"""Run the NIDS Mini ONNX model on OpenVINO CPU and compare with ONNX Runtime."""

import argparse
import json
import platform
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import openvino as ov


FEATURES = 78
INPUT = "flow_features"
OUTPUT = "scores"


def validation_rows(samples_path, metadata_path):
    # Synthetic, already-normalized rows exercise the network, not detection accuracy.
    rng = np.random.default_rng(42)
    synthetic = rng.normal(size=(256, FEATURES)).astype(np.float32)
    if samples_path is None:
        return synthetic, 0

    meta = json.loads(metadata_path.read_text(encoding="utf-8"))
    samples = json.loads(samples_path.read_text(encoding="utf-8"))
    raw = np.asarray([item["features"] for item in samples], dtype=np.float64)
    mean = np.asarray(meta["mean"], dtype=np.float64)
    scale = np.asarray(meta["scale"], dtype=np.float64)
    if raw.ndim != 2 or raw.shape[1] != FEATURES:
        raise ValueError(f"Saved flows must contain {FEATURES} features each.")
    if mean.shape != (FEATURES,) or scale.shape != (FEATURES,):
        raise ValueError(f"Training metadata must contain {FEATURES} means and scales.")
    if not (np.isfinite(raw).all() and np.isfinite(mean).all() and np.isfinite(scale).all()):
        raise ValueError("Saved flows and their training metadata must contain finite values.")
    if (scale <= 0).any():
        raise ValueError("Training scales must be positive.")
    raw = np.sign(raw) * np.log1p(np.abs(raw))
    normalized = ((raw - mean) / scale).astype(np.float32)
    if not np.isfinite(normalized).all():
        raise ValueError("Normalization produced a nonfinite value.")
    return np.concatenate((synthetic, normalized)), len(samples)


def latency(model, row, repetitions):
    for _ in range(20):
        model(row)
    times = []
    for _ in range(repetitions):
        start = time.perf_counter_ns()
        model(row)
        times.append((time.perf_counter_ns() - start) / 1e6)
    return {"median_ms": round(float(np.median(times)), 4),
            "p95_ms": round(float(np.percentile(times, 95)), 4)}


def run(model_path, rows, repetitions, threads):
    # Force FP32: a CPU plugin may otherwise use a lower inference precision.
    core = ov.Core()
    compiled = core.compile_model(str(model_path), "CPU", {
        "INFERENCE_PRECISION_HINT": "f32",
        "INFERENCE_NUM_THREADS": str(threads),
        "PERFORMANCE_HINT": "LATENCY",
    })
    request = compiled.create_infer_request()

    config = ort.SessionOptions()
    config.intra_op_num_threads = threads
    config.inter_op_num_threads = 1
    reference = ort.InferenceSession(
        str(model_path), sess_options=config, providers=["CPUExecutionProvider"])

    def openvino(row_batch):
        return request.infer({INPUT: row_batch})[compiled.output(OUTPUT)]

    def onnx_runtime(row_batch):
        return reference.run([OUTPUT], {INPUT: row_batch})[0]

    # The request buffers may be reused. Copy parity output before benchmarking.
    expected = onnx_runtime(rows)
    actual = openvino(rows).copy()
    if expected.shape != (len(rows), 15):
        raise ValueError("The NIDS Mini model must return 15 scores for each flow.")
    if not (np.isfinite(expected).all() and np.isfinite(actual).all()):
        raise ValueError("Inference returned nonfinite scores.")
    np.testing.assert_allclose(actual, expected, atol=1e-4, rtol=1e-4)
    matches = int(np.count_nonzero(actual.argmax(axis=1) == expected.argmax(axis=1)))
    if matches != len(rows):
        raise ValueError(f"Top predictions differed on {len(rows) - matches} row(s).")

    # A reproducible, warm one-flow timing; excludes file load and preprocessing.
    row = rows[:1]
    return {
        "device": core.get_property("CPU", "FULL_DEVICE_NAME"),
        "host": platform.system(),
        "openvino_version": ov.__version__,
        "onnxruntime_version": ort.__version__,
        "threads": threads,
        "rows": len(rows),
        "matching_top_labels": matches,
        "max_abs_logit_difference": float(np.max(np.abs(actual - expected))),
        "timed_runs_per_runtime": repetitions,
        "openvino_cpu": latency(openvino, row, repetitions),
        "onnx_runtime_cpu": latency(onnx_runtime, row, repetitions),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path("nids_mini.onnx"))
    parser.add_argument("--samples", type=Path, help="Optional saved flows JSON.")
    parser.add_argument("--metadata", type=Path, default=Path("data/meta.json"))
    parser.add_argument("--runs", type=int, default=200, help="Warm timings per runtime.")
    parser.add_argument("--threads", type=int, default=1)
    args = parser.parse_args()
    if args.runs < 1 or args.threads < 1:
        parser.error("--runs and --threads must be positive")
    if not args.model.is_file():
        parser.error(f"Model not found: {args.model}. Export it with export_onnx.py first.")
    rows, saved = validation_rows(args.samples, args.metadata)
    result = run(args.model, rows, args.runs, args.threads)
    result.update(synthetic_rows=len(rows) - saved, saved_rows=saved)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
