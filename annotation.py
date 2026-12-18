from __future__ import annotations

import colorsys

import cv2
import numpy as np

from config import CAPTURE_HEIGHT, CAPTURE_WIDTH, COCO_CLASSES, LOST_COLOR
from mot import Track


def _class_name(class_id: int, class_names) -> str:
    names = class_names if class_names is not None else COCO_CLASSES
    return names[class_id] if 0 <= class_id < len(names) else f"class {class_id}"


def _annotation_scale(frame: np.ndarray) -> float:
    height, width = frame.shape[:2]
    return max(height, width) / max(CAPTURE_HEIGHT, CAPTURE_WIDTH)


def track_color(track_id: int) -> tuple[int, int, int]:
    """Deterministic, well-separated BGR color for each track ID."""
    hue = (track_id * 0.618033988749895) % 1.0
    r, g, b = colorsys.hsv_to_rgb(hue, 0.85, 1.0)
    return int(b * 255), int(g * 255), int(r * 255)


def annotate_detections(
    frame: np.ndarray,
    boxes: np.ndarray,
    scores: np.ndarray,
    class_ids: np.ndarray,
    color: tuple[int, int, int],
    thickness: int = 2,
    class_names=None,
) -> np.ndarray:
    """Draw detector boxes with 'class confidence' labels on a copy of the frame."""
    output = frame.copy()
    scale = _annotation_scale(frame)
    line_thickness = max(1, round(thickness * scale))
    text_thickness = max(1, round(2 * scale))
    font_scale = 0.55 * scale
    label_min_y = round(20 * scale)
    label_offset = round(8 * scale)
    for box, score, class_id in zip(boxes, scores, class_ids):
        x1, y1, x2, y2 = (int(round(v)) for v in box)
        cv2.rectangle(output, (x1, y1), (x2, y2), color, line_thickness)
        label = f"{_class_name(int(class_id), class_names)} {float(score):.2f}"
        cv2.putText(output, label, (x1, max(label_min_y, y1 - label_offset)), cv2.FONT_HERSHEY_SIMPLEX,
                    font_scale, color, text_thickness, cv2.LINE_AA)
    return output


def annotate_tracks(
    frame: np.ndarray,
    tracks: list[Track],
    show_ids: bool,
    show_trajectories: bool,
    trajectory_length: int,
) -> np.ndarray:
    """Draw tracks: one color per ID, ID labels and recent trajectories.

    Tracks that are currently lost (missed > 0) are drawn in gray at their last known position.
    """
    output = frame.copy()
    scale = _annotation_scale(frame)
    line_thickness = max(1, round(2 * scale))
    lost_thickness = max(1, round(scale))
    font_scale = 0.6 * scale
    label_min_y = round(20 * scale)
    label_offset = round(8 * scale)
    for track in tracks:
        lost = track.missed > 0
        color = LOST_COLOR if lost else track_color(track.id)

        if show_trajectories and len(track.trajectory) > 1:
            points = np.asarray(track.trajectory[-trajectory_length:], dtype=np.int32).reshape(-1, 1, 2)
            cv2.polylines(output, [points], False, color, line_thickness, cv2.LINE_AA)

        x1, y1, x2, y2 = (int(round(v)) for v in track.box)
        cv2.rectangle(output, (x1, y1), (x2, y2), color, lost_thickness if lost else line_thickness)
        if show_ids:
            label = f"ID {track.id}" + (" lost" if lost else "")
            cv2.putText(output, label, (x1, max(label_min_y, y1 - label_offset)), cv2.FONT_HERSHEY_SIMPLEX,
                        font_scale, color, line_thickness, cv2.LINE_AA)
    return output
