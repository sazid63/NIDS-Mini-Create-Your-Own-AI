import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np

class FocalLoss(nn.Module):
    """
    Multi-class Focal Loss:
    FL(p_t) = -alpha_t * (1 - p_t)^gamma * log(p_t)
    Down-weights easy examples (high p_t) and focuses gradients on hard attacks.
    """
    def __init__(self, alpha: torch.Tensor = None, gamma: float = 2.0, reduction: str = 'mean'):
        super().__init__()
        self.alpha = alpha
        self.gamma = gamma
        self.reduction = reduction

    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        # logits: [batch_size, num_classes], targets: [batch_size]
        ce_loss = F.cross_entropy(logits, targets, reduction='none')
        p_t = torch.exp(-ce_loss)  # Probability of true class

        focal_weight = (1.0 - p_t) ** self.gamma

        if self.alpha is not None:
            if self.alpha.device != logits.device:
                self.alpha = self.alpha.to(logits.device)
            alpha_t = self.alpha[targets]
            focal_loss = alpha_t * focal_weight * ce_loss
        else:
            focal_loss = focal_weight * ce_loss

        if self.reduction == 'mean':
            return focal_loss.mean()
        elif self.reduction == 'sum':
            return focal_loss.sum()
        return focal_loss

def compute_class_weights(labels: np.ndarray, num_classes: int) -> torch.Tensor:
    """Computes inverse frequency weights so rare attacks get higher priority."""
    counts = np.bincount(labels, minlength=num_classes)
    total = len(labels)
    # Smooth inverse frequencies
    weights = total / (num_classes * np.maximum(counts, 1.0))
    # Normalize weights so mean is 1.0
    weights = weights / np.mean(weights)
    return torch.tensor(weights, dtype=torch.float32)

if __name__ == "__main__":
    # Test FocalLoss with dummy imbalanced distribution
    dummy_logits = torch.randn(64, 15)
    dummy_targets = torch.randint(0, 15, (64,))
    
    fl = FocalLoss(gamma=2.0)
    loss = fl(dummy_logits, dummy_targets)
    print(f"Focal Loss test passed! Computed loss: {loss.item():.4f}")
    print("Day 8 Focal Loss module ready to integrate!")