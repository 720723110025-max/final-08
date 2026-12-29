# DeepFake Detection Using CNN

A complete Flask + React deepfake detection system using a PyTorch ResNet18 CNN, RetinaFace face detection, and Grad-CAM.

## Features

- Secure registration and login
- Image and video prediction
- RetinaFace face detection
- Real CNN and Grad-CAM explainability
- SQLite user-specific history and statistics
- Dataset preparation and CNN training pipelines
- Responsive dashboard matching the supplied reference

## Structure

See `backend/`, `frontend/`, `dataset/`, and `docs/`.

## Windows Setup

```powershell
cd "D:\final project team-08\DeepFake-Detection-CNN-Final"
python -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
copy backend\.env.example backend\.env
cd frontend
npm install
```

PowerShell execution policy may require:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

## Run

Backend:

```powershell
cd "D:\final project team-08\DeepFake-Detection-CNN-Final"
backend\.venv\Scripts\python.exe -m flask --app backend.app run --host=0.0.0.0 --port=5000
```

Frontend:

```powershell
cd "D:\final project team-08\DeepFake-Detection-CNN-Final\frontend"
npm run dev
```

Open `http://localhost:5173`.

Alternatively, run `start_project.bat`.

## Dataset and Training

See `dataset/README.md` for extraction and preparation instructions.

Prepare the dataset:

```powershell
backend\.venv\Scripts\python.exe -m backend.training.prepare_dataset --source "D:\datasets\FaceForensics++" --destination "dataset" --frame-interval 30 --seed 42
```

Train:

```powershell
backend\.venv\Scripts\python.exe -m backend.training.train --train-dir "dataset\train" --val-dir "dataset\val" --epochs 20 --batch-size 32 --lr 0.0001 --checkpoint "backend\checkpoints\best_cnn_model.pth"
```

Evaluate:

```powershell
backend\.venv\Scripts\python.exe -m backend.training.evaluate --test-dir "dataset\test" --checkpoint "backend\checkpoints\best_cnn_model.pth"
```

Predictions are disabled with HTTP 503 until `backend/checkpoints/best_cnn_model.pth` exists. The application does not fabricate predictions.

## Testing

```powershell
Invoke-RestMethod http://localhost:5000/api/health
npm run build
```
