import torch
from model import ResFlowNet

def export_to_onnx(checkpoint_path="checkpoints/best_nids_model.pth", onnx_path="nids_mini.onnx"):
    print("Loading PyTorch model for ONNX export...")
    model = ResFlowNet()
    model.load_state_dict(torch.load(checkpoint_path, map_location='cpu'))
    model.eval()

    # Dummy input matching our 78 network features tensor shape
    dummy_input = torch.randn(1, 78)

    torch.onnx.export(
        model,
        dummy_input,
        onnx_path,
        export_params=True,
        opset_version=14,
        do_constant_folding=True,
        input_names=['flow_features'],
        output_names=['attack_logits'],
        dynamic_axes={'flow_features': {0: 'batch_size'}, 'attack_logits': {0: 'batch_size'}}
    )

    print(f"✓ Model successfully serialized to {onnx_path}")
    print("ONNX model is ready for sub-millisecond edge deployment!")

if __name__ == "__main__":
    export_to_onnx()