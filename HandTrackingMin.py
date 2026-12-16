"""Hand tracking and distance measurement for the volume controller."""
from math import hypot

import cv2
import mediapipe as mp
import numpy as np


def measure(points, width, height):
    def pixel(index):
        p = points[index]
        return round(p.x * width), round(p.y * height)

    def distance(a, b):
        return hypot(a[0] - b[0], a[1] - b[1])

    thumb, index = pixel(4), pixel(8)
    palm = distance(pixel(0), pixel(9))  # Wrist to middle finger base
    if palm < height * 0.08:
        return None
    ratio = distance(thumb, index) / palm
    percent = float(np.interp(ratio, [0.15, 1.45], [0, 100]))
    return thumb, index, percent


def track(frame, hands):
    result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    if not result.multi_hand_landmarks:
        return None
    hand = result.multi_hand_landmarks[0]
    height, width = frame.shape[:2]
    reading = measure(hand.landmark, width, height)
    if reading is None:
        return None

    mp.solutions.drawing_utils.draw_landmarks(
        frame, hand, mp.solutions.hands.HAND_CONNECTIONS,
        mp.solutions.drawing_utils.DrawingSpec((255, 255, 255), 1, 2),
        mp.solutions.drawing_utils.DrawingSpec((205, 166, 94), 2),
    )
    thumb, index, percent = reading
    color = (145, 245, 63)
    cv2.line(frame, thumb, index, color, 3, cv2.LINE_AA)
    for tip in (thumb, index):
        cv2.circle(frame, tip, 9, color, -1, cv2.LINE_AA)
        cv2.circle(frame, tip, 4, (30, 20, 14), -1, cv2.LINE_AA)
    return percent
