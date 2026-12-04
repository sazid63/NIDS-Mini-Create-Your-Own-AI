import torch
import numpy as np
from sklearn.metrics import classification_report, accuracy_score, f1_score
from model import ResFlowNet
from dataset_pipeline import prepare_dataloaders
import joblib

def run_soc_evaluation():
    device = torch.device("cuda" if torch.cuda.is_available() else "mps" if hasattr(torch.backends, "mps") and torch.backends.mps.is_available() else "cpu")
    print(f"Running SOC Evaluation on device: {device}")

    # Load test dataloader and label encoder
    _, _, test_loader, encoder = prepare_dataloaders()
    
    # Load trained model weights from Day 9 checkpoint
    model = ResFlowNet().to(device)
    model.load_state_dict(torch.load("checkpoints/best_nids_model.pth", map_location=device))
    model.eval()  # Put model in evaluation mode (disables Dropout)

    all_preds = []
    all_targets = []

    print("Scoring test dataset flows...")
    with torch.no_grad():
        for features, targets in test_loader:
            features = features.to(device)
            logits = model(features)
            preds = logits.argmax(dim=-1).cpu().numpy()
            all_preds.extend(preds)
            all_targets.extend(targets.numpy())

    all_preds = np.array(all_preds)
    all_targets = np.array(all_targets)

    # Compute SOC metrics
    macro_f1 = f1_score(all_targets, all_preds, average='macro', zero_division=0)
    weighted_f1 = f1_score(all_targets, all_preds, average='weighted', zero_division=0)
    acc = accuracy_score(all_targets, all_preds)

    print("=" * 70)
    print("NIDS MINI SOC EVALUATION REPORT")
    print("=" * 70)
    print(f"Overall Accuracy:   {acc * 100:.2f}%")
    print(f"Macro F1-Score:     {macro_f1:.4f} (Unweighted across all attack types)")
    print(f"Weighted F1-Score:  {weighted_f1:.4f}")
    print("-" * 70)
    
    target_names = [str(cls) for cls in encoder.classes_]
    report = classification_report(all_targets, all_preds, target_names=target_names, digits=4, zero_division=0)
    print(report)
    print("=" * 70)

if __name__ == "__main__":
    run_soc_evaluation()