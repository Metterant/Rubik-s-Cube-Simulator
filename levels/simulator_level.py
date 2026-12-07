import os
import OpenGL.GL as GL
from functools import partial
from py3d.core_ext.renderer import Renderer

from py3d.core.input import Input

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from overlays.simulator_overlay import SimulatorOverlay

from rubik.rubiks_cube import RubiksCube
from rubik.cubie_data import CubieData

from .level import Level

class SimulatorLevel(Level):
    """
    The Level of Simulator
    """
    
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, name="simulator") -> None:
        super().__init__(screen_width, screen_height, input, renderer, name)
    
    def start(self):
        super().start()
        
        # UI scene
        self.main_gui = SimulatorOverlay(self.screen_width, self.screen_height, self._see_manual)
        self.main_gui.add_button(x=10, y=10, width=120, height=32, callback=self._scramble, text="Scramble")
        self.main_gui.add_button(x=10, y=50, width=120, height=32, callback=self._solve, text="Solve")
        
        self.main_gui.add_button(x=self.screen_width - 130, y=10, width=120, height=32, callback=self._undo, text="Undo")
        
        self.main_gui.quarter_speed_button.callback = partial(self._set_turn_speed, 0.25)
        self.main_gui.half_speed_button.callback = partial(self._set_turn_speed, 0.5)
        self.main_gui.normal_speed_button.callback = partial(self._set_turn_speed, 1.0)
        self.main_gui.double_speed_button.callback = partial(self._set_turn_speed, 2.0)
        self.main_gui.serialize_button.callback = self._serialize
        
    def update(self, delta):
        super().update(delta)
        
        self._handle_gui_labels()
        self.main_gui.time_label.set_text(f"Time: {self._format_mm_ss_ms(self.time_elapsed)}")
        
    def _handle_gui_labels(self):
        if self.main_gui.scrambling_label:
            self.main_gui.scrambling_label.set_visible(self.is_scrambling)
        if self.main_gui.solving_label:
            self.main_gui.solving_label.set_visible(self.is_solving)
