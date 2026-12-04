import torch
import torch.nn as nn
import torch.nn.functional as F

class ResBlock(nn.Module):
    """
    A Residual MLP Block for tabular flow representations:
    x -> LayerNorm -> Linear(d_model -> d_ffn) -> GELU -> Dropout ->
         Linear(d_ffn -> d_model) -> Dropout -> + x (Skip Connection)
    """
    def __init__(self, d_model: int = 256, expansion: int = 4, dropout: float = 0.1):
        super().__init__()
        d_ffn = d_model * expansion
        self.ln1 = nn.LayerNorm(d_model)
        self.fc1 = nn.Linear(d_model, d_ffn)
        self.act = nn.GELU()
        self.drop1 = nn.Dropout(dropout)
        
        self.ln2 = nn.LayerNorm(d_ffn)
        self.fc2 = nn.Linear(d_ffn, d_model)
        self.drop2 = nn.Dropout(dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        residual = x  # Save input for skip connection
        
        out = self.ln1(x)
        out = self.fc1(out)
        out = self.act(out)
        out = self.drop1(out)
        
        out = self.ln2(out)
        out = self.fc2(out)
        out = self.drop2(out)
        
        return out + residual  # Add skip connection: prevents gradient vanishing

class ResFlowNet(nn.Module):
    """
    NIDS Mini 3.5M Parameter Neural Network Intrusion Detector
    """
    def __init__(
        self,
        d_in: int = 78,
        d_model: int = 256,
        num_blocks: int = 6,
        expansion: int = 4,
        num_classes: int = 15,
        dropout: float = 0.1
    ):
        super().__init__()
        
        # 1. Input feature projection (78 -> 256)
        self.input_proj = nn.Sequential(
            nn.Linear(d_in, d_model),
            nn.LayerNorm(d_model),
            nn.GELU()
        )
        
        # 2. Residual backbone (Stacked ResBlocks)
        self.blocks = nn.ModuleList([
            ResBlock(d_model=d_model, expansion=expansion, dropout=dropout)
            for _ in range(num_blocks)
        ])
        
        # 3. Classifier head (256 -> 15 attack classes)
        self.final_ln = nn.LayerNorm(d_model)
        self.classifier = nn.Linear(d_model, num_classes)
        
        self._init_weights()

    def _init_weights(self):
        """Kaiming normal initialization for stable gradient start."""
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.kaiming_normal_(m.weight, nonlinearity='relu')
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0.0)
            elif isinstance(m, nn.LayerNorm):
                nn.init.constant_(m.weight, 1.0)
                nn.init.constant_(m.bias, 0.0)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x shape: [batch_size, 78]
        out = self.input_proj(x)  # -> [batch_size, 256]
        
        for block in self.blocks:
            out = block(out)      # -> [batch_size, 256]
            
        out = self.final_ln(out)
        logits = self.classifier(out) # -> [batch_size, 15]
        return logits

def count_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)

if __name__ == "__main__":
    model = ResFlowNet()
    total_params = count_parameters(model)
    print(f"ResFlowNet instantiated successfully!")
    print(f"Total Trainable Parameters: {total_params:,}")
    print("Day 5 Model Architecture Ready!")