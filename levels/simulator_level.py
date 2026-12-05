import os
import OpenGL.GL as GL
from collections import deque
from functools import partial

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
    
    def __init__(self, screen_width, screen_height, input: Input, name="simulator") -> None:
        super().__init__(screen_width, screen_height, input, name)
    
    def start(self):
        super().start()
        
        # UI scene
        self.gui = SimulatorOverlay(self.screen_width, self.screen_height)
        self.gui.add_button(x=10, y=10, width=120, height=32, callback=self._scramble, text="Scramble")
        self.gui.add_button(x=10, y=50, width=120, height=32, callback=self._solve, text="Solve")
        
        self.gui.add_button(x=self.screen_width - 130, y=10, width=120, height=32, callback=self._undo, text="Undo")
        
        self.gui.quarter_speed_button.callback = partial(self._set_turn_speed, 0.25)
        self.gui.half_speed_button.callback = partial(self._set_turn_speed, 0.5)
        self.gui.normal_speed_button.callback = partial(self._set_turn_speed, 1.0)
        self.gui.double_speed_button.callback = partial(self._set_turn_speed, 2.0)
        self.gui.serialize_button.callback = self._serialize
        
    def update(self, delta):
        super().update(delta)
        
        self._handle_gui_labels()
        self.gui.time_label.set_text(f"Time: {self._format_mm_ss_ms(self.time_elapsed)}")
        
    def _handle_gui_labels(self):
        if self.gui.scrambling_label:
            self.gui.scrambling_label.set_visible(self.is_scrambling)
        if self.gui.solving_label:
            self.gui.solving_label.set_visible(self.is_solving)
