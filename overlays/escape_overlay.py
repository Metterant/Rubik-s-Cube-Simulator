from gui_overlay import GUIOverlay

from typing import Callable

from py3d.core.input import Input

class EscapeOverlay(GUIOverlay):
    def __init__(
        self,
        screen_width,
        screen_height,
        on_back_to_menu: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(screen_width, screen_height)

        button_width = 260
        button_height = 56
        button_x = (screen_width - button_width) // 2
        center_y = screen_height // 2

        self.add_button(
            x=button_x,
            y=center_y + 12,
            width=button_width,
            height=button_height,
            callback=self.resume,
            text="Resume",
        )
        self.add_button(
            x=button_x,
            y=center_y - button_height - 12,
            width=button_width,
            height=button_height,
            callback=self.back_to_main_menu,
            text="Back to Main Menu",
        )

        self._on_back_to_menu = on_back_to_menu
        self.is_visible = False

    def resume(self) -> None:
        self.is_visible = False

    def back_to_main_menu(self) -> None:
        self.is_visible = False
        if self._on_back_to_menu is not None:
            self._on_back_to_menu()

    def handle_input(self, input: Input) -> bool:
        if input.is_key_down("escape"):
            self.is_visible = not self.is_visible
            return True
        
        if input.is_mouse_down(Input.LEFT_CLICK_MOUSE) and self.is_visible:
            return self.handle_buttons(input)
        
        return False