from overlays.gui_overlay import GUIOverlay

from typing import Callable

from py3d.core.input import Input
from py3d.core_ext.mesh import Mesh
from py3d.geometry.rectangle import RectangleGeometry
from py3d.material.material import Material
from py3d.material.surface import SurfaceMaterial

class EscapeOverlay(GUIOverlay):
    def __init__(
        self,
        screen_width,
        screen_height,
        on_restart: Callable[[], None] | None = None,
        on_back_to_menu: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(screen_width, screen_height)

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

        panel_width = min(440, screen_width - 32)
        panel_height = min(260, screen_height - 32)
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

        button_width = min(260, screen_width - 40)
        button_height = 56
        button_x = (screen_width - button_width) // 2
        center_y = screen_height // 2

        self.add_button(
            x=button_x,
            y=center_y + 44,
            width=button_width,
            height=button_height,
            callback=self.resume,
            text="Resume",
        )
        self.add_button(
            x=button_x,
            y=center_y - 28,
            width=button_width,
            height=button_height,
            callback=self.start_again,
            text="Restart",
        )
        self.add_button(
            x=button_x,
            y=center_y - 100,
            width=button_width,
            height=button_height,
            callback=self.back_to_main_menu,
            text="Back to Main Menu",
        )

        self._on_start_again = on_restart
        self._on_back_to_menu = on_back_to_menu
        self.is_visible = False

    def resume(self) -> None:
        self.is_visible = False

    def start_again(self) -> None:
        self.is_visible = False
        if self._on_start_again is not None:
            self._on_start_again()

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