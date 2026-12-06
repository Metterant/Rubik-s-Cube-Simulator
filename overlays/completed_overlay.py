from typing import Callable

from gui.label import Label
from overlays.gui_overlay import GUIOverlay
from py3d.core_ext.mesh import Mesh
from py3d.geometry.rectangle import RectangleGeometry
from py3d.material.material import Material
from py3d.material.surface import SurfaceMaterial


class CompletedOverlay(GUIOverlay):
    def __init__(
        self,
        screen_width: int,
        screen_height: int,
        time: float,
        turns: int,
        score= 0,
        rank="NA",
        is_new_record=False,
        on_restart: Callable[[], None] | None = None,
        on_back_to_menu: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(screen_width, screen_height)
        self._on_restart = on_restart
        self._on_back_to_menu = on_back_to_menu

        backdrop_material = Material(
            vertex_shader_code="""
                uniform mat4 projectionMatrix;
                uniform mat4 viewMatrix;
                uniform mat4 modelMatrix;
                in vec3 vertexPosition;

                void main() {
                    gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(vertexPosition, 1.0);
                }
            """,
            fragment_shader_code="""
                uniform vec4 backgroundColor;
                out vec4 fragColor;

                void main() {
                    fragColor = backgroundColor;
                }
            """,
        )
        backdrop_material.add_uniform("vec4", "backgroundColor", [0.0, 0.0, 0.0, 0.68])
        backdrop_material.locate_uniforms()

        backdrop = Mesh(
            RectangleGeometry(
                width=screen_width,
                height=screen_height,
                alignment=(0, 0),
            ),
            backdrop_material,
        )
        backdrop.set_position([0, 0, -0.9])
        self.scene.add(backdrop)

        panel_width = min(560, screen_width - 32)
        panel_height = min(440, screen_height - 32)
        panel = Mesh(
            RectangleGeometry(
                width=panel_width,
                height=panel_height,
                alignment=(0.5, 0.5),
            ),
            SurfaceMaterial(
                property_dict={"baseColor": [0x35/255, 0x3A/255, 0x47/255]}, #353A47
                use_vertex_colors=False,
            ),
        )
        panel.set_position([screen_width / 2, screen_height / 2, -0.5])
        self.scene.add(panel)

        center_y = screen_height // 2
        self._add_centered_label("LEVEL COMPLETE", center_y + 127, 36)
        self._add_centered_label(f"TIME: {time:.2f} seconds", center_y + 73, 26)
        self._add_centered_label(f"TURNS: {turns}", center_y + 37, 26)

        score_text = f"SCORE: {int(score)}"
        if is_new_record:
            score_text += " (New Record!)"

        self.score_label = self._add_centered_label(score_text, center_y + 1, 26)
        self.rank_label = self._add_centered_label(f"{rank} RANK", center_y - 35, 26)

        if rank == "S":
            self.rank_label.set_color(color=(255, 93, 93))
        if rank == "A":
            self.rank_label.set_color(color=(255, 154, 61))
        if rank == "B":
            self.rank_label.set_color(color=(255, 210, 61))
        if rank == "C":
            self.rank_label.set_color(color=(95, 214, 107))
        if rank == "D":
            self.rank_label.set_color(color=(67, 197, 224))

        button_width = min(320, screen_width - 40)
        button_x = (screen_width - button_width) // 2
        button_height = 48
        self.add_button(
            x=button_x,
            y=center_y - 103,
            width=button_width,
            height=button_height,
            callback=self.start_again,
            text="Restart",
        )
        self.add_button(
            x=button_x,
            y=center_y - 163,
            width=button_width,
            height=button_height,
            callback=self.back_to_main_menu,
            text="Back to Main Menu",
        )

    def _add_centered_label(self, text: str, y: int, font_size: int):
        label = Label(text=text, font_size=font_size, color=(255, 255, 255))
        label_width = label.texture.surface.get_width() / 2  # type: ignore[union-attr]
        label.translate((self.screen_width - label_width) / 2, y, 0, False)
        self.scene.add(label)

        return label

    def start_again(self) -> None:
        if self._on_restart is not None:
            self._on_restart()

    def back_to_main_menu(self) -> None:
        if self._on_back_to_menu is not None:
            self._on_back_to_menu()
