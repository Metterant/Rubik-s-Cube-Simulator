from .button import Button
from .label import Label

from py3d.core_ext.mesh import Mesh
from py3d.core_ext.object3d import Object3D

class DropdownMenu(Object3D):
    def __init__(self) -> None:
        self._button = None
        self.is_visible = True
        super().__init__()
    
    @property
    def button(self):
        return self._button
    
    @button.setter
    def button(self, button: Button):
        self._button = button
        self._button.set_callback(self.button_callback)
    
    def add(self, child: Object3D):
        super().add(child=child)
    
    def button_callback(self):
        self.set_visible(not self.is_visible)
    
    def set_visible(self, visible):
        self.is_visible = visible
        
        for descendant in self.descendant_list:
            if isinstance(descendant, Mesh):
                if isinstance(self._button, Button) and descendant in self._button.descendant_list:
                    continue
                descendant.visible = visible
    