from py3d.core.input import Input
from py3d.core_ext.renderer import Renderer

from overlays.replay_overlay import ReplayOverlay

from rubik.rubiks_cube import RubiksCube

from .level import Level

class ReplayLevel(Level):
    """
    The Level of White Cross
    """
    
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, init_state: RubiksCube, move_list, name_of_replayed_level="unknown", name="replay") -> None:
        super().__init__(screen_width, screen_height, input, renderer, name)
        
        self.init_state = init_state
        self.move_list = move_list
        self.name_of_replayed_level = name_of_replayed_level
        
        self.curr_index = -1
        
    def start(self):
        super().start()
        
        self.main_gui = ReplayOverlay(self.screen_width, self.screen_height)
        self.main_gui.next_button.callback = self._on_next
        self.main_gui.previous_button.callback = self._on_previous

    def update(self, delta):
        super().update(delta)
        
        self.main_gui.move_label.set_text(f"Move: {self.curr_index + 1}/{len(self.move_list)}")
        
    def _create_rubiks_cube(self):
        old_name = self.name
        self.name = self.name_of_replayed_level

        self.rubiks_cube = self.init_state
        super()._create_rubiks_cube()
        self._sync_cubies()
        
        self.name = old_name
    
    def _check_keyboard_input(self):
        if self.input.is_key_down("left"):
            self._on_previous()
        elif self.input.is_key_down("right"):
            self._on_next()
    
    def _on_next(self):
        if self.curr_index + 1 >= len(self.move_list):
            return
            
        self.curr_index += 1
        move = self.move_list[self.curr_index]
        
        self._feed_moves([move], False, False, False)
    
    def _on_previous(self):
        if self.curr_index < 0:
            return
        
        move = self._translate_undo_move_of(self.move_list[self.curr_index])
        self.curr_index -= 1
        
        self._feed_moves([move], False, False, False)