from py3d.core.input import Input

from .puzzle_level import PuzzleLevel

class PermutationLastLayerLevel(PuzzleLevel):
    """
    The Level of First Two Layers
    """
    
    def __init__(self, screen_width, screen_height, input: Input, name="pll") -> None:
        super().__init__(screen_width, screen_height, input, name)