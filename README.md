# OpenCV Face Detector

A lightweight, local computer vision project demonstrating frontal-face detection, image annotation and camera lifecycle management with Python and OpenCV.

[![Tests](https://github.com/Ammaqouliqp/opencv-face-detector/actions/workflows/tests.yml/badge.svg)](https://github.com/Ammaqouliqp/opencv-face-detector/actions/workflows/tests.yml)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
![OpenCV 4.x](https://img.shields.io/badge/OpenCV-4.x-green)

## Features

| Area | Capability |
| --- | --- |
| Detection | OpenCV's bundled frontal-face Haar cascade |
| Live preview | Estimated face count and bounding boxes |
| Camera management | Configurable camera indices, switching, attempted restoration after failure, cleanup |
| Still images | Local image preview including Unicode file paths |
| Image safety | Clipped bounding boxes and annotation without mutating the input frame |
| Privacy | No automatic recordings, crops, uploads, identity recognition or tracking |
| Testing | Synthetic images, mocked camera devices and automated CI |

## Quick start

Python 3.10–3.12 recommended. A desktop session with OpenCV GUI support is required for interactive preview.

```bash
git clone https://github.com/Ammaqouliqp/opencv-face-detector.git
cd opencv-face-detector
python -m venv .venv
# Activate the virtual environment before installing dependencies.
python -m pip install -r requirements.txt
python main.py --camera 0 --alternate 1
```

For a local still image that you are authorized to use:

```bash
python main.py --image photo.jpg
```

| Key | Action |
| --- | --- |
| C | Switch between the configured cameras |
| Q / Esc | Close the preview |

Closing the preview window also stops camera capture. Still-image mode never opens the camera. The legacy script names remain as compatibility entry points.

## Architecture

```mermaid
flowchart TD
    Input[Local camera or still image] --> Frame[OpenCV BGR frame]
    Frame --> Gray[Grayscale conversion]
    Gray --> Cascade[Haar cascade]
    Cascade --> Clip[Clip bounding boxes]
    Clip --> Annotate[Annotate a frame copy]
    Frame --> Annotate
    Annotate --> Preview[Local window]
    Camera[CameraSession] --> Input
```

- main.py: command-line interface, preview and event loop.
- detector.py: Haar cascade, bounding-box clipping and Unicode image loading.
- switch_camera.py: camera lifecycle and recovery.
- examples/: reproducible synthetic annotation demonstration.
- tests/: regression tests.

## Reproducible preview

```bash
python examples/annotation_preview.py
```

This optional script writes a new synthetic illustration to outputs/annotation-preview.png and refuses to replace an existing file. It uses manually supplied bounding boxes on cartoon shapes, not measured face detections. No photographs are bundled. The same preview is available as an artifact on the [Actions page](https://github.com/Ammaqouliqp/opencv-face-detector/actions).

## Testing

```bash
python -m unittest discover -s tests -v
```

CI uses headless OpenCV on Python 3.10 and 3.12. Tests cover blank images, invalid image data, clipping, annotation, Unicode filenames and camera lifecycle using mock devices. No real webcam or face dataset is required.

## Privacy and limitations

Camera frames and photographs are processed locally and are not written to disk by the interactive app. No identity matching, biometric database, attendance or surveillance system is provided. Obtain permission before using a camera around other people. Haar cascades can miss faces or return false positives, especially with unusual angles, occlusion or lighting. The project is educational; no real-camera validation or quantitative accuracy benchmark has been performed. The synthetic annotation preview is not proof of detector accuracy.

## Source availability

Public portfolio edition. No new source-code license is granted. OpenCV, its bundled cascade and other dependencies retain their respective licenses.
