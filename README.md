# Hand Gesture Volume Control

Use your webcam to adjust how loudly your Windows speakers or headphones play. Bring your thumb and index finger closer together to turn the sound down. Spread them apart to turn it up.

**Start in Preview.** The blue meter shows the volume your gesture would set. Windows keeps its current sound level until you press **Space** to switch to **Live**.

[Run the app](#run-the-app) · [Try the gestures](#try-the-gestures) · [Screenshots](#screenshots) · [How it works](#how-it-works) · [Troubleshooting](#troubleshooting)

## Run the app

You need a Windows computer, a webcam, speakers or headphones, and 64-bit Python 3.12 with the Python launcher. The first setup needs an internet connection to download the packages in [requirements.txt](requirements.txt).

### Double-click to start

1. If you downloaded a ZIP, right-click it and choose **Extract All**. Open the extracted folder.
2. Double-click **Start.cmd**. The launcher creates a local Python environment in `.venv` if needed and installs the required packages.
3. Wait for the **Gesture Volume** camera window. Allow camera access if Windows asks.

### Run from PowerShell or the PyCharm terminal

Open a terminal in the folder containing `main.py`. If you already used the launcher, you only need the last command.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

To use PyCharm's **Run** button, select `.venv\Scripts\python.exe` as the project interpreter. Right-click [main.py](main.py) and choose **Run 'main'**. The file `HandTrackingMin.py` contains helper functions that the main program calls.

## Try the gestures

1. **Find your hand.** Hold one palm toward the camera in good light. Keep your wrist and fingertips in view. Two green circles should appear on your thumb and index fingertip.
2. **Practice in Preview.** Slowly open and close the gap between the circles. Watch the blue bar grow and shrink. The green line measures the gap in both modes.
3. **Start low.** Bring the fingertips together and wait for a low percentage. Click the camera window and press **Space** once. The label changes to **LIVE** and the meter turns green. The first valid reading immediately sets the Windows volume.
4. **Listen.** Play a song or video at a comfortable level. Slowly widen the gap to make it louder, then close the gap to make it quieter. This changes the default Windows output for all apps using that device.
5. **Pause or finish.** Press **Space** again to return to Preview. Press **Q** or **Esc** to exit. Windows keeps the last volume setting. The app leaves the mute switch unchanged.

| Action | What happens in Live mode |
| --- | --- |
| Bring the two fingertips together | Volume falls toward 0%. |
| Spread them apart | Volume rises toward 100%. |
| Move your hand out of view | Volume stays at its last setting. |
| Bring your hand back | Control resumes immediately. Start with a small gap. |

## Screenshots

All three screenshots show **Preview**. The percentages illustrate how the gesture changes the meter while the Windows sound level stays unchanged. Your readings may vary with hand position and camera angle.

### 3% · Fingertips nearly touching

The green line is short and only one blue segment is filled.

![Preview showing a nearly closed pinch and a 3% reading](screenshots/preview-03.png)

### 47% · Fingers partway apart

The longer gap fills almost half the meter.

![Preview showing a wider thumb and index finger gap and a 47% reading](screenshots/preview-47.png)

### 100% · Fingers spread wide

The bar reaches its maximum. You can practice this gesture in Preview without raising the sound.

![Preview showing widely separated fingertips and a full meter at 100%](screenshots/preview-100.png)

## How it works

1. **Capture the image.** OpenCV reads and mirrors each webcam frame. It converts the color order from BGR to RGB before passing the frame to MediaPipe Hands.
2. **Locate the fingertips.** MediaPipe tracks 21 points on one hand. The program converts their relative coordinates to pixel positions. Point 4 is the thumb tip and point 8 is the index fingertip.
3. **Measure the gap.** For two points at `(x1, y1)` and `(x2, y2)`, Python calculates the straight-line distance with `math.hypot(x2 - x1, y2 - y1)`.
4. **Account for camera distance.** The program divides the gap by the distance from the wrist (0) to the base of the middle finger (9). This reduces the effect of moving closer to the camera.
5. **Convert to a percentage.** NumPy maps a ratio of 0.15 to 0%, 0.80 to 50%, and 1.45 to 100%. Readings outside the range stay at the nearest limit.
6. **Update the display and sound.** The app combines 75% of the previous smoothed reading with 25% of the new reading to reduce jitter. In Live mode, PyCAW sends the level to Windows Core Audio. The meter shows the last level sent. Changes smaller than two percentage points are skipped unless the target reaches 0% or 100%.

To adjust the gesture range, edit the two values in `np.interp` inside `measure()` in [HandTrackingMin.py](HandTrackingMin.py). Lower the upper value if a comfortable stretch never fills the meter. Keep the lower value below the upper one. Restart the app and check the result in Preview.

## Testing

Run the automated checks from the project folder after setup.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

The four tests in [test_gestures.py](test_gestures.py) cover distance mapping, hand scale, smoothing, drawing the meter, and simulated audio changes when tracking starts or stops. They use synthetic hand coordinates and a mock audio device.

For a hardware check, watch the Windows volume slider while changing the gap. It should stay still in Preview and follow your gesture in Live mode. Press **Space** to pause and confirm that moving your fingers no longer changes it.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| Windows cannot find `py` | Install Python 3.12 with the Windows Python launcher. Reopen the terminal and run `py -3.12 --version`. |
| Camera unavailable or wrong camera | Close other camera apps. Allow desktop apps to access the camera in Windows Settings. Try `.\Start.cmd --camera 1` in PowerShell to select a second camera. |
| The meter disappears or jumps | Face your palm toward the lens, improve lighting, and move closer while keeping the whole hand visible. |
| The bar moves but the sound stays the same | Click the camera window and press **Space**. Check for the green **LIVE** label, then check the Windows output device, mute switch, and media player's own volume. |
| Sound output changed during use | Return to Preview, select the desired Windows playback device, then enable Live again. Check the terminal for audio errors. |
| PyCharm runs and immediately exits | Select `main.py` as the run target and use the project interpreter under `.venv`. |
| Missing module or MediaPipe `solutions` error | Repeat the PowerShell installation commands using the versions in `requirements.txt`. |

## Sharing the project

Keep the `screenshots/` folder beside `README.md` so the images display on GitHub. Include the Python files, `Start.cmd`, `requirements.txt`, and `.gitignore`. Leave out `.venv`, `.idea`, and `__pycache__`.

The app processes webcam frames locally and does not save footage. The three screenshots included here show a face and desktop details. Review them before publishing the repository.

## Reference

[Gesture Volume Control | OpenCV Python | Computer Vision](https://www.youtube.com/watch?v=9iEPzbG-xLE) by Murtaza's Workshop.
