import numpy as np

from .cubie_data import CubieData, PieceType
from .orientation import Orientation

class RubiksCube:
    def __init__(self) -> None:
        self.cubies: list[CubieData] = []
        self.move_dict = {
            "R": self.perform_r_move,
            "L": self.perform_l_move,
            "U": self.perform_u_move,
            "D": self.perform_d_move,
            "F": self.perform_f_move,
            "B": self.perform_b_move,
            "M": self.perform_m_move,
            "E": self.perform_e_move,
            "S": self.perform_s_move,
            "x": self.perform_x_move,
            "y": self.perform_y_move,
            "z": self.perform_z_move,
            "r": self.perform_r_move,
            "l": self.perform_l_move,
            "u": self.perform_u_move,
            "d": self.perform_d_move,
            "f": self.perform_f_move,
            "b": self.perform_b_move,
            "m": self.perform_m_move,
            "e": self.perform_e_move,
            "s": self.perform_s_move
        }
        self._initialize_cube()

    def _initialize_cube(self):
        """
        Generate the 26 Cubies
        """
        
        for x in [-1, 0, 1]:
            for y in [-1, 0, 1]:
                for z in [-1, 0, 1]:
                    if x == 0 and y == 0 and z == 0:
                        continue
                    
                    zeros = [x, y, z].count(0)
                    
                    if zeros == 0:    p_type = PieceType.CORNER
                    elif zeros == 1:  p_type = PieceType.EDGE
                    else:             p_type = PieceType.CENTER
                    
                    new_cubie = CubieData(p_type, (x, y, z), (x, y, z), Orientation.identity())
                    self.cubies.append(new_cubie)

    def _perform_layer_move(
        self,
        axis: str,
        layer: int,
        clockwise_degrees: int,
        prime: bool,
    ) -> None:
        axis_index = {"x": 0, "y": 1, "z": 2}[axis]
        rotation_factory = {
            "x": Orientation.rotated_x,
            "y": Orientation.rotated_y,
            "z": Orientation.rotated_z,
        }[axis]
        angle = -clockwise_degrees if prime else clockwise_degrees
        rotational_matrix = rotation_factory(angle)

        for cubie in self.cubies:
            if cubie.current_position[axis_index] == layer:
                cubie.current_position = rotational_matrix * cubie.current_position  # type: ignore[assignment]
                cubie.orientation = rotational_matrix * cubie.orientation  # type: ignore[assignment]
    
    def consume_move(self, move):
        prime = False
        number_of_repeats = 1
        
        if not move: return
        
        if len(move) > 1:
            if move[1] == "'": prime = True
            else: number_of_repeats = max(1, int(move[1]))
        
        for i in range(number_of_repeats):
            self.move_dict[move[0]](prime)
    
    def perform_r_move(self, prime: bool = False):
        self._perform_layer_move("x", 1, -90, prime)
    
    def perform_l_move(self, prime: bool = False):
        self._perform_layer_move("x", -1, 90, prime)
        
    def perform_u_move(self, prime: bool = False):
        self._perform_layer_move("y", 1, -90, prime)
            
    def perform_d_move(self, prime: bool = False):
        self._perform_layer_move("y", -1, 90, prime)
    
    def perform_f_move(self, prime: bool = False):
        self._perform_layer_move("z", 1, -90, prime)
    
    def perform_b_move(self, prime: bool = False):
        self._perform_layer_move("z", -1, 90, prime)

    def perform_m_move(self, prime: bool = False):
        self._perform_layer_move("x", 0, -90, prime)
    
    def perform_e_move(self, prime: bool = False):
        self._perform_layer_move("y", 0, -90, prime)
        
    def perform_s_move(self, prime: bool = False):
        self._perform_layer_move("z", 0, -90, prime)
    
    def perform_x_move(self, prime: bool = False):
        self.perform_r_move(prime)
        self.perform_m_move(prime)
        self.perform_l_move(not prime)
    
    def perform_y_move(self, prime: bool = False):
        self.perform_u_move(prime)
        self.perform_e_move(prime)
        self.perform_d_move(not prime)
    
    def perform_z_move(self, prime: bool = False):
        self.perform_f_move(prime)
        self.perform_s_move(prime)
        self.perform_b_move(not prime)

    def get_cube_orientation(self):
        # Get directions of R, U, and F faces
        r_dir = u_dir = f_dir = ()
        for cubie in self.cubies:
            if cubie.home_position == (1, 0, 0):
                r_dir = cubie.orientation.get_column(0)
            elif cubie.home_position == (0, 1, 0):
                u_dir = cubie.orientation.get_column(1)
            elif cubie.home_position == (0, 0, 1):
                f_dir = cubie.orientation.get_column(2)
        
        row0 = (r_dir[0], u_dir[0], f_dir[0]) # type: ignore
        row1 = (r_dir[1], u_dir[1], f_dir[1]) # type: ignore
        row2 = (r_dir[2], u_dir[2], f_dir[2]) # type: ignore
        
        return Orientation((row0, row1, row2))
    
    def is_solved(self, criteria="all") -> bool:
        if criteria == "all":
            for cubie in self.cubies:
                if not cubie.is_solved():
                    return False
                
        if criteria == "white_cross":
            cube_orientation = self.get_cube_orientation()
            up_direction = cube_orientation * (0, 1, 0)
            for cubie in self.cubies:
                if cubie.home_position[1] == 1 and cubie.type == PieceType.EDGE:
                    expected_position = cube_orientation * cubie.home_position
                    white_sticker_direction = cubie.orientation * (0, 1, 0)
                    if cubie.current_position != expected_position or white_sticker_direction != up_direction:
                        return False
        
        if criteria == "f2l":
            for cubie in self.cubies:
                if cubie.home_position[1] >= 0 and cubie.current_position != self.get_cube_orientation() * cubie.home_position:
                    return False
                
        if criteria == "oll":
            return (
                self.is_solved("f2l")
                and self.serialize()[27:36] == "D" * 9
            )
                
        return True
    
    def serialize(self) -> str:
        face_order = "URFDLB"
        
        # Two-way mapping (get face by normal and get normal by face)
        normals = {
            "U": (0, 1, 0),
            "R": (1, 0, 0),
            "F": (0, 0, 1),
            "D": (0, -1, 0),
            "L": (-1, 0, 0),
            "B": (0, 0, -1),
        }
        color_by_normal = {normal: face for face, normal in normals.items()}

        # Facelet order expected by the common URFDLB cube-string format.
        positions = {
            "U": [(x, 1, z) for z in (-1, 0, 1) for x in (-1, 0, 1)],
            "R": [(1, y, z) for y in (1, 0, -1) for z in (1, 0, -1)],
            "F": [(x, y, 1) for y in (1, 0, -1) for x in (-1, 0, 1)],
            "D": [(x, -1, z) for z in (1, 0, -1) for x in (-1, 0, 1)],
            "L": [(-1, y, z) for y in (1, 0, -1) for z in (-1, 0, 1)],
            "B": [(x, y, -1) for y in (1, 0, -1) for x in (1, 0, -1)],
        }

        # Dict for instant access to cubie by position
        cubie_at = {cubie.current_position: cubie for cubie in self.cubies}
        result = []

        for face in face_order:
            target_normal = normals[face]

            for position in positions[face]:
                cubie = cubie_at[position]

                for axis, component in enumerate(cubie.home_position):
                    if component == 0:
                        continue
                        
                    # Get the normal of the sticker
                    home_normal = [0, 0, 0]
                    home_normal[axis] = component
                    home_normal_tuple = tuple(home_normal)

                    # Check if the normal is facing the same direction as the current face's normal
                    if cubie.orientation * home_normal_tuple == target_normal: # type: ignore
                        result.append(color_by_normal[home_normal_tuple]) # type: ignore
                        break
                else:
                    raise ValueError(f"No sticker found at {position} facing {face}")

        return "".join(result)
                    