import pygame
import random
import math

class Ball:
    def __init__(self, x, y, width, height, screen_width, screen_height):
        self.original_x = x
        self.original_y = y
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Base speed components
        self.speed = 5
        self.velocity_x = random.choice([-self.speed, self.speed])
        self.velocity_y = random.choice([-3, 3])


    def move(self):
        self.x += self.velocity_x
        self.y += self.velocity_y

        bounced = False
        # Bounce off top and bottom walls with clamping
        if self.y <= 0:
            self.y = 0
            self.velocity_y *= -1
            bounced = True
        elif self.y + self.height >= self.screen_height:
            self.y = self.screen_height - self.height
            self.velocity_y *= -1
            bounced = True
        return bounced


    def check_collision(self, player, ai):
        collided = False
        ball_rect = self.rect()

        # Check collision with player paddle
        if ball_rect.colliderect(player.rect()):
            collided = True
            self.velocity_x *= -1
            # Move ball outside the paddle to avoid sticking
            self.x = player.rect().right

            # Calculate spin effect based on hit position
            offset = (self.y + self.height/2) - (player.y + player.height/2)
            self.velocity_y = offset * 0.3  # adjust spin sensitivity here

            self.normalize_velocity()

        # Check collision with AI paddle
        elif ball_rect.colliderect(ai.rect()):
            collided = True
            self.velocity_x *= -1
            self.x = ai.rect().left - self.width

            offset = (self.y + self.height/2) - (ai.y + ai.height/2)
            self.velocity_y = offset * 0.3

            self.normalize_velocity()

        return collided


    def normalize_velocity(self):
        # Normalize velocity vector length to maintain consistent speed
        speed = self.speed
        vector_length = math.hypot(self.velocity_x, self.velocity_y)
        if vector_length == 0:
            return
        self.velocity_x = (self.velocity_x / vector_length) * speed
        self.velocity_y = (self.velocity_y / vector_length) * speed


    def reset(self):
        self.x = self.original_x
        self.y = self.original_y
        self.velocity_x *= -1
        self.velocity_y = random.choice([-3, 3])
        self.normalize_velocity()


    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
