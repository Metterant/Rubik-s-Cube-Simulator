from typing import Callable

from gui.label import Label
from gui.button import Button
from gui.dropdown_menu import DropdownMenu

from overlays.gui_overlay import GUIOverlay

class ReplayOverlay(GUIOverlay):
    def __init__(self, screen_width, screen_height) -> None:
        super().__init__(screen_width, screen_height)

        self.title_label = self.add_centered_label("Showing replay", center_x=screen_width//2, center_y=screen_height-50)
        self.move_label = self.add_centered_label("Move: 0/0", center_x=screen_width//2, center_y=50)
        
        self.next_button = self.add_button(x=10, y=50, width=200, height=32, text="Next Move")
        self.previous_button = self.add_button(x=10, y=10, width=200, height=32, text="Previous Move")
    