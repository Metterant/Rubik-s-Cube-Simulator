from py3d.core.input import Input
from py3d.core_ext.renderer import Renderer

from overlays.level_overlay import LevelOverlay
from utils.score_util import ScoreUtil

from rubik.rubiks_cube import RubiksCube

from .level import Level

class PuzzleLevel(Level):
    """
    The Level of White Cross
    """
    
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, name="default") -> None:
        super().__init__(screen_width, screen_height, input, renderer, name)
        
    def start(self):
        super().start()
        
        self.timer_lock = True
        self.turn_stack_max_size = 100_000
        
        # Start Scrambling
        self.turn_speed = 1.5
        self._scramble()
        self._feed_moves(moves=["z2"], clear=False)
        self.rubiks_scrambled_state = RubiksCube()

        for move, _ in self.turn_queue:
            self.rubiks_scrambled_state.consume_move(move)

        # UI scene
        self.main_gui = LevelOverlay(self.screen_width, self.screen_height, self._see_manual) # type: ignore
        self.main_gui.f2l_time_label.set_visible(False)
        self.main_gui.oll_time_label.set_visible(False)
        self.main_gui.pll_time_label.set_visible(False)
        
        # Booleans
        self.is_white_cross_solved = False
        self.is_f2l_solved = False
        self.is_oll_solved = False
        self.is_pll_solved = False
        
        # Times
        self.white_cross_time = 0
        self.f2l_time = 0
        self.oll_time = 0
        self.pll_time = 0
        
        # Debugs
        # self.can_complete = False
        
    def update(self, delta):
        super().update(delta)
                
        if self.is_locked:
            return
        
        self.turn_speed = 1.5
        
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
            # Clear the turn stack inserted by the scramble and insert the first turn from the user
            self.turn_stack.clear()
            self.turn_stack.append(self.curr_turn)
            
            self.inspection_countdown = 0
            self.timer_lock = False
        if not self.timer_lock:
            self.main_gui.time_label.set_text(f"Time: {self._format_mm_ss_ms(self.time_elapsed)}")
            
        # Booleans
        if not self.is_white_cross_solved and self.check_is_solved("white_cross"):
            self.is_white_cross_solved = True
            
            self.main_gui.f2l_time_label.set_visible(True)
            self.main_gui.white_cross_time_label.set_color((0, 255, 0))

        elif not self.is_f2l_solved and self.check_is_solved("f2l"):
            self.is_f2l_solved = True

            self.main_gui.oll_time_label.set_visible(True)
            self.main_gui.f2l_time_label.set_color((0, 255, 0))
            
        elif not self.is_oll_solved and self.check_is_solved("oll"):
            self.is_oll_solved = True
            
            self.main_gui.pll_time_label.set_visible(True)
            self.main_gui.oll_time_label.set_color((0, 255, 0))
            
        if not self.is_pll_solved and self.check_is_solved("pll"):
            self.is_pll_solved = True
            
            self.main_gui.pll_time_label.set_color((0, 255, 0))
        
        if self.timer_lock or self.is_level_completed: return
        
        # Times
        if not self.is_white_cross_solved:
            self.white_cross_time += delta
            self.main_gui.white_cross_time_label.set_text(f"White Cross: {self.white_cross_time:.2f}s")
        elif not self.is_f2l_solved:
            self.f2l_time += delta
            self.main_gui.f2l_time_label.set_text(f"F2L: {self.f2l_time:.2f}s")
        elif not self.is_oll_solved:
            self.oll_time += delta
            self.main_gui.oll_time_label.set_text(f"OLL: {self.oll_time:.2f}s")
        elif not self.is_pll_solved:
            self.pll_time += delta
            self.main_gui.pll_time_label.set_text(f"PLL: {self.pll_time:.2f}s")

    def _save_score(self):
        # Data validation before saving        
        if self.final_score > 0 and self.name in ("white_cross", "f2l", "oll", "pll, jperm_challenge"):
            if self.name == "white_cross":
                self.total_time = self.white_cross_time
            elif self.name == "f2l":
                self.total_time = self.white_cross_time + self.f2l_time
            elif self.name == "oll":
                self.total_time = self.white_cross_time + self.f2l_time + self.oll_time
            elif self.name in ("jperm_challenge", "pll"):
                self.total_time = self.white_cross_time + self.f2l_time + self.oll_time + self.pll_time

            ScoreUtil.save_score(self.name, self.final_score, self.total_time)