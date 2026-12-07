from typing import Callable

from gui.label import Label
from gui.button import Button
from gui.dropdown_menu import DropdownMenu

from overlays.gui_overlay import GUIOverlay

class SimulatorOverlay(GUIOverlay):
    def __init__(self, screen_width, screen_height, on_see_manual: Callable) -> None:
        super().__init__(screen_width, screen_height)
        
        self._on_see_manual = on_see_manual
        
        self.solving_label = Label(pos_x=20, pos_y=self.screen_height - 90, text="Solving...", font_size=30)
        self.scrambling_label = Label(pos_x=20, pos_y=self.screen_height - 90, text="Scrambling...", font_size=30)
        self.time_label = Label(pos_x=20, pos_y=self.screen_height - 50, text="Time: ", font_size=30, color=(0xF7, 0xC1, 0xBB))

        self.scene.add(self.solving_label)
        self.scene.add(self.scrambling_label)
        self.scene.add(self.time_label)
        
        self.scramble_button = self.add_button(x=10, y=10, width=120, height=32, text="Scramble")
        self.solve_button = self.add_button(x=10, y=50, width=120, height=32, text="Solve")
        self.undo_button = self.add_button(x=self.screen_width - 130, y=10, width=120, height=32, text="Undo")
        
        self.dropdown_menu = DropdownMenu()
        
        self.dropdown_button = self.add_button(
            self.screen_width - 30 - 10,
            self.screen_height - 30 - 10,
            width = 30,
            height = 30,
            text="v",
        )
        
        # Left of dropdown button
        self.see_manual_button = self.add_button(
            self.screen_width - 30 - 10 - 30 - 10,
            self.screen_height - 30 - 10,
            width = 30,
            height = 30,
            callback=self._see_manual,
            text="?",
        )
        
        self.speed_label = Label(pos_x=self.screen_width - 450, pos_y=screen_height - 100, text="Turn Speedup: ", font_size=24)

        self.quarter_speed_button = self.add_button(x=self.screen_width - 284, y=screen_height - 100, width=64, height=28, text="x0.25", font_size=24, add_to_scene=False)
        self.half_speed_button = self.add_button(x=self.screen_width - 214, y=screen_height - 100, width=64, height=28, text="x0.50", font_size=24, add_to_scene=False)
        self.normal_speed_button = self.add_button(x=self.screen_width - 144, y=screen_height - 100, width=64, height=28, text="x1.00", font_size=24, add_to_scene=False)
        self.double_speed_button = self.add_button(x=self.screen_width - 74, y=screen_height - 100, width=64, height=28, text="x2.00", font_size=24, add_to_scene=False)
        self.serialize_button = self.add_button(x=self.screen_width - 130, y=screen_height - 144, width=120, height=32, text="Serialize", add_to_scene=False)
        
        self.dropdown_menu.button = self.dropdown_button
        self.scene.add(self.dropdown_menu)
        self.buttons.append(self.dropdown_menu.button) # type: ignore
        
        self.dropdown_menu.add(self.speed_label)
        self.dropdown_menu.add(self.quarter_speed_button)
        self.dropdown_menu.add(self.half_speed_button)
        self.dropdown_menu.add(self.normal_speed_button)
        self.dropdown_menu.add(self.double_speed_button)
        self.dropdown_menu.add(self.serialize_button)
        
        self.dropdown_menu.set_visible(False)
    
    def _see_manual(self):
        if self._on_see_manual:
            self._on_see_manual()