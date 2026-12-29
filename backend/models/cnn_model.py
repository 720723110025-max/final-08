import torch
import torch.nn as nn
from torchvision import models


class DeepFakeCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.backbone = models.resnet18(weights=None)
        in_features = self.backbone.fc.in_features
        self.backbone.fc = nn.Sequential(
            nn.Dropout(p=0.45),
            nn.Linear(in_features, 2),
        )

    def forward(self, x):
        return self.backbone(x)

    def load_checkpoint(self, path, device):
        checkpoint = torch.load(path, map_location=device)
        state = checkpoint.get("model_state_dict", checkpoint) if isinstance(checkpoint, dict) else checkpoint
        self.load_state_dict(state, strict=False)
        self.to(device)
        self.eval()
