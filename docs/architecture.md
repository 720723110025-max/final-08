# System Architecture

```text
React Frontend
  -> Flask REST API
  -> Authentication + SQLite
  -> Image/Video preprocessing
  -> RetinaFace detection
  -> ResNet18 CNN
  -> Grad-CAM
  -> Detection history + statistics
```

## Video aggregation

Representative frames are sampled evenly. Each frame is classified independently. The overall prediction is a majority vote of frame predictions. The displayed confidence is the mean of frame confidence values and is not represented as a calibrated whole-video probability.
