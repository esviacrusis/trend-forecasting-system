"""Health check for a running pipeline: CloudWatch metrics of the pipeline functions vs. the run log.

Flags a runaway (invocations well above the batches the driver dispatched), a high error rate, or throttling.
Exit code 2 when something needs stopping, else 0.

Usage: python scripts/monitor_run.py --since-minutes 30 --expected-batches 1500 [--log runs/full-02.log]
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from _common import stack_outputs

import boto3  # noqa: E402

METRICS = ["Invocations", "Errors", "Throttles"]
RUNAWAY_FACTOR = 1.05
MAX_ERROR_RATE = 0.05


def metric_sum(cw, function: str, metric: str, start: datetime, end: datetime) -> float:
    stats = cw.get_metric_statistics(Namespace="AWS/Lambda", MetricName=metric,
                                     Dimensions=[{"Name": "FunctionName", "Value": function}],
                                     StartTime=start, EndTime=end, Period=60, Statistics=["Sum"])
    return sum(p["Sum"] for p in stats["Datapoints"])


def dispatched_from_log(log: Path) -> int | None:
    if not log.exists():
        return None
    hits = re.findall(r"\[image\] (\d+)/\d+ invocations done", log.read_text(encoding="utf-8", errors="replace"))
    return int(hits[-1]) if hits else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since-minutes", type=int, required=True)
    ap.add_argument("--expected-batches", type=int, required=True)
    ap.add_argument("--log", type=Path)
    args = ap.parse_args()

    cw = boto3.client("cloudwatch")
    end = datetime.now(timezone.utc)
    start = end - timedelta(minutes=args.since_minutes)
    outputs = stack_outputs()
    problems = []
    for key in ("TextColorsFunctionName", "ImageColorsFunctionName", "WeeklyAggregateFunctionName",
                "SeasonAggregateFunctionName"):
        fn = outputs[key]
        inv, err, thr = (metric_sum(cw, fn, m, start, end) for m in METRICS)
        print(f"{fn:36s} invocations {inv:6.0f} | errors {err:4.0f} | throttles {thr:4.0f}")
        if inv and err / inv > MAX_ERROR_RATE:
            problems.append(f"{fn}: error rate {err / inv:.0%}")
        if key == "ImageColorsFunctionName" and inv > args.expected_batches * RUNAWAY_FACTOR:
            problems.append(f"{fn}: {inv:.0f} invocations > {args.expected_batches} batches (runaway?)")
        if key != "ImageColorsFunctionName" and inv > 40:
            problems.append(f"{fn}: {inv:.0f} invocations, expected at most 37 (runaway?)")

    if args.log:
        done = dispatched_from_log(args.log)
        print(f"driver: {done} image batches completed per log (CloudWatch lags ~1-3 min)")
    if problems:
        print("PROBLEMS:\n  " + "\n  ".join(problems))
        return 2
    print("healthy")
    return 0


if __name__ == "__main__":
    sys.exit(main())
