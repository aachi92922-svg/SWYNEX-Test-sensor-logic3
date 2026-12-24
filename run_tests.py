"""Test the sensor logic for missing samples and out-of-range values.
Usage: python run_tests.py"""
import csv, os
from datetime import datetime, timedelta
from simulator import FIELDS, read_samples, state_of

HEADER = ",".join(FIELDS)

def row(value="42", threshold="60", sample="TEST", hour=8):
    return f"{sample},2026-01-01T{hour:02d}:00:00Z,voltage,{value},{threshold},open"

def find_gaps(rows):
    """Return hourly timestamps that are missing between the first and last sample."""
    times = [datetime.strptime(r["timestamp"], "%Y-%m-%dT%H:%M:%SZ") for r in rows]
    gaps, t = [], min(times)
    while t < max(times):
        t += timedelta(hours=1)
        if t not in times:
            gaps.append(t.strftime("%H:%M"))
    return gaps

def observe(rows):
    if not rows:
        return "no samples"
    states = [state_of(r) for r in rows]
    if len(rows) == 1:
        state, reason = states[0]
        return f"{state}: {reason}" if state == "ERROR" else state
    counts = " ".join(f"{sum(s == n for s, _ in states)} {n}" for n in ("NORMAL", "ALERT", "ERROR"))
    gaps = find_gaps(rows)
    return f"{counts}; gaps: {', '.join(gaps) if gaps else 'none'}"

RANGE = "ERROR: out of range 0-100"
NAN = "ERROR: value or threshold is not a number"
CASES = [  # id, description, data rows (None = supplied file), expected
    ("T01", "Normal input", None, "11 NORMAL 13 ALERT 0 ERROR; gaps: none"),
    ("T02", "Missing or empty input (empty value)", [row("")], "ERROR: missing value"),
    ("T03", "Constraint violation (value 500)", [row("500")], RANGE),
    ("T04", "Empty threshold", [row(threshold="")], "ERROR: missing threshold"),
    ("T05", "Empty file (header only)", [], "no samples"),
    ("T06", "Missing sample (09:00 row absent)", [row(sample="A", hour=8), row(sample="B", hour=10)], "2 NORMAL 0 ALERT 0 ERROR; gaps: 09:00"),
    ("T07", "Negative value (-1)", [row("-1")], RANGE),
    ("T08", "Just above range (100.1)", [row("100.1")], RANGE),
    ("T09", "Lower boundary (0)", [row("0")], "NORMAL"),
    ("T10", "Upper boundary (100)", [row("100")], "ALERT"),
    ("T11", "Value equals threshold", [row("60")], "NORMAL"),
    ("T12", "Threshold out of range (150)", [row(threshold="150")], RANGE),
    ("T13", "Text instead of number", [row("abc")], NAN),
]

def main():
    os.makedirs("test-inputs", exist_ok=True)
    results, log = [], []
    for test_id, name, data, expected in CASES:
        path = "practice-data.csv"
        if data is not None:
            path = f"test-inputs/{test_id}.csv"
            with open(path, "w", newline="") as fh:
                fh.write("\n".join([HEADER] + data) + "\n")
        observed = observe(read_samples(path))
        verdict = "Pass" if observed == expected else "Fail"
        results.append([test_id, name, expected, observed, verdict, path])
        log.append(f"{test_id} {verdict} | {name} | expected: {expected} | observed: {observed}")
    log.append(f"Passed {sum(r[4] == 'Pass' for r in results)} of {len(results)}")
    with open("test-results.csv", "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
        writer.writerows(results)
    with open("test-log.txt", "w") as fh:
        fh.write("\n".join(log) + "\n")
    print("\n".join(log))

if __name__ == "__main__":
    main()
