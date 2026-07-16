# 2-3 Minute Demo Shot List

Target length: about 150 seconds total.

1. 0:00-0:20. Open the repository in VS Code, show the project files, and say: "This is a desktop proof of concept for blink and yawn detection using MediaPipe Face Mesh and EAR/MAR thresholds. It is not a safety-critical in-car system." Then open `src/run_drowsiness_detector.py`.

2. 0:20-0:45. Run one normal clip, for example `clip_01.mp4`, with the detector in headless or windowed mode. Say: "The app reads the video, tracks face landmarks, overlays status and counters, and logs every detected event to CSV."

3. 0:45-1:10. Show a clip with a deliberate blink, such as `clip_04.mp4`. Narrate: "When EAR stays below threshold for the configured debounce window and the eyes reopen, the blink counter increments." Point out the on-screen counter change.

4. 1:10-1:35. Show a clip with a deliberate yawn, such as `clip_03.mp4` or `clip_10.mp4`. Narrate: "The yawn path works the same way with MAR. Once the mouth stays open long enough, the yawn counter increments and a screenshot can be saved for evidence."

5. 1:35-1:55. Open `logs/` and `screenshots/` to show the CSV event log and one or two saved screenshots. Say: "These are the artifacts I can include in the submission: per-video event logs, saved frames, and a short evaluation report."

6. 1:55-2:20. Open `eval/evaluate.py` and the manifest file. Say: "The final step is filling the manifest with the true blink and yawn counts, then running the evaluation script to compute precision and recall plus a plain-English error summary per clip."

7. 2:20-2:30. End on the README limitations section. Say: "The known limitations are lighting, glasses, head angle, and camera quality, which I validated while testing clips."

Recording notes: keep the camera framing stable, use one clean desktop capture, and avoid cutting between clips unless the app output is clearly visible. If you want a single-take feel, narrate steadily and pause briefly only when the counter changes.
