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

from overlays.simulator_overlay import SimulatorOverlay

from rubik.rubiks_cube import RubiksCube
from rubik.cubie_data import CubieData

from .level import Level

class SimulatorLevel(Level):
    def start(self):
        super().start()
        
        # UI scene
        self.gui = SimulatorOverlay(self.screen_width, self.screen_height)
        self.gui.add_button(x=10, y=10, width=100, height=32, callback=self._scramble, text="Scramble")
        self.gui.add_button(x=10, y=50, width=100, height=32, callback=self._solve, text="Solve", text_offset=(12, 0))
        
        self.gui.add_button(x=self.screen_width - 110, y=10, width=100, height=32, callback=self._undo, text="Undo", text_offset=(20, 0))
        
        self.gui.quarter_speed_button.callback = partial(self._set_turn_speed, 0.25)
        self.gui.half_speed_button.callback = partial(self._set_turn_speed, 0.5)
        self.gui.normal_speed_button.callback = partial(self._set_turn_speed, 1.0)
        self.gui.double_speed_button.callback = partial(self._set_turn_speed, 2.0)
        self.gui.serialize_button.callback = self._serialize
        
    def update(self, delta):
        super().update(delta)
        
        self._handle_gui_labels()
        self.gui.timer_label.set_text(f"Time: {self.timer_time}")
        
    def _handle_gui_labels(self):
        if self.gui.scrambling_label:
            self.gui.scrambling_label.set_visible(self.is_scrambling)
        if self.gui.solving_label:
            self.gui.solving_label.set_visible(self.is_solving)
