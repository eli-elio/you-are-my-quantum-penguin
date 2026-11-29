"""Paired pressure plates: both projections must occupy the same corridor."""
import pygame
from settings import ICE_TOP, ICE_BOTTOM, WATER_TOP, WATER_BOTTOM


class QuantumSwitches:
    def __init__(self):
        self.x = 2250
        self.width = 35
        self.plate_x = 2080
        self.plate_width = 375
        self.relative_y = 0.53
        self.plate_height = 180
        self.active = (False, False)
        self.touched = False
        self.passed = False
        self.font = pygame.font.SysFont('arial', 18, bold=True)

    def plate(self, layer):
        top, bottom = (ICE_TOP, ICE_BOTTOM) if layer == 0 else (WATER_TOP, WATER_BOTTOM)
        center = top + self.relative_y * (bottom - top)
        return pygame.Rect(self.plate_x, int(center - self.plate_height / 2), self.plate_width, self.plate_height)

    def activation(self, player, x, y, quantum):
        top, bottom = (ICE_TOP, ICE_BOTTOM) if quantum.layer == 0 else (WATER_TOP, WATER_BOTTOM)
        relative = (y - top) / (bottom - top)
        result = []
        for layer, (a, b) in enumerate(((ICE_TOP, ICE_BOTTOM), (WATER_TOP, WATER_BOTTOM))):
            center = (int(x + player.width / 2), int(a + relative * (b - a) + player.height / 2))
            result.append((quantum.is_superposition or quantum.layer == layer) and self.plate(layer).collidepoint(center))
        return tuple(result)

    def overlap(self, player, x):
        return max(0, min(x + player.width, self.x + self.width) - max(x, self.x))

    def blocks(self, player, old_x, old_y, x, y, quantum):
        if not self.overlap(player, x):
            return False
        if all(self.activation(player, x, y, quantum)):
            return False
        self.touched = True
        return self.overlap(player, x) >= self.overlap(player, old_x)

    def update(self, player, quantum):
        self.active = self.activation(player, player.x, player.y, quantum)
        if player.x >= self.x + self.width:
            self.passed = True

    def hint(self, player):
        if abs(player.x - self.x) > 400:
            return None
        if all(self.active):
            return 'Both plates active! Cross the passage.'
        if self.touched or any(self.active):
            return 'Stand on the paired plates in superposition (H).'
        return None

    def draw(self, screen, camera, layer):
        rect = self.plate(layer).move(-int(camera.x), -int(camera.y))
        color = (95, 220, 145) if self.active[layer] else (150, 115, 205)
        pygame.draw.rect(screen, color, rect, border_radius=12)
        pygame.draw.rect(screen, (230, 230, 255), rect, 3, border_radius=12)
        label = self.font.render('ACTIVE' if self.active[layer] else 'Quantum plate', True, (35, 40, 65))
        screen.blit(label, label.get_rect(center=rect.center))
        if not all(self.active):
            top, bottom = (ICE_TOP, ICE_BOTTOM) if layer == 0 else (WATER_TOP, WATER_BOTTOM)
            wall = pygame.Rect(self.x - int(camera.x), top - int(camera.y), self.width, bottom - top)
            pygame.draw.rect(screen, (115, 75, 175), wall)
