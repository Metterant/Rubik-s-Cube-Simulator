from overlays.gui_overlay import GUIOverlay

from typing import Callable

from py3d.core.input import Input
from py3d.core_ext.mesh import Mesh
from py3d.geometry.rectangle import RectangleGeometry
from py3d.material.surface import SurfaceMaterial

class MainMenuOverlay(GUIOverlay):
    def __init__(
        self,
        screen_width,
        screen_height,
        on_play: Callable[[], None] | None = None,
        on_quit: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(screen_width, screen_height)

        self._on_play = on_play
        self._on_quit = on_quit

    def play(self):
        if self._on_play:
            self._on_play()

    def quit_game(self):
        if self._on_quit:
            self._on_quit()