from gui_overlay import GUIOverlay

from gui.label import Label

class LevelOverlay(GUIOverlay):
    def __init__(self, screen_width, screen_height) -> None:
        super().__init__(screen_width, screen_height)
        
        self.timer_label = Label(20, self.screen_height - 36, "Time: ", 24)

        self.scene.add(self.timer_label)
