from cameras_interface import CamerasInterface
import numpy as np
import cv2 as cv


class SimulatedCameras(CamerasInterface):
    def __init__(self, num_cams=2, frame_size=(320, 240), num_dots=3):
        self.num_cams = num_cams
        self.frame_size = frame_size
        self.num_dots = num_dots
        self.t = 0

    def read(self, squeeze=False):
        frames = []
        for cam in range(self.num_cams):
            frame = np.zeros((*self.frame_size, 3), dtype=np.uint8)
            for dot in range(self.num_dots):
                x = int(160 + 50 * np.sin(self.t + cam + dot))
                y = int(120 + 50 * np.cos(self.t + cam + dot))
                cv.circle(frame, (x, y), 4, (0, 255, 0), -1)
            frames.append(frame)
        self.t += 0.1
        timestamps = np.array([self.t * 1000] * self.num_cams)
        return frames, timestamps

    def end(self):
        pass

    @property
    def exposure(self):
        return 50

    @property
    def gain(self):
        return 1