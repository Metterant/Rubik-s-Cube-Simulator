from py3d.core.input import Input
from py3d.core_ext.renderer import Renderer

from overlays.level_overlay import LevelOverlay

from .level import Level

class PuzzleLevel(Level):
    """
    The Level of White Cross
    """
    
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, name="default") -> None:
        super().__init__(screen_width, screen_height, input, renderer, name)
        
    def start(self):
        super().start()
        
        # UI scene
        self.main_gui = LevelOverlay(self.screen_width, self.screen_height, self._see_manual) # type: ignore
        
        self.timer_lock = True
        
        # Start Scrambling
        self.turn_speed = 3.0
        self._scramble()
        self._feed_moves(moves=["z2"], clear=False)
        
        # Debugs
        # self.can_complete = False
        
    def update(self, delta):
        super().update(delta)
        
        if self.is_locked:
            return
        
        self.turn_speed = 3.0
        
        if self.inspection_countdown > 0:
            self.inspection_countdown -= delta
            
            if self.inspection_countdown > 10:
                self.main_gui.inspection_label.color = (0, 255, 0)
            elif self.inspection_countdown > 5:
                self.main_gui.inspection_label.color = (255, 255, 0)
            else:
                self.main_gui.inspection_label.color = (0x8B, 0x00, 0x00) #8B0000
                
            self.main_gui.inspection_label.set_text(f"Inspection Timer: {self.inspection_countdown:.2f}")
        
        if self.inspection_countdown <= 0:
            self.main_gui.inspection_label.set_visible(False)
            self.timer_lock = False
        elif self.timer_lock and self.has_turned:
            self.inspection_countdown = 0
            self.timer_lock = False
        if not self.timer_lock:
            self.main_gui.time_label.set_text(f"Time: {self._format_mm_ss_ms(self.time_elapsed)}")
