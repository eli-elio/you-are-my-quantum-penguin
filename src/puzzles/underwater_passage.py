"""A submerged wall that requires a pure ice state in either direction."""
import pygame
from settings import WATER_TOP, WATER_BOTTOM


class UnderwaterPassage:
    def __init__(self):
        self.rect = pygame.Rect(1500, WATER_TOP, 100, WATER_BOTTOM - WATER_TOP)
        self.touched = False
        self.image = self.wall_image(self.rect.size)

    @staticmethod
    def wall_image(size):
        image = pygame.Surface(size, pygame.SRCALPHA)
        image.fill((55, 105, 125))
        w, h = size
        # Left edge - highlight
        pygame.draw.line(image, (75, 140, 155), (3, 0), (3, h), 5)
        # Right edge - shadow
        pygame.draw.line(image, (30, 75, 95), (w - 3, 0), (w - 3, h), 5)
        return image

    def overlap(self, player, x):
        return max(0, min(x + player.width, self.rect.right) - max(x, self.rect.left))

    def blocks(self, player, old_x, new_x, quantum):
        if quantum.layer == 0 and not quantum.is_superposition:
            return False
        blocked = self.overlap(player, new_x) > self.overlap(player, old_x)
        if blocked:
            self.touched = True
        return blocked

    def blocks_gate(self, player, quantum, gate):
        return (quantum.layer == 0 and not quantum.is_superposition
                and gate in ('X', 'H') and self.overlap(player, player.x) > 0)

    def hint(self, player, quantum):
        if not self.touched or min(abs(player.x - self.rect.right), abs(player.x + player.width - self.rect.left)) > 150:
            return None
        if quantum.is_superposition:
            return 'Underwater passage blocked! Use H from |+> to reach |0>.'
        if quantum.layer == 1:
            return 'Underwater passage blocked! X: return to ice (1 fish).'
        return 'Cross on ice before entering superposition again.'

    def draw(self, screen, camera, layer):
        if layer != 1:
            return
        rect = pygame.Rect(int(camera.apply_x(self.rect.x)), int(camera.apply_y(self.rect.y)), self.rect.width, self.rect.height)
        screen.blit(self.image, rect)
