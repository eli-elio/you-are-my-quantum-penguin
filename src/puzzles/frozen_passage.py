"""An ice-only passage that teaches switching to the water layer."""
import pygame
from settings import ICE_TOP, ICE_BOTTOM


class FrozenPassage:
    def __init__(self):
        self.rect = pygame.Rect(700, ICE_TOP, 100, ICE_BOTTOM - ICE_TOP)
        image = self.wall_image(self.rect.size)
        self.obstacle = {
            "x": self.rect.x, "y": self.rect.y,
            "width": self.rect.width, "height": self.rect.height,
            "image": image, "mask": pygame.mask.Mask(self.rect.size, fill=True),
        }
        self.touched = False
        self.passed = False

    @staticmethod
    def wall_image(size):
        image = pygame.Surface(size, pygame.SRCALPHA)
        image.fill((130, 205, 230))
        w, h = size
        # Left edge - highlight
        pygame.draw.line(image, (175, 225, 245), (3, 0), (3, h), 5)
        # Right edge - shadow
        pygame.draw.line(image, (85, 155, 185), (w - 3, 0), (w - 3, h), 5)
        return image

    def overlaps_x(self, player, x):
        return x < self.rect.right and x + player.width > self.rect.left

    def update(self, player, attempted_x, quantum):
        if (quantum.layer == 0 or quantum.is_superposition) and self.overlaps_x(player, attempted_x):
            self.touched = True
        if player.x >= self.rect.right:
            self.passed = True

    def blocks_gate(self, player, quantum, gate):
        # Do not materialize an ice projection inside the solid wall.
        return (quantum.layer == 1 and not quantum.is_superposition
                and gate in ("X", "H") and self.overlaps_x(player, player.x))

    def hint(self, quantum):
        if not self.touched or self.passed:
            return None
        if quantum.is_superposition:
            return "Use H to leave superposition, then enter water"
        if quantum.layer == 1:
            return "Swim past the ice wall before switching back"
        return "Ice passage blocked! X: enter water (1 fish)"
