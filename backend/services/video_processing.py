import cv2


def extract_representative_frames(video_path, max_frames=12):
    capture = cv2.VideoCapture(video_path)
    if not capture.isOpened():
        raise RuntimeError("Unable to open the uploaded video.")
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    step = max(1, frame_count // max_frames)
    frames = []
    index = 0
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        if index % step == 0:
            frames.append(frame)
            if len(frames) >= max_frames:
                break
        index += 1
    capture.release()
    return frames
