from py3d.core.input import Input
from py3d.core_ext.renderer import Renderer

from overlays.level_overlay import LevelOverlay

from rubik.rubiks_cube import RubiksCube

from .level import Level

class ReplayLevel(Level):
    """
    The Level of White Cross
    """
    
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, init_state: RubiksCube, move_stack, name="default") -> None:
        super().__init__(screen_width, screen_height, input, renderer, name)
        
        self.init_state = init_state
        self.move_stack = move_stack
        
    def start(self):
        super().start()
        
    def update(self, delta):
        super().update(delta)
        
    def _create_rubiks_cube(self):
        self.rubiks_cube = self.init_state
        
        super()._create_rubiks_cube()
