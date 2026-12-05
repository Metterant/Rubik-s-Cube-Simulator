from py3d.core.input import Input
from py3d.core_ext.camera import Camera
from py3d.core_ext.scene import Scene

from overlays.gui_overlay import GUIOverlay

class Screen:
    def __init__(self, screen_width, screen_height, input: Input, name="default_screen") -> None:
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.input = input
        self.gui = GUIOverlay(screen_width, screen_height)
        self.name = name
    
    def start(self):
        self.scene = Scene()
        self.camera = Camera(aspect_ratio=self.screen_width/self.screen_height) # type: ignore
        self.camera.set_position([0, 0, 9])
        self.scene.add(self.camera)

    def update(self, delta):
        pass