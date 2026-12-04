import torch
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import joblib

class NIDSDataset(Dataset):
    """Custom PyTorch Dataset for network intrusion flow records."""
    def __init__(self, features: np.ndarray, labels: np.ndarray):
        self.X = torch.tensor(features, dtype=torch.float32)
        self.y = torch.tensor(labels, dtype=torch.long)

    def __len__(self) -> int:
        return len(self.X)

    def __getitem__(self, idx: int):
        return self.X[idx], self.y[idx]

def prepare_dataloaders(parquet_path: str = "clean_nids_sample.parquet", batch_size: int = 128):
    df = pd.read_parquet(parquet_path)
    label_col = 'Label' if 'Label' in df.columns else df.columns[-1]

    # Separate features and target
    X_raw = df.drop(columns=[label_col]).values
    y_raw = df[label_col].values

    # Encode attack labels to integers (0, 1, 2, ...)
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y_raw)

    # Stratified 80/10/10 split preserving attack proportions
    X_train_raw, X_temp, y_train, y_temp = train_test_split(
        X_raw, y_encoded, test_size=0.20, random_state=42, stratify=y_encoded
    )
    X_val_raw, X_test_raw, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, random_state=42, stratify=y_temp
    )

    # Fit scaler strictly on TRAINING set to avoid data leakage
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train_raw)
    X_val = scaler.transform(X_val_raw)
    X_test = scaler.transform(X_test_raw)

    # Save scaler and encoder artifacts for later inference
    joblib.dump(scaler, "scaler.joblib")
    joblib.dump(label_encoder, "label_encoder.joblib")

    # Instantiate PyTorch Datasets
    train_dataset = NIDSDataset(X_train, y_train)
    val_dataset = NIDSDataset(X_val, y_val)
    test_dataset = NIDSDataset(X_test, y_test)

    # Instantiate DataLoaders
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, drop_last=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)

    print(f"DataLoaders Ready:")
    print(f"  • Train batches: {len(train_loader)}")
    print(f"  • Val batches:   {len(val_loader)}")
    print(f"  • Test batches:  {len(test_loader)}")
    print(f"  • Total classes: {len(label_encoder.classes_)}")
    
    return train_loader, val_loader, test_loader, label_encoder

if __name__ == "__main__":
    train_loader, val_loader, test_loader, encoder = prepare_dataloaders()
    sample_x, sample_y = next(iter(train_loader))
    print(f"\nSample Batch Shape: X={sample_x.shape}, y={sample_y.shape}")
    print("Day 3 Pipeline Verified Successfully!")