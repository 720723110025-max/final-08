import argparse
import cv2
from ..services.prediction_service import PredictionService


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--checkpoint", default="checkpoints")
    parser.add_argument("--output", default="outputs")
    args = parser.parse_args()
    image = cv2.imread(args.image)
    if image is None:
        raise SystemExit("Image could not be read")
    result = PredictionService(args.checkpoint, args.output).predict(image, "cli_heatmap.jpg")
    print(result)


if __name__ == "__main__":
    main()
