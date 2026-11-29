"""Keyboard input and player interactions."""

import pygame
from src.ui.dialogue_data import INTRO_DIALOGUE, RETURN_DIALOGUE, ENDING_DIALOGUE


class InputHandler:
    def __init__(self, game):
        self.game = game

    def handle(self, event):
        game = self.game
        if event.type == pygame.QUIT:
            game.running = False
            return
        if event.type != pygame.KEYDOWN:
            return

        if game.won:
            if event.key == pygame.K_r:
                game.reset()
            elif event.key == pygame.K_ESCAPE:
                game.running = False
            return

        if event.key == pygame.K_TAB:
            game.hud.toggle_controls()
            return

        if game.hud.controls_open:
            if event.key == pygame.K_ESCAPE:
                game.hud.toggle_controls()
            return

        if game.dialogue.active:
            if event.key == pygame.K_f:
                if game.dialogue.advance():
                    if game.ending_dialogue:
                        game.won = True
                    elif not game.quests.talked_to_partner:
                        game.quests.talk_to_partner()
            return

        gate_keys = {
            pygame.K_x: "X",
            pygame.K_h: "H",
            pygame.K_z: "Z",
        }
        if event.key in gate_keys:
            gate = gate_keys[event.key]
            if gate == "H" and game.quantum.is_superposition and game.switches.overlap(game.player, game.player.x):
                game.hud.show_message("Cross the quantum passage before leaving superposition!")
            elif game.world.underwater_passage.blocks_gate(game.player, game.quantum, gate):
                game.hud.show_message("Cross clear of the underwater wall first!")
            elif game.world.frozen_passage.blocks_gate(game.player, game.quantum, gate):
                game.hud.show_message("Swim clear of the ice wall first!")
            else:
                was_in_scanner = game.pebble.in_scanner(game.player, game.quantum)
                before = game.quantum.qubit.get_state_name()
                fish_before = game.quantum.fish_count
                game.hud.show_message(game.quantum.apply_gate(gate))
                if game.quantum.fish_count < fish_before:
                    game.pebble.record_gate(gate, before, game.player, game.quantum, was_in_scanner)
        elif event.key == pygame.K_f:
            message = game.pebble.interact(game.player, game.quantum) if game.quests.talked_to_partner else None
            if message:
                game.quests.has_pebble = game.pebble.collected
                game.hud.show_message(message)
            else:
                self.talk_to_partner()
        elif event.key == pygame.K_e:
            self.catch_fish()

    def talk_to_partner(self):
        game = self.game
        world = game.world
        player = game.player
        partner_x = world.partner_x + world.partner_image.get_width() / 2
        partner_y = world.partner_y + world.partner_image.get_height() / 2
        player_x = player.x + player.width / 2
        player_y = player.y + player.height / 2
        near_partner = (
            game.quantum.layer == 0
            and not game.quantum.is_superposition
            and abs(player_x - partner_x) < 135
            and abs(player_y - partner_y) < 125
        )
        if near_partner:
            lines = RETURN_DIALOGUE if game.quests.talked_to_partner else INTRO_DIALOGUE
            if game.quests.has_pebble:
                lines = ENDING_DIALOGUE
                game.ending_dialogue = True
            game.dialogue.say(lines)

    def catch_fish(self):
        game = self.game
        result = game.fish_manager.try_catch(
            game.player, game.quantum.layer, game.quantum.is_superposition
        )
        if result == "caught":
            game.quantum.add_fish()
            game.quests.record_fish_caught()
            game.hud.show_message("Fish caught! +1 fish")
        elif result == "missed":
            game.hud.show_message("Measurement failed!")
        else:
            game.hud.show_message("No fish within reach")
