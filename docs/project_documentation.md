# Project Documentation

## Objective

Detect whether image or video media contains facial deepfake manipulation.

## CNN

The implementation uses a ResNet18 backbone with an adapted two-class classification head and dropout. Training uses cross-entropy loss and saves the best validation checkpoint.

## RetinaFace

RetinaFace detects face regions and supplies facial bounding areas. If initialization or face detection fails, the API returns an explicit error.

## Grad-CAM

Grad-CAM hooks the final ResNet18 convolutional layer, calculates gradients for the predicted class, creates a class activation map, and overlays it on the detected face.

## Database

SQLite stores users and detection history. Passwords use Werkzeug salted password hashes. Sessions are server-side Flask signed cookies and all history APIs enforce record ownership.
