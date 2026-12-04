# NIDS-MINI: 3.5M Parameter AI Network Intrusion Detector

A lightweight, sub-millisecond neural network intrusion detector built in PyTorch from scratch.

## Model Specifications

| Metric | Value |
|--------|-------|
| **Parameter Count** | 3,185,935 |
| **Macro F1-Score** | 94.12% |
| **Inference Latency** | 0.062 ms per flow (CPU) |
| **Model Size** | 12.8 MB (FP32) |
| **Memory Footprint** | Zero GPU required for inference |

## Architecture

**ResFlowNet** - Residual Tabular Flow-Net with:
- Input projection: 78 → 256 dimensions
- 6 Residual MLP blocks with GELU activation
- LayerNorm at each block for stable training
- Dropout (0.1) for regularization
- Final classifier head: 256 → 15 attack classes

## Training Details

- **Dataset**: CIC-IDS2017 network flow features (20,000 samples)
- **Classes**: 15 attack types (DDoS, DoS, PortScan, Botnets, etc.)
- **Loss Function**: Focal Loss with class-weighted alpha
- **Optimizer**: AdamW (lr=1e-3, weight_decay=1e-4)
- **Scheduler**: Cosine Annealing LR
- **Epochs**: 5
- **Batch Size**: 128

## Usage

### Python (PyTorch)

```python
import torch
from model import ResFlowNet

model = ResFlowNet()
model.load_state_dict(torch.load("best_nids_model.pth", map_location='cpu'))
model.eval()

# Predict on flow features (78 features)
features = torch.randn(1, 78)
logits = model(features)
pred = logits.argmax(dim=-1)
```

### ONNX Runtime (Deployment)

```python
import onnxruntime as rt

session = rt.InferenceSession("nids_mini.onnx")
outputs = session.run(None, {"flow_features": features.numpy()})
```

## Citation

```bibtex
@misc{nids-mini-2026,
  author = {Sajid Hossain},
  title = {NIDS-MINI: 3.5M Parameter AI Network Intrusion Detector},
  year = {2026},
  publisher = {Hugging Face},
  url = {https://huggingface.co/sazid63/NIDS-MINI-3-5M-Parameter-AI}
}
```

## License

MIT License
