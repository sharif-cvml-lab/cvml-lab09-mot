from __future__ import annotations

import numpy as np
from scipy.optimize import linear_sum_assignment as _scipy_linear_sum_assignment


def linear_assignment(
    score_matrix: np.ndarray,
) -> tuple[list[tuple[int, int]], list[int], list[int]]:
    """Find the maximum-score one-to-one assignment.

    Args:
        score_matrix: A 2D array with shape (num_tracks, num_detections).
            Non-negative entries are valid match scores. Negative entries
            represent invalid track-detection pairs.

    Returns:
        A tuple ``(matches, unmatched_tracks, unmatched_detections)``:

        - ``matches``: sorted ``(track_index, detection_index)`` pairs.
        - ``unmatched_tracks``: sorted indices of tracks without a valid match.
        - ``unmatched_detections``: sorted indices of detections without a match.

    The assignment details, including the additional dummy columns needed to
    leave tracks unmatched, are intentionally hidden from the caller.
    """
    scores = np.asarray(score_matrix, dtype=float)
    if scores.ndim != 2:
        raise ValueError(
            "score_matrix must be a 2D array with shape "
            "(num_tracks, num_detections)."
        )
    if not np.isfinite(scores).all():
        raise ValueError("score_matrix must contain only finite values.")

    num_tracks, num_detections = scores.shape

    if num_tracks == 0:
        return [], [], list(range(num_detections))
    if num_detections == 0:
        return [], list(range(num_tracks)), []

    # Each track can either match a real detection or choose one dummy column.
    # Dummy columns have score 0; invalid real pairs have a negative score.
    extended_scores = np.zeros(
        (num_tracks, num_detections + num_tracks),
        dtype=float,
    )
    extended_scores[:, :num_detections] = scores

    rows, columns = _scipy_linear_sum_assignment(
        extended_scores,
        maximize=True,
    )

    matches: list[tuple[int, int]] = []
    matched_tracks: set[int] = set()
    matched_detections: set[int] = set()

    for row, column in zip(rows, columns):
        track_index = int(row)
        detection_index = int(column)

        # Dummy columns and negative-score pairs are not real matches.
        if (
            detection_index < num_detections
            and scores[track_index, detection_index] >= 0.0
        ):
            matches.append((track_index, detection_index))
            matched_tracks.add(track_index)
            matched_detections.add(detection_index)

    matches.sort()
    unmatched_tracks = [
        index for index in range(num_tracks) if index not in matched_tracks
    ]
    unmatched_detections = [
        index for index in range(num_detections) if index not in matched_detections
    ]

    return matches, unmatched_tracks, unmatched_detections
