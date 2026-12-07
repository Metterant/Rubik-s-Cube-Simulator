from py3d.core_ext.object3d import Object3D
from py3d.core_ext.scene import Scene
from py3d.core_ext.camera import Camera
from py3d.core.input import Input
from py3d.core_ext.renderer import Renderer

import utils.create_objects as create_objects
import utils.cubies as cubies

from screens.screen import Screen
from overlays.main_menu_overlay import MainMenuOverlay
from overlays.level_select_overlay import LevelSelectOverlay

from rubik.rubiks_cube import RubiksCube

class MainMenuScreen(Screen):
    def __init__(self,
            screen_width, 
            screen_height, 
            input: Input, 
            renderer: Renderer, 
            on_quit=None,
            on_selects=dict(),
            name="main_menu_screen", 
        ) -> None:
        
        super().__init__(screen_width, screen_height, input, renderer, name)
        self._on_quit = on_quit
        self._on_selects = on_selects
    
    def start(self):
        super().start()

        self.yaw_pivot1 = Object3D()
        self.yaw_pivot2 = Object3D()

        self.pitch_pivot1 = Object3D()
        self.pitch_pivot2 = Object3D()

        self.yaw_pivot1.rotate_y(0.73)
        self.pitch_pivot1.rotate_x(-0.41)
        self.yaw_pivot2.rotate_y(2.18)
        self.pitch_pivot2.rotate_x(0.62)
        
        self.yaw_pivot1.add(self.pitch_pivot1)
        self.yaw_pivot2.add(self.pitch_pivot2)
        
        self.scene.add(self.yaw_pivot1)
        self.scene.add(self.yaw_pivot2)
        
        # Create Cubie Objects
        self.rubiks_cube1 = RubiksCube()
        self.rubiks_cube2 = RubiksCube()
        self.cubie_objects1: list[Object3D] = []
        self.cubie_objects2: list[Object3D] = []
        
        self._create_rubiks_cubes()
        
        self.yaw_pivot1.translate(6, -1.4, 2, False)
        self.yaw_pivot2.translate(-5, -2, 2, False)

        self.main_menu_overlay = MainMenuOverlay(
            screen_width=self.screen_width,
            screen_height=self.screen_height,
            on_play=self._on_play,
            on_manual=self._open_manual,
            on_quit=self._on_quit,
        )
        
        self.level_select_overlay = LevelSelectOverlay(
            self.screen_width,
            self.screen_height,
            self._on_selects
        )
        self.level_select_overlay.is_visible = False
        
        self.use_postprocessor = False

    def update(self, delta):
        super().update(delta)

        self._rotate_cube1(delta)
        self._rotate_cube2(delta)
        
        if self.level_select_overlay.is_visible:
            self.manual_overlay.is_visible = False
            self.level_select_overlay.handle_input(self.input)
        else:
            self.main_menu_overlay.handle_input(self.input)

    def _rotate_cube1(self, delta):
        self.yaw_pivot1.rotate_y(delta * 0.45)
        self.pitch_pivot1.rotate_x(delta * 0.22)

    def _rotate_cube2(self, delta):
        self.yaw_pivot2.rotate_y(delta * -0.38)
        self.pitch_pivot2.rotate_x(delta * 0.28)

    def render(self):
        super().render()
        
        self.renderer.render(
            self.main_menu_overlay.scene,
            self.main_menu_overlay.camera,
            clear_color=False,
            clear_depth=True,
        )
        
        if self.manual_overlay.is_visible:
            self.renderer.render(
                scene=self.manual_overlay.scene,
                camera=self.manual_overlay.camera,
                clear_color=False,
                clear_depth=True
            ) 
    
        
        if self.level_select_overlay.is_visible:
            self.renderer.render(
                self.level_select_overlay.scene,
                self.level_select_overlay.camera,
                clear_color=False,
                clear_depth=True,
            )

    def _create_rubiks_cubes(self):
        for cubie in self.rubiks_cube1.cubies:
            cubie_obj1 = create_objects.create_cubie(cubie.home_position)
            cubies.sync_cubie_mesh(cubie=cubie, object3d=cubie_obj1, spacing=1.02)

            self.cubie_objects1.append(cubie_obj1)            
            self.pitch_pivot1.add(cubie_obj1)
        
        scrambled_seq = ['R2', 'U2', 'F2', 'R2', 'L', 'F2', 'U2', "F'", 'R2', "F'", "U'", 'B2', 'L2', "B'", 'F', 'L2', 'F2', 'R', "F'", 'U']
        for move in scrambled_seq:
            self.rubiks_cube2.consume_move(move)

        for cubie in self.rubiks_cube2.cubies:
            cubie_obj2 = create_objects.create_cubie(cubie.home_position)
            cubies.sync_cubie_mesh(cubie=cubie, object3d=cubie_obj2, spacing=1.02)                

            self.cubie_objects2.append(cubie_obj2)
            self.pitch_pivot2.add(cubie_obj2)   
            
    #==========================
    # Callbacks
    #==========================

    def _on_play(self):
        self.level_select_overlay.is_visible = True
    
    def _open_manual(self):
        self.manual_overlay.is_visible = True