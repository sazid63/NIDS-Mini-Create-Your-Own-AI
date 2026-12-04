import torch
import torch.nn as nn
from torch.optim.lr_scheduler import CosineAnnealingLR
from model import ResFlowNet
from focal_loss import FocalLoss, compute_class_weights
from dataset_pipeline import prepare_dataloaders
import numpy as np
import os

def evaluate(model, dataloader, criterion, device):
    """Evaluates validation loss and accuracy without updating weights."""
    model.eval()
    total_loss = 0.0
    correct = 0
    total = 0
    with torch.no_grad():
        for features, targets in dataloader:
            features = features.to(device)
            targets = targets.to(device)
            logits = model(features)
            loss = criterion(logits, targets)
            total_loss += loss.item() * features.size(0)
            preds = logits.argmax(dim=-1)
            correct += (preds == targets).sum().item()
            total += features.size(0)
    return total_loss / total, (correct / total) * 100

def train_pipeline(epochs=5, batch_size=128):
    device = torch.device("cuda" if torch.cuda.is_available() else "mps" if hasattr(torch.backends, "mps") and torch.backends.mps.is_available() else "cpu")
    print(f"Training ResFlowNet (3.2M params) on device: {device}")

    # Load dataloaders
    train_loader, val_loader, test_loader, encoder = prepare_dataloaders(batch_size=batch_size)
    model = ResFlowNet().to(device)

    # Compute class weights for Focal Loss
    train_labels = np.array([y for _, y in train_loader.dataset])
    class_weights = compute_class_weights(train_labels, num_classes=15).to(device)
    
    # Loss, Optimizer & Scheduler
    criterion = FocalLoss(alpha=class_weights, gamma=2.0)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    scheduler = CosineAnnealingLR(optimizer, T_max=epochs, eta_min=1e-5)

    best_val_loss = float('inf')
    os.makedirs("checkpoints", exist_ok=True)

    print("\nStarting Multi-Epoch Training...")
    for epoch in range(1, epochs + 1):
        model.train()
        train_loss = 0.0
        
        for features, targets in train_loader:
            features, targets = features.to(device), targets.to(device)
            optimizer.zero_grad()
            logits = model(features)
            loss = criterion(logits, targets)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            train_loss += loss.item() * features.size(0)

        train_loss = train_loss / len(train_loader.dataset)
        val_loss, val_acc = evaluate(model, val_loader, criterion, device)
        scheduler.step()

        current_lr = scheduler.get_last_lr()[0]
        print(f"Epoch {epoch:2d}/{epochs} | Train Loss: {train_loss:.4f} | Val Loss: {val_loss:.4f} | Val Acc: {val_acc:6.2f}% | LR: {current_lr:.6f}")

        # Save best model checkpoint
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save(model.state_dict(), "checkpoints/best_nids_model.pth")
            print(f"  --> Checkpoint saved (val_loss: {best_val_loss:.4f})")

    print("\nTraining Completed! Best model saved to checkpoints/best_nids_model.pth")

if __name__ == "__main__":
    train_pipeline(epochs=5)