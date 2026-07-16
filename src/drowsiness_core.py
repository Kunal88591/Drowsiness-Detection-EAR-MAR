from __future__ import annotations

from dataclasses import dataclass, field
from math import dist
from typing import Sequence


LEFT_EYE_LANDMARKS = (33, 160, 158, 133, 153, 144)
RIGHT_EYE_LANDMARKS = (362, 385, 387, 263, 373, 380)
MOUTH_LANDMARKS = (61, 291, 13, 14, 78, 308, 81, 311)


def _as_xy(landmarks: Sequence[object], index: int) -> tuple[float, float]:
    point = landmarks[index]
    return float(point.x), float(point.y)


def calculate_ear(landmarks: Sequence[object], eye_indices: Sequence[int]) -> float:
    """Compute eye aspect ratio from six eye landmarks."""

    p1 = _as_xy(landmarks, eye_indices[0])
    p2 = _as_xy(landmarks, eye_indices[1])
    p3 = _as_xy(landmarks, eye_indices[2])
    p4 = _as_xy(landmarks, eye_indices[3])
    p5 = _as_xy(landmarks, eye_indices[4])
    p6 = _as_xy(landmarks, eye_indices[5])

    vertical_1 = dist(p2, p6)
    vertical_2 = dist(p3, p5)
    horizontal = dist(p1, p4)

    if horizontal == 0:
        return 0.0

    return (vertical_1 + vertical_2) / (2.0 * horizontal)


def calculate_mar(landmarks: Sequence[object], mouth_indices: Sequence[int]) -> float:
    """Compute mouth aspect ratio from a compact mouth landmark set."""

    left_corner = _as_xy(landmarks, mouth_indices[0])
    right_corner = _as_xy(landmarks, mouth_indices[1])
    upper_lip = _as_xy(landmarks, mouth_indices[2])
    lower_lip = _as_xy(landmarks, mouth_indices[3])
    upper_left = _as_xy(landmarks, mouth_indices[4])
    lower_right = _as_xy(landmarks, mouth_indices[5])
    upper_right = _as_xy(landmarks, mouth_indices[6])
    lower_left = _as_xy(landmarks, mouth_indices[7])

    vertical_1 = dist(upper_lip, lower_lip)
    vertical_2 = dist(upper_left, lower_right)
    vertical_3 = dist(upper_right, lower_left)
    horizontal = dist(left_corner, right_corner)

    if horizontal == 0:
        return 0.0

    return (vertical_1 + vertical_2 + vertical_3) / (3.0 * horizontal)


@dataclass
class DrowsinessStateMachine:
    ear_threshold: float = 0.21
    mar_threshold: float = 0.60
    consec_frames: int = 3
    blink_count: int = 0
    yawn_count: int = 0
    eye_closed_frames: int = 0
    mouth_open_frames: int = 0
    eye_closed_active: bool = False
    mouth_open_active: bool = False
    last_event_types: list[str] = field(default_factory=list)

    def update(self, ear: float | None, mar: float | None) -> tuple[str, list[str]]:
        """Update the state machine with a new frame measurement."""

        events: list[str] = []

        if ear is not None and ear < self.ear_threshold:
            self.eye_closed_frames += 1
            self.eye_closed_active = True
        else:
            if self.eye_closed_active and self.eye_closed_frames >= self.consec_frames:
                self.blink_count += 1
                events.append("blink")
            self.eye_closed_frames = 0
            self.eye_closed_active = False

        if mar is not None and mar > self.mar_threshold:
            self.mouth_open_frames += 1
            self.mouth_open_active = True
        else:
            if self.mouth_open_active and self.mouth_open_frames >= self.consec_frames:
                self.yawn_count += 1
                events.append("yawn")
            self.mouth_open_frames = 0
            self.mouth_open_active = False

        self.last_event_types = events
        status = "Drowsy" if self.eye_closed_active or self.mouth_open_active else "Awake"
        return status, events


def summarize_event_counts(sm: DrowsinessStateMachine) -> dict[str, int]:
    return {"blinks": sm.blink_count, "yawns": sm.yawn_count}
