# Drowsiness Detection EAR/MAR Summary Report

This repository packages a desktop webcam/video proof of concept for drowsiness-related event detection using MediaPipe Face Mesh, OpenCV, and simple EAR/MAR rules. The detector computes eye aspect ratio for blink-style eye closure, mouth aspect ratio for yawn-style mouth opening, overlays the current status and counters on the frame, and writes an event CSV per video so clips can be reviewed and scored later. The code is intentionally scoped to a demo workflow rather than a safety-critical system.

The current defaults are `ear_threshold=0.21`, `mar_threshold=0.60`, and `consec_frames=3`. Those values were kept conservative so the detector needs a short sustained signal before counting an event, which reduces one-frame noise while still responding to deliberate blink and yawn motion. The state machine is debounced; a blink or yawn is only counted when the threshold condition persists for the configured consecutive frame window and then clears.

Environment verification on this machine completed successfully in a fresh Python virtual environment with `mediapipe==0.10.14`, `opencv-python==4.10.0.84`, `numpy==1.26.4`, and `pytest==8.3.2`. The core tests in `src/test_drowsiness_core.py` passed 8/8.

The repository is prepared to score clips once the 15 recordings are added and the manifest is filled with ground-truth counts. The evaluator prints count-based precision and recall plus a short plain-English error summary for each clip. At this snapshot there are no empirical clip metrics to report yet because the workspace does not include recorded test videos or their annotated counts.

Representative outputs will be saved in `screenshots/` when `--save-screenshots` is enabled. Good submission candidates should show a clearly annotated frame where the status is `Drowsy` and the event occurred on a visible blink or yawn frame rather than a blurred transition frame. Example filenames will follow the pattern `clip_03_yawn_001.png` and `clip_04_blink_002.png`.

Known limitations that should be called out in the final submission are side-angle head pose, dim lighting, glasses reflections, partial face occlusion, and low-quality webcams. Those conditions can reduce landmark stability and cause missed or delayed counts, especially when the face is not frontal or the mouth/eyes are only partially visible. The detector is also tuned for short desktop clips rather than long-form continuous monitoring.

For submission, this markdown can be exported to PDF if the internship requires a PDF attachment instead of a plain markdown report.
