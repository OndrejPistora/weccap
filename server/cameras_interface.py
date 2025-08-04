from abc import ABC, abstractmethod

class CamerasInterface(ABC):
    @abstractmethod
    def read(self, squeeze=False):
        """Return frames and timestamps"""
        pass

    @abstractmethod
    def end(self):
        """Clean up camera resources"""
        pass

    @property
    @abstractmethod
    def exposure(self):
        pass

    @property
    @abstractmethod
    def gain(self):
        pass
