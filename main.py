"""Webcam gesture control for the Windows default playback device."""
import argparse
from contextlib import closing

import cv2
import mediapipe as mp

from HandTrackingMin import track

TITLE = "Gesture Volume"
MINT = (145, 245, 63)
WHITE = (247, 245, 240)


class Controller:
    def __init__(self):
        self.level = None
        self.endpoint = None
        self.sent = None

    def toggle(self):
        if self.endpoint is None:
            from pycaw.pycaw import AudioUtilities
            self.endpoint = AudioUtilities.GetSpeakers().EndpointVolume
        else:
            self.endpoint = None
        self.sent = None

    def update(self, value):
        if value is None:
            self.level = self.sent = None
            return
        # Smooth the meter and suppress small changes to Windows volume.
        self.level = value if self.level is None else self.level * 0.75 + value * 0.25
        target = round(self.level)
        if self.endpoint is not None and (
            self.sent is None or abs(target - self.sent) >= 2 or
            (target in (0, 100) and target != self.sent)
        ):
            self.endpoint.SetMasterVolumeLevelScalar(target / 100, None)
            self.sent = target


def hud(frame, control):
    h, w = frame.shape[:2]
    live = control.endpoint is not None
    color = MINT if live else (255, 202, 95)
    level = control.sent if live else control.level
    panel = frame.copy()
    cv2.rectangle(panel, (12, 12), (w - 12, 90), (31, 21, 13), -1)
    cv2.rectangle(panel, (12, h - 46), (w - 12, h - 12), (31, 21, 13), -1)
    cv2.addWeighted(panel, 0.86, frame, 0.14, 0, frame)

    def label(text, x, y, size, ink=WHITE, weight=1):
        cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX,
                    size, ink, weight, cv2.LINE_AA)

    label("LIVE" if live else "PREVIEW", 26, 44, 0.62, color, 2)
    if level is None:
        label("Show one hand, palm facing camera", 150, 44, 0.55)
    else:
        label("VOLUME", 150, 44, 0.55)
        label(f"{level:.0f}%", w - 106, 47, 0.85, WHITE, 2)
    for i in range(40):
        x = 26 + i * (w - 52) // 40
        end = 26 + (i + 1) * (w - 52) // 40 - 3
        filled = i < round((level or 0) * 0.4)
        cv2.rectangle(frame, (x, 62), (end, 75), color if filled else (84, 72, 61), -1)
    action = "Pause control" if live else "Control Windows volume"
    label(f"SPACE  {action}       Q  Quit", 26, h - 23, 0.52)


def run(camera):
    control = Controller()
    cap = cv2.VideoCapture(camera)
    try:
        if not cap.isOpened():
            raise SystemExit("Camera unavailable. Check camera permissions or try --camera 1.")
        with closing(mp.solutions.hands.Hands(
            max_num_hands=1, model_complexity=0,
            min_detection_confidence=0.7, min_tracking_confidence=0.6,
        )) as hands:
            while True:
                ok, frame = cap.read()
                if not ok:
                    raise SystemExit("Camera stopped providing frames.")
                frame = cv2.flip(frame, 1)
                h, w = frame.shape[:2]
                if w < 640:
                    frame = cv2.resize(frame, (640, round(h * 640 / w)))
                value = track(frame, hands)
                try:
                    control.update(value)
                except Exception as error:
                    print(f"Audio write failed. Returning to preview. {error}")
                    control.toggle()
                hud(frame, control)
                cv2.imshow(TITLE, frame)
                key = cv2.waitKey(1) & 255
                if key in (27, ord("q"), ord("Q")) or cv2.getWindowProperty(
                    TITLE, cv2.WND_PROP_VISIBLE
                ) < 1:
                    break
                if key == 32:
                    try:
                        control.toggle()
                    except Exception as error:
                        print(f"Cannot access Windows audio. Staying in preview. {error}")
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", type=int, default=0, help="Camera index (default 0)")
    run(parser.parse_args().camera)
