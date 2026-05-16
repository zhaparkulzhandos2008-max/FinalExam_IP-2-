"""
entity.py – base class for all game entities.
"""

import pygame


class Entity:
    """Base class for Player and Enemy. Holds position, size, and HP."""

    def __init__(self, x: int, y: int, width: int, height: int, hp: int):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.hp = hp

    def get_rect(self) -> pygame.Rect:
        """Return a pygame.Rect representing this entity's bounding box."""
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self):
        """Update entity state each frame. Override in subclasses."""
        pass

    def draw(self, surface: pygame.Surface, camera_x: int):
        """Draw entity on surface. Override in subclasses."""
        pass
