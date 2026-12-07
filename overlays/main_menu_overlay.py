from typing import Callable

from py3d.core.input import Input

from gui.label import Label

from overlays.gui_overlay import GUIOverlay
class MainMenuOverlay(GUIOverlay):
    def __init__(
        self,
        screen_width,
        screen_height,
        on_play: Callable[[], None] | None = None,
        on_manual: Callable[[], None] | None = None,
        on_quit: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(screen_width, screen_height)

        self._on_play = on_play
        self._on_manual = on_manual
        self._on_quit = on_quit

        button_width = min(260, screen_width - 40)
        button_height = 56
        button_x = (screen_width - button_width) // 2
        center_y = screen_height // 2

        self.game_title_label = self.add_centered_label(
            text="Rubik's Cube Simulator",
            center_x=self.screen_width/2,
            center_y=self.screen_height - 150,
            color=(150, 75, 0), 
            font_size=36, 
            font_name="ka1"
        )

        self.add_button(
            x=button_x,
            y=center_y + 42,
            width=button_width,
            height=button_height,
            callback=self.play,
            text="Play",
        )
        self.add_button(
            x=button_x,
            y=center_y-30,
            width=button_width,
            height=button_height,
            callback=self.see_manual,
            text="See Manual",
        )
        self.add_button(
            x=button_x,
            y=center_y - 102,
            width=button_width,
            height=button_height,
            callback=self.quit_game,
            text="Quit",
        )

    def play(self) -> None:
        if self._on_play:
            self._on_play()

    def see_manual(self) -> None:
        if self._on_manual:
            self._on_manual()

    def quit_game(self) -> None:
        if self._on_quit:
            self._on_quit()

    def handle_input(self, input: Input) -> bool:
        if input.is_mouse_down(Input.LEFT_CLICK_MOUSE) and self.is_visible:
            return self.handle_buttons(input)

        return False