"""Simulated sensor firmware: read each sample, then set NORMAL, ALERT or ERROR.
Usage: python simulator.py [input.csv] [output.csv]"""
import csv, sys

FIELDS = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]
UNITS = {"voltage": "V", "current": "A", "temperature": "degC"}

def read_samples(path):
    """Simulated sensor read: one CSV row is one reading."""
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))

def state_of(row):
    """Return (state, reason). ALERT only when value is above threshold."""
    missing = [f for f in FIELDS if not (row.get(f) or "").strip()]
    if missing:
        return "ERROR", "missing " + " ".join(missing)
    if row["sensor"] not in UNITS:
        return "ERROR", "unknown sensor"
    try:
        value, limit = float(row["value"]), float(row["threshold"])
    except ValueError:
        return "ERROR", "value or threshold is not a number"
    if not (0 <= value <= 100 and 0 <= limit <= 100):
        return "ERROR", "out of range 0-100"
    if value > limit:
        return "ALERT", "value above threshold"
    return "NORMAL", "value at or below threshold"

def main(source="practice-data.csv", target="simulator-output.csv"):
    rows = read_samples(source)
    if not rows:
        print("ERROR: no samples to read")
        return
    count = {"NORMAL": 0, "ALERT": 0, "ERROR": 0}
    for row in rows:
        row["state"], row["reason"] = state_of(row)
        count[row["state"]] += 1
        unit = UNITS.get(row["sensor"], "")
        print(f"{row['sample_id']} {row['sensor']} value={row['value']}{unit} "
              f"threshold={row['threshold']}{unit} -> {row['state']} ({row['reason']})")
    with open(target, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS + ["state", "reason"], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Total {len(rows)}: NORMAL {count['NORMAL']}, ALERT {count['ALERT']}, ERROR {count['ERROR']}")

if __name__ == "__main__":
    main(*sys.argv[1:3])
