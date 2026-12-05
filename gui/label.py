from OpenGL import GL

from py3d.core_ext.mesh import Mesh
from py3d.geometry.rectangle import RectangleGeometry
from py3d.material.texture import TextureMaterial
from py3d.extras.text_texture import TextTexture

class Label(Mesh):
    def __init__(self, pos_x = 0, pos_y = 0, text="label", font_size=28):
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.font_size = font_size
        self.is_visible = True
        self.text = text
        
        self.texture = TextTexture(
            text=text,
            font_size=font_size * 2,
            transparent=True,
        )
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
        
    def set_visible(self, visible):
        self.is_visible = visible
        
        for descendant in self.descendant_list:
            if isinstance(descendant, Mesh):
                descendant.visible = visible
                
    def set_text(self, text):
        updated = TextTexture(
            text=text,
            font_size=self.font_size * 2,
            transparent=True,
        )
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