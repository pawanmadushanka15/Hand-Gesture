import unittest
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np

from HandTrackingMin import measure
from main import Controller, hud


def landmarks(gap, palm=100):
    points = [SimpleNamespace(x=0.25, y=0.5) for _ in range(21)]
    points[9].y += palm / 480
    points[8].x += gap / 640
    return points


class GestureTests(unittest.TestCase):
    def test_distance_mapping(self):
        for gap, expected in [(0, 0), (80, 50), (170, 100)]:
            self.assertAlmostEqual(measure(landmarks(gap), 640, 480)[2], expected)

    def test_scale(self):
        self.assertAlmostEqual(measure(landmarks(40, 50), 640, 480)[2], 50)
        self.assertIsNone(measure(landmarks(10, 10), 640, 480))

    def test_preview_and_hud(self):
        c = Controller()
        c.update(20)
        c.update(60)
        self.assertEqual(c.level, 30)
        self.assertIsNone(c.endpoint)
        frame = np.zeros((480, 640, 3), np.uint8)
        hud(frame, c)
        self.assertTrue(frame.any())

    def test_audio_and_lost_hand(self):
        c = Controller()
        audio = c.endpoint = Mock()
        c.update(50)
        c.update(51)
        c.update(None)
        audio.SetMasterVolumeLevelScalar.assert_called_once_with(0.5, None)
        self.assertIsNone(c.level)
        c.update(0)
        audio.SetMasterVolumeLevelScalar.assert_called_with(0, None)
        c.toggle()
        c.update(100)
        self.assertEqual(audio.SetMasterVolumeLevelScalar.call_count, 2)
