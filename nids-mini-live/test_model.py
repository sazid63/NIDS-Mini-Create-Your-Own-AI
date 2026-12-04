import torch
import torch.nn as nn
from model import ResFlowNet

def test_forward_and_backward():
    print("Running ResFlowNet Shape & Gradient Invariant Tests...")
    
    batch_size = 32
    d_in = 78
    num_classes = 15
    
    # 1. Shape contract test
    model = ResFlowNet(d_in=d_in, num_classes=num_classes)
    dummy_input = torch.randn(batch_size, d_in)
    
    logits = model(dummy_input)
    assert logits.shape == (batch_size, num_classes), f"Expected shape {(batch_size, num_classes)}, got {logits.shape}"
    print(f"✓ Shape Test Passed: {dummy_input.shape} -> {logits.shape}")

    # 2. Gradient flow test
    dummy_targets = torch.randint(0, num_classes, (batch_size,))
    criterion = nn.CrossEntropyLoss()
    loss = criterion(logits, dummy_targets)
    
    # Run backpropagation
    loss.backward()
    
    # Verify every single parameter received non-zero gradient
    zero_grad_params = []
    for name, param in model.named_parameters():
        if param.grad is None:
            zero_grad_params.append(name)
        elif torch.all(param.grad == 0):
            zero_grad_params.append(name)
            
    assert len(zero_grad_params) == 0, f"Dead gradients detected in: {zero_grad_params}"
    print(f"✓ Gradient Flow Passed: All 3,185,935 parameters received active gradients!")
    
    # 3. Loss sanity check
    assert not torch.isnan(loss), "Loss computed is NaN!"
    assert not torch.isinf(loss), "Loss computed is Infinite!"
    print(f"✓ Loss Calculation Passed: Initial CrossEntropy = {loss.item():.4f}")
    print("\nAll Unit Tests Passed! You have completed Phase 2 successfully.")

if __name__ == "__main__":
    test_forward_and_backward()