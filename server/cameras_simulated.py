from cameras_interface import CamerasInterface
import numpy as np
import cv2 as cv
import time


class SimulatedCameras(CamerasInterface):
    def __init__(self, target_fps, num_cams=2, frame_size=(320, 240)):
        self._num_cams = num_cams
        print(f"SimulatedCameras: num_cams initialized = {self._num_cams}")
        self.frame_size = frame_size
        self.num_dots = 1
        self.t = 0
        self.fps = target_fps
        self.frame_interval = 1.0 / self.fps
        self.last_time = time.time()

    def read(self, squeeze=False):
        # generate frames
        width, height = self.frame_size
        frames = []
        for cam in range(self.num_cams):
            frame = np.zeros((height, width, 3), dtype=np.uint8)  # RGB format
            sim_dots = True
            if sim_dots:
                for dot in range(self.num_dots):
                    x = int(width // 2 + 50 * np.sin(self.t/10 + cam + dot))
                    y = int(height // 2 + 50 * np.cos(self.t/10 + cam + dot))
                    cv.circle(frame, (x, y), 4, (0, 255, 0), -1)  # green dot
            frames.append(frame)
        self.t += 0.1
        timestamps = np.array([self.t * 1000] * self.num_cams, dtype=np.float64)  # milliseconds
        # cap FPS
        now = time.time()
        elapsed = now - self.last_time
        sleep_time = self.frame_interval - elapsed
        if sleep_time > 0:
            time.sleep(sleep_time)
        self.last_time = time.time()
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
        return self._num_cams