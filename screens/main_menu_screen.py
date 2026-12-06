import json
import OpenGL.GL as GL
from collections import deque
from pathlib import Path

from py3d.core_ext.object3d import Object3D
from py3d.core_ext.scene import Scene
from py3d.core_ext.camera import Camera
from py3d.core.input import Input
from py3d.core_ext.renderer import Renderer

from screens.screen import Screen

from utils.score_util import ScoreUtil

class MainMenuScreen(Screen):
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, name="main_menu_screen") -> None:
        super().__init__(screen_width, screen_height, input, renderer, name)
    
    def start(self):
        super().start()
        
        # Callbacks

    def update(self, delta):
        super().update(delta)
