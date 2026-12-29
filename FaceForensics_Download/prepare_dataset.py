import cv2
import csv
import random
import re
from pathlib import Path
from retinaface import RetinaFace

BASE = Path(__file__).parent
OUTPUT = BASE / "processed_faces"

SOURCES = {
    "real": BASE / "data/original_sequences/youtube/c40/videos",
    "fake": BASE / "data/manipulated_sequences/Deepfakes/c40/videos"
}

IMAGE_SIZE = 224
FRAME_INTERVAL = 30
MAX_FRAMES = 10
SEED = 42

random.seed(SEED)


def source_ids(video):
    parts = re.findall(r"\d+", video.stem)
    return parts if parts else [video.stem]


def make_groups(videos):
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]

    def union(a, b):
        a, b = find(a), find(b)
        parent[a] = b

    for video in videos:
        ids = source_ids(video)
        for item in ids:
            find(item)
        for item in ids[1:]:
            union(ids[0], item)

    groups = {}
    for video in videos:
        root = find(source_ids(video)[0])
        groups.setdefault(root, []).append(video)

    return list(groups.values())


def split_groups(groups):
    random.shuffle(groups)

    total = len(groups)
    if total < 3:
        raise RuntimeError(
            "Not enough independent source groups for train/val/test. "
            "Download more videos."
        )

    train_end = max(1, int(total * 0.70))
    val_end = max(train_end + 1, int(total * 0.85))

    val_end = min(val_end, total - 1)

    result = {}
    for group in groups[:train_end]:
        for video in group:
            result[video] = "train"

    for group in groups[train_end:val_end]:
        for video in group:
            result[video] = "val"

    for group in groups[val_end:]:
        for video in group:
            result[video] = "test"

    return result


def main():
    videos = []

    for label, folder in SOURCES.items():
        if not folder.exists():
            raise FileNotFoundError(folder)

        for video in folder.glob("*.mp4"):
            videos.append((video, label))

    if not videos:
        raise RuntimeError("No videos found.")

    split_map = split_groups(
        make_groups([video for video, _ in videos])
    )

    rows = []

    for video, label in videos:
        split = split_map[video]
        cap = cv2.VideoCapture(str(video))

        if not cap.isOpened():
            print("Cannot open:", video.name)
            continue

        frame_index = 0
        saved = 0

        while saved < MAX_FRAMES:
            success, frame = cap.read()

            if not success:
                break

            if frame_index % FRAME_INTERVAL == 0:
                try:
                    detections = RetinaFace.detect_faces(frame)

                    if isinstance(detections, dict):
                        faces = []

                        for detection in detections.values():
                            x1, y1, x2, y2 = detection["facial_area"]
                            area = max(0, x2-x1) * max(0, y2-y1)

                            if area > 0:
                                faces.append((area, x1, y1, x2, y2))

                        if faces:
                            _, x1, y1, x2, y2 = max(faces)

                            h, w = frame.shape[:2]
                            x1, x2 = max(0, x1), min(w, x2)
                            y1, y2 = max(0, y1), min(h, y2)

                            face = frame[y1:y2, x1:x2]

                            if face.size:
                                face = cv2.resize(
                                    face,
                                    (IMAGE_SIZE, IMAGE_SIZE)
                                )

                                folder = (
                                    OUTPUT / split / label
                                )
                                folder.mkdir(
                                    parents=True,
                                    exist_ok=True
                                )

                                filename = (
                                    f"{video.stem}_frame_"
                                    f"{frame_index}.jpg"
                                )

                                destination = folder / filename

                                if cv2.imwrite(
                                    str(destination), face
                                ):
                                    rows.append([
                                        str(destination.relative_to(BASE)),
                                        label,
                                        split,
                                        video.name,
                                        frame_index
                                    ])
                                    saved += 1

                except Exception as error:
                    print("Face detection error:", error)

            frame_index += 1

        cap.release()

        print(
            f"{video.name}: {saved} face images saved "
            f"({label}, {split})"
        )

    with open(
        BASE / "dataset_manifest.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.writer(file)
        writer.writerow([
            "image_path",
            "label",
            "split",
            "source_video",
            "frame_number"
        ])
        writer.writerows(rows)

    print("\nDATASET PREPARATION COMPLETE")
    print("Total face images:", len(rows))
    print("Output:", OUTPUT)


if __name__ == "__main__":
    main()