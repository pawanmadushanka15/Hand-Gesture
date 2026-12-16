# Gesture Volume Control

Control the default Windows playback volume by changing the gap between your thumb and index finger. OpenCV mirrors the live webcam feed and displays a segmented meter. Frames are processed locally and never recorded by this program.

## Run on Windows

Use 64-bit Python 3.12 with the Python launcher, a webcam and an audio output device. Extract the ZIP first if needed. Double-click **Start.cmd**. The launcher creates a project environment and installs dependencies on first use. Allow a few minutes and an internet connection for setup.

Alternatively, run these commands in PowerShell from the project folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

In PyCharm select `.venv\Scripts\python.exe` as the project interpreter and run `main.py`.

## Controls

1. Face your palm toward the camera. Keep the wrist and fingertips visible. The blue preview shows the proposed volume without changing audio.
2. Pinch your thumb and index finger together to start low. With the camera window focused, press **Space** to enable live control. The meter turns green. The first valid reading sets the volume immediately.
3. Spread the fingers to increase volume and pinch to decrease it. Removing your hand stops updates and leaves the last volume in place. Tracking resumes when your hand returns.
4. Press **Space** to pause or **Q** or **Esc** to exit. The volume stays at its last setting. The program does not change mute status.

## How it works

- `HandTrackingMin.py` converts OpenCV BGR frames to RGB for MediaPipe Hands. It converts normalized landmarks to pixels and computes the Euclidean distance between thumb tip 4 and index tip 8 with `math.hypot`.
- Dividing by the distance from wrist 0 to middle finger base 9 reduces sensitivity to camera distance. NumPy interpolates ratios from 0.15 to 1.45 into 0 to 100 percent, clamping values outside that range. Adjust these two limits in `measure` to suit your reach.
- `main.py` smooths readings, draws the meter and sends changes to Windows Core Audio through PyCAW. Live mode displays the last commanded percentage. Small changes under two percentage points are ignored except at the endpoints.

## Checks and troubleshooting

Run `.\.venv\Scripts\python.exe -m unittest -v` for tests with simulated landmarks and audio.

- If the camera is unavailable, close other camera apps, allow desktop camera access in Windows Settings or try `.\Start.cmd --camera 1`.
- If tracking drops, improve lighting and move your hand closer. Keep the palm facing forward.
- If audio fails, check the default Windows output and the console message. Toggle control off and on to reconnect after switching devices.
- If MediaPipe lacks `solutions`, use the project environment with the versions in `requirements.txt`.

Inspired by [Gesture Volume Control by Murtaza's Workshop](https://www.youtube.com/watch?v=9iEPzbG-xLE).
