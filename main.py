import os
import OpenGL.GL as GL
from collections import deque
from functools import partial

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from py3d.core_ext.object3d import Object3D
from py3d.geometry.box import BoxGeometry
from py3d.material.surface import SurfaceMaterial
from py3d.material.material import Material
from py3d.core.base import Base
from py3d.core_ext.camera import Camera
from py3d.core_ext.mesh import Mesh
from py3d.core_ext.renderer import Renderer
from py3d.core_ext.scene import Scene
from py3d.core_ext.texture import Texture
from py3d.geometry.rectangle import RectangleGeometry
from py3d.geometry.sphere import SphereGeometry
from py3d.material.texture import TextureMaterial
from py3d.extras.movement_rig import MovementRig
from py3d.extras.text_texture import TextTexture
from py3d.material.basic import BasicMaterial
from py3d.core.matrix import Matrix
from py3d.extras.postprocessor import Postprocessor

import utils.create_objects as create_objects
import utils.cubies as cubies
import utils.rotate as rotate
import utils.sequences as sequences

from screens.screen import Screen
from screens.main_menu_screen import MainMenuScreen

from levels.level import Level
from levels.simulator_level import SimulatorLevel
from levels.white_cross_level import WhiteCrossLevel
from levels.first_two_layers_level import FirstTwoLayersLevel
from levels.orientation_last_layer_level import OrientationLastLayerLevel
from levels.permutation_last_layer_level import PermutationLastLayerLevel
from levels.jperm_challenge_level import JPermChallengeLevel

from rubik.rubiks_cube import RubiksCube
from rubik.cubie_data import CubieData

class Game(Base):
    def initialize(self):
        print("Initializing program...")
        self.screen_width = 1280
        self.screen_height = 720
        
        self.renderer = Renderer(clear_color=(0.0, 0.8, 0.8))
        self.scene = Scene()
        self.screen = None
        self.camera = Camera(aspect_ratio=self.screen_width/self.screen_height) # type: ignore
        self.camera.set_position([0, 0, 10])
        self.scene.add(self.camera)
        
        self.load_main_screen()
        
    def load_screen(self, screen: Screen):
        self.screen = screen
        self.screen.start()
        self.scene = screen.scene
        self.camera = screen.camera
        
        if isinstance(self.screen, Level):
            self.screen.restart_callback = self.reload_screen
            self.screen.back_to_main_menu_callback = self.load_main_screen

    def load_main_screen(self):
        self.load_screen(MainMenuScreen(
            self.screen_width,
            self.screen_height,
            self.input,
            self.renderer,
            on_quit=self.quit_game,
            on_selects={
                "white_cross": self.load_white_cross_level,
                "f2l": self.load_first_two_layers_level,
                "oll": self.load_orientation_last_layer_level,
                "pll": self.load_permutation_last_layer_level,
                "simulator": self.load_simulator_level,
                "jperm_challenge": self.load_jperm_challenge_level,
            }
        ))

    def load_white_cross_level(self):
        self.load_screen(WhiteCrossLevel(
            self.screen_width,
            self.screen_height,
            self.input,
            self.renderer,
        ))

    def load_first_two_layers_level(self):
        self.load_screen(FirstTwoLayersLevel(
            self.screen_width,
            self.screen_height,
            self.input,
            self.renderer,
        ))

    def load_orientation_last_layer_level(self):
        self.load_screen(OrientationLastLayerLevel(
            self.screen_width,
            self.screen_height,
            self.input,
            self.renderer,
        ))

    def load_permutation_last_layer_level(self):
        self.load_screen(PermutationLastLayerLevel(
            self.screen_width,
            self.screen_height,
            self.input,
            self.renderer,
        ))

    def load_simulator_level(self):
        self.load_screen(SimulatorLevel(
            self.screen_width,
            self.screen_height,
            self.input,
            self.renderer,
        ))
            
    def load_jperm_challenge_level(self):
        self.load_screen(JPermChallengeLevel(
            self.screen_width,
            self.screen_height,
            self.input,
            self.renderer,
        ))

    def quit_game(self):
        self._running = False

    def reload_screen(self):
        if isinstance(self.screen, WhiteCrossLevel):
            self.load_white_cross_level()
        elif isinstance(self.screen, FirstTwoLayersLevel):
            self.load_first_two_layers_level()
        elif isinstance(self.screen, OrientationLastLayerLevel):
            self.load_orientation_last_layer_level()
        elif isinstance(self.screen, PermutationLastLayerLevel):
            self.load_permutation_last_layer_level()
        elif isinstance(self.screen, SimulatorLevel):
            self.load_simulator_level()
        elif isinstance(self.screen, JPermChallengeLevel):
            self.load_jperm_challenge_level()

    def update(self):
        if not self.screen:
            return
        
        self.screen.update(self.delta_time)
        
        self.screen.render()

if __name__ == "__main__":
    Game(screen_size=[1280, 720]).run()