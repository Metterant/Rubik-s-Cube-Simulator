from gui_overlay import GUIOverlay

from gui.label import Label
from gui.button import Button
from gui.dropdown_menu import DropdownMenu

class SimulatorOverlay(GUIOverlay):
    def __init__(self, screen_width, screen_height) -> None:
        super().__init__(screen_width, screen_height)
        
        self.solving_label = Label(20, self.screen_height - 64, "Solving...", 24)
        self.scrambling_label = Label(20, self.screen_height - 64, "Scrambling...", 24)
        self.timer_label = Label(20, self.screen_height - 36, "Time: ", 24)
        self.scene.add(self.solving_label)
        self.scene.add(self.scrambling_label)
        self.scene.add(self.timer_label)
        
        self.dropdown_menu = DropdownMenu()
        
        self.dropdown_button = self.add_button(
            self.screen_width - 30 - 10,
            self.screen_height - 30 - 10,
            width = 30,
            height = 30,
            text="v",
            text_offset=(9, 0)
        )
        
        self.speed_label = Label(pos_x=self.screen_width - 424, pos_y=screen_height - 100, text="Turn Speedup: ", font_size=24)

        self.quarter_speed_button = self.add_button(x=self.screen_width - 284, y=screen_height - 100, width=64, height=28, text="x0.25", font_size=24, text_offset=(10, 0), add_to_scene=False)
        self.half_speed_button = self.add_button(x=self.screen_width - 214, y=screen_height - 100, width=64, height=28, text="x0.50", font_size=24, text_offset=(10, 0), add_to_scene=False)
        self.normal_speed_button = self.add_button(x=self.screen_width - 144, y=screen_height - 100, width=64, height=28, text="x1.00", font_size=24, text_offset=(10, 0), add_to_scene=False)
        self.double_speed_button = self.add_button(x=self.screen_width - 74, y=screen_height - 100, width=64, height=28, text="x2.00", font_size=24, text_offset=(10, 0), add_to_scene=False)
        self.serialize_button = self.add_button(x=self.screen_width - 110, y=screen_height - 144, width=100, height=32, text="Serialize", add_to_scene=False)
        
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