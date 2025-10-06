import pygame

class Paddle:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.speed = 7  # Max speed for paddle movement

    def move(self, dy, screen_height):
        # Move paddle by dy within vertical screen bounds
        self.y += dy
        self.y = max(0, min(self.y, screen_height - self.height))

    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def auto_track(self, ball, screen_height):
        # Track ball center relative to paddle center for smoother AI movement
        ball_center = ball.y + ball.height / 2
        paddle_center = self.y + self.height / 2

        distance = ball_center - paddle_center

        if abs(distance) <= self.speed:
            # Move exactly to align if within speed range
            self.move(distance, screen_height)
        elif distance > 0:
            self.move(self.speed, screen_height)
        elif distance < 0:
            self.move(-self.speed, screen_height)
