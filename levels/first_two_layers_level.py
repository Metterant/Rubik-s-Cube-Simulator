from py3d.core.input import Input

from .puzzle_level import PuzzleLevel

class FirstTwoLayersLevel(PuzzleLevel):
    """
    The Level of First Two Layers
    """
    
    def __init__(self, screen_width, screen_height, input: Input, name="f2l") -> None:
        super().__init__(screen_width, screen_height, input, name)