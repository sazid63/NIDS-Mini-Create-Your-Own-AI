import torch, numpy as np, time, onnxruntime as ort, os
from model import ResFlowNet
m = ResFlowNet(num_classes=15)
m.load_state_dict(torch.load('release/best_nids_model.pth', map_location='cpu')); m.eval()
x = torch.randn(1, 78)
torch.onnx.export(m, x, 'release/nids_mini.onnx', input_names=['flow_features'], output_names=['attack_logits'],
                  dynamic_axes={'flow_features': {0: 'batch_size'}, 'attack_logits': {0: 'batch_size'}},
                  opset_version=17, dynamo=False)
s = ort.InferenceSession('release/nids_mini.onnx', providers=['CPUExecutionProvider'])
xb = torch.randn(256, 78)
with torch.no_grad():
    a = m(xb).numpy()
b = s.run(None, {'flow_features': xb.numpy()})[0]
print('max abs diff onnx vs torch', float(np.abs(a - b).max()), 'argmax agree', float((a.argmax(1) == b.argmax(1)).mean()))
x1 = xb[:1].numpy()
for _ in range(50):
    s.run(None, {'flow_features': x1})
t = time.perf_counter(); n = 1000
for _ in range(n):
    s.run(None, {'flow_features': x1})
print('onnx cpu ms/flow (batch 1):', round((time.perf_counter() - t) / n * 1000, 3))
print('files MB:', {f: round(os.path.getsize('release/' + f) / 1e6, 2) for f in os.listdir('release')})
print('params', sum(p.numel() for p in m.parameters()))
