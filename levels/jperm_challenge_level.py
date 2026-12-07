from py3d.core.input import Input
from py3d.core_ext.renderer import Renderer

from .puzzle_level import PuzzleLevel

from overlays.jperm_challenge_overlay import JPermChallengeOverlay

class JPermChallengeLevel(PuzzleLevel):
    """
    J Perm only Challenge (Ja and Jb)
    """
    
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, name="jperm_challenge") -> None:
        super().__init__(screen_width, screen_height, input, renderer, name)
    
    def start(self):
        super().start()
        
        self.main_gui =  JPermChallengeOverlay(self.screen_width, self.screen_height, self._see_manual)
        self.main_gui.ja_perm_button.callback = self._ja_perm
        self.main_gui.jb_perm_button.callback = self._jb_perm
        
        self.jperm_locked = False
    
    def update(self, delta):
        super().update(delta)

        if self.jperm_locked and not self.curr_turn and not self.turn_queue:
            self.jperm_locked = False 
    
    def _check_keyboard_input(self):
        self.is_holding_shift = self.input.is_key_pressed("left shift") or self.input.is_key_pressed("right shift")
        self.is_holding_ctrl = self.input.is_key_pressed("left ctrl") or self.input.is_key_pressed("right ctrl")
        
        move = ""
        if self.input.is_key_down("x"):
            move = "x"
        if self.input.is_key_down("y"):
            move = "y"
        if self.input.is_key_down("z"):
            move = "z"
        if self.is_holding_ctrl:
            if self.input.is_key_down("up"):
                move = "x'"
            if self.input.is_key_down("down"):
                move = "x"
            if self.input.is_key_down("right"):
                move = "y"
            if self.input.is_key_down("left"):
                move = "y'"
        
        if move and not self.is_locked:
            if self.is_holding_shift: move += "'"
            self._feed_moves([move], False, False)
            
    #=============================
    # Callbacks
    #=============================
    
    def _ja_perm(self):
        if self.is_locked or self.jperm_locked:
            return
        
        if not self.timer_lock:
            self.timer_lock = False

        self.jperm_locked = True
        
        sequence = ["R'", "U", "L'", "U2", "R", "U'", "R'", "U2", "R", "L"]
        
        self._feed_moves(sequence, True, False)
        
    def _jb_perm(self):
        if self.is_locked:
            return
        
        if not self.timer_lock:
            self.timer_lock = False
        
        self.jperm_locked = True
        
        sequence = ["R", "U", "R'", "F'", "R", "U", "R'", "U'", "R'", "F", "R2", "U'", "R'"]
        
        self._feed_moves(sequence, True, False)