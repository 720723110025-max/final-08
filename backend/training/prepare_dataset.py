import argparse
import random
import shutil
from pathlib import Path
import cv2
from retinaface import RetinaFace


def collect_videos(root):
    real, fake = [], []
    real_names = ("original", "real", "source", "youtube")
    for path in sorted(Path(root).rglob("*")):
        if path.suffix.lower() not in {".mp4", ".avi", ".mov"}:
            continue
        name = path.as_posix().lower()
        (real if any(token in name for token in real_names) else fake).append(path)
    return real, fake


def extract_faces(videos, label, split, destination, frame_interval, image_size, seed):
    random.seed(seed)
    output = destination / split / label
    output.mkdir(parents=True, exist_ok=True)
    for video in videos:
        capture = cv2.VideoCapture(str(video))
        frame_index = 0
        saved = 0
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            if frame_index % frame_interval == 0:
                try:
                    detections = RetinaFace.detect_faces(frame)
                    if isinstance(detections, dict):
                        for name, data in detections.items():
                            x1, y1, x2, y2 = data["facial_area"]
                            face = frame[max(0, y1):y2, max(0, x1):x2]
                            if face.size:
                                face = cv2.resize(face, (image_size, image_size))
                                cv2.imwrite(str(output / f"{video.stem}_{frame_index}_{name}.jpg"), face)
                                saved += 1
                except Exception:
                    pass
            frame_index += 1
        capture.release()
    print(f"{split}/{label}: extracted {sum(1 for _ in output.glob('*.jpg'))} face images")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--destination", default="dataset")
    parser.add_argument("--frame-interval", type=int, default=30)
    parser.add_argument("--image-size", type=int, default=224)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    real, fake = collect_videos(args.source)
    if not real or not fake:
        raise SystemExit("Could not identify real and fake video folders. Rename folders or adapt collect_videos.")
    def split(items):
        random.Random(args.seed).shuffle(items)
        n = len(items)
        train_end = int(n * 0.7)
        val_end = int(n * 0.85)
        return items[:train_end], items[train_end:val_end], items[val_end:]
    real_splits = split(real)
    fake_splits = split(fake)
    destination = Path(args.destination)
    for index, split_name in enumerate(("train", "val", "test")):
        extract_faces(real_splits[index], "real", split_name, destination, args.frame_interval, args.image_size, args.seed)
        extract_faces(fake_splits[index], "fake", split_name, destination, args.frame_interval, args.image_size, args.seed)


if __name__ == "__main__":
    main()
