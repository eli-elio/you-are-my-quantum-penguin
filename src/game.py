"""Game setup, update loop, and rendering."""

import pygame
from settings import WIDTH, HEIGHT, FPS, ICE_TOP, ICE_BOTTOM, WATER_TOP, WATER_BOTTOM
from src.world.camera import Camera
from src.entities.player import Player
from src.world.world import World
from src.world.background import Background
from src.systems.fish_manager import FishManager
from src.world.split_screen import SplitScreenCamera
from src.ui.hud import HUD
from src.systems.quest_manager import QuestManager
from src.ui.dialogue import Dialogue
from src.quantum.quantum_controller import QuantumController
from src.input_handler import InputHandler
from src.entities.pebble import Pebble
from src.puzzles.quantum_switches import QuantumSwitches


def draw_split_screen(screen, player, world, background, fish_manager, ice_camera, water_camera, pebble, switches, quantum):
    half_height = HEIGHT // 2

    ice_camera.update(player)
    water_camera.update(player)

    # ICE VIEW
    ice_surface = pygame.Surface((WIDTH, half_height))
    ice_surface.fill((190, 225, 240))

    background.draw(ice_surface, ice_camera)
    world.draw(ice_surface, ice_camera, 0)
    switches.draw(ice_surface, ice_camera, 0)
    fish_manager.draw(ice_surface, ice_camera)
    pebble.draw(ice_surface, ice_camera, quantum, 0)

    if ICE_TOP <= player.y < ICE_BOTTOM:
        player.draw(ice_surface, ice_camera, 0)
    else:
        player.draw_projection(
            ice_surface,
            ice_camera,
            0,
            alpha=180
        )

    screen.blit(ice_surface, (0, 0))

    # WATER VIEW
    water_surface = pygame.Surface((WIDTH, half_height))
    water_surface.fill((40, 100, 140))

    background.draw(water_surface, water_camera)
    world.draw(water_surface, water_camera, 1)
    switches.draw(water_surface, water_camera, 1)
    fish_manager.draw(water_surface, water_camera)
    pebble.draw(water_surface, water_camera, quantum, 1)

    if WATER_TOP <= player.y < WATER_BOTTOM:
        player.draw(water_surface, water_camera, 1)
    else:
        player.draw_projection(
            water_surface,
            water_camera,
            1,
            alpha=180
        )

    screen.blit(water_surface, (0, half_height))

    # DIVIDER
    pygame.draw.line(
        screen,
        (255, 255, 255),
        (0, half_height),
        (WIDTH, half_height),
        4
    )



class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("You Are My Quantum Penguin")
        self.clock = pygame.time.Clock()
        self.reset()

    def reset(self):
        self.camera = Camera()
        self.player = Player()
        self.ice_camera = SplitScreenCamera(0, self.player)
        self.water_camera = SplitScreenCamera(1, self.player)
        self.world = World()
        self.background = Background()
        self.fish_manager = FishManager()
        self.quantum = QuantumController(self.player, self.world)
        self.hud = HUD()
        self.quests = QuestManager()
        self.pebble = Pebble()
        self.switches = QuantumSwitches()
        self.ending_dialogue = False
        self.won = False
        self.dialogue = Dialogue()
        self.input_handler = InputHandler(self)
        self.running = True

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                self.input_handler.handle(event)
            if not self.running:
                break
            self.update(dt)
            self.draw(dt)
            pygame.display.flip()
        pygame.quit()

    def update(self, dt):
        if self.won:
            return
        player = self.player
        world = self.world
        quantum = self.quantum

        world.update_quantum_barrier(quantum.qubit)
        world.update_barrier_animation(dt)

        keys = pygame.key.get_pressed()
        if self.dialogue.active or self.hud.controls_open:
            old_x = new_x = player.x
            old_y = new_y = player.y
        else:
            old_x, old_y, new_x, new_y = player.move(keys, quantum.layer)

        world.frozen_passage.update(player, new_x, quantum)

        # Show the barrier hint only after an attempted collision.
        if (
            not self.dialogue.active
            and not self.hud.controls_open
            and (new_x != old_x or new_y != old_y)
            and world.barrier_collides(player, new_x, new_y, quantum.layer)
        ):
            self.quests.touch_barrier()

        if quantum.is_superposition:
            world.handle_superposition_collision(
                player, old_x, old_y, new_x, new_y, quantum.layer
            )
        else:
            world.handle_collision(
                player, old_x, old_y, new_x, new_y, quantum.layer
            )

        if world.underwater_passage.blocks(player, old_x, player.x, quantum):
            player.x = old_x

        # Resolve the paired-plate passage after ordinary world collisions.
        if self.switches.blocks(player, old_x, old_y, player.x, player.y, quantum):
            player.x, player.y = old_x, old_y
        self.switches.update(player, quantum)
        self.pebble.update(player, quantum)
        self.camera.update(player.x, player.y, player.width, player.height)
        self.fish_manager.update(dt, self.camera, world)
        self.quests.passed_switches = self.switches.passed
        self.quests.scanner_found = self.pebble.scanner_found
        self.quests.garden_discovered = self.pebble.discovered
        self.quests.pebble_seen = self.pebble.seen
        self.quests.update(player.x, world.quantum_barrier.x, world.barrier_open)
        self.dialogue.update(dt)

    def draw(self, dt):
        screen = self.screen
        if self.won:
            screen.fill((190, 225, 240))
            for text, size, y in [("The perfect pebble!", 54, 250), ("You found a gift and returned home.", 28, 330), ("R - Play again     ESC - Quit", 24, 420)]:
                label = pygame.font.SysFont("arial", size, bold=True).render(text, True, (35, 55, 75))
                screen.blit(label, label.get_rect(center=(WIDTH // 2, y)))
            return
        player = self.player
        quantum = self.quantum

        if quantum.is_superposition:
            draw_split_screen(
                screen, player, self.world, self.background, self.fish_manager,
                self.ice_camera, self.water_camera, self.pebble, self.switches, quantum
            )
            self.dialogue.draw(screen, self.ice_camera, player, self.world, 0)
        else:
            screen.fill((190, 225, 240))
            self.background.draw(screen, self.camera)
            self.world.draw(screen, self.camera, quantum.layer)
            self.switches.draw(screen, self.camera, quantum.layer)
            self.fish_manager.draw(screen, self.camera)
            self.pebble.draw(screen, self.camera, quantum, quantum.layer)
            player.draw(screen, self.camera, quantum.layer)
            self.dialogue.draw(screen, self.camera, player, self.world, quantum.layer)

        hints = self.quests.get_hints(
            quantum.fish_count, player.x, self.world.quantum_barrier.x,
            quantum.is_superposition, quantum.qubit.get_state_name()
        )
        passage_hint = self.world.frozen_passage.hint(quantum)
        if passage_hint and self.quests.talked_to_partner:
            hints.append(passage_hint)
        underwater_hint = self.world.underwater_passage.hint(player, quantum)
        if underwater_hint and self.quests.talked_to_partner:
            hints.append(underwater_hint)
        switch_hint = self.switches.hint(player)
        if switch_hint and self.quests.talked_to_partner:
            hints.append(switch_hint)
        pebble_hint = self.pebble.hint(player, quantum)
        if pebble_hint and self.quests.talked_to_partner:
            hints = [hint for hint in hints if hint not in ("Observe the pebble garden in the plus phase", "Observe the pebble garden in the |+> phase")]
            hints.append(pebble_hint)
        if self.dialogue.active:
            hints = ["Press F to continue the conversation"]
        self.hud.set_tutorial(hints)
        self.hud.update(dt)
        self.hud.draw(screen, quantum.fish_count, quantum.qubit, self.quests)
