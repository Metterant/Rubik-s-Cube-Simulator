from overlays.gui_overlay import GUIOverlay

from pathlib import Path
from typing import Callable

from py3d.core.input import Input
from py3d.core_ext.mesh import Mesh
from py3d.core_ext.texture import Texture
from py3d.geometry.rectangle import RectangleGeometry
from py3d.material.material import Material
from py3d.material.surface import SurfaceMaterial
from py3d.material.texture import TextureMaterial

from gui.label import Label
from utils.score_util import ScoreUtil

class LevelSelectOverlay(GUIOverlay):
    def __init__(
        self,
        screen_width,
        screen_height,
        on_select: Callable[[str], None] | None = None,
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

        self._on_select = on_select
        
        backdrop = Mesh(
            RectangleGeometry(screen_width, screen_height, alignment=(0, 0)),
            SurfaceMaterial(use_vertex_colors=False),
        )
        
        backdrop.material.uniform_dict["baseColor"].data = [0.35, 0.35, 0.35]
        backdrop.translate(0, 0, -1, False)
        self.scene.add(backdrop)

        # (title, level_key, image_name)
        self.levels = [
            ("Permutation of the Last Layer", "pll", "pll_image.png"),
            ("Simulator", "simulator", "pll_image.png"),
            ("Free Play", "simulator", "pll_image.png"),
            ("White Cross", "white_cross", "white_cross_image.png"),
            ("First Two Layers", "f2l", "f2l_image.png"),
            ("Orientation of the Last Layer", "oll", "oll_image.png"),
        ]

        image_width = int(min(240, (screen_width - 80) / 3, (screen_height - 180) / 2 / 0.8))
        image_height = int(image_width * 0.8)
        button_height = 48
        button_gap = 42
        row_height = image_height + button_gap + button_height
        row_gap = 24
        back_button_height = 44
        back_button_y = 12
        reserved_bottom = back_button_y + back_button_height + 16
        available_height = screen_height - reserved_bottom
        bottom_margin = reserved_bottom + (available_height - (row_height * 2 + row_gap)) / 2
        column_gap = (screen_width - image_width * 3) / 4
        image_root = Path(__file__).resolve().parents[1] / "textures" / "images"

        self.images: list[Mesh] = []
        self.level_names: list[Label] = []
        self.score_labels: list[Label] = []
        self.rank_labels: list[Label] = []

        for index, (title, level_key, image_name) in enumerate(self.levels):
            row = index // 3
            column = index % 3
            x = column_gap + column * (image_width + column_gap)
            image_y = bottom_margin + button_height + button_gap
            if row == 1:
                image_y += row_height + row_gap

            texture = Texture(str(image_root / image_name))
            image = Mesh(
                RectangleGeometry(image_width, image_height, alignment=(0, 0)),
                TextureMaterial(texture),
            )
            image.translate(x, image_y, 0, False)
            self.scene.add(image)
            self.images.append(image)

            title_label = self._add_centered_label(
                title,
                x + image_width / 2,
                image_y + image_height - 30,
                font_size=18,
                color=(0, 0, 0),
            )
            self.level_names.append(title_label)

            self._add_score_and_rank(level_key, x, image_y, image_width)
            
            self.add_button(
                x=x,
                y=image_y - button_gap - button_height,
                width=image_width,
                height=button_height,
                callback=lambda key=level_key: self._select_level(key),
                text="Load",
                font_size=20,
            )

        self.add_button(
            x=(screen_width - 160) / 2,
            y=back_button_y,
            width=160,
            height=back_button_height,
            callback=self._go_back,
            text="Back",
            font_size=20,
        )
        
    def _add_score_and_rank(self, level, x, image_y, image_width):
        if level not in ("white_cross", "f2l", "oll", "pll"):
            return
        
        score = ScoreUtil.ensure_scores_file().get(level, {"score": 0, "rank": "NA"}).get("score", 0)
        rank = ScoreUtil.get_tier_from_score(score) or "NA"
        
        text_color = (255, 255, 255)
        
        if rank == "S":
            text_color = (255, 93, 93)
        if rank == "A":
            text_color = (255, 154, 61)
        if rank == "B":
            text_color = (255, 210, 61)
        if rank == "C":
            text_color = (95, 214, 107)
        if rank == "D":
            text_color = (67, 197, 224)
        
        labels_y = image_y - 24
        score_label = Label(text=f"Score: {score}", font_size=15, color=text_color)
        
        score_label.translate(x + 8, labels_y, 0.1, False)

        self.scene.add(score_label)
        self.score_labels.append(score_label)

        rank_label = Label(text=f"Rank: {rank}", font_size=15, color=text_color)
        rank_surface = rank_label.texture.surface
        rank_width = rank_surface.get_width() / 2 if rank_surface else 0
        
        rank_label.translate(x + image_width - rank_width - 8, labels_y, 0.1, False)
        
        self.scene.add(rank_label)
        self.rank_labels.append(rank_label)

    def _add_centered_label(self, text, center_x, y, font_size, color):
        label = Label(text=text, font_size=font_size, color=color)
        label_surface = label.texture.surface
        label_width = label_surface.get_width() / 2 if label_surface else 0
        label.translate(center_x - label_width / 2, y, 0.1, False)
        self.scene.add(label)
        return label

    def _select_level(self, level_key: str) -> None:
        if self._on_select:
            self._on_select(level_key)

    def _go_back(self) -> None:
        self.is_visible = False

    def handle_input(self, input: Input) -> bool:
        if input.is_mouse_down(Input.LEFT_CLICK_MOUSE) and self.is_visible:
            return self.handle_buttons(input)

        return False