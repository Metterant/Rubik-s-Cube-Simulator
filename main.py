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

from rubik.rubiks_cube import RubiksCube
from rubik.cubie_data import CubieData

class Game(Base):
    def initialize(self):
        print("Initializing program...")
        self.screen_width = 1000
        self.screen_height = 720
        
        self.renderer = Renderer(clear_color=(0.0, 0.8, 0.8))
        self.scene = Scene()
        self.screen = None
        self.camera = Camera(aspect_ratio=self.screen_width/self.screen_height) # type: ignore
        self.camera.set_position([0, 0, 10])
        self.scene.add(self.camera)
        
        self.load_screen(WhiteCrossLevel(self.screen_width, self.screen_height, self.input))

    def reload_postprocessor(self):
        # Post-rendering vignette effect
        default_vs_code = """
        in vec2 vertexPosition;
        in vec2 vertexUV;
        out vec2 UV;
        void main()
        {
            gl_Position = vec4(vertexPosition, 0.0, 1.0);
            UV = vertexUV;
        }
        """
        
        vignette_fs_code = """
        uniform sampler2D textureSampler;
        uniform vec2 resolution;
        uniform float strength;
        in vec2 UV;
        out vec4 fragColor;

        void main() {
            vec4 color = texture(textureSampler, UV);

            vec2 centered = UV * 2.0 - 1.0;
            centered.x *= resolution.x / resolution.y;

            float edge = smoothstep(0.35, 1.15, length(centered));
            color.rgb *= 1.0 - strength * edge;

            fragColor = color;
        }
        """
        vignette_material = Material(
            vertex_shader_code=default_vs_code,
            fragment_shader_code=vignette_fs_code,
        )
        # postprocessor renders the scene into textureSample which is then passed to this shader
        vignette_material.add_uniform("sampler2D", "textureSampler", [0, 1]) 
        vignette_material.add_uniform(
            "vec2", "resolution", [self.screen_width, self.screen_height]
        )
        vignette_material.add_uniform("float", "strength", 0.45)
        vignette_material.locate_uniforms()
        
        # Code taken from https://github.com/raysan5/raylib/issues/4038 with minor fixes
        # - texture0 uniform changed to textureSampler
        # - fragTexCoord changed to UV (output of default_vs_code)
        fxaa_fs_code = """
        #define FXAA_REDUCE_MIN (1.0/128.0)
        #define FXAA_REDUCE_MUL (1.0/8.0)
        #define FXAA_SPAN_MAX 8.0

        in vec2 UV;
        in vec4 fragColor;

        out vec4 finalColor;

        uniform sampler2D textureSampler;
        uniform vec2 resolution;
        
        void main()
        {
            vec2 inverse_resolution = vec2(1.0/resolution.x,1.0/resolution.y);
            
            vec3 rgbNW = texture2D(textureSampler, UV.xy + (vec2(-1.0,-1.0)) * inverse_resolution).xyz;
            vec3 rgbNE = texture2D(textureSampler, UV.xy + (vec2(1.0,-1.0)) * inverse_resolution).xyz;
            vec3 rgbSW = texture2D(textureSampler, UV.xy + (vec2(-1.0,1.0)) * inverse_resolution).xyz;
            vec3 rgbSE = texture2D(textureSampler, UV.xy + (vec2(1.0,1.0)) * inverse_resolution).xyz;
            
            vec3 rgbM  = texture2D(textureSampler, UV.xy).xyz;
            
            vec3 luma = vec3(0.299, 0.587, 0.114);

            float lumaNW = dot(rgbNW, luma);
            float lumaNE = dot(rgbNE, luma);
            float lumaSW = dot(rgbSW, luma);
            float lumaSE = dot(rgbSE, luma);
            float lumaM  = dot(rgbM,  luma);
            float lumaMin = min(lumaM, min(min(lumaNW, lumaNE), min(lumaSW, lumaSE)));
            float lumaMax = max(lumaM, max(max(lumaNW, lumaNE), max(lumaSW, lumaSE))); 

            vec2 dir;
            dir.x = -((lumaNW + lumaNE) - (lumaSW + lumaSE));
            dir.y =  ((lumaNW + lumaSW) - (lumaNE + lumaSE));

            float dirReduce = max((lumaNW + lumaNE + lumaSW + lumaSE) * (0.25 * FXAA_REDUCE_MUL),FXAA_REDUCE_MIN);
            float rcpDirMin = 1.0/(min(abs(dir.x), abs(dir.y)) + dirReduce);

            dir = min(vec2( FXAA_SPAN_MAX,  FXAA_SPAN_MAX),max(vec2(-FXAA_SPAN_MAX, -FXAA_SPAN_MAX),dir * rcpDirMin)) * inverse_resolution;

            vec3 rgbA = 0.5 * (texture2D(textureSampler, UV.xy   + dir * (1.0/3.0 - 0.5)).xyz + texture2D(textureSampler,  UV.xy   + dir * (2.0/3.0 - 0.5)).xyz);
            vec3 rgbB = rgbA * 0.5 + 0.25 * (texture2D(textureSampler, UV.xy   + dir *  - 0.5).xyz + texture2D(textureSampler, UV.xy   + dir * 0.5).xyz);
            
            float lumaB = dot(rgbB, luma);

            if((lumaB < lumaMin) || (lumaB > lumaMax)) 
            {
                finalColor = vec4(rgbA, 1.0);
            } 
            else 
            {
                finalColor = vec4(rgbB,1.0);
            }
        } 
        """
        fxaa_material = Material(
            vertex_shader_code=default_vs_code,
            fragment_shader_code=fxaa_fs_code,
        )
        # postprocessor renders the scene into textureSample which is then passed to this shader
        fxaa_material.add_uniform("sampler2D", "textureSampler", [0, 1]) 
        fxaa_material.add_uniform(
            "vec2", "resolution", [self.screen_width, self.screen_height]
        )
        fxaa_material.locate_uniforms()
        
        self.postprocessor = Postprocessor(self.renderer, self.scene, self.camera)
        self.postprocessor.add_effect(vignette_material)
        self.postprocessor.add_effect(fxaa_material)

    def load_screen(self, screen: Screen):
        self.screen = screen
        self.screen.start()
        self.scene = screen.scene
        self.camera = screen.camera
        
        if isinstance(self.screen, Level):
            self.screen.start_again_callback = self.reload_screen
        
        self.reload_postprocessor()

    def load_main_screen(self):
        self.load_screen(MainMenuScreen(self.screen_width, self.screen_height, self.input))
    
    def reload_screen(self):
        if isinstance(self.screen, WhiteCrossLevel):
            self.load_screen(WhiteCrossLevel(self.screen_width, self.screen_height, self.input))
        elif isinstance(self.screen, FirstTwoLayersLevel):
            self.load_screen(FirstTwoLayersLevel(self.screen_width, self.screen_height, self.input))
        elif isinstance(self.screen, FirstTwoLayersLevel):
            self.load_screen(OrientationLastLayerLevel(self.screen_width, self.screen_height, self.input))
        elif isinstance(self.screen, OrientationLastLayerLevel):
            self.load_screen(OrientationLastLayerLevel(self.screen_width, self.screen_height, self.input))
        elif isinstance(self.screen, PermutationLastLayerLevel):
            self.load_screen(PermutationLastLayerLevel(self.screen_width, self.screen_height, self.input))
        elif isinstance(self.screen, SimulatorLevel):
            self.load_screen(SimulatorLevel(self.screen_width, self.screen_height, self.input))

    def update(self):
        if self.screen:
            self.screen.update(self.delta_time)
        
        self.postprocessor.render()
        
        if not self.screen:
            return
        
        self.renderer.render(
            self.screen.gui.scene,
            self.screen.gui.camera,
            clear_color=False, # Keep color buffer
            clear_depth=True, # Make sure other objects will not block the UI
        )
        if not isinstance(self.screen, Level):
            return
        
        if self.screen.escape_overlay and self.screen.escape_overlay.is_visible:
            self.renderer.render(
                self.screen.escape_overlay.scene,
                self.screen.escape_overlay.camera,
                clear_color=False, # Keep color buffer
                clear_depth=True, # Make sure other objects will not block the UI
            )
        if self.screen.completed_overlay and self.screen.completed_overlay.is_visible:
            self.renderer.render(
                self.screen.completed_overlay.scene,
                self.screen.completed_overlay.camera,
                clear_color=False, # Keep color buffer
                clear_depth=True, # Make sure other objects will not block the UI
            )
            
            

if __name__ == "__main__":
    Game(screen_size=[1000, 720]).run()