import numpy as np
from copy import deepcopy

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
        serialized = self.serialize()
        solved = "U" * 9 + "R" * 9 + "F" * 9 + "D" * 9 + "L" * 9 + "B" * 9

        if criteria == "all":
            return serialized == solved

        if criteria == "white_cross":
            cross_facelets = (
                (1, "U"), (3, "U"), (5, "U"), (7, "U"),
                (10, "R"), (19, "F"), (37, "L"), (46, "B"),
            )
            return all(serialized[index] == face for index, face in cross_facelets)

        if criteria == "f2l":
            f2l_indices = (
                *range(0, 9),
                *range(9, 15),
                *range(18, 24),
                *range(36, 42),
                *range(45, 51),
            )
            return all(serialized[index] == solved[index] for index in f2l_indices)

        if criteria == "oll":
            return (
                self.is_solved("f2l")
                and serialized[27:36] == "D" * 9
            )

        return False
    
    def serialize(self) -> str:
        # Cubestring represntation
        #             |************|
        #             |*U1**U2**U3*|
        #             |************|
        #             |*U4**U5**U6*|
        #             |************|
        #             |*U7**U8**U9*|
        #             |************|
        # ************|************|************|************
        # *L1**L2**L3*|*F1**F2**F3*|*R1**R2**R3*|*B1**B2**B3*
        # ************|************|************|************
        # *L4**L5**L6*|*F4**F5**F6*|*R4**R5**R6*|*B4**B5**B6*
        # ************|************|************|************
        # *L7**L8**L9*|*F7**F8**F9*|*R7**R8**R9*|*B7**B8**B9*
        # ************|************|************|************
        #             |************|
        #             |*D1**D2**D3*|
        #             |************|
        #             |*D4**D5**D6*|
        #             |************|
        #             |*D7**D8**D9*|
        #             |************|
        #
        # Order: U1, U2, U3, U4, U5, U6, U7, U8, U9, 
        #        R1, R2, R3, R4, R5, R6, R7, R8, R9, 
        #        F1, F2, F3, F4, F5, F6, F7, F8, F9, 
        #        D1, D2, D3, D4, D5, D6, D7, D8, D9, 
        #        L1, L2, L3, L4, L5, L6, L7, L8, L9, 
        #        B1, B2, B3, B4, B5, B6, B7, B8, B9
        
        
        # Obtain the inversed rotational matrix of the Rubik's Cube
        cube_orientation = self.get_cube_orientation()
        inversed_matrix = np.linalg.inv(np.matrix(cube_orientation.matrix))
        inversed_orientation = Orientation(
            ((inversed_matrix[0, 0], inversed_matrix[0, 1], inversed_matrix[0, 2]), 
             (inversed_matrix[1, 0], inversed_matrix[1, 1], inversed_matrix[1, 2]), 
             (inversed_matrix[2, 0], inversed_matrix[2, 1], inversed_matrix[2, 2]))
        )

        rotated = deepcopy(self)
        
        # Rotate the cube back to normal orientation
        for cubie in rotated.cubies:
            cubie.current_position = inversed_orientation * cubie.current_position  # type: ignore[assignment]
            cubie.orientation = inversed_orientation * cubie.orientation  # type: ignore[assignment]
        
        face_order = "URFDLB"
        
        # Two-way mapping (get normal by face and get face by normal)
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
        cubie_at = {cubie.current_position: cubie for cubie in rotated.cubies}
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
                    