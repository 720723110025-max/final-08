import argparse
import torch
from sklearn.metrics import classification_report, confusion_matrix
from ..models.cnn_model import DeepFakeCNN
from .dataset import create_dataloaders


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-dir", required=True)
    parser.add_argument("--checkpoint", default="checkpoints/best_cnn_model.pth")
    args = parser.parse_args()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = DeepFakeCNN()
    model.load_checkpoint(args.checkpoint, device)
    _, test_loader, classes = create_dataloaders(args.test_dir, args.test_dir)
    predictions, labels = [], []
    with torch.no_grad():
        for images, batch_labels in test_loader:
            predictions.extend(model(images.to(device)).argmax(1).cpu().tolist())
            labels.extend(batch_labels.tolist())
    print("Confusion matrix:")
    print(confusion_matrix(labels, predictions))
    print(classification_report(labels, predictions, target_names=classes, digits=4))


if __name__ == "__main__":
    main()
