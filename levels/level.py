import json
import OpenGL.GL as GL
from collections import deque
from pathlib import Path

from py3d.core.input import Input
from py3d.core.matrix import Matrix
from py3d.core_ext.object3d import Object3D
from py3d.core_ext.camera import Camera
from py3d.core_ext.scene import Scene
from py3d.core_ext.renderer import Renderer
from py3d.extras.postprocessor import Postprocessor

from screens.screen import Screen

import utils.create_objects as create_objects
import utils.cubies as cubies
import utils.rotate as rotate
import utils.sequences as sequences
from utils.score_util import ScoreUtil

from overlays.gui_overlay import GUIOverlay
from overlays.level_overlay import LevelOverlay
from overlays.escape_overlay import EscapeOverlay
from overlays.completed_overlay import CompletedOverlay

from rubik.rubiks_cube import RubiksCube
from rubik.cubie_data import CubieData

class Level(Screen):
    def __init__(self, screen_width, screen_height, input: Input, renderer: Renderer, name="default_level") -> None:
        super().__init__(screen_width, screen_height, input, renderer, name)
    
    def start(self):
        super().start()
        
        self.camera.set_position([0, 4, 7])
        self.camera.look_at([0, 0, 0])

        # Values
        self.camera_z_range = [5, 14]
        self.turn_duration = 0.2
        self.turn_speed = 1.0
        self.mouse_rotate_multiplier = 0.005
        self.mouse_wheel_zoom_multiplier = 0.4
        self.moves_turned = 0
        self.final_score = 0
        
        # Times
        self.turn_elapsed = 0.0
        self.time_elapsed = 0.0
        self.inspection_countdown = 15
        
        # Configurations
        self.timer_lock = False
        self.is_locked = False
        self.cubie_spacing = 1.02
        
        # Information
        self.is_solving = False
        self.is_scrambling = False
        self.is_solved = False
        self.is_level_completed = False
        self.has_turned = False
        
        # Input Logics
        self.is_holding_shift = False
        self.is_holding_ctrl = False

        # Turn
        self.turn_queue = deque() # Element structure: (move: str)
        self.turn_stack = deque() # Turn history
        self.turn_stack_max_size = 30
        self.curr_turn = ""
        
        # Pivots of the Rubik's Cube
        self.yaw_pivot = Object3D()
        self.pitch_pivot = Object3D()
        
        self.yaw_pivot.add(self.pitch_pivot)
        self.scene.add(self.yaw_pivot)
        
        # Create Cubie Objects
        self.rubiks_cube = RubiksCube()
        self.cubie_objects: list[Object3D] = []
        self._create_rubiks_cube()
        
        # Callbacks
        self.restart_callback = lambda : None
        self.watch_replay_callback = lambda : None
        self.back_to_main_menu_callback = lambda : None

        # UI
        self.main_gui = GUIOverlay(self.screen_width, self.screen_height)
        
        self.escape_overlay = EscapeOverlay(
            self.screen_width,
            self.screen_height,
            on_restart=lambda: self.restart_callback(),
            on_back_to_menu=lambda: self.back_to_main_menu_callback()
        )
        self.completed_overlay = None
        
        # Debugs
        self.can_complete = True
        self.use_postprocessor = True

    def update(self, delta):        
        self._animate_turn(self.curr_turn, delta)
        
        gui_consumed = False
        if self.completed_overlay and self.completed_overlay.is_visible:
            gui_consumed = self.completed_overlay.handle_input(self.input)
            return
        
        if not gui_consumed and self.manual_overlay.is_visible:
            gui_consumed = self.manual_overlay.handle_input(self.input)
        
        if not gui_consumed and self.escape_overlay:
            gui_consumed = self.escape_overlay.handle_input(self.input)
        
        if not gui_consumed:
            gui_consumed = self.main_gui.handle_input(self.input)
        
        if not gui_consumed:
            self._check_input()
        
        self.is_solved = self.check_is_solved(self.name)
        if (self.can_complete 
                and not self.is_locked 
                and not self.is_level_completed 
                and not self.curr_turn
                and self.is_solved
            ):
                
            self._level_complete()
        
        if self.turn_queue or self.curr_turn:
            if not self.curr_turn:
                self._sync_cubies()
                self._process_queue()
                
            self.turn_elapsed += delta
            
            if self.turn_elapsed >= self.turn_duration / self.turn_speed:
                self.turn_elapsed = 0
                self._sync_cubies()
                self._process_queue()
        else:
            self.is_locked = False
            self.is_scrambling = False
            self.is_solving = False
            self.turn_elapsed = 0
        
        if not self.timer_lock:
            self.time_elapsed += delta
    
    def render(self):
        if self.use_postprocessor:
            if isinstance(self.postprocessor, Postprocessor):
                self.postprocessor.render()
        else:
            self.renderer.render(self.scene, self.camera)
        
        if self.main_gui and self.main_gui.is_visible:
            self.renderer.render(
                self.main_gui.scene,
                self.main_gui.camera,
                clear_color=False, # Keep color buffer
                clear_depth=True, # Make sure other objects will not block the UI
            )
            
        if self.manual_overlay.is_visible:
            self.renderer.render(
                scene=self.manual_overlay.scene,
                camera=self.manual_overlay.camera,
                clear_color=False,
                clear_depth=True
            )
            
        if self.escape_overlay.is_visible:
            self.renderer.render(
                self.escape_overlay.scene,
                self.escape_overlay.camera,
                clear_color=False, # Keep color buffer
                clear_depth=True, # Make sure other objects will not block the UI
            )
        if self.completed_overlay and self.completed_overlay.is_visible:
            self.renderer.render(
                self.completed_overlay.scene,
                self.completed_overlay.camera,
                clear_color=False, # Keep color buffer
                clear_depth=True, # Make sure other objects will not block the UI
            )
    
    
    def _translate_camera_z(self, z_amount=0.0):
        curr_z = self.camera.local_position[2]
        
        if self.camera_z_range[0] <= curr_z + z_amount <= self.camera_z_range[1]:
            self.camera.translate(0, 0, z_amount)
            
    def check_is_solved(self, step):
        if step == "white_cross":
            return self.rubiks_cube.is_solved("white_cross")

        if step == "f2l":
            return self.rubiks_cube.is_solved("f2l")

        if step == "oll":
            return self.rubiks_cube.is_solved("oll")
        
        if step == "pll":
            return self.rubiks_cube.is_solved("pll")

        return False
    
    def _level_complete(self):
        self.turn_queue.clear()
        self.timer_lock = True
                
        self.final_score = ScoreUtil.calculate_final_score(self.time_elapsed, self.moves_turned, self.name)
        
        record = ScoreUtil.ensure_scores_file().get(self.name, {"score": 0, "rank": "NA"}).get("score", 0)
        
        is_new_record = False
        if self.final_score > record:
            is_new_record = True
            self._save_score()
        
        rank = ScoreUtil.get_tier_from_score(self.final_score) or "NA"

        completed_times = {
            key: getattr(self, key)
            for key in ("white_cross_time", "f2l_time", "oll_time", "pll_time")
            if hasattr(self, key)
        }
        
        self.is_level_completed = True
        self.is_locked = True
        self.completed_overlay = CompletedOverlay(
            screen_width=self.screen_width, 
            screen_height=self.screen_height,
            time=self.time_elapsed,
            turns=self.moves_turned,
            score=self.final_score,
            rank=rank,
            is_new_record=is_new_record,
            completed_times=completed_times,
            on_restart=lambda: self.restart_callback(),
            on_watch_replay=lambda: self.watch_replay_callback(),
            on_back_to_menu=lambda: self.back_to_main_menu_callback()
        )
        self.escape_overlay.is_visible = False
        self.completed_overlay.is_visible = True
    
    def _create_rubiks_cube(self):
        included_path = Path(__file__).resolve().parents[1] / "data" / "included.json"
        with included_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        
        included = dict()
        
        if self.name == "white_cross":
            included = data["white_cross"]
        elif self.name == "f2l":
            included = data["f2l"]
        else:
            included = data["all"]
            
        for cubie in self.rubiks_cube.cubies:
            if list(cubie.home_position) in included:
                cubie_obj = create_objects.create_cubie(cubie.home_position)
            else:
                cubie_obj = create_objects.create_monotone_cubie(cubie.home_position)
                
            self.cubie_objects.append(cubie_obj)
            cubies.sync_cubie_mesh(cubie=cubie, object3d=cubie_obj, spacing=self.cubie_spacing)
            
            self.pitch_pivot.add(cubie_obj)

    def _rotate_rubiks(self, horizontal_amount, vertical_amount):
        self.yaw_pivot.rotate_y(horizontal_amount)
        self.pitch_pivot.rotate_x(vertical_amount)

    def _reset_rotations(self):
        self.pitch_pivot._matrix = Matrix.make_identity()
        self.yaw_pivot._matrix = Matrix.make_identity()  

    def _feed_moves(self, moves, clear=True, lock_until_complete=True, add_to_history=True):
        self.is_locked = lock_until_complete
        if clear:
            self.turn_queue.clear()
        
        for move in moves:
            self.turn_queue.append((move, add_to_history))

    def _process_queue(self):
        if self.turn_queue:
            self.curr_turn, add_to_history = self.turn_queue.popleft()

            if add_to_history:
                self._push_stack(self.curr_turn)

            if not self.is_locked and self.curr_turn: 
                self.has_turned = True
                if self.curr_turn[0] not in ('x', 'y', 'z'): # Rotation move is not counted
                    self.moves_turned += 1
                
            self.rubiks_cube.consume_move(self.curr_turn)
        else:
            self.curr_turn = ""

    def _push_stack(self, move):
        while len(self.turn_stack) >= self.turn_stack_max_size:
            self.turn_stack.popleft()
            
        self.turn_stack.append(move)
        
    def _get_undo_move(self):
        if not self.turn_stack:
            return ""
        
        move = self.turn_stack.pop()
        
        return self._translate_undo_move_of(move)
    
    def _translate_undo_move_of(self, move):
        prime = False
        number_of_repeats = 1
        
        if len(move) > 1:
            if move[1] == "'": prime = True
            else: number_of_repeats = max(1, int(move[1]))
        
        if prime == True:
            return move[0]
        if number_of_repeats == 1:
            return move[0] + "'"
        return move[0] + str(4 - (number_of_repeats % 4))

    def _check_mouse_input(self):        
        if self.input.buttons[0]:
            mouse_rel = self.input.mouse_rel
            self._rotate_rubiks(
                mouse_rel[0] * self.mouse_rotate_multiplier,
                mouse_rel[1] * self.mouse_rotate_multiplier,
            )
        if self.input.is_mouse_down(self.input.RIGHT_CLICK_MOUSE):
            self._reset_rotations()
            
        self._translate_camera_z(-self.input.wheel_y * self.mouse_wheel_zoom_multiplier)
        
    def _check_keyboard_input(self):   
        self.is_holding_shift = self.input.is_key_pressed("left shift") or self.input.is_key_pressed("right shift")
        self.is_holding_ctrl = self.input.is_key_pressed("left ctrl") or self.input.is_key_pressed("right ctrl")
        
        move = ""
        if self.input.is_key_down("f"):
            move = "F"
        if self.input.is_key_down("b"):
            move = "B"
        if self.input.is_key_down("u") or (not self.is_holding_ctrl and self.input.is_key_down("up")):
            move = "U"
        if self.input.is_key_down("d") or (not self.is_holding_ctrl and self.input.is_key_down("down")):
            move = "D"
        if self.input.is_key_down("r") or (not self.is_holding_ctrl and self.input.is_key_down("right")):
            move = "R"
        if self.input.is_key_down("l") or (not self.is_holding_ctrl and self.input.is_key_down("left")):
            move = "L"
        if self.input.is_key_down("m"):
            move = "M"
        if self.input.is_key_down("e"):
            move = "E"
        if self.input.is_key_down("s"):
            move = "S"
        if self.input.is_key_down("x"):
            move = "x"
        if self.input.is_key_down("y"):
            move = "y"
        if self.input.is_key_down("z"):
            move = "z"
        if self.is_holding_ctrl:
            if self.input.is_key_down("up"):
                move = "x'"
            if self.input.is_key_down("down"):
                move = "x"
            if self.input.is_key_down("right"):
                move = "y"
            if self.input.is_key_down("left"):
                move = "y'"
        
        if move and not self.is_locked:
            if self.is_holding_shift: move += "'"
            self._feed_moves([move], False, False)

    def _check_input(self):
        self._check_keyboard_input()
        self._check_mouse_input()

    def _sync_cubies(self):
        for cubie, cubie_obj in zip(self.rubiks_cube.cubies, self.cubie_objects):
            cubies.sync_cubie_mesh(cubie, cubie_obj, self.cubie_spacing)

    def _animate_turn(self, move, delta):
        if not move:
            return
        
        clockwise = True
        number_of_repeats = 1
        face = move[0]
        if len(move) > 1:
            if move[1] == "'": clockwise = False
            else: number_of_repeats = max(1, int(move[1]))
        
        t = delta / self.turn_duration * self.turn_speed * number_of_repeats
        
        match face:
            case "R":
                selected = cubies.select_r_cubies(self.cubie_objects)
                for cubie in selected:
                    rotate.rotate_about_x_axis(object3d=cubie, delta_t=t, clockwise=clockwise)
            case "L":
                selected = cubies.select_l_cubies(self.cubie_objects)
                for cubie in selected:
                    rotate.rotate_about_x_axis(object3d=cubie, delta_t=t, clockwise=not clockwise)
            case "U":
                selected = cubies.select_u_cubies(self.cubie_objects)
                for cubie in selected:
                    rotate.rotate_about_y_axis(object3d=cubie, delta_t=t, clockwise=clockwise)
            case "D":
                selected = cubies.select_d_cubies(self.cubie_objects)
                for cubie in selected:
                    rotate.rotate_about_y_axis(object3d=cubie, delta_t=t, clockwise=not clockwise)
            case "F":
                selected = cubies.select_f_cubies(self.cubie_objects)
                for cubie in selected:
                    rotate.rotate_about_z_axis(object3d=cubie, delta_t=t, clockwise=clockwise)
            case "B":
                selected = cubies.select_b_cubies(self.cubie_objects)
                for cubie in selected:
                    rotate.rotate_about_z_axis(object3d=cubie, delta_t=t, clockwise= not clockwise)
            case "M":
                selected = cubies.select_m_cubies(self.cubie_objects)
                for cubie in selected:
                    rotate.rotate_about_x_axis(object3d=cubie, delta_t=t, clockwise=clockwise)
            case "E":
                selected = cubies.select_e_cubies(self.cubie_objects)
                for cubie in selected:
                    rotate.rotate_about_y_axis(object3d=cubie, delta_t=t, clockwise=clockwise)
            case "S":
                selected = cubies.select_s_cubies(self.cubie_objects)
                for cubie in selected:
                    rotate.rotate_about_z_axis(object3d=cubie, delta_t=t, clockwise=clockwise)
            case "x":
                selected = self.cubie_objects
                for cubie in selected:
                    rotate.rotate_about_x_axis(object3d=cubie, delta_t=t, clockwise=clockwise)
            case "y":
                selected = self.cubie_objects
                for cubie in selected:
                    rotate.rotate_about_y_axis(object3d=cubie, delta_t=t, clockwise=clockwise)
            case "z":
                selected = self.cubie_objects
                for cubie in selected:
                    rotate.rotate_about_z_axis(object3d=cubie, delta_t=t, clockwise=clockwise)                 

    # ========================
    # Callbacks
    # ========================

    def _serialize(self):
        print(f"Serialized: {self.rubiks_cube.serialize()}")
        
    def _scramble(self):
        """
        Replace turn_queue with a sequence of 20 random moves and locks 
        the rubik's cube from getting turned until the turn_queue is empty.
        """
        
        if self.is_scrambling or self.is_solving:
            return
        
        print("Scrambling")
        sequence = sequences.generate_scramble_sequence()
        self._feed_moves(sequence)

        print("Scramble sequence: ", sequence)
        
        self.is_scrambling = True
                
    def _solve(self):
        if self.is_scrambling or self.is_solving:
            return

        solution_sequence = sequences.generate_solution_sequence(self.rubiks_cube)
        
        print("Solution sequence: ", solution_sequence)
        self._feed_moves(solution_sequence)

        self.is_solving = True

    def _undo(self):
        move = self._get_undo_move()
        self._feed_moves([move], False, False, False)

    def _set_turn_speed(self, speed):
        self.turn_speed = speed
        print(f"Set speed to x{speed}")

    def _see_manual(self):
        self.manual_overlay.is_visible = True

    ############################
    # UTILS
    ############################
    
    def _save_score(self):
        pass
    
    def _format_mm_ss_ms(self, seconds: float) -> str:
        # Convert to total milliseconds and round to the nearest integer
        total_ms = round(seconds * 1000)

        # Extract minutes, seconds, and remaining milliseconds
        total_seconds, ms = divmod(total_ms, 1000)
        minutes, secs = divmod(total_seconds, 60)

        return f"{minutes:02d}:{secs:02d}:{ms:03d}"