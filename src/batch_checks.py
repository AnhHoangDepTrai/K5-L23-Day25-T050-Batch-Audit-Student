"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

# Nhóm T050: một class chỉ được dùng để kết luận lỗi cả lô khi có đủ box (≥ 12 box, tránh cảnh báo từ vài box lẻ).
MIN_CLASS_N = 12
# Đáy box so với mặt đất cục bộ: mặt đường phân vị 5 thấp hơn vỉa hè/làn xe đạp ~0,1–0,3 m, ngưỡng lỗi cả lô là 0,35 m.
BASE_GROUND_MAX = 0.35
# Độ cao đáy tuyệt đối chỉ là bằng chứng phụ: mặt đường mỗi cảnh khác nhau tới ±0,4 m.
REF_BASE_TOL = 0.25
# Tỉ lệ box nằm trong Bảng 4.3 của các lô sạch là 0,5–0,7 (Car) và > 0,9 (Cyclist).
SIZE_INSIDE_MIN = 0.30
# Dịch cả lô: dò lưới ±0,6 m, bước 0,05 m; cảnh báo khi |dịch| ≥ 0,25 m và số điểm trong box tăng ≥ 15 %.
XY_GRID = np.round(np.arange(-0.6, 0.601, 0.05), 3)
XY_SHIFT_MIN = 0.25
XY_GAIN_MIN = 1.15
# Cyclist quay ngược so với Car gần nhất (≤ 8 m) lệch > 135°. Lô sạch: 13–41 %; lật cả lô sẽ > 60 %.
YAW_REVERSED_MAX = 0.60
YAW_MIN_PAIRS = 10


def _classes(lot):
    out = {}
    for b in lot:
        out.setdefault(b["label"], []).append(b)
    return out


def _yaw_diff(a, b):
    d = abs(a - b) % math.tau
    return min(d, math.tau - d)


def batch_rule_base(lot, ctx):
    """L-Z: trung vị (đáy box − mặt đất quanh box) theo class; đáy tuyệt đối so với REF_BASE chỉ ghi làm bằng chứng."""
    evidence, flagged = {}, []
    for cls, group in _classes(lot).items():
        key = cls.lower()
        gaps = [base(b) - g for b in group if (g := ctx.ground_z(b)) is not None]
        evidence[f"n_{key}"] = len(group)
        evidence[f"median_base_{key}"] = round(statistics.median(base(b) for b in group), 3)
        if cls in REF_BASE:
            evidence[f"ref_base_{key}"] = REF_BASE[cls]
        if gaps:
            gap = round(statistics.median(gaps), 3)
            evidence[f"median_base_minus_ground_{key}"] = gap
            evidence[f"share_E2_{key}"] = round(sum(abs(v) > 0.3 for v in gaps) / len(gaps), 3)
            if len(group) >= MIN_CLASS_N and abs(gap) > BASE_GROUND_MAX:
                flagged.append(cls)
                evidence[f"suggest_dz_{key}"] = round(-(gap - 0.08), 2)
    evidence["flag_classes"] = flagged
    flag = bool(flagged)
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """L-SIZE: trung vị dài/rộng/cao và tỉ lệ box nằm trong Bảng 4.3, theo class."""
    evidence, flagged = {}, []
    for cls, group in _classes(lot).items():
        key = cls.lower()
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(lo <= b[k] <= hi for k, (lo, hi) in zip("lwh", SIZES[cls])) for b in group) / len(group)
        out_of_table = [k for k, (lo, hi) in zip("lwh", SIZES[cls]) if not lo <= med[k] <= hi]
        evidence[f"median_lwh_{key}"] = [round(med[k], 3) for k in "lwh"]
        evidence[f"share_in_table_{key}"] = round(inside, 3)
        if len(group) >= MIN_CLASS_N and (inside < SIZE_INSIDE_MIN or len(out_of_table) >= 2):
            flagged.append(cls)
            evidence[f"median_outside_table_{key}"] = out_of_table
    evidence["flag_classes"] = flagged
    flag = bool(flagged)
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def _best_shift(group, ctx):
    """Dịch (dx, dy) chung cho cả nhóm box làm tổng số điểm LiDAR (trên mặt đất) nằm trong đáy box lớn nhất."""
    prepared = []
    for b in group:
        big = dict(b, l=b["l"] + 2.0, w=b["w"] + 2.0, h=b["h"] + 0.4)
        pts = ctx.points_in(big)
        ground = ctx.ground_z(b)
        pts = pts[pts[:, 2] > (ground if ground is not None else base(b)) + 0.25]
        prepared.append((b, pts[:, 0] - b["x"], pts[:, 1] - b["y"], math.cos(b["yaw"]), math.sin(b["yaw"])))
    score = np.zeros((len(XY_GRID), len(XY_GRID)))
    for i, dx in enumerate(XY_GRID):
        for j, dy in enumerate(XY_GRID):
            total = 0
            for b, px, py, c, s in prepared:
                ux, uy = px - dx, py - dy
                total += np.count_nonzero((np.abs(c * ux + s * uy) <= b["l"] / 2) & (np.abs(-s * ux + c * uy) <= b["w"] / 2))
            score[i, j] = total
    zero = int(np.argmin(np.abs(XY_GRID)))
    i, j = np.unravel_index(score.argmax(), score.shape)
    gain = score[i, j] / score[zero, zero] if score[zero, zero] else float("inf")
    return float(XY_GRID[i]), float(XY_GRID[j]), round(float(gain), 3)


def batch_rule_xy(lot, ctx):
    """L-XY: Car và Cyclist cùng cần một phép dịch ngang giống nhau để ôm điểm LiDAR. Lệch tâm box so với tâm điểm ghi làm bằng chứng."""
    evidence, shifts = {}, {}
    for cls, group in _classes(lot).items():
        key = cls.lower()
        offsets = []
        for b in group:
            pts = ctx.points_in(b)
            if len(pts) >= 10:
                offsets.append((float(pts[:, 0].mean()) - b["x"], float(pts[:, 1].mean()) - b["y"]))
        if offsets:
            evidence[f"median_centroid_offset_xy_{key}"] = [round(statistics.median(o[0] for o in offsets), 3),
                                                             round(statistics.median(o[1] for o in offsets), 3)]
        if cls in ("Car", "Cyclist") and len(group) >= MIN_CLASS_N:
            dx, dy, gain = _best_shift(group, ctx)
            evidence[f"best_shift_xy_{key}"] = [dx, dy]
            evidence[f"points_gain_{key}"] = gain
            if math.hypot(dx, dy) >= XY_SHIFT_MIN and gain >= XY_GAIN_MIN:
                shifts[cls] = (dx, dy)
    agree = (len(shifts) == 2 and math.dist(shifts["Car"], shifts["Cyclist"]) <= 0.15)
    # Chỉ một class muốn dịch thường là do box sai kích thước (box co lại ôm nửa gần của xe), không phải L-XY.
    evidence["shift_classes"] = sorted(shifts)
    if agree:
        evidence["suggest_dxdy"] = [round((shifts["Car"][0] + shifts["Cyclist"][0]) / 2, 3),
                                    round((shifts["Car"][1] + shifts["Cyclist"][1]) / 2, 3)]
    return {"flag": agree, "type": "L-XY" if agree else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """L-YAW (dấu hiệu): tỉ lệ Cyclist lệch yaw > 135° trên các cặp song song (< 45° hoặc > 135°) với Car gần nhất trong 8 m."""
    pairs = aligned = reversed_ = 0
    for b in lot:
        if b["label"] != "Cyclist":
            continue
        cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
        if not cars:
            continue
        car = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
        pairs += 1
        diff = _yaw_diff(b["yaw"], car["yaw"])
        if diff < math.radians(45):
            aligned += 1
        elif diff > math.radians(135):
            reversed_ += 1
    parallel = aligned + reversed_
    share_all = round(reversed_ / pairs, 3) if pairs else None
    share_parallel = round(reversed_ / parallel, 3) if parallel else None
    flag = parallel >= YAW_MIN_PAIRS and share_parallel > YAW_REVERSED_MAX
    return {
        "flag": flag,
        "type": "L-YAW" if flag else "L-NONE",
        "evidence": {
            "cyclist_car_pairs": pairs,
            "parallel_pairs": parallel,
            "cyclist_aligned": aligned,
            "cyclist_reversed": reversed_,
            "share_reversed_all": share_all,
            "share_reversed_parallel": share_parallel,
        },
    }


def batch_rule_codes(lot, ctx):
    """Tỉ lệ box bị cảnh báo theo từng mã E (từ các rule_* phía trên). Chỉ ghi bằng chứng, không tự cắm cờ."""
    counts = {}
    for b in lot:
        for rule in (rule_base, rule_size, rule_points):
            for code in rule(b, ctx):
                counts[code] = counts.get(code, 0) + 1
    evidence = {f"share_{code}": round(n / len(lot), 3) for code, n in sorted(counts.items())} if lot else {}
    evidence["n_boxes"] = len(lot)
    return {"flag": False, "type": "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries, quiet = [], {}
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
            else:
                quiet[rule_name] = result.get("evidence", {})
        # Lô không cờ vẫn giữ số đo của mọi rule để so với lô khác.
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": quiet}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
