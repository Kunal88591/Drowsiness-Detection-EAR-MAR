# Clip Recording Plan

Record short clips with a stable camera, one face in frame, and clear lighting whenever possible. Target each clip at roughly 8-12 seconds.

1. `clip_01.mp4` - 8 seconds. Neutral baseline with normal blinking only. Condition: good lighting, frontal face.
2. `clip_02.mp4` - 8 seconds. Normal blinking plus a small head shift left and right. Condition: keep eyes visible.
3. `clip_03.mp4` - 10 seconds. One deliberate yawn in the middle of the clip. Condition: frontal face.
4. `clip_04.mp4` - 10 seconds. Two deliberate blinks separated by a few seconds. Condition: keep the rest of the face still.
5. `clip_05.mp4` - 10 seconds. One deliberate yawn with a slight side angle near the end. Condition: test mild pose change.
6. `clip_06.mp4` - 8 seconds. Normal blinking under dimmer lighting. Condition: reduce light but keep the face visible.
7. `clip_07.mp4` - 8 seconds. Normal blinking while wearing glasses, if available. Condition: frontal face, avoid strong glare.
8. `clip_08.mp4` - 8 seconds. Side-angle head turn and return to center. Condition: test landmark stability under pose change.
9. `clip_09.mp4` - 10 seconds. Three fast blinks in succession. Condition: frontal face, steady lighting.
10. `clip_10.mp4` - 10 seconds. One longer yawn. Condition: keep the mouth fully visible while yawning.
11. `clip_11.mp4` - 8 seconds. Normal blinking under brighter light. Condition: baseline comparison clip.
12. `clip_12.mp4` - 8 seconds. Head turn away and recovery to front. Condition: no yawn or blink on purpose.
13. `clip_13.mp4` - 10 seconds. Glasses plus dimmer light, if possible. Condition: intentionally harder detection case.
14. `clip_14.mp4` - 8 seconds. Long neutral baseline with very little motion. Condition: use this as a control clip.
15. `clip_15.mp4` - 12 seconds. Mixed blink and yawn sample, with one yawn and one blink near the end. Condition: final stress-test clip.

After recording, watch each clip back and fill the expected blink and yawn counts into `videos/test_video_list.csv`.
