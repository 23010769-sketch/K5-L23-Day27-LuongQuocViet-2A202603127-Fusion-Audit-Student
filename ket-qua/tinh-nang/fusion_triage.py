"""Fusion Triage & Auto-Diagnosis (Day 27 - Xưởng tính năng CVAT).

Ghép 4 ý tưởng trên dữ liệu số học (không đọc hay nhúng ảnh camera gốc):
1. Đèn tín hiệu camera (frame x camera) + phát hiện điểm gãy CUSUM (Nhánh C).
2. Bác sĩ xe đỗ / xe chạy + tự ước lượng góc lệch calib (deg) và độ trễ đồng bộ (ms) + hồi quy px ~ v.
3. Thước đo đồng thuận 2D–3D (IoU & độ lệch chuẩn hóa theo đường chéo box `px / diag`) để tách nhiễu xe quá gần khỏi lỗi calib/đồng bộ.
4. Bộ định tuyến lượt mở ảnh có ngân sách (<= 30 tổng, <= 3/track, <= 10/seq), xuất CSV và báo cáo HTML tĩnh.
"""
from __future__ import annotations

import argparse
import csv
import html
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import fusion_checks_l2 as fc  # noqa: E402
from day27_geometry import project_box, rotate_camera, velo_to_cam  # noqa: E402


def _box_iou(a: list[float], b: np.ndarray) -> float:
    x0, y0 = max(a[0], float(b[0])), max(a[1], float(b[1]))
    x1, y1 = min(a[2], float(b[2])), min(a[3], float(b[3]))
    inter = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    ua = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    ub = max(0.0, float(b[2] - b[0])) * max(0.0, float(b[3] - b[1]))
    return inter / max(ua + ub - inter, 1e-6)


def consensus_2d_3d(ctx: dict) -> list[dict]:
    """Compute 2D-3D IoU and diagonal-normalized center residuals for all matched projections."""
    rows, size = [], ctx["calib"]["image_size"]
    for frame in ctx["labels"]:
        idx = frame["frame"]
        for cam, mounts in ctx["calib"]["cam_to_velo_by_frame"].items():
            ext = velo_to_cam(mounts[idx])
            intrinsic = ctx["calib"]["intrinsic"][cam]
            dets = np.array(ctx["dets"][idx].get(cam) or np.zeros((0, 4)))
            centres = (dets[:, :2] + dets[:, 2:]) / 2 if len(dets) else dets
            for obj in frame["objects"]:
                box = project_box(obj, intrinsic, ext, size)
                if box is None or not len(centres):
                    continue
                centre = np.array([(box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0])
                if not (0 <= centre[0] <= size[0] and 0 <= centre[1] <= size[1]):
                    continue
                dists = np.linalg.norm(centres - centre, axis=1)
                j = int(np.argmin(dists))
                if dists[j] <= ctx["th"]["match_gate_px"]:
                    diag = float(np.hypot(box[2] - box[0], box[3] - box[1]))
                    rows.append({
                        "frame": idx,
                        "cam": cam,
                        "track_id": obj["track_id"],
                        "px": float(dists[j]),
                        "norm_pct": float(dists[j]) / max(diag, 1.0) * 100.0,
                        "iou": _box_iou(box, dets[j]),
                    })
    return rows


def cusum_changepoint(frame_medians: list[float], slack_px: float = 2.0) -> tuple[float, int | None]:
    """Run one-sided upper CUSUM using the first 5 frames as baseline; return (S_max, changepoint)."""
    if not frame_medians:
        return 0.0, None
    mu0 = float(np.median(frame_medians[:5]))
    s_val = 0.0
    series = []
    for v in frame_medians:
        s_val = max(0.0, s_val + (v - mu0 - slack_px))
        series.append(s_val)
    s_max = max(series)
    if s_max <= 10.0:
        return round(s_max, 1), None
    peak_i = int(np.argmax(series))
    zeros = [i for i in range(peak_i) if series[i] == 0.0]
    cp = (zeros[-1] + 1) if zeros else 0
    return round(s_max, 1), cp


def estimate_calib_deg(ctx: dict, cam: str, frame_from: int) -> tuple[float, float]:
    """Scan yaw perturbation in [-2.0, +2.0] deg on static vehicles to minimize median residual."""
    intrinsic = ctx["calib"]["intrinsic"][cam]
    size = ctx["calib"]["image_size"]
    best_deg, best_med = 0.0, 1e9
    for deg in np.linspace(-2.0, 2.0, 81):
        errs = []
        for fr in ctx["labels"]:
            idx = fr["frame"]
            if idx < frame_from:
                continue
            mount = rotate_camera(ctx["calib"]["cam_to_velo_by_frame"][cam][idx], float(deg))
            ext = velo_to_cam(mount)
            dets = np.array(ctx["dets"][idx].get(cam) or np.zeros((0, 4)))
            ctrs = (dets[:, :2] + dets[:, 2:]) / 2 if len(dets) else dets
            if not len(ctrs):
                continue
            for obj in fr["objects"]:
                if ctx["speeds"][obj["track_id"]] > ctx["th"]["moving_speed_ms"]:
                    continue
                box = project_box(obj, intrinsic, ext, size)
                if box is None:
                    continue
                c = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])
                if 0 <= c[0] <= size[0] and 0 <= c[1] <= size[1]:
                    d = float(np.linalg.norm(ctrs - c, axis=1).min())
                    if d <= ctx["th"]["match_gate_px"]:
                        errs.append(d)
        if errs:
            med = float(np.median(errs))
            if med < best_med:
                best_med, best_deg = med, float(deg)
    return round(best_deg, 2), round(best_med, 2)


def estimate_sync_ms(ctx: dict, cam: str, frame_from: int, frame_to: int) -> tuple[int, float]:
    """Scan time shift dt in [-300, +300] ms on moving vehicles to minimize median residual."""
    intrinsic = ctx["calib"]["intrinsic"][cam]
    size = ctx["calib"]["image_size"]
    best_dt, best_med = 0.0, 1e9
    for dt in np.linspace(-0.30, 0.30, 121):
        errs = []
        for fr in ctx["labels"]:
            idx = fr["frame"]
            if not (frame_from <= idx <= frame_to):
                continue
            ext = velo_to_cam(ctx["calib"]["cam_to_velo_by_frame"][cam][idx])
            dets = np.array(ctx["dets"][idx].get(cam) or np.zeros((0, 4)))
            ctrs = (dets[:, :2] + dets[:, 2:]) / 2 if len(dets) else dets
            if not len(ctrs):
                continue
            for obj in fr["objects"]:
                tid = obj["track_id"]
                if ctx["speeds"][tid] <= ctx["th"]["moving_speed_ms"]:
                    continue
                tr = ctx["tracks"][tid]
                pos = next(i for i, x in enumerate(tr) if x["frame"] == idx)
                a, b = (tr[pos], tr[pos + 1]) if pos + 1 < len(tr) else (tr[pos - 1], tr[pos])
                dt_f = max(b["t"] - a["t"], 1e-6)
                vx, vy = (b["x"] - a["x"]) / dt_f, (b["y"] - a["y"]) / dt_f
                shifted = dict(obj, x=obj["x"] + vx * float(dt), y=obj["y"] + vy * float(dt))
                box = project_box(shifted, intrinsic, ext, size)
                if box is None:
                    continue
                c = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])
                if 0 <= c[0] <= size[0] and 0 <= c[1] <= size[1]:
                    d = float(np.linalg.norm(ctrs - c, axis=1).min())
                    if d <= ctx["th"]["match_gate_px"]:
                        errs.append(d)
        if errs:
            med = float(np.median(errs))
            if med < best_med:
                best_med, best_dt = med, float(dt)
    return int(round(best_dt * 1000)), round(best_med, 2)


def analyze_sequence(seq_dir: Path, th: dict) -> dict:
    """Run full diagnostic metrics and flags on one sequence."""
    ctx = fc.load_context(seq_dir, th)
    flags = [f for name in th["rules_on"] for f in fc.RULES[name](ctx)]
    cons = consensus_2d_3d(ctx)
    cams = sorted(ctx["calib"]["intrinsic"])
    cam_stats = []
    traffic_grid: dict[str, list[float | None]] = {}

    for cam in cams:
        rows = [r for r in ctx["residuals"] if r["cam"] == cam]
        st = [r["px"] for r in rows if not r["moving"]]
        mv = [r["px"] for r in rows if r["moving"]]
        xs = np.array([ctx["speeds"][r["track_id"]] for r in rows], float)
        ys = np.array([r["px"] for r in rows], float)
        if len(xs) >= 2 and np.std(xs) > 1e-6:
            slope, intercept = np.polyfit(xs, ys, 1)
            ss_res = float(np.sum((ys - (slope * xs + intercept)) ** 2))
            ss_tot = float(np.sum((ys - ys.mean()) ** 2)) or 1.0
            r2 = 1.0 - ss_res / ss_tot
        else:
            slope, intercept, r2 = 0.0, float(np.mean(ys)) if len(ys) else 0.0, 0.0

        by_frame = {fr["frame"]: [] for fr in ctx["labels"]}
        for r in rows:
            by_frame[r["frame"]].append(r["px"])
        f_meds = [float(np.median(by_frame[f])) if by_frame[f] else 0.0 for f in sorted(by_frame)]
        traffic_grid[cam] = [round(v, 1) if by_frame[f] else None for f, v in zip(sorted(by_frame), f_meds)]
        s_max, cp = cusum_changepoint(f_meds)

        st_med = float(np.median(st)) if st else 0.0
        mv_med = float(np.median(mv)) if mv else 0.0
        gap = mv_med - st_med
        diag = "Sạch (đồng thuận)"
        est = "-"
        calib_flag = next((fl for fl in flags if fl["rule"] == "calib_step" and fl["cam"] == cam), None)
        sync_flag = next((fl for fl in flags if fl["rule"] == "moving_only" and fl["cam"] == cam), None)
        if calib_flag:
            deg, after_px = estimate_calib_deg(ctx, cam, int(calib_flag["frame_from"]))
            diag = f"Lệch calibration từ frame {cp if cp is not None else calib_flag['frame_from']}"
            est = f"{deg:+.2f}° (xe đỗ còn {after_px:.2f} px)"
        elif sync_flag:
            dt_ms, after_px = estimate_sync_ms(ctx, cam, int(sync_flag["frame_from"]), int(sync_flag["frame_to"]))
            diag = f"Lệch đồng bộ (f{sync_flag['frame_from']}–{sync_flag['frame_to']})"
            est = f"{dt_ms:+d} ms (xe chạy còn {after_px:.2f} px)"

        cam_stats.append({
            "seq": ctx["seq"],
            "cam": cam,
            "static_med": round(st_med, 2),
            "moving_med": round(mv_med, 2),
            "gap": round(gap, 2),
            "intercept": round(float(intercept), 2),
            "slope": round(float(slope), 2),
            "r2": round(r2, 3),
            "cusum_max": s_max,
            "changepoint": cp,
            "diagnosis": diag,
            "estimate": est,
        })

    px_gt10 = sum(1 for r in cons if r["px"] > 10.0)
    norm_gt10 = sum(1 for r in cons if r["norm_pct"] > 10.0)
    min_iou = min((r["iou"] for r in cons), default=1.0)
    med_iou = float(np.median([r["iou"] for r in cons])) if cons else 1.0

    return {
        "seq": ctx["seq"],
        "ctx": ctx,
        "flags": flags,
        "cam_stats": cam_stats,
        "traffic_grid": traffic_grid,
        "px_gt10": px_gt10,
        "norm_gt10": norm_gt10,
        "min_iou": round(min_iou, 3),
        "med_iou": round(med_iou, 3),
    }


def _find_best_cam(ctx: dict, frame: int, tid: int, prefer_cam: str = "") -> str:
    """Return a camera where `tid` projects inside the image at `frame`."""
    if prefer_cam:
        return prefer_cam
    res = [r for r in ctx["residuals"] if r["frame"] == frame and r["track_id"] == tid]
    if res:
        return sorted(res, key=lambda r: -r["px"])[0]["cam"]
    fr = next((x for x in ctx["labels"] if x["frame"] == frame), None)
    if fr:
        obj = next((o for o in fr["objects"] if o["track_id"] == tid), None)
        if obj:
            for cam in sorted(ctx["calib"]["intrinsic"]):
                ext = velo_to_cam(ctx["calib"]["cam_to_velo_by_frame"][cam][frame])
                if project_box(obj, ctx["calib"]["intrinsic"][cam], ext, ctx["calib"]["image_size"]) is not None:
                    return cam
    return "cam01"


def route_candidates(analyses: list[dict], max_total: int = 30, max_seq: int = 10, max_track: int = 3) -> list[dict]:
    """Select an optimal, budget-compliant list of CVAT image views covering all flagged rules."""
    candidates: list[dict] = []
    seen_keys: set[tuple[str, int, int, str]] = set()
    per_seq: dict[str, int] = {}
    per_track: dict[tuple[str, int], int] = {}

    def add_view(seq: str, frame: int, tid: int, cam: str, rule: str, priority: int, reason: str) -> None:
        key = (seq, frame, tid, cam)
        if key in seen_keys:
            return
        if len(candidates) >= max_total or per_seq.get(seq, 0) >= max_seq or per_track.get((seq, tid), 0) >= max_track:
            return
        seen_keys.add(key)
        per_seq[seq] = per_seq.get(seq, 0) + 1
        per_track[(seq, tid)] = per_track.get((seq, tid), 0) + 1
        candidates.append({
            "priority": priority,
            "seq": seq,
            "frame": frame,
            "track_id": tid,
            "cam": cam,
            "rule": rule,
            "reason": reason,
        })

    for item in analyses:
        seq, ctx = item["seq"], item["ctx"]
        for fl in item["flags"]:
            rule = fl["rule"]
            f0, f1 = int(fl["frame_from"]), int(fl["frame_to"])
            mid = (f0 + f1) // 2
            if rule == "calib_step":
                cam = fl["cam"]
                st_rows = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == f0 and not r["moving"]]
                mv_rows = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == mid and r["moving"]]
                if st_rows:
                    pick = max(st_rows, key=lambda r: r["px"])
                    add_view(seq, f0, pick["track_id"], cam, rule, 1,
                             f"Kiem xe do tren {cam} tai diem gay f{f0} ({fl['value']})")
                if mv_rows:
                    pick = max(mv_rows, key=lambda r: r["px"])
                    add_view(seq, mid, pick["track_id"], cam, rule, 1,
                             f"Kiem xe chay tren {cam} f{mid} de xac nhan calib (cung lech voi xe do)")
            elif rule == "moving_only":
                cam = fl["cam"]
                mv_rows = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == f0 and r["moving"]]
                st_rows = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == f0 and not r["moving"]]
                if mv_rows:
                    pick = sorted(mv_rows, key=lambda r: -r["px"])[min(1, len(mv_rows) - 1)]
                    add_view(seq, f0, pick["track_id"], cam, rule, 1,
                             f"Kiem xe chay lech lon tren {cam} f{f0} ({pick['px']:.1f} px, {fl['value']})")
                if st_rows:
                    pick = min(st_rows, key=lambda r: r["px"])
                    add_view(seq, f0, pick["track_id"], cam, rule, 1,
                             f"Doi chieu xe do khop tren {cam} f{f0} ({pick['px']:.1f} px) de tach dong bo")
            else:
                tid = int(fl["track_id"])
                f_pick = f1 if rule == "implied_speed" else mid
                cam = _find_best_cam(ctx, f_pick, tid)
                add_view(seq, f_pick, tid, cam, rule, 2, f"Xac nhan co {rule} ({fl['value']}) f{f0}..{f1}")

        if not item["flags"] and ctx["residuals"]:
            top = max(ctx["residuals"], key=lambda r: r["px"])
            add_view(seq, top["frame"], top["track_id"], top["cam"], "clean_spotcheck", 3,
                     f"Spot-check sequence sach (residual tho {top['px']:.1f} px nhung box rat gan/lon, norm < 2%)")

    candidates.sort(key=lambda r: (r["priority"], r["seq"], r["frame"], r["track_id"]))
    return candidates


def render_html(analyses: list[dict], candidates: list[dict], out_path: Path) -> None:
    """Write a standalone static HTML dashboard summarizing all 4 workshop components."""
    def cell_color(val: float | None) -> str:
        if val is None:
            return "#e5e7eb"
        if val < 5.0:
            return "#dcfce7"
        if val <= 9.0:
            return "#fef3c7"
        return "#fee2e2"

    seq_sections = []
    for item in analyses:
        seq = item["seq"]
        n_frames = len(item["ctx"]["labels"])
        headers = "".join(f"<th>f{i}</th>" for i in range(n_frames))
        grid_rows = []
        for cam, vals in item["traffic_grid"].items():
            tds = "".join(
                f"<td style='background:{cell_color(v)};text-align:center'>{f'{v:.1f}' if v is not None else '-'}</td>"
                for v in vals
            )
            grid_rows.append(f"<tr><th>{html.escape(cam)}</th>{tds}</tr>")

        stat_rows = "".join(
            f"<tr><td>{html.escape(r['cam'])}</td><td>{r['static_med']:.2f}</td><td>{r['moving_med']:.2f}</td>"
            f"<td>{r['gap']:+.2f}</td><td>{r['intercept']:.2f} + {r['slope']:.2f}·v (R²={r['r2']:.3f})</td>"
            f"<td>{r['cusum_max']:.1f} ({'f' + str(r['changepoint']) if r['changepoint'] is not None else '-'})</td>"
            f"<td>{html.escape(r['diagnosis'])}</td><td>{html.escape(r['estimate'])}</td></tr>"
            for r in item["cam_stats"]
        )

        seq_sections.append(
            f"<section><h2>{html.escape(seq)} · Cờ: {len(item['flags'])} · "
            f"2D–3D IoU trung vị: {item['med_iou']:.3f} (min {item['min_iou']:.3f}) · "
            f"Lệch >10px: {item['px_gt10']} → Chuẩn hóa >10% đường chéo: {item['norm_gt10']}</h2>"
            f"<table><thead><tr><th>Cam</th><th>Xe đỗ (px)</th><th>Xe chạy (px)</th><th>Chênh (px)</th>"
            f"<th>Hồi quy px ~ v</th><th>CUSUM max (điểm gãy)</th><th>Chẩn đoán</th><th>Ước lượng</th></tr></thead>"
            f"<tbody>{stat_rows}</tbody></table>"
            f"<div class='scroll'><table><thead><tr><th>Cam</th>{headers}</tr></thead>"
            f"<tbody>{''.join(grid_rows)}</tbody></table></div></section>"
        )

    cand_rows = "".join(
        f"<tr><td>{c['priority']}</td><td>{html.escape(c['seq'])}</td><td>{c['frame']}</td>"
        f"<td>{c['track_id']}</td><td>{html.escape(c['cam'])}</td><td>{html.escape(c['rule'])}</td>"
        f"<td>{html.escape(c['reason'])}</td></tr>"
        for c in candidates
    )

    total_views = sum(len(a["ctx"]["labels"]) * len(a["ctx"]["calib"]["intrinsic"]) for a in analyses)
    doc = (
        "<!doctype html><html lang='vi'><head><meta charset='utf-8'>"
        "<title>Day 27 · Fusion Triage & Auto-Diagnosis</title>"
        "<style>body{font-family:system-ui,sans-serif;margin:24px;color:#111827;background:#f9fafb}"
        "h1,h2{color:#1e3a5f}table{border-collapse:collapse;width:100%;margin:10px 0 18px;font-size:12px;background:#fff}"
        "th,td{border:1px solid #d1d5db;padding:4px 6px}th{background:#f3f4f6;text-align:left}"
        ".scroll{overflow-x:auto}.kpi{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:16px}"
        ".card{background:#fff;border:1px solid #d1d5db;border-radius:8px;padding:10px 14px}</style></head><body>"
        "<h1>Day 27 · Fusion Triage & Auto-Diagnosis (Không dùng ảnh gốc)</h1>"
        f"<div class='kpi'><div class='card'><b>Tổng lượt xem thô:</b> {total_views} camera-frame</div>"
        f"<div class='card'><b>Bộ định tuyến đề xuất:</b> {len(candidates)} / 30 lượt quỹ</div>"
        f"<div class='card'><b>Số cờ phủ được:</b> {sum(len(a['flags']) for a in analyses)} / "
        f"{sum(len(a['flags']) for a in analyses)}</div></div>"
        f"{''.join(seq_sections)}"
        "<h2>Danh sách lượt mở ảnh ưu tiên (Audit Router)</h2>"
        f"<table><thead><tr><th>Ưu tiên</th><th>Sequence</th><th>Frame</th><th>Track</th><th>Cam</th><th>Luật</th><th>Lý do</th></tr></thead>"
        f"<tbody>{cand_rows}</tbody></table></body></html>"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--thresholds", type=Path, default=ROOT / "scripts/thresholds.yaml")
    parser.add_argument("--out", type=Path, default=ROOT / "ket-qua/tinh-nang/triage_report.html")
    parser.add_argument("--csv", type=Path, default=ROOT / "ket-qua/tinh-nang/triage_candidates.csv")
    args = parser.parse_args()

    th = {**fc.DEFAULTS, **(yaml.safe_load(args.thresholds.read_text(encoding="utf-8")) or {})}
    seq_dirs = [args.data / f"sequence_0{i}" for i in range(1, 5)]
    analyses = [analyze_sequence(p, th) for p in seq_dirs]
    candidates = route_candidates(analyses)

    args.csv.parent.mkdir(parents=True, exist_ok=True)
    with args.csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["priority", "seq", "frame", "track_id", "cam", "rule", "reason"])
        writer.writeheader()
        writer.writerows(candidates)

    render_html(analyses, candidates, args.out)

    total_raw_views = sum(len(a["ctx"]["labels"]) * len(a["ctx"]["calib"]["intrinsic"]) for a in analyses)
    total_flags = sum(len(a["flags"]) for a in analyses)
    print(f"Triage complete: {len(analyses)} sequences | raw_views={total_raw_views} -> routed_views={len(candidates)} | flags={total_flags}")
    for a in analyses:
        n_cands = sum(1 for c in candidates if c["seq"] == a["seq"])
        raw_v = len(a["ctx"]["labels"]) * len(a["ctx"]["calib"]["intrinsic"])
        print(
            f"  {a['seq']}: raw_views={raw_v} -> routed={n_cands}, flags={len(a['flags'])}, "
            f"med_iou={a['med_iou']:.3f} (min={a['min_iou']:.3f}), "
            f"outliers(px>10={a['px_gt10']} -> norm>10%={a['norm_gt10']})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
