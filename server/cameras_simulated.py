from cameras_interface import CamerasInterface
import numpy as np
import cv2 as cv


class SimulatedCameras(CamerasInterface):
    def __init__(self, target_fps, num_cams=2, frame_size=(320, 240), num_dots=3):
        self._num_cams = num_cams
        print(f"SimulatedCameras: num_cams initialized = {self._num_cams}")
        self.frame_size = frame_size
        self.num_dots = num_dots
        self.t = 0

    def read(self, squeeze=False):
        width, height = self.frame_size
        frames = []
        for cam in range(self.num_cams):
            frame = np.zeros((height, width, 3), dtype=np.uint8)  # RGB format
            sim_dots = True
            if sim_dots:
                for dot in range(self.num_dots):
                    x = int(width // 2 + 50 * np.sin(self.t + cam + dot))
                    y = int(height // 2 + 50 * np.cos(self.t + cam + dot))
                    cv.circle(frame, (x, y), 4, (0, 255, 0), -1)  # green dot
            frames.append(frame)
        self.t += 0.1
        timestamps = np.array([self.t * 1000] * self.num_cams, dtype=np.float64)  # milliseconds
        return frames, timestamps

    def end(self):
        pass

    @property
    def exposure(self):
        return 50

    @property
    def gain(self):
        return 1
    
    @property
    def num_cams(self):
        print(f"SimulatedCameras: num_cams property accessed = {self._num_cams}")
        return self._num_cams