# NIDS Mini on Intel OpenVINO CPU

This optional demo runs the same trained NIDS Mini ONNX model with OpenVINO and ONNX Runtime. It checks the scores and predicted labels side by side. It does not change the guide's default server, inspect live traffic, or send anything to a model API.

## Run it

Use Python 3.11. Start in the `ai-project` folder. If you haven't trained and exported `nids_mini.onnx` yet, follow the Data, Training, and Launch rooms, or run `python export_onnx.py` after training. The checkpoint, ONNX file, and sample flows are not bundled.

In a virtual environment with the ONNX model already available:

```shell
python -m pip install -r requirements-openvino.txt
python openvino_demo.py --model nids_mini.onnx --runs 500
```

If you ran the data preparation step, you can also compare predictions on your saved examples using the same preprocessing as the existing predictor:

```shell
python openvino_demo.py --model nids_mini.onnx --samples data/sample_flows.json --metadata data/meta.json --runs 500
```

The script uses OpenVINO's CPU device in FP32 and compares against ONNX Runtime's CPU provider. It exits with an error if the floating-point scores differ beyond the stated tolerance or if the top predicted label differs on any input.

## Measured on an Intel laptop

Tested on Windows 11 with an Intel Core i5-12450HX, Python 3.11, OpenVINO 2026.5.1, and ONNX Runtime 1.32.0. Both ran on one CPU thread, using the same trained model and the same inputs.

- **260 of 260 predicted labels matched**: 256 seeded synthetic rows plus four saved flow examples.
- The largest absolute difference between raw scores was **0.0000458**. All scores passed the comparison.
- Over 500 warm single-flow runs, median inference latency was **0.564 ms with OpenVINO** and **0.521 ms with ONNX Runtime**. The 95th percentiles were **0.989 ms** and **0.795 ms**, respectively.

These timings exclude setup and preprocessing. This is a reproducibility and portability demo, not an inference speedup claim, a new accuracy estimate, or a production security recommendation.
