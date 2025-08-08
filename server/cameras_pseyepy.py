from pseyepy import Camera, cam_count, Stream
from cameras_interface import CamerasInterface

class PsyepyCameras(CamerasInterface):
    def __init__(self, target_fps):
        self.cameras = Camera(fps=target_fps, resolution=Camera.RES_SMALL, colour=True, gain=1, exposure=50)
        self.num_cams = cam_count()

    def read(self, squeeze=False):
        return self.cameras.read(squeeze=squeeze)

    def end(self):
        self.cameras.end()

    @property
    def exposure(self):
        return self.cameras.exposure

    @exposure.setter
    def exposure(self, value):
        self.cameras.exposure = value
    
    @property
    def gain(self):
        return self.cameras.gain

    @gain.setter
    def gain(self, value):
        self.cameras.gain = value
    
