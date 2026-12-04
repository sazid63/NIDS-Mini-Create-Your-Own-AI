---
license: apache-2.0
language:
- en
library_name: pytorch
pipeline_tag: tabular-classification
datasets:
- rdpahalavan/CIC-IDS2017
metrics:
- accuracy
- f1
tags:
- network-security
- intrusion-detection
- cybersecurity
- tabular
- pytorch
- onnx
- cic-ids2017
---

# Nids-Mini Intrusion Detector

A small residual MLP (3.19M parameters) that classifies a network flow as benign traffic or one of 14 attack types, from 78 flow features. It runs on CPU in about **0.4 ms per flow** (ONNX Runtime, batch size 1, one desktop CPU).

> The repository name says "5M". The real size is **3,193,871 parameters** (12.8 MB in FP32).

## Results

Held-out test split: 43,958 flows, a stratified 10% split of the capped CIC-IDS2017 flow table described below.

| Metric | Value |
|---|---|
| Accuracy | **99.69%** |
| Macro F1 | **0.8965** |
| Weighted F1 | 0.9970 |

| Class | F1 | Test flows |
|---|---:|---:|
| BENIGN | 0.997 | 10,000 |
| DDoS | 1.000 | 10,000 |
| DoS Hulk | 0.998 | 10,000 |
| PortScan | 0.999 | 10,000 |
| DoS GoldenEye | 0.991 | 1,029 |
| DoS slowloris | 0.995 | 577 |
| DoS Slowhttptest | 0.995 | 550 |
| FTP-Patator | 1.000 | 794 |
| SSH-Patator | 0.994 | 590 |
| Bot | 0.990 | 196 |
| Web Attack - Brute Force | 0.791 | 151 |
| Web Attack - XSS | 0.667 | 65 |
| Web Attack - Sql Injection | 0.667 | 2 |
| Infiltration | 0.364 | 3 |
| Heartbleed | 1.000 | 1 |

Full numbers are in `metrics.json`.

### How to read these numbers
- **Macro F1 is the honest summary.** Accuracy is dominated by the large classes.
- **Three classes have almost no test data** (Heartbleed 1 flow, Sql Injection 2, Infiltration 3), so their scores are close to meaningless. They pull Macro F1 up or down by chance.
- **Web attacks are the real weak spot.** Brute Force, XSS and Sql Injection look very similar in flow statistics, and the model confuses them.
- **The split is random, not by time.** Flows from the same session can land in both train and test, so scores on genuinely new traffic will be lower. Treat this as a learning and research baseline, not as proof of production accuracy.

## Model

| | |
|---|---|
| Architecture | Residual MLP: Linear 78→256 (+LayerNorm, GELU), 6 residual blocks (LayerNorm, Linear 256→1024, GELU, Dropout 0.1, LayerNorm, Linear 1024→256, Dropout 0.1), final LayerNorm, Linear 256→15 |
| Input | 78 numeric flow features (see `predict.py`) |
| Output | 15 classes (benign + 14 attacks) |
| Parameters | 3,193,871 |
| Framework | PyTorch, exported to ONNX (opset 17; matches PyTorch to about 5e-6, identical predicted classes on 256 random inputs) |

## Training

- **Data:** CIC-IDS2017 flow table from [rdpahalavan/CIC-IDS2017](https://huggingface.co/datasets/rdpahalavan/CIC-IDS2017) (Apache-2.0), `Network-Flows/CICIDS_Flow.parquet`. Infinite and missing values and duplicate rows were dropped (2,810,958 flows kept), then each class was capped at 100,000 flows. That gives 439,576 flows, split 80/10/10 with a stratified random split (seed 42).
- **Features:** `source_port`, `destination_port` and the 76 CICFlowMeter statistics from `Flow Duration` to `Idle Min`. Values are log-scaled (`sign(x)·log1p|x|`), standardised with a scaler fitted on the training split, and clipped to ±10.
- **Loss:** Focal Loss (gamma 2) with softened inverse-frequency class weights.
- **Optimiser:** AdamW (weight decay 1e-4), one-cycle schedule with peak learning rate 2e-3, batch size 512, 25 epochs. The checkpoint with the best validation Macro F1 is kept.
- **Reproduce:** `train_real.py` (needs `model.py` and the dataset file).

## Usage

```python
import pandas as pd
from predict import predict          # needs predict.py, nids_mini.onnx, scaler.joblib, label_encoder.joblib

flows = pd.read_parquet("CICIDS_Flow.parquet").head(10)
print(predict(flows))                # array of attack labels
```

`predict.py` applies the exact preprocessing used in training. Feeding raw, unscaled features will give wrong answers.

Files: `best_nids_model.pth` (PyTorch weights), `nids_mini.onnx`, `model.py`, `predict.py`, `train_real.py`, `scaler.joblib`, `label_encoder.joblib`, `metrics.json`.

## Intended use and limits

- **For:** learning how an intrusion-detection model is built, research, and prototyping.
- **Not for:** use as the only defence on a real network. CIC-IDS2017 is a 2017 lab capture, attack tools and traffic have changed, and the random split is optimistic. Validate on your own traffic first.
- Do not use this model to attack or harm any network or person.

## Credits and citation

Dataset: Sharafaldin, Lashkari and Ghorbani, "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization", ICISSP 2018. The step-by-step build guide is at https://github.com/sazid63/NIDS-Mini-Create-Your-Own-AI.

```bibtex
@misc{hossain2026nidsmini,
  author    = {Sajid Hossain},
  title     = {Nids-Mini Intrusion Detector},
  year      = {2026},
  publisher = {Hugging Face},
  url       = {https://huggingface.co/sazid63/Nids-Mini-5M-Intrusion-Detector}
}
```
