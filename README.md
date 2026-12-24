# SWYNEX Task 3: Test Sensor Logic (Sensor Monitor, simulated)

Tests the Task 2 simulator for missing samples and out-of-range values. All data is synthetic.

## Workflow
practice-data.csv + test-inputs/ -> run_tests.py (uses simulator.py) -> test-results.csv, test-log.txt

## Run
    python run_tests.py

## Files
- run_tests.py: 13 test cases and the missing-sample (gap) check
- simulator.py: Task 2 logic, unchanged
- test-inputs/: synthetic test files (T02-T13); T01 uses practice-data.csv
- test-results.csv: expected, observed, pass/fail, evidence
- test-log.txt: output of the test run
- practice-data.csv, data-dictionary.csv, mock-input.json: supplied inputs, unchanged

## Assumptions
- Samples are expected every hour; a skipped hour is a missing sample.
- Valid range for value and threshold is 0-100 (chosen practice limit).
- A value equal to the threshold is NORMAL.

## Limitations
- The gap check is in run_tests.py, not in the simulator.
- Gaps before the first or after the last sample cannot be detected.
- Gaps are checked across the whole file, not per sensor.
- No real hardware; CSV input only.

## Tools
- Python 3, GitHub
- Created with help from an AI assistant (Claude)
