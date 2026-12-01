"""Paired pressure plates: both projections must occupy the same corridor."""
import pygame
import math
from pathlib import Path
from settings import ICE_TOP, ICE_BOTTOM, WATER_TOP, WATER_BOTTOM


class QuantumSwitches:
    def __init__(self):
        self.x = 2250
        self.width = 35
        self.plate_x = 2135
        self.plate_width = 265
        self.relative_y = 0.53
        self.plate_height = 130
        self.active = (False, False)
        self.touched = False
        self.passed = False
        self.font = pygame.font.SysFont('arial', 18, bold=True)

        path = Path('assets/objects/quantum_plate.png')
        self.image = None
        self.glow_image = None
        if path.is_file():
            original = pygame.image.load(str(path)).convert_alpha()
            bounds = original.get_bounding_rect(min_alpha=8)
            if bounds.width and bounds.height:
                self.image = pygame.transform.smoothscale(original.subsurface(bounds), (self.plate_width, self.plate_height))
                self.glow_image = pygame.mask.from_surface(self.image).to_surface(setcolor=(100, 255, 155, 255), unsetcolor=(0, 0, 0, 0)).convert_alpha()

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
        pulse = (math.sin(pygame.time.get_ticks() / 400) + 1) / 2
        if self.active[layer] and self.glow_image is not None:
            for pad in (24, 16, 8):
                halo = pygame.transform.smoothscale(self.glow_image, (rect.width + pad, rect.height + pad))
                halo.set_alpha(int(20 + 15 * pulse))
                screen.blit(halo, halo.get_rect(center=rect.center))
        if self.image is not None:
            screen.blit(self.image, rect)
            if self.active[layer]:
                self.glow_image.set_alpha(int(35 + 25 * pulse))
                screen.blit(self.glow_image, rect)
        else:
            color = (95, 220, 145) if self.active[layer] else (150, 115, 205)
            pygame.draw.rect(screen, color, rect, border_radius=12)
        label = self.font.render('ACTIVE' if self.active[layer] else 'Quantum plate', True, (35, 40, 65))
        screen.blit(label, label.get_rect(midbottom=(rect.centerx, rect.top-5)))
        top, bottom = (ICE_TOP, ICE_BOTTOM) if layer == 0 else (WATER_TOP, WATER_BOTTOM)
        wall = pygame.Rect(self.x-int(camera.x), top-int(camera.y), self.width, bottom-top)
        visible = wall.clip(screen.get_rect())
        if visible.width and visible.height:
            opened = all(self.active)
            for width, color, alpha in [(95, (165, 100, 255), 10 if opened else int(20+25*pulse)), (35, (150, 95, 235), 25 if opened else int(110+65*pulse)), (6, (235, 210, 255), 20 if opened else int(100+80*pulse))]:
                strip = pygame.Surface((width, visible.height), pygame.SRCALPHA)
                strip.fill((*color, alpha))
                screen.blit(strip, (wall.centerx-width//2, visible.top))
