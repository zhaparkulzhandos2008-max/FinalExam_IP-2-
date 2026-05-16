"""
enemy.py – Enemy entity with idle animation.
"""

import pygame

from game.entity import Entity


class Enemy(Entity):
    """
    Enemy character.
    Inherits from Entity; adds sprite animation and alive flag.
    """

    def __init__(self, x: int, y: int, frames: list):
        super().__init__(x=x, y=y, width=220, height=220, hp=50)
        self.frames = frames
        self.current_frame = 0
        self.anim_timer = 0
        self.anim_speed = 8
        self.alive = True

    def update(self):
        """Advance idle animation each frame."""
        self.anim_timer += 1
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0
            self.current_frame = (self.current_frame + 1) % len(self.frames)

    def draw(self, surface: pygame.Surface, camera_x: int):
        """Draw the enemy sprite at its world position offset by camera."""
        frame = self.frames[self.current_frame]
        frame = pygame.transform.scale(frame, (self.width, self.height))
        frame = pygame.transform.flip(frame, True, False)
        surface.blit(frame, (self.x - camera_x, self.y))
