from py3d.core_ext.scene import Scene
from py3d.core_ext.camera import Camera
from py3d.core.input import Input
from py3d.core_ext.renderer import Renderer
from py3d.extras.postprocessor import Postprocessor

from py3d.material.material import Material

from overlays.gui_overlay import GUIOverlay
from overlays.manual_overlay import ManualOverlay

class Screen:
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, name="default_screen") -> None:
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.input = input
        self.renderer = renderer
        self.postprocessor = None
        self.name = name
    
    def start(self):
        self.scene = Scene()
        self.camera = Camera(aspect_ratio=self.screen_width/self.screen_height) # type: ignore
        self.camera.set_position([0, 0, 9])
        self.scene.add(self.camera)

        self.manual_overlay = ManualOverlay(self.screen_width, self.screen_height)
        self.manual_overlay.is_visible = False

        self.use_postprocessor = True
        self._create_postprocessor()

    def update(self, delta):
        if self.manual_overlay.is_visible:
            self.manual_overlay.handle_input(self.input)
    
    def render(self):
        if self.use_postprocessor:
            if isinstance(self.postprocessor, Postprocessor):
                self.postprocessor.render()
        else:
            self.renderer.render(self.scene, self.camera)
            
    def _create_postprocessor(self):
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
