# FaceForensics++ Dataset Setup

The FaceForensics++ archive is not downloaded automatically. Download and extract it manually, then run the preparation script.

Example source layout:

```
D:\datasets\FaceForensics++
  original_sequences\
  manipulated_sequences\
  Deepfakes\
  Face2Face\
  FaceSwap\
  NeuralTextures\
```

PowerShell command:

```powershell
cd "D:\final project team-08\DeepFake-Detection-CNN-Final"
backend\.venv\Scripts\python.exe -m backend.training.prepare_dataset --source "D:\datasets\FaceForensics++" --destination "dataset" --frame-interval 30 --image-size 224 --seed 42
```

The preparation script organizes output into `dataset/train`, `dataset/val`, and `dataset/test`, with `real` and `fake` subfolders. Video splits are randomized reproducibly, but source/manipulated pairing should be checked before training to avoid leakage.
