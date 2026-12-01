"""Interference scanner and hidden pebble garden."""
import random
import math
from pathlib import Path
import pygame
from settings import ICE_TOP, WATER_TOP


class Pebble:
    def __init__(self):
        self.x, self.y = 3750, 540
        self.collected = False
        self.discovered = False
        self.scanner_found = False
        self.progress = 0
        self.seen = False
        self.points = [(3140, 478), (3285, 590), (3390, 456),
                       (3505, 535), (3650, 465), (3805, 600), (3890, 470)]
        self.correct = random.randrange(len(self.points))
        self.font = pygame.font.SysFont('arial', 18, bold=True)
        path = Path('assets/objects/pebble.png')
        self.image = (pygame.transform.smoothscale(pygame.image.load(str(path)).convert_alpha(), (64, 48))
                      if path.is_file() else None)

        self.special_image = self.load_sprite('pebble-special.png', (64, 48))
        self.scanner_image = None
        scanner_path = Path('assets/objects/interference_scanner.png')
        if scanner_path.is_file():
            original = pygame.image.load(str(scanner_path)).convert_alpha()
            bounds = original.get_bounding_rect(min_alpha=8)
            if bounds.width and bounds.height:
                self.scanner_image = pygame.transform.smoothscale(original.subsurface(bounds), (150, max(1, round(150 * bounds.height / bounds.width))))

    @staticmethod
    def load_sprite(name, size):
        path = Path('assets/objects') / name
        if path.is_file():
            return pygame.transform.smoothscale(pygame.image.load(str(path)).convert_alpha(), size)
        return None

    @staticmethod
    def glow(screen, center, radius, color, strength):
        halo = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -2):
            alpha = int(strength * (1 - r / radius) ** 2)
            pygame.draw.circle(halo, (*color, alpha), (radius, radius), r)
        screen.blit(halo, (center[0] - radius, center[1] - radius))

    def center(self, player, quantum):
        return (player.x + player.width / 2,
                player.y + player.height / 2 - (WATER_TOP - ICE_TOP if quantum.layer == 1 else 0))

    def in_scanner(self, player, quantum):
        x, y = self.center(player, quantum)
        return abs(x - self.x) < 125 and abs(y - self.y) < 115

    def update(self, player, quantum):
        if self.in_scanner(player, quantum):
            self.scanner_found = True
        else:
            self.progress = 0
        x, y = self.center(player, quantum)
        if self.discovered and quantum.qubit.get_state_name() == '|+> SUPERPOSITION' and x > 3050 and y < 650:
            self.seen = True

    def record_gate(self, gate, before, player, quantum, was_in_scanner):
        if self.discovered:
            return
        if not was_in_scanner:
            self.progress = 0
            return
        expected = [('H', '|0> ICE'), ('Z', '|+> SUPERPOSITION'), ('H', '|-> SUPERPOSITION')]
        if (gate, before) == expected[self.progress]:
            self.progress += 1
            if self.progress == 3:
                self.discovered = True
                self.progress = 0
        else:
            self.progress = int((gate, before) == expected[0])

    def nearest(self, player, quantum):
        x, y = self.center(player, quantum)
        distances = [(x-a)**2 + (y-b)**2 for a,b in self.points]
        i = min(range(len(distances)), key=distances.__getitem__)
        return i if distances[i] < 80**2 else None

    def interact(self, player, quantum):
        if self.collected or not self.discovered or quantum.layer != 0 or quantum.is_superposition:
            return None
        i = self.nearest(player, quantum)
        if i is None:
            return None
        if not self.seen:
            return 'Observe the pebble garden in the |+> phase first.'
        if i != self.correct:
            return "Lovely, but this is not the perfect pebble."
        self.collected = True
        return 'Perfect pebble found! Return home.'

    def hint(self, player, quantum):
        if self.collected:
            return None
        if not self.discovered and self.in_scanner(player, quantum):
            state = quantum.qubit.get_state_name()
            if self.progress == 1 and state == '|+> SUPERPOSITION':
                gate, cost, message = 'Z', 3, 'Change the relative phase (Z).'
            elif self.progress == 2 and state == '|-> SUPERPOSITION':
                gate, cost, message = 'H', 2, 'Let the paths interfere (H).'
            elif state == '|0> ICE':
                gate, cost, message = 'H', 2, 'Start on ice. Create superposition (H).'
            elif state == '|1> WATER':
                gate, cost, message = 'X', 1, 'Return to ice with X to restart.'
            elif state == '|+> SUPERPOSITION':
                gate, cost, message = 'H', 2, 'Return to ice with H to restart.'
            else:
                gate, cost, message = 'H', 2, 'Use H, then X to return to ice.'
            if quantum.fish_count < cost:
                return f'Need {cost} fish for {gate}. Catch fish (E), then return.'
            return message
        x, y = self.center(player, quantum)
        if self.discovered and x > 3050 and y < 720:
            if quantum.qubit.get_state_name() == '|+> SUPERPOSITION':
                return 'Remember the glowing pebble. Return to ice to collect it.'
            if self.seen and quantum.layer == 0 and not quantum.is_superposition:
                return 'Find the remembered pebble and press F.'
            return 'Observe the pebble garden in the |+> phase.'
        return None

    def draw(self, screen, camera, quantum, layer):
        offset = WATER_TOP - ICE_TOP if layer == 1 else 0
        def pos(x, y):
            return int(camera.apply_x(x)), int(camera.apply_y(y + offset))
        x, y = pos(self.x, self.y)
        pulse = (math.sin(pygame.time.get_ticks() / 450) + 1) / 2
        self.glow(screen, (x, y), 100, (185, 115, 255), int(85 + 55 * pulse))
        if self.scanner_image:
            screen.blit(self.scanner_image, self.scanner_image.get_rect(center=(x, y)))
        else:
            pygame.draw.circle(screen, (155, 110, 210), (x, y), 55, 4)
        if not self.discovered:
            label = self.font.render('Interference scanner', True, (35, 55, 75))
            screen.blit(label, label.get_rect(midbottom=(x, y - (self.scanner_image.get_height() // 2 if self.scanner_image is not None else 55) - 8)))
            return
        for i, (a, b) in enumerate(self.points):
            if self.collected and i == self.correct:
                continue
            x, y = pos(a, b)
            special = i == self.correct and quantum.qubit.get_state_name() == '|+> SUPERPOSITION'
            image = self.special_image if special and self.special_image else self.image
            if special:
                self.glow(screen, (x, y), 58, (255, 215, 65), int(130 + 65 * pulse))
                if not self.special_image:
                    pygame.draw.circle(screen, (255, 220, 90), (x, y), 38, 3)
            if image:
                screen.blit(image, image.get_rect(center=(x, y)))
            else:
                pygame.draw.ellipse(screen, (235, 190, 65) if special else (110, 135, 150), (x-30, y-22, 60, 44))
