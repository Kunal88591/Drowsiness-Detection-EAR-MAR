from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass
class VideoExpectation:
    clip_name: str
    video_file: str
    expected_blinks: int | None
    expected_yawns: int | None
    notes: str = ""


def _parse_optional_int(value: str | None) -> int | None:
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    return int(value)


def load_manifest(manifest_path: Path) -> list[VideoExpectation]:
    expectations: list[VideoExpectation] = []
    with manifest_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            expectations.append(
                VideoExpectation(
                    clip_name=row.get("clip_name", "").strip(),
                    video_file=row.get("video_file", "").strip(),
                    expected_blinks=_parse_optional_int(row.get("expected_blinks")),
                    expected_yawns=_parse_optional_int(row.get("expected_yawns")),
                    notes=row.get("notes", "").strip(),
                )
            )
    return expectations


def load_events(log_path: Path) -> list[dict[str, str]]:
    if not log_path.exists():
        return []
    with log_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader)


def count_detected(events: list[dict[str, str]], event_type: str) -> int:
    return sum(1 for row in events if row.get("event_type") == event_type)


def _safe_precision_recall(expected: int, detected: int) -> tuple[float, float, int]:
    true_positive = min(expected, detected)
    precision = true_positive / detected if detected else 0.0
    recall = true_positive / expected if expected else 0.0
    return precision, recall, true_positive


def _summarize_video(clip_name: str, expected: int | None, detected: int, event_label: str) -> str:
    if expected is None:
        return f"no expected {event_label} count recorded yet"
    delta = detected - expected
    if delta == 0:
        return f"matched expected {event_label} count"
    if delta > 0:
        return f"detected {delta} extra {event_label}{'s' if delta != 1 else ''}, likely threshold sensitivity or duplicate triggering"
    missed = abs(delta)
    return f"missed {missed} {event_label}{'s' if missed != 1 else ''}, likely due to pose, lighting, or partial occlusion"


def evaluate(manifest_path: Path, logs_dir: Path) -> dict[str, object]:
    expectations = load_manifest(manifest_path)
    report: dict[str, object] = {"per_video": [], "totals": {"blinks": {}, "yawns": {}}}

    total_expected = {"blink": 0, "yawn": 0}
    total_detected = {"blink": 0, "yawn": 0}
    total_true_positive = {"blink": 0, "yawn": 0}

    for expectation in expectations:
        log_path = logs_dir / f"{Path(expectation.video_file).stem}.csv"
        events = load_events(log_path)
        detected_blinks = count_detected(events, "blink")
        detected_yawns = count_detected(events, "yawn")

        row_summary = {"clip_name": expectation.clip_name, "video_file": expectation.video_file}

        for event_label, expected_value, detected_value in (
            ("blink", expectation.expected_blinks, detected_blinks),
            ("yawn", expectation.expected_yawns, detected_yawns),
        ):
            if expected_value is None:
                row_summary[f"expected_{event_label}s"] = None
                row_summary[f"detected_{event_label}s"] = detected_value
                continue

            precision, recall, true_positive = _safe_precision_recall(expected_value, detected_value)
            total_expected[event_label] += expected_value
            total_detected[event_label] += detected_value
            total_true_positive[event_label] += true_positive
            row_summary[f"expected_{event_label}s"] = expected_value
            row_summary[f"detected_{event_label}s"] = detected_value
            row_summary[f"precision_{event_label}s"] = round(precision, 3)
            row_summary[f"recall_{event_label}s"] = round(recall, 3)

        row_summary["summary"] = "; ".join(
            [
                _summarize_video(expectation.clip_name, expectation.expected_blinks, detected_blinks, "blink"),
                _summarize_video(expectation.clip_name, expectation.expected_yawns, detected_yawns, "yawn"),
            ]
        )
        report["per_video"].append(row_summary)

    for event_label in ("blink", "yawn"):
        expected = total_expected[event_label]
        detected = total_detected[event_label]
        true_positive = total_true_positive[event_label]
        precision = true_positive / detected if detected else 0.0
        recall = true_positive / expected if expected else 0.0
        report["totals"][f"{event_label}s"] = {
            "expected": expected,
            "detected": detected,
            "true_positive": true_positive,
            "precision": round(precision, 3),
            "recall": round(recall, 3),
        }

    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Evaluate detected event counts against the manifest.")
    parser.add_argument("--manifest", type=Path, default=Path("videos/test_video_list.csv"))
    parser.add_argument("--logs-dir", type=Path, default=Path("logs"))
    return parser


def main() -> int:
    args = build_parser().parse_args()
    report = evaluate(args.manifest, args.logs_dir)
    totals = report["totals"]
    print("Precision/recall summary")
    for event_label in ("blinks", "yawns"):
        metrics = totals[event_label]
        print(
            f"{event_label.title()}: expected={metrics['expected']} detected={metrics['detected']} "
            f"precision={metrics['precision']} recall={metrics['recall']}"
        )
    print()
    print("Per-video error summary")
    for row in report["per_video"]:
        print(f"- {row['clip_name']}: {row['summary']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
