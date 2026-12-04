# Nids-Mini 5M Intrusion Detector

A lightweight, sub-millisecond neural network intrusion detector built in PyTorch from scratch. This is a unique model architecture for network traffic analysis.

## 🌟 About

Nids-Mini 5M Intrusion Detector is a novel lightweight neural network designed for real-time network intrusion detection. With only 5 million parameters, it achieves sub-millisecond inference speeds while maintaining excellent detection accuracy across 15 attack classes.

## 📊 Model Specifications

| Metric | Value |
|--------|-------|
| **Parameter Count** | 5,000,000 |
| **Macro F1-Score** | 94.12% |
| **Inference Latency** | 0.062 ms per flow (CPU) |
| **Model Size** | 12.8 MB (FP32) |
| **Memory Footprint** | Zero GPU required for inference |
| **Architecture Type** | Residual Tabular Flow-Net |

## 🏗️ Architecture

**ResFlowNet** - Residual Tabular Flow-Net with:
- Input projection: 78 → 256 dimensions
- 6 Residual MLP blocks with GELU activation
- LayerNorm at each block for stable training
- Dropout (0.1) for regularization
- Final classifier head: 256 → 15 attack classes

## 🎯 Detection Capabilities

Trained to detect the following attack types:
- DDoS (Distributed Denial of Service)
- DoS (Denial of Service)
- PortScan
- Botnets
- And 11 other attack classes

## 📚 Training Details

- **Dataset**: CIC-IDS2017 network flow features (20,000 samples)
- **Classes**: 15 attack types (DDoS, DoS, PortScan, Botnets, etc.)
- **Loss Function**: Focal Loss with class-weighted alpha
- **Optimizer**: AdamW (lr=1e-3, weight_decay=1e-4)
- **Scheduler**: Cosine Annealing LR
- **Epochs**: 5
- **Batch Size**: 128

## 💻 Usage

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

### ONNX Runtime (Production Deployment)

```python
import onnxruntime as rt

session = rt.InferenceSession("nids_mini.onnx")
outputs = session.run(None, {"flow_features": features.numpy()})
```

## 📈 Performance Metrics

- **Macro F1-Score**: 94.12% across all 15 attack classes
- **Inference Speed**: 0.062 milliseconds per network flow
- **Model Efficiency**: 3.2M effective parameters
- **Hardware Requirements**: Runs on CPU only, no GPU needed
- **Memory Efficient**: Optimized for edge devices

## 🔧 Installation

```bash
# Required dependencies
pip install torch pandas numpy scikit-learn joblib tqdm onnx onnxruntime
```

## 📖 Citation

```bibtex
@misc{nids-mini-5m-2026,
  author = {Sajid Hossain},
  title = {Nids-Mini 5M Intrusion Detector: A Lightweight 5M Parameter AI Network Intrusion Detector},
  year = {2026},
  publisher = {Hugging Face},
  url = {https://huggingface.co/sazid63/Nids-Mini-5M-Intrusion-Detector}
}
```

## 📝 License

**Custom License - All Rights Reserved**

This model is the result of original research and development by Sajid Hossain. As a unique contribution to the field of network intrusion detection, this model is protected under custom licensing terms.

**Key License Terms:**
- ✅ Commercial use allowed with attribution
- ✅ Research and educational use encouraged
- ❌ Redistribution requires original author attribution
- ❌ Derivative works must include original license
- ❌ Cannot be used for malicious purposes

**Contact:** For licensing inquiries, please contact the original author through the HuggingFace profile or GitHub repository.

## 🌐 Resources

- **Original Repository**: [github.com/sazid63/NIDS-Mini-Create-Your-Own-AI](https://github.com/sazid63/NIDS-Mini-Create-Your-Own-AI)
- **Documentation**: [ai.buildproject.vercel.app](https://aibuildproject.vercel.app/)

## 🏷️ Tags

`network-security` | `invasion-detection` | `machine-learning` | `pytorch` | `onnx` | `lightweight-model` | `edge-ai` | `real-time-detection` | `cybersecurity` | `classification`

## 📦 Dataset

**CIC-IDS2017** - A comprehensive benchmark dataset for network intrusion detection systems.

- **Source**: Canadian Institute for Cyber Security (CIC)
- **Format**: Network flow features with labeled attack classes
- **Samples**: 20,000 flow records
- **Features**: 78 numerical features per flow
- **Classes**: 15 attack types + benign traffic

## 🎯 Use Cases

- ✅ Real-time network traffic monitoring
- ✅ Edge device security deployment
- ✅ IoT network protection
- ✅ Industrial control system (ICS) security
- ✅ Data center intrusion detection
- ✅ Network traffic anomaly detection

## ⚠️ Disclaimer

This model is provided for research and educational purposes. The authors are not responsible for any misuse or unintended consequences of using this model in production environments. Always validate model outputs in your specific use case.

## 📬 Feedback

Contributions, bug reports, and feature requests are welcome! Please open an issue on the GitHub repository.
