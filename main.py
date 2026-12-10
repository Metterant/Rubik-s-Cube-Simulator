from py3d.core.base import Base
from py3d.core_ext.renderer import Renderer

from screens.screen import Screen
from screens.main_menu_screen import MainMenuScreen

from levels.level import Level
from levels.puzzle_level import PuzzleLevel
from levels.simulator_level import SimulatorLevel
from levels.white_cross_level import WhiteCrossLevel
from levels.first_two_layers_level import FirstTwoLayersLevel
from levels.orientation_last_layer_level import OrientationLastLayerLevel
from levels.permutation_last_layer_level import PermutationLastLayerLevel
from levels.jperm_challenge_level import JPermChallengeLevel
from levels.replay_level import ReplayLevel

class Game(Base):
    def initialize(self):
        print("Initializing program...")
        self.screen_width = 1280
        self.screen_height = 720
        
        self.renderer = Renderer(clear_color=(0.0, 0.8, 0.8))
        self.screen = None
        
        self.load_main_screen()
        
    def load_screen(self, screen: Screen):
        self.screen = screen
        self.screen.start()
        
        if isinstance(self.screen, Level):
            self.screen.restart_callback = self.reload_screen
            self.screen.watch_replay_callback = self.load_replay_level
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
    
    def load_replay_level(self):
        if isinstance(self.screen, PuzzleLevel):
            self.load_screen(ReplayLevel(
                self.screen_width,
                self.screen_height,
                self.input,
                self.renderer,
                self.screen.rubiks_scrambled_state,
                self.screen.turn_stack,
                self.screen.name,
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