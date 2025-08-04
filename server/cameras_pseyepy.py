from pseyepy import Camera, cam_count, Stream
from cameras_interface import CamerasInterface

class PsyepyCameras(CamerasInterface):
    def __init__(self, target_fps):
        self.cameras = Camera(fps=target_fps, resolution=Camera.RES_SMxALL, colour=True, gain=1, exposure=50)
        self.num_cameras = cam_count()

    def read(self, squeeze=False):
        return self.cam.read(squeeze=squeeze)

    def end(self):
        self.cam.end()

    @property
    def gain(self):
        return self.cam.gain
    
    @property
    def exposure(self):
        return self.cam.exposure
    
