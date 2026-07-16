from __future__ import annotations

from dataclasses import dataclass

from drowsiness_core import (
    DrowsinessStateMachine,
    LEFT_EYE_LANDMARKS,
    MOUTH_LANDMARKS,
    RIGHT_EYE_LANDMARKS,
    calculate_ear,
    calculate_mar,
)


@dataclass
class Point:
    x: float
    y: float


def _make_landmarks(points: dict[int, tuple[float, float]]):
    max_index = max(points)
    landmarks = [Point(0.0, 0.0) for _ in range(max_index + 1)]
    for index, (x, y) in points.items():
        landmarks[index] = Point(x, y)
    return landmarks


def test_calculate_ear_returns_expected_value_for_open_eye():
    landmarks = _make_landmarks(
        {
            33: (0.0, 0.0),
            160: (0.2, 0.2),
            158: (0.2, -0.2),
            133: (1.0, 0.0),
            153: (0.8, 0.2),
            144: (0.8, -0.2),
        }
    )

    ear = calculate_ear(landmarks, LEFT_EYE_LANDMARKS)

    assert round(ear, 3) == 0.721


def test_calculate_ear_returns_zero_for_degenerate_eye_geometry():
    landmarks = _make_landmarks({index: (1.0, 1.0) for index in LEFT_EYE_LANDMARKS})

    assert calculate_ear(landmarks, LEFT_EYE_LANDMARKS) == 0.0


def test_calculate_ear_is_symmetric_across_left_and_right_eye_points():
    landmarks = _make_landmarks(
        {
            33: (0.0, 0.0),
            160: (0.2, 0.2),
            158: (0.2, -0.2),
            133: (1.0, 0.0),
            153: (0.8, 0.2),
            144: (0.8, -0.2),
            362: (0.0, 0.0),
            385: (0.2, 0.2),
            387: (0.2, -0.2),
            263: (1.0, 0.0),
            373: (0.8, 0.2),
            380: (0.8, -0.2),
        }
    )

    assert calculate_ear(landmarks, LEFT_EYE_LANDMARKS) == calculate_ear(landmarks, RIGHT_EYE_LANDMARKS)


def test_calculate_mar_returns_expected_value_for_open_mouth():
    landmarks = _make_landmarks(
        {
            61: (0.0, 0.0),
            291: (2.0, 0.0),
            13: (1.0, 0.8),
            14: (1.0, -0.8),
            78: (0.6, 0.8),
            308: (1.4, -0.8),
            81: (1.4, 0.7),
            311: (0.6, -0.7),
        }
    )

    mar = calculate_mar(landmarks, MOUTH_LANDMARKS)

    assert mar > 0.6


def test_calculate_mar_returns_zero_for_degenerate_mouth_geometry():
    landmarks = _make_landmarks({index: (1.0, 1.0) for index in MOUTH_LANDMARKS})

    assert calculate_mar(landmarks, MOUTH_LANDMARKS) == 0.0


def test_blink_counts_only_after_consecutive_below_threshold_frames_then_reopen():
    machine = DrowsinessStateMachine(consec_frames=3)

    for ear in (0.2, 0.19, 0.18):
        status, events = machine.update(ear=ear, mar=0.2)
        assert status == "Drowsy"
        assert events == []

    status, events = machine.update(ear=0.25, mar=0.2)

    assert status == "Awake"
    assert events == ["blink"]
    assert machine.blink_count == 1


def test_yawn_counts_only_after_consecutive_above_threshold_frames_then_close():
    machine = DrowsinessStateMachine(consec_frames=3)

    for mar in (0.61, 0.62, 0.63):
        status, events = machine.update(ear=0.3, mar=mar)
        assert status == "Drowsy"
        assert events == []

    status, events = machine.update(ear=0.3, mar=0.4)

    assert status == "Awake"
    assert events == ["yawn"]
    assert machine.yawn_count == 1


def test_machine_can_count_blink_and_yawn_independently():
    machine = DrowsinessStateMachine(consec_frames=3)

    for ear in (0.2, 0.19, 0.18):
        machine.update(ear=ear, mar=0.2)
    machine.update(ear=0.25, mar=0.2)

    for mar in (0.61, 0.63, 0.64):
        machine.update(ear=0.3, mar=mar)
    status, events = machine.update(ear=0.3, mar=0.4)

    assert status == "Awake"
    assert events == ["yawn"]
    assert machine.blink_count == 1
    assert machine.yawn_count == 1
