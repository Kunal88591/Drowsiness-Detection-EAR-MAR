# Drowsiness-Detection-EAR-MAR

This project is a small desktop app that watches a webcam or a video clip and tries to tell when a person blinks or yawns.

Think of it like this:

- Eyes closed for a short time = blink
- Mouth open for a short time = yawn
- If the app sees that pattern, it marks the frame as `Drowsy`
- If not, it stays `Awake`

It is built as a proof of concept for a computer vision internship demo. It is not a car safety system.

## What This Project Does

- Reads a webcam feed or a video file.
- Finds face landmarks using MediaPipe Face Mesh.
- Measures eye shape with EAR and mouth shape with MAR.
- Uses a small debounce rule so one noisy frame does not create a false alert.
- Shows the status on the screen.
- Counts blinks and yawns.
- Saves a CSV log for each video.
- Can save screenshots when a blink or yawn is detected.

## Super Simple Flow

```mermaid
flowchart LR
	A[Webcam or Video Clip] --> B[OpenCV Reads Frames]
	B --> C[MediaPipe Finds Face Landmarks]
	C --> D[EAR for Eyes]
	C --> E[MAR for Mouth]
	D --> F[Simple State Machine]
	E --> F
	F --> G[Awake or Drowsy]
	F --> H[Blink / Yawn Counters]
	F --> I[CSV Log]
	F --> J[Screenshots]
```

## Architecture

```mermaid
flowchart TB
	subgraph Input
		A1[Webcam]
		A2[Saved Video Clip]
	end

	subgraph Processing
		B1[OpenCV frame reader]
		B2[MediaPipe Face Mesh]
		B3[EAR calculator]
		B4[MAR calculator]
		B5[Debounced state machine]
	end

	subgraph Output
		C1[On-screen overlay]
		C2[Blink counter]
		C3[Yawn counter]
		C4[logs/*.csv]
		C5[screenshots/*.png]
	end

	A1 --> B1
	A2 --> B1
	B1 --> B2
	B2 --> B3
	B2 --> B4
	B3 --> B5
	B4 --> B5
	B5 --> C1
	B5 --> C2
	B5 --> C3
	B5 --> C4
	B5 --> C5
```

## How It Works

The app does not guess from the whole face at once. It looks at small landmark points around the eyes and mouth.

- EAR means eye aspect ratio. It becomes smaller when the eye closes.
- MAR means mouth aspect ratio. It becomes larger when the mouth opens wide.
- If EAR stays below the threshold for a few frames, the app counts a blink.
- If MAR stays above the threshold for a few frames, the app counts a yawn.

That short wait is important. It helps avoid false counts from one shaky frame.

## Main Parts Of The Code

```mermaid
flowchart TB
	A[src/drowsiness_core.py] --> B[EAR and MAR math]
	A --> C[Debounced blink/yawn state machine]
	D[src/run_drowsiness_detector.py] --> E[Reads webcam or video]
	D --> F[Draws overlay]
	D --> G[Saves CSV logs and screenshots]
	H[eval/evaluate.py] --> I[Compares expected vs detected counts]
	H --> J[Prints precision, recall, and error notes]
```

## Project Files

- `src/drowsiness_core.py` - EAR/MAR math and the blink/yawn logic.
- `src/run_drowsiness_detector.py` - runs the detector on webcam or video.
- `src/test_drowsiness_core.py` - unit tests for the core logic.
- `eval/evaluate.py` - compares detected counts with expected counts.
- `videos/test_video_list.csv` - list of test clips and expected counts.
- `docs/summary_report.md` - short report for submission.
- `docs/clip_recording_plan.md` - simple shot list for recording test clips.

## Setup

Tested on Linux with Python 3.12.

```bash
python3 -m venv venv
. venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Important note: `mediapipe==0.10.14` is pinned on purpose. This version still works well with the Face Mesh API used by this project.

## Run The Tests

```bash
. venv/bin/activate
python -m pytest src/test_drowsiness_core.py -q
```

## Run The Detector

### Webcam

```bash
. venv/bin/activate
python src/run_drowsiness_detector.py 0 --display --save-screenshots
```

### Video File

```bash
. venv/bin/activate
python src/run_drowsiness_detector.py videos/clip_01.mp4 --headless --save-screenshots
```

### Helpful Flags

```bash
python src/run_drowsiness_detector.py --help
```

What the app saves:

- CSV logs in `logs/`
- Screenshots in `screenshots/`
- On-screen status if display mode is on

## Test Video Plan

Record 15 short clips and save them as:

- `videos/clip_01.mp4`
- `videos/clip_02.mp4`
- `videos/clip_03.mp4`
- and so on up to `videos/clip_15.mp4`

Follow the clip list in `docs/clip_recording_plan.md`.

After recording, fill the true blink and yawn counts into `videos/test_video_list.csv`.

## Evaluate Results

```bash
. venv/bin/activate
python eval/evaluate.py --manifest videos/test_video_list.csv --logs-dir logs
```

This prints:

- total blink precision and recall
- total yawn precision and recall
- a short plain-English summary for each video

## Example Output Flow

```mermaid
sequenceDiagram
	participant U as User
	participant A as App
	participant M as MediaPipe
	participant L as Logger

	U->>A: Start webcam or video
	A->>M: Send frame
	M-->>A: Face landmarks
	A->>A: Compute EAR and MAR
	A->>A: Update blink/yawn state
	A->>L: Write CSV row if event happens
	A-->>U: Show Awake/Drowsy overlay
```

## Known Limitations

This is a demo, so it has limits.

- Side-angle face views can reduce accuracy.
- Dim lighting can make landmarks unstable.
- Glasses glare can hide eye landmarks.
- Poor webcams can miss small face details.
- If the face is partly out of frame, the result can be wrong.

## Why This Is Useful

This project is good for an internship demo because it shows:

- computer vision basics
- landmark detection
- simple real-time decision logic
- logging and evaluation
- clean project structure

## One-Line Summary

The app looks at eyes and mouth landmarks, decides whether the person is awake or drowsy, counts blinks and yawns, and saves the result for later checking.