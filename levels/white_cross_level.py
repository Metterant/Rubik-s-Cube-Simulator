from py3d.core.input import Input
from py3d.core_ext.renderer import Renderer

from .puzzle_level import PuzzleLevel

class WhiteCrossLevel(PuzzleLevel):
    """
    The Level of First Two Layers
    """
    
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, name="white_cross") -> None:
        super().__init__(screen_width, screen_height, input, renderer, name)