import json
import OpenGL.GL as GL
from collections import deque
from pathlib import Path
import webbrowser

from py3d.core_ext.object3d import Object3D
from py3d.core_ext.scene import Scene
from py3d.core_ext.camera import Camera
from py3d.core.input import Input
from py3d.core_ext.renderer import Renderer

from screens.screen import Screen
from overlays.main_menu_overlay import MainMenuOverlay

from utils.score_util import ScoreUtil

class MainMenuScreen(Screen):
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, name="main_menu_screen", on_play=None, on_quit=None) -> None:
        super().__init__(screen_width, screen_height, input, renderer, name)
        self._on_play = on_play
        self._on_quit = on_quit
    
    def start(self):
        super().start()

        self.main_menu_overlay = MainMenuOverlay(
            self.screen_width,
            self.screen_height,
            on_play=self._on_play,
            on_manual=self._open_manual,
            on_quit=self._on_quit,
        )

    def update(self, delta):
        super().update(delta)
        self.main_menu_overlay.handle_input(self.input)

    def render(self):
        super().render()
        self.renderer.render(
            self.main_menu_overlay.scene,
            self.main_menu_overlay.camera,
            clear_color=False,
            clear_depth=True,
        )

    def _open_manual(self) -> None:
        readme_path = Path(__file__).resolve().parent.parent / "README.md"
        webbrowser.open(readme_path.as_uri())
