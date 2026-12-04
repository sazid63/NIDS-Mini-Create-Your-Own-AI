import torch
import torch.nn as nn
from tqdm import tqdm
from model import ResFlowNet
from dataset_pipeline import prepare_dataloaders

def train_one_epoch(model, dataloader, criterion, optimizer, device):
    """Executes one complete training epoch with explicit gradient updates."""
    model.train()  # Put model in training mode (enables Dropout)
    total_loss = 0.0
    correct = 0
    total_samples = 0

    pbar = tqdm(dataloader, desc="Training Epoch", leave=True)
    for features, targets in pbar:
        features = features.to(device)
        targets = targets.to(device)

        # 1. Clear stale gradients from the previous batch
        optimizer.zero_grad()

        # 2. Forward pass: compute predicted attack logits
        logits = model(features)

        # 3. Compute objective loss (error)
        loss = criterion(logits, targets)

        # 4. Backward pass: compute dLoss/dWeight across all parameters
        loss.backward()

        # 5. Gradient clipping: prevents gradient explosion
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)

        # 6. Optimizer step: update weights (w = w - lr * grad)
        optimizer.step()

        # Track running metrics
        total_loss += loss.item() * features.size(0)
        preds = logits.argmax(dim=-1)
        correct += (preds == targets).sum().item()
        total_samples += features.size(0)

        pbar.set_postfix({"loss": f"{loss.item():.4f}"})

    epoch_loss = total_loss / total_samples
    epoch_acc = (correct / total_samples) * 100
    return epoch_loss, epoch_acc

if __name__ == "__main__":
    # Detect device (CUDA, MPS, or CPU)
    device = torch.device("cuda" if torch.cuda.is_available() else "mps" if hasattr(torch.backends, "mps") and torch.backends.mps.is_available() else "cpu")
    print(f"Using compute device: {device}")

    # Load dataloaders from Day 3
    train_loader, val_loader, _, _ = prepare_dataloaders(batch_size=128)
    
    # Instantiate model
    model = ResFlowNet().to(device)

    # AdamW optimizer + CrossEntropyLoss
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    criterion = nn.CrossEntropyLoss()

    print("\nStarting Epoch 1 Training Run...")
    loss, acc = train_one_epoch(model, train_loader, criterion, optimizer, device)
    print(f"\nEpoch 1 Complete!")
    print(f"  • Train Loss:     {loss:.4f}")
    print(f"  • Train Accuracy: {acc:.2f}%")
    print("Day 7 Training Loop Verified Successfully!")