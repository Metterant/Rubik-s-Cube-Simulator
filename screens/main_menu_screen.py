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
from overlays.level_select_overlay import LevelSelectOverlay

from utils.score_util import ScoreUtil

class MainMenuScreen(Screen):
    def __init__(self,
            screen_width, 
            screen_height, 
            input: Input, 
            renderer: Renderer, 
            on_quit=None,
            on_selects=dict(),
            name="main_menu_screen", 
        ) -> None:
        
        super().__init__(screen_width, screen_height, input, renderer, name)
        self._on_quit = on_quit
        self._on_selects = on_selects
    
    def start(self):
        super().start()

        self.main_menu_overlay = MainMenuOverlay(
            screen_width=self.screen_width,
            screen_height=self.screen_height,
            on_play=self._on_play,
            on_manual=self._open_manual,
            on_quit=self._on_quit,
        )
        
        self.level_select_overlay = LevelSelectOverlay(
            self.screen_width,
            self.screen_height,
            self._on_selects
        )
        self.level_select_overlay.is_visible = False
        
        self.use_postprocessor = False

    def update(self, delta):
        super().update(delta)
        
        if self.level_select_overlay.is_visible:
            self.manual_overlay.is_visible = False
            self.level_select_overlay.handle_input(self.input)
        else:
            self.main_menu_overlay.handle_input(self.input)

    def render(self):
        super().render()
        
        self.renderer.render(
            self.main_menu_overlay.scene,
            self.main_menu_overlay.camera,
            clear_color=False,
            clear_depth=True,
        )
        
        if self.manual_overlay.is_visible:
            self.renderer.render(
                scene=self.manual_overlay.scene,
                camera=self.manual_overlay.camera,
                clear_color=False,
                clear_depth=True
            ) 
    
        
        if self.level_select_overlay.is_visible:
            self.renderer.render(
                self.level_select_overlay.scene,
                self.level_select_overlay.camera,
                clear_color=False,
                clear_depth=True,
            )

    def _on_play(self):
        self.level_select_overlay.is_visible = True
    
    def _open_manual(self):
        self.manual_overlay.is_visible = True