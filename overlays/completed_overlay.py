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
        completed_times=dict(),
        on_restart: Callable[[], None] | None = None,
        on_watch_replay: Callable[[], None] | None = None,
        on_back_to_menu: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(screen_width, screen_height)
        self._on_restart = on_restart
        self._on_back_to_menu = on_back_to_menu
        self._on_watch_replay = on_watch_replay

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
        has_completed_times = bool(completed_times)
        table_width = 390
        table_gap = 24
        if has_completed_times:
            layout_width = table_width + table_gap + panel_width
            layout_left = (screen_width - layout_width) // 2
            center_x = layout_left + table_width + table_gap + panel_width // 2
        else:
            layout_left = 0
            center_x = screen_width // 2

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
        panel.set_position([center_x, screen_height / 2, -0.5])
        self.scene.add(panel)

        center_y = screen_height // 2
        color = (255, 255, 255)
        self.add_centered_label(text="LEVEL COMPLETE", center_x=center_x, center_y=(center_y + 127), font_size=36, color=color)
        self.add_centered_label(text=f"TIME: {time:.2f} seconds", center_x=center_x, center_y=(center_y + 73), font_size=26, color=color)
        self.add_centered_label(text=f"TURNS: {turns}", center_x=center_x, center_y=(center_y + 37), font_size=26, color=color)

        score_text = f"SCORE: {int(score)}"
        if is_new_record:
            score_text += " (New Record!)"

        self.score_label = self.add_centered_label(text=score_text, center_x=center_x, center_y=(center_y + 1), font_size=26, color=color)
        self.rank_label = self.add_centered_label(text=f"{rank} RANK", center_x=center_x, center_y=(center_y - 35), font_size=26, color=color)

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
        button_x = center_x - button_width // 2
        button_height = 48
        self.add_button(
            x=button_x,
            y=center_y - 90,
            width=button_width,
            height=button_height,
            callback=self.start_again,
            text="Restart",
        )
        self.add_button(
            x=button_x,
            y=center_y - 147,
            width=button_width,
            height=button_height,
            callback=self.watch_replay,
            text="Watch Level Replay",
        )
        self.add_button(
            x=button_x,
            y=center_y - 204,
            width=button_width,
            height=button_height,
            callback=self.back_to_main_menu,
            text="Back to Main Menu",
        )
        
        if has_completed_times:
            self._create_completed_time_table(completed_times, layout_left, table_width)
        
    def _create_completed_time_table(self, completed_times: dict, panel_x: int, panel_width: int):
        center_y = self.screen_height // 2
        panel_height = min(260, self.screen_height - 32)
        panel_center_x = panel_x + panel_width / 2
        table_panel = Mesh(
            RectangleGeometry(
                width=panel_width,
                height=panel_height,
                alignment=(0.5, 0.5),
            ),
            SurfaceMaterial(
                property_dict={"baseColor": [0x35 / 255, 0x3A / 255, 0x47 / 255]},
                use_vertex_colors=False,
            ),
        )
        table_panel.set_position([panel_center_x, center_y, -0.5])
        self.scene.add(table_panel)

        header_height = 36
        header = Mesh(
            RectangleGeometry(
                width=panel_width - 2,
                height=header_height,
                alignment=(0.5, 0.5),
            ),
            SurfaceMaterial(
                property_dict={"baseColor": [0x43 / 255, 0x4A / 255, 0x58 / 255]},
                use_vertex_colors=False,
            ),
        )
        header.set_position([panel_center_x, center_y + panel_height / 2 - header_height / 2 - 1, -0.3])
        self.scene.add(header)

        columns = (panel_x + 14, panel_x + 120, panel_x + 235)
        header_y = center_y + panel_height // 2 - header_height + 10
        
        for x, text in zip(columns, ("Step", "Step solve time", "Cummulative Time")):
            self.scene.add(Label(x, header_y, text, 14, color=(255, 255, 255)))

        rows = (
            ("White Cross", "white_cross_time"),
            ("F2L", "f2l_time"),
            ("OLL", "oll_time"),
            ("PLL", "pll_time"),
        )
        
        cumulative_time = 0.0

        row_top = center_y + panel_height // 2 - header_height - 8
        row_height = 39
        
        for index, (step_name, key) in enumerate(rows):
            step_time = float(completed_times.get(key, 0.0))
            cumulative_time += step_time
            
            row_y = row_top - (index + 1) * row_height

            values = (step_name, f"{step_time:.2f} s", f"{cumulative_time:.2f} s")
            
            for x, text in zip(columns, values):
                self.scene.add(Label(x, row_y, text, 16, color=(235, 238, 244)))

            if index < len(rows) - 1:
                separator = Mesh(
                    RectangleGeometry(
                        width=panel_width - 28,
                        height=1,
                        alignment=(0.5, 0.5),
                    ),
                    SurfaceMaterial(
                        property_dict={"baseColor": [0x54 / 255, 0x5C / 255, 0x6B / 255]},
                        use_vertex_colors=False,
                    ),
                )
                separator.set_position([panel_center_x, row_y - 6, -0.3])
                self.scene.add(separator)

    def start_again(self) -> None:
        if self._on_restart is not None:
            self._on_restart()

    def back_to_main_menu(self) -> None:
        if self._on_back_to_menu is not None:
            self._on_back_to_menu()

    def watch_replay(self) -> None:
        if self._on_watch_replay is not None:
            self._on_watch_replay()
