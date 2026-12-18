from __future__ import annotations

import numpy as np
from scipy.optimize import linear_sum_assignment

MAX_TRAJECTORY_POINTS = 300


class Detection:
    def __init__(self, box: np.ndarray, score: float, class_id: int):
        """One detector output; box is (x1, y1, x2, y2)."""
        self.box = np.asarray(box, dtype=np.float32).copy()
        self.score = float(score)
        self.class_id = int(class_id)


class Track:
    def __init__(self, track_id: int, detection: Detection):
        """Create one track from its first detection."""
        self.id = track_id
        self.box = np.asarray(detection.box, dtype=np.float32).copy()
        self.score = float(detection.score)
        self.class_id = int(detection.class_id)
        self.hits = 1
        self.age = 1
        self.missed = 0
        self.trajectory: list[tuple[float, float]] = [self.center]

    @property
    def center(self) -> tuple[float, float]:
        """Return the center of the current box."""
        return (float((self.box[0] + self.box[2]) / 2),
                float((self.box[1] + self.box[3]) / 2))

    def update(self, detection: Detection) -> None:
        """Update this track with a matched detection.

        TODO: Replace pass with these steps, in order:
        1. Copy detection.box to self.box exactly as in __init__, and assign
           float(detection.score) to self.score. Keep self.class_id unchanged.
        2. Increase self.hits and self.age by 1; set self.missed to 0.
        3. Append self.center to self.trajectory. If its length exceeds
           MAX_TRAJECTORY_POINTS, remove its first element with pop(0).
        """
        pass

    def mark_missed(self) -> None:
        """TODO: Replace pass with self.age += 1 followed by self.missed += 1."""
        pass


def compute_iou(box_a: np.ndarray, box_b: np.ndarray) -> float:
    """IoU of two (x1, y1, x2, y2) boxes."""
    x1 = max(box_a[0], box_b[0])
    y1 = max(box_a[1], box_b[1])
    x2 = min(box_a[2], box_b[2])
    y2 = min(box_a[3], box_b[3])
    intersection = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = (box_a[2] - box_a[0]) * (box_a[3] - box_a[1])
    area_b = (box_b[2] - box_b[0]) * (box_b[3] - box_b[1])
    union = area_a + area_b - intersection
    return float(intersection / union) if union > 0 else 0.0


def association(
    tracks: list[Track], detections: list[Detection], iou_threshold: float
) -> tuple[list[tuple[int, int]], list[int], list[int]]:
    """Return matches, unmatched_tracks, unmatched_detections as lists of indices.

    Each match is a (track_index, detection_index) tuple. All lists are sorted.
    TODO: Replace the placeholder return with the following sequence:
    1. Set num_tracks = len(tracks), num_detections = len(detections).
       If either is zero, return ([], list(range(num_tracks)),
       list(range(num_detections))).
    2. Create iou_matrix = np.zeros((num_tracks, num_detections), dtype=float).
       With nested loops over track_index then detection_index, fill each entry
       using compute_iou(tracks[track_index].box, detections[detection_index].box).
    3. Create valid = np.zeros((num_tracks, num_detections), dtype=bool).
       In nested loops mark an entry True only when the class IDs are equal and
       the corresponding IoU is >= iou_threshold.
    4. Create score_matrix = np.zeros((num_tracks, num_detections + num_tracks),
       dtype=float). In nested loops set each real detection entry to its IoU
       if valid, otherwise to -1.0. The remaining dummy columns stay zero.
    5. Call linear_sum_assignment(score_matrix, maximize=True), unpack its two
       arrays as rows, columns. Iterate through zip(rows, columns), append
       (int(row), int(column)) to matches only if column < num_detections and
       valid[row, column] is True; sort matches using matches.sort().
    6. Make sets of matched track and detection indices from matches. Build
       unmatched_tracks and unmatched_detections by iterating over range() in
       ascending order and retaining indices absent from the respective set.
       Return matches, unmatched_tracks, unmatched_detections.

    Dummy columns allow unmatched tracks. Invalid pairs cannot displace valid
    pairs. SciPy resolves ties; zero-IoU pairs can tie with dummy choices.
    """
    return [], list(range(len(tracks))), list(range(len(detections)))


class Tracker:
    def __init__(self, iou_threshold: float = 0.3, max_age: int = 15, min_hits: int = 3):
        """Already implemented. Do not modify; the GUI changes these values live."""
        self.iou_threshold = iou_threshold
        self.max_age = max_age
        self.min_hits = min_hits
        self.tracks: list[Track] = []
        self.next_id = 1

    def update(self, detections: list[Detection]) -> list[Track]:
        """Process one frame and return confirmed tracks, including lost ones.

        TODO: Replace the placeholder return with these steps, in order:
        1. Call association(self.tracks, detections, self.iou_threshold) and
           unpack matches, unmatched_tracks, unmatched_detections.
        2. For each (track_index, detection_index) in matches, call
           self.tracks[track_index].update(detections[detection_index]).
        3. For each track_index in unmatched_tracks, call
           self.tracks[track_index].mark_missed().
        4. For each detection_index in unmatched_detections, append
           Track(self.next_id, detections[detection_index]) to self.tracks,
           then increment self.next_id by 1.
        5. Replace self.tracks with a list comprehension retaining tracks whose
           missed <= self.max_age.
        6. Return a list comprehension of tracks in self.tracks with
           hits >= self.min_hits.
        """
        return []
