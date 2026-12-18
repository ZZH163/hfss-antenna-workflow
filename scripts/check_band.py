"""Read-only check of a single HFSS nominal dB report. Python 3.9+."""
import argparse
import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path


def assess(raw, band, limits, gap=None):
    start, stop, step = map(float, band)
    if not all(map(math.isfinite, (start, stop, step))) or not (0 <= start < stop and step > 0):
        raise ValueError("Expected finite start < stop and positive step")
    count = round((stop - start) / step)
    tol = step * 1e-6
    if count < 1 or abs(start + count * step - stop) > tol:
        raise ValueError("Grid must include both band edges")
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig")), strict=True)
    header = [s.strip() for s in next(reader, [])]
    if not header or not re.fullmatch(r"Freq\s*\[(?:Hz|kHz|MHz|GHz|THz)\]", header[0]):
        raise ValueError("Missing or unsupported HFSS frequency header")
    columns = [re.sub(r"\s*\[\s*(?:dB)?\s*\]$", "", s) for s in header[1:]]
    if len(set(columns)) != len(columns):
        raise ValueError("Duplicate traces; export a single variation")
    rules = {}
    for key, op, limit in limits:
        limit = float(limit)
        if (key not in columns or not re.fullmatch(r"dB\(S\([^()]+\)\)", key)
                or key in rules or op not in ("lt", "le") or not math.isfinite(limit)):
            raise ValueError("Invalid, ambiguous or missing dB(S(...)) limit: " + key)
        rules[key] = (op, limit)
    if not rules or (gap and (len(set(gap)) != 2 or not set(gap) <= rules.keys())):
        raise ValueError("Specify limits and two distinct limited traces for gap")
    rows = []
    prev = -math.inf
    for line, row in enumerate(reader, 2):
        if not row:
            continue
        if len(row) != len(header):
            raise ValueError(f"Column count changed at row {line}")
        f, *values = map(float, row)
        if not all(map(math.isfinite, [f] + values)) or f <= prev:
            raise ValueError(f"Nonfinite, repeated or reversed sample at row {line}")
        prev = f
        if start - tol <= f <= stop + tol:
            if abs(f - start - len(rows) * step) > tol:
                raise ValueError(f"Unexpected sample or missing grid point near {f}")
            rows.append((f, dict(zip(columns, values))))
    if len(rows) != count + 1:
        raise ValueError("Incomplete band")
    metrics = {}
    for key, (op, limit) in rules.items():
        f, vals = max(rows, key=lambda r: r[1][key])
        peak = vals[key]
        metrics[key] = dict(worst_db=peak, frequency=f, op=op, limit_db=limit,
                            margin_db=limit - peak, passed=peak < limit if op == "lt" else peak <= limit)
    out = dict(sha256=hashlib.sha256(raw).hexdigest(), frequency_axis=header[0],
               grid=[start, stop, step], points=len(rows), traces=metrics,
               samples_pass=all(m["passed"] for m in metrics.values()))
    if gap:
        diffs = [(abs(v[gap[0]] - v[gap[1]]), f) for f, v in rows]
        worst, freq = max(diffs, key=lambda d: d[0])
        out["gap"] = dict(traces=gap, mean_db=math.fsum(d for d, _ in diffs) / len(rows),
                          max_db=worst, frequency=freq)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--band", nargs=3, required=True, metavar=("START", "STOP", "STEP"))
    parser.add_argument("--limit", nargs=3, action="append", required=True, metavar=("TRACE", "lt|le", "DB"))
    parser.add_argument("--gap", nargs=2)
    args = parser.parse_args()
    try:
        result = assess(args.csv.read_bytes(), args.band, args.limit, args.gap)
        result["source"] = str(args.csv.resolve())
        print(json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2))
    except (OSError, ValueError, csv.Error, OverflowError) as exc:
        parser.error(str(exc))
    raise SystemExit(0 if result["samples_pass"] else 1)
