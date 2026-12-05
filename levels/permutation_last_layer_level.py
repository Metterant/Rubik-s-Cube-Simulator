import os

from py3d.core.input import Input

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from overlays.level_overlay import LevelOverlay

from rubik.rubiks_cube import RubiksCube
from rubik.cubie_data import CubieData

from .level import Level

class PermutationLastLayerLevel(Level):
    """
    The Level of Permutation of the Last Layer
    """
    
    def __init__(self, screen_width, screen_height, input: Input, name="oll") -> None:
        super().__init__(screen_width, screen_height, input, name)
        
    def start(self):
        super().start()
        
        # UI scene
        self.gui = LevelOverlay(self.screen_width, self.screen_height)
        
        self.timer_lock = True
        
        # Start Scrambling
        self.turn_speed = 3.0
        self._scramble()
        self._feed_moves(moves=["z2"], clear=False)
        
    def update(self, delta):
        super().update(delta)
        
        if self.is_locked:
            return
        
        self.turn_speed = 1.0
        
        if self.inspection_countdown > 0:
            self.inspection_countdown -= delta
            self.gui.inspection_label.set_text(f"Inspection Time: {self.inspection_countdown:.2f}")
        
        if self.inspection_countdown <= 0:
            self.gui.inspection_label.set_visible(False)
            self.timer_lock = False
        elif self.timer_lock and self.has_turned:
            self.inspection_countdown = 0
            self.timer_lock = False
        if not self.timer_lock:
            self.gui.time_label.set_text(f"Time: {self.format_mm_ss_ms(self.time_elapsed)}")
