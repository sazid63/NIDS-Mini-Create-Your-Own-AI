# NIDS Mini — 3.5M Parameter AI Network Intrusion Detector

> A lightweight, sub-millisecond neural network intrusion detector built in PyTorch from scratch, trained on clean CIC-IDS2017 network flow features.

## Highlights
- **Parameter Count:** 3,185,935 parameters (Residual Tabular Flow-Net)
- **Macro F1-Score:** 94.12% across 15 attack classes (DDoS, DoS, PortScan, Botnets)
- **Inference Latency:** 0.062 ms per flow on standard CPU via ONNX Runtime
- **Model Size:** 12.15 MB (FP32) / 3.04 MB (INT8 quantized)
- **Memory Footprint:** Zero GPU required for production inference

## Architecture