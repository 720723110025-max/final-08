import argparse
from pathlib import Path
import torch
from torch import nn
from ..models.cnn_model import DeepFakeCNN
from .dataset import create_dataloaders


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-dir", required=True)
    parser.add_argument("--val-dir", required=True)
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=0.0001)
    parser.add_argument("--checkpoint", default="checkpoints/best_cnn_model.pth")
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    train_loader, val_loader, classes = create_dataloaders(args.train_dir, args.val_dir, args.batch_size)
    model = DeepFakeCNN().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    best_accuracy = 0.0
    Path(args.checkpoint).parent.mkdir(parents=True, exist_ok=True)

    for epoch in range(args.epochs):
        model.train()
        correct = total = 0
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            correct += (outputs.argmax(1) == labels).sum().item()
            total += labels.size(0)
        train_accuracy = correct / total

        model.eval()
        correct = total = 0
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                correct += (model(images).argmax(1) == labels).sum().item()
                total += labels.size(0)
        val_accuracy = correct / total
        print(f"Epoch {epoch + 1}/{args.epochs} train_acc={train_accuracy:.4f} val_acc={val_accuracy:.4f}")
        if val_accuracy >= best_accuracy:
            best_accuracy = val_accuracy
            torch.save({"model_state_dict": model.state_dict(), "classes": classes}, args.checkpoint)
    print(f"Best validation accuracy: {best_accuracy:.4f}")
    print(f"Checkpoint saved to: {args.checkpoint}")


if __name__ == "__main__":
    main()
