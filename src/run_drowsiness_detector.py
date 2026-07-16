from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp

from drowsiness_core import (
    DrowsinessStateMachine,
    LEFT_EYE_LANDMARKS,
    MOUTH_LANDMARKS,
    RIGHT_EYE_LANDMARKS,
    calculate_ear,
    calculate_mar,
)


@dataclass
class DetectionResult:
    frames_processed: int = 0
    event_rows: list[dict[str, object]] | None = None


def _parse_source(source: str) -> int | str:
    try:
        return int(source)
    except ValueError:
        return source


def _landmark_points(face_landmarks):
    return face_landmarks.landmark


def _average_ear(landmarks) -> float:
    left = calculate_ear(landmarks, LEFT_EYE_LANDMARKS)
    right = calculate_ear(landmarks, RIGHT_EYE_LANDMARKS)
    return (left + right) / 2.0


def _write_csv(log_path: Path, event_rows: list[dict[str, object]]) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["frame", "time_sec", "event_type", "ear", "mar", "status"])
        writer.writeheader()
        for row in event_rows:
            writer.writerow(row)


def run_detector(
    source: int | str,
    *,
    ear_threshold: float,
    mar_threshold: float,
    consec_frames: int,
    display: bool,
    headless: bool,
    save_screenshots: bool,
    logs_dir: Path,
    screenshots_dir: Path,
) -> DetectionResult:
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise RuntimeError(f"Unable to open video source: {source}")

    face_mesh = mp.solutions.face_mesh.FaceMesh(
        static_image_mode=False,
        refine_landmarks=True,
        max_num_faces=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    )
    drawing = mp.solutions.drawing_utils
    style = mp.solutions.drawing_styles

    machine = DrowsinessStateMachine(
        ear_threshold=ear_threshold,
        mar_threshold=mar_threshold,
        consec_frames=consec_frames,
    )

    event_rows: list[dict[str, object]] = []
    screenshot_count = 0
    frame_index = 0
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    video_name = Path(str(source)).stem if isinstance(source, str) else f"camera_{source}"
    logs_dir.mkdir(parents=True, exist_ok=True)
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            frame_index += 1
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = face_mesh.process(rgb)
            ear = None
            mar = None
            status = "Awake"
            events: list[str] = []

            if result.multi_face_landmarks:
                face_landmarks = result.multi_face_landmarks[0]
                landmarks = _landmark_points(face_landmarks)
                ear = _average_ear(landmarks)
                mar = calculate_mar(landmarks, MOUTH_LANDMARKS)
                status, events = machine.update(ear=ear, mar=mar)

                if display and not headless:
                    drawing.draw_landmarks(
                        image=frame,
                        landmark_list=face_landmarks,
                        connections=mp.solutions.face_mesh.FACEMESH_TESSELATION,
                        landmark_drawing_spec=None,
                        connection_drawing_spec=style.get_default_face_mesh_tesselation_style(),
                    )
            else:
                status, events = machine.update(ear=None, mar=None)

            overlay_lines = [
                f"Status: {status}",
                f"Blinks: {machine.blink_count}",
                f"Yawns: {machine.yawn_count}",
                f"EAR: {ear:.3f}" if ear is not None else "EAR: --",
                f"MAR: {mar:.3f}" if mar is not None else "MAR: --",
            ]
            for line_index, line in enumerate(overlay_lines):
                cv2.putText(
                    frame,
                    line,
                    (20, 35 + line_index * 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.75,
                    (0, 255, 0) if status == "Awake" else (0, 0, 255),
                    2,
                    cv2.LINE_AA,
                )

            if events:
                timestamp = frame_index / fps
                for event_type in events:
                    row = {
                        "frame": frame_index,
                        "time_sec": round(timestamp, 3),
                        "event_type": event_type,
                        "ear": round(ear or 0.0, 4),
                        "mar": round(mar or 0.0, 4),
                        "status": status,
                    }
                    event_rows.append(row)

                    if save_screenshots:
                        screenshot_count += 1
                        screenshot_path = screenshots_dir / f"{video_name}_{event_type}_{screenshot_count:03d}.png"
                        cv2.imwrite(str(screenshot_path), frame)

            if display and not headless:
                cv2.imshow("Drowsiness Detector", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break

    finally:
        cap.release()
        if display and not headless:
            cv2.destroyAllWindows()

    log_path = logs_dir / f"{video_name}.csv"
    _write_csv(log_path, event_rows)
    return DetectionResult(frames_processed=frame_index, event_rows=event_rows)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Webcam/video drowsiness detector based on EAR and MAR.")
    parser.add_argument("source", nargs="?", default="0", help="Webcam index or video path.")
    parser.add_argument("--ear-threshold", type=float, default=0.21)
    parser.add_argument("--mar-threshold", type=float, default=0.60)
    parser.add_argument("--consec-frames", type=int, default=3)
    parser.add_argument("--logs-dir", type=Path, default=Path("logs"))
    parser.add_argument("--screenshots-dir", type=Path, default=Path("screenshots"))
    parser.add_argument("--save-screenshots", action="store_true")
    parser.add_argument("--display", action="store_true", help="Show the annotated frame window.")
    parser.add_argument("--headless", action="store_true", help="Disable any OpenCV window calls.")
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()
    source = _parse_source(args.source)
    run_detector(
        source,
        ear_threshold=args.ear_threshold,
        mar_threshold=args.mar_threshold,
        consec_frames=args.consec_frames,
        display=args.display,
        headless=args.headless or not args.display,
        save_screenshots=args.save_screenshots,
        logs_dir=args.logs_dir,
        screenshots_dir=args.screenshots_dir,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
