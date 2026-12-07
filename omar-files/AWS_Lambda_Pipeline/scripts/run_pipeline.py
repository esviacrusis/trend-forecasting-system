"""Run the Lambda pipeline over whatever inputs are in the bucket.

Steps (in order, each optional):
  text    capstone-lambda-text-colors     one invocation per platform x brand with uploaded posts
  image   capstone-lambda-image-colors    one invocation per batch of --batch-size images
  weekly  capstone-lambda-weekly-aggregate once, over the run's text + image results (dated sources)
  season  capstone-lambda-season-aggregate once, per season_window, all sources incl. vogue runway

Results: s3://<bucket>/results/<run_id>/...; a run summary is written to runs/<run_id>.json locally and to
results/<run_id>/run_summary.json. Rerunning with the same --run-id skips image batches already written
(unless --overwrite).

Usage:
  python scripts/run_pipeline.py                                   # all steps, new run id
  python scripts/run_pipeline.py --sample 40 --run-id sample-01    # 40 images per brand
  python scripts/run_pipeline.py --steps image weekly --run-id <existing>
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

from _common import CONFIG, RUNS_DIR, ensure_inside_pipeline, stack_outputs

import boto3  # noqa: E402
from botocore.config import Config  # noqa: E402

from pipeline import layout, s3io  # noqa: E402

LAMBDA_CONFIG = Config(read_timeout=920, connect_timeout=10,
                       retries={"max_attempts": 8, "mode": "adaptive"}, max_pool_connections=32)


class Invoker:
    def __init__(self):
        self.client = boto3.client("lambda", config=LAMBDA_CONFIG)

    def __call__(self, function: str, payload: dict) -> dict:
        resp = self.client.invoke(FunctionName=function, Payload=json.dumps(payload).encode())
        body = json.loads(resp["Payload"].read() or b"null")
        if resp.get("FunctionError"):
            raise RuntimeError(f"{body.get('errorType')}: {body.get('errorMessage')}")
        return body


def uploaded_posts() -> list[tuple[str, str]]:
    """(platform, brand-slug) for every posts file in inputs/."""
    out = []
    for key in s3io.list_keys("inputs/posts/", ".csv.gz"):
        _, _, platform, name = key.split("/")
        out.append((platform, name[: -len(".csv.gz")]))
    return sorted(out)


def uploaded_image_indexes() -> list[tuple[str, str, int]]:
    """(platform, brand-slug, n_images) for every image index in inputs/."""
    out = []
    for key in s3io.list_keys("inputs/images/", "_index.csv.gz"):
        _, _, platform, brand_slug, _ = key.split("/")
        n = len(s3io.read_csv(key, usecols=["image_key"]))
        out.append((platform, brand_slug, n))
    return sorted(out)


def selected(platform: str, brand_slug: str, args) -> bool:
    if args.platform and platform not in args.platform:
        return False
    return not args.brand or brand_slug in {layout.slug(b) for b in args.brand}


def write_checkpoint(path, data: dict) -> None:
    """Atomically persist progress so a killed driver can be rerun with the same run id."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    payload = json.dumps(data, indent=2, default=str)
    for attempt in range(6):
        try:
            tmp.write_text(payload, encoding="utf-8")
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 5:
                # A checkpoint is diagnostic; never abort completed AWS work because a local reader
                # briefly holds the file. The next successful callback will refresh it.
                return
            time.sleep(0.25 * (attempt + 1))


def run_parallel(invoke: Invoker, function: str, payloads: list[dict], workers: int, label: str,
                 checkpoint=None, step_state=None) -> list[dict]:
    results = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(invoke, function, p): p for p in payloads}
        for n, fut in enumerate(as_completed(futures), start=1):
            p = futures[fut]
            try:
                results.append({"payload": p, "result": fut.result()})
            except Exception as exc:  # recorded per invocation; the run summary lists them
                results.append({"payload": p, "error": f"{type(exc).__name__}: {exc}"})
                print(f"[{label}] ERROR {p.get('platform')}/{p.get('brand')} start={p.get('start')}: {exc}",
                      file=sys.stderr)
            if n % 25 == 0 or n == len(payloads):
                print(f"[{label}] {n}/{len(payloads)} invocations done", flush=True)
            if checkpoint is not None:
                step_state["completed_invocations"] = n
                step_state["results"] = results
                write_checkpoint(checkpoint, step_state)
    return results


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-id", default="run-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    ap.add_argument("--steps", nargs="+", choices=["text", "image", "weekly", "season"],
                    default=["text", "image", "weekly", "season"])
    ap.add_argument("--platform", nargs="+", choices=list(layout.IMAGE_PLATFORMS))
    ap.add_argument("--brand", action="append", help="brand display name or slug (repeatable)")
    ap.add_argument("--sample", type=int, default=None, help="only the first N images per brand")
    ap.add_argument("--batch-size", type=int, default=40)
    ap.add_argument("--workers", type=int, default=8, help="parallel invocations (image Lambda capped at 50)")
    ap.add_argument("--overwrite", action="store_true", help="recompute image batches already written")
    args = ap.parse_args()

    functions = stack_outputs()
    invoke = Invoker()
    summary = {"run_id": args.run_id, "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "steps": {}}
    t0 = time.time()
    print(f"run_id: {args.run_id}")
    checkpoint = RUNS_DIR / f"{args.run_id}.checkpoint.json"
    checkpoint_data = {"run_id": args.run_id, "status": "running", "started_utc": summary["started_utc"],
                       "steps": {}, "note": "Reuse this run_id to skip completed image result parts."}
    write_checkpoint(checkpoint, checkpoint_data)

    if "text" in args.steps:
        payloads = [{"run_id": args.run_id, "platform": p, "brand": b, "seasons": CONFIG["seasons"]}
                    for p, b in uploaded_posts() if selected(p, b, args)]
        text_state = {"total_invocations": len(payloads), "completed_invocations": 0, "results": []}
        checkpoint_data["steps"]["text"] = text_state
        res = run_parallel(invoke, functions["TextColorsFunctionName"], payloads, args.workers, "text", checkpoint, text_state)
        summary["steps"]["text"] = res

    if "image" in args.steps:
        payloads = []
        for platform, brand_slug, n in uploaded_image_indexes():
            if not selected(platform, brand_slug, args):
                continue
            n = min(n, args.sample) if args.sample else n
            payloads += [{"run_id": args.run_id, "platform": platform, "brand": brand_slug, "start": s,
                          "count": min(args.batch_size, n - s), "skip_existing": not args.overwrite}
                         for s in range(0, n, args.batch_size)]
        image_state = {"total_invocations": len(payloads), "completed_invocations": 0, "results": []}
        checkpoint_data["steps"]["image"] = image_state
        res = run_parallel(invoke, functions["ImageColorsFunctionName"], payloads, args.workers, "image", checkpoint, image_state)
        summary["steps"]["image"] = {
            "invocations": len(res),
            "images": sum(r.get("result", {}).get("images", 0) for r in res),
            "garment_found": sum(r.get("result", {}).get("ok", 0) for r in res),
            "no_garment": sum(r.get("result", {}).get("no_garment", 0) for r in res),
            "failed_images": sum(r.get("result", {}).get("failed", 0) for r in res),
            "skipped_batches": sum(r.get("result", {}).get("status") == "skipped" for r in res),
            "errors": [r for r in res if "error" in r],
        }

    if "weekly" in args.steps:
        summary["steps"]["weekly"] = invoke(functions["WeeklyAggregateFunctionName"], {"run_id": args.run_id})
    if "season" in args.steps:
        summary["steps"]["season"] = invoke(functions["SeasonAggregateFunctionName"], {"run_id": args.run_id})

    summary["elapsed_s"] = round(time.time() - t0, 1)
    data = json.dumps(summary, indent=2, default=str)
    RUNS_DIR.mkdir(exist_ok=True)
    ensure_inside_pipeline(RUNS_DIR / f"{args.run_id}.json").write_text(data, encoding="utf-8")
    s3io.write_bytes(f"{layout.run_prefix(args.run_id)}run_summary.json", data.encode(), "application/json")

    text = summary["steps"].get("text", [])
    text_errors = [r for r in text if "error" in r]
    print(f"\ntext:   {len(text) - len(text_errors)}/{len(text)} brands ok")
    if "image" in summary["steps"]:
        s = summary["steps"]["image"]
        print(f"image:  {s['images']} images in {s['invocations']} batches | garment found {s['garment_found']}"
              f" | no garment {s['no_garment']} | failed images {s['failed_images']}"
              f" | batch errors {len(s['errors'])} | skipped (already done) {s['skipped_batches']}")
    if "weekly" in summary["steps"]:
        w = summary["steps"]["weekly"]
        print("weekly: " + ", ".join(f"{k} {v['rows']} rows / {v['weeks']} weeks"
                                     for k, v in w.items() if isinstance(v, dict)))
    if "season" in summary["steps"]:
        s = summary["steps"]["season"]["season_color_signal"]
        print(f"season: season_color_signal {s['rows']} rows | {', '.join(s['platform_seasons'])}")
    print(f"elapsed {summary['elapsed_s']} s | results: s3://{CONFIG['bucket']}/{layout.run_prefix(args.run_id)}")
    has_errors = text_errors or summary["steps"].get("image", {}).get("errors")
    checkpoint_data["status"] = "completed_with_errors" if has_errors else "completed"
    checkpoint_data["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    checkpoint_data["summary_path"] = str(RUNS_DIR / f"{args.run_id}.json")
    write_checkpoint(checkpoint, checkpoint_data)
    return 1 if has_errors else 0


if __name__ == "__main__":
    sys.exit(main())
