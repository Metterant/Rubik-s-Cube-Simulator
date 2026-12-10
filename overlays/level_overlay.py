from overlays.gui_overlay import GUIOverlay

from gui.label import Label

class LevelOverlay(GUIOverlay):
    def __init__(self, screen_width, screen_height, on_see_manual) -> None:
        super().__init__(screen_width, screen_height)
        
        self._on_see_manual = on_see_manual
        
        self.time_label = Label(20, self.screen_height - 50, "Time: 00:00:000", 30, color=(0xF7, 0xC1, 0xBB))
        self.inspection_label = Label(20, self.screen_height - 90, "Inspection Timer: 15.00", 30, color=(0, 0xFF, 0))

        self.white_cross_time_label = Label(20, self.screen_height - 210, "White Cross: 0.00s", 24, color=(255, 255, 255))
        self.f2l_time_label = Label(20, self.screen_height - 250, "F2L: 0.00s", 24, color=(255, 255, 255))
        self.oll_time_label = Label(20, self.screen_height - 290, "OLL: 0.00s", 24, color=(255, 255, 255))
        self.pll_time_label = Label(20, self.screen_height - 330, "PLL: 0.00s", 24, color=(255, 255, 255))

        self.scene.add(self.time_label)
        self.scene.add(self.inspection_label)
        self.scene.add(self.white_cross_time_label)
        self.scene.add(self.f2l_time_label)
        self.scene.add(self.oll_time_label)
        self.scene.add(self.pll_time_label)
        
        self.see_manual_button = self.add_button(
            self.screen_width - 30 - 10,
            self.screen_height - 30 - 10,
            width = 30,
            height = 30,
            callback=self._see_manual,
            text="?",
        )
        
    def _see_manual(self):
        if self._on_see_manual:
            self._on_see_manual()