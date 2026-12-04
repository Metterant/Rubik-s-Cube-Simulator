from gui_overlay import GUIOverlay

from gui.label import Label

class LevelOverlay(GUIOverlay):
    def __init__(self, screen_width, screen_height) -> None:
        super().__init__(screen_width, screen_height)
        
        self.time_label = Label(20, self.screen_height - 36, "Time: 00:00:000", 30)
        self.inspection_label = Label(20, self.screen_height - 70, "Inspection Time: 0.00", 30)

        self.scene.add(self.time_label)
        self.scene.add(self.inspection_label)
