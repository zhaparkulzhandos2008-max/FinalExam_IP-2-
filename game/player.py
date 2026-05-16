"""
player.py – Player entity controlled by keyboard input.
"""

import pygame

from utils.settings import GROUND_Y
from game.entity import Entity


class Player(Entity):
    """
    Player character.
    Inherits from Entity; adds movement, animation, and damage logic.
    """

    def __init__(self, fly_frames: list, stay_frames: list):
        super().__init__(x=100, y=GROUND_Y - 100, width=100, height=100, hp=50)
        self.speed = 5
        self.fly_frames = fly_frames
        self.stay_frames = stay_frames
        self.current_frame = 0
        self.anim_speed = 5
        self.anim_timer = 0
        self.facing_right = True
        self.moving = False
        self.max_hp = 50

    def take_damage(self, amount: int):
        """Reduce HP by amount, clamped to 0."""
        self.hp = max(0, self.hp - amount)

    @property
    def is_dead(self) -> bool:
        """Return True if the player has no HP left."""
        return self.hp <= 0

    def move(self, keys, max_width: int):
        """Move player based on pressed keys and advance animation."""
        was_moving = self.moving
        self.moving = False
        if keys[pygame.K_LEFT]:
            self.x -= self.speed
            self.facing_right = False
            self.moving = True
        if keys[pygame.K_RIGHT]:
            self.x += self.speed
            self.facing_right = True
            self.moving = True
        self.x = max(0, min(self.x, max_width - self.width))

        if self.moving != was_moving:
            self.current_frame = 0
            self.anim_timer = 0

        self.anim_timer += 1
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0
            if self.moving:
                self.current_frame = (self.current_frame + 1) % len(self.fly_frames)
            else:
                self.current_frame = (self.current_frame + 1) % len(self.stay_frames)

    def update(self):
        pass

    def draw(self, screen: pygame.Surface, camera_x: int):
        """Draw the correct animation frame, flipped if facing left."""
        frame = self.fly_frames[self.current_frame] if self.moving else self.stay_frames[self.current_frame]
        if not self.facing_right:
            frame = pygame.transform.flip(frame, True, False)
        screen.blit(frame, (self.x - camera_x, self.y))
