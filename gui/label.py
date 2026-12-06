import os
from OpenGL import GL

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from py3d.core_ext.mesh import Mesh
from py3d.geometry.rectangle import RectangleGeometry
from py3d.material.texture import TextureMaterial
from py3d.extras.text_texture import TextTexture

class Label(Mesh):
    def __init__(self, pos_x = 0, pos_y = 0, text="label", font_size=28, color=(0, 0, 0), font_name="Inter_24pt-Regular"):
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.is_visible = True
        self.text = text
        self.font_size = font_size
        self.color = color
        self.font_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "fonts",
            f"{font_name}.ttf",
        )
        
        self.texture = self._create_text_texture()
        self.texture.set_properties({
            "magFilter": GL.GL_LINEAR,
            "minFilter": GL.GL_LINEAR,
        })
        # Reupload data because filters have been changed
        self.texture.upload_data()
    
        text_width, text_height = self.texture.surface.get_size() # type: ignore
    
        geometry = RectangleGeometry(
            text_width/2, # type: ignore
            text_height/2, # type: ignore
            position=(0, 0),
            alignment=(0, 0),
        )
        
        super().__init__(geometry, TextureMaterial(self.texture))
        self.translate(pos_x, pos_y, 0.0, False)
        
    def _create_text_texture(self):
        return TextTexture(
            text=self.text,
            font_file_name=self.font_path,
            font_size=self.font_size * 2,
            transparent=True,
            font_color=self.color
        )
        
    def set_visible(self, visible):
        self.is_visible = visible
        
        for descendant in self.descendant_list:
            if isinstance(descendant, Mesh):
                descendant.visible = visible
                
    def set_text(self, text):
        updated = self._create_text_texture()
        try:
            self.text = text
            self.texture.surface = updated.surface
            self.texture.upload_data()
            
            text_width, text_height = updated.surface.get_size() #type: ignore
            width = text_width / 2
            height = text_height / 2

            position_data = [
                [0, 0, 0], [width, 0, 0], [width, height, 0],
                [0, 0, 0], [width, height, 0], [0, height, 0],
            ]

            position_attribute = self.geometry.attribute_dict["vertexPosition"]
            position_attribute.data = position_data
            position_attribute.upload_data()
            
        finally:
            GL.glDeleteTextures(1, [updated.texture_ref])
            
    def set_color(self, color=(0, 0, 0)):
        self.color = color
        
        updated = self._create_text_texture()
        
        try:
            self.texture.surface = updated.surface
            self.texture.upload_data()
            
            text_width, text_height = updated.surface.get_size() #type: ignore
            width = text_width / 2
            height = text_height / 2

            position_data = [
                [0, 0, 0], [width, 0, 0], [width, height, 0],
                [0, 0, 0], [width, height, 0], [0, height, 0],
            ]

            position_attribute = self.geometry.attribute_dict["vertexPosition"]
            position_attribute.data = position_data
            position_attribute.upload_data()
            
        finally:
            GL.glDeleteTextures(1, [updated.texture_ref])