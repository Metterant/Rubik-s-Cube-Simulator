from pathlib import Path

from py3d.core.input import Input
from py3d.core_ext.mesh import Mesh
from py3d.core_ext.texture import Texture
from py3d.geometry.rectangle import RectangleGeometry
from py3d.material.material import Material
from py3d.material.texture import TextureMaterial

from overlays.gui_overlay import GUIOverlay

class ManualOverlay(GUIOverlay):
    def __init__(
        self,
        screen_width,
        screen_height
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

        image_scale = 0.75
        image_width = int(1700 * image_scale)
        image_height = int(751 * image_scale)
        image_root = Path(__file__).resolve().parents[1] / "textures" / "images"

        texture = Texture(str(image_root / "manual.png"))
        image = Mesh(
            RectangleGeometry(image_width, image_height, alignment=(0, 0)),
            TextureMaterial(texture),
        )
        image.translate(self.screen_width//2 - image_width//2, self.screen_height//2 - image_height//2 + 30, 0, False)
        self.scene.add(image)

        button_width = min(260, screen_width - 40)
        button_height = 56
        button_x = (screen_width - button_width) // 2

        self.title_label = self.add_centered_label(text="Manual", center_x=self.screen_width//2, center_y = self.screen_height - 42, font_size=32, color=(0xF7, 0xC1, 0xBB), font_name="ka1")

        self.add_button(
            x=button_x,
            y=20,
            width=button_width,
            height=button_height,
            callback=self.on_back,
            text="Back",
        )

        self.is_visible = False

    def resume(self) -> None:
        self.is_visible = False

    def on_back(self) -> None:
        self.is_visible = False

    def handle_input(self, input: Input) -> bool:
        if input.is_key_down("escape"):
            self.is_visible = not self.is_visible
            return True
        
        if input.is_mouse_down(Input.LEFT_CLICK_MOUSE) and self.is_visible:
            return self.handle_buttons(input)
        
        return False