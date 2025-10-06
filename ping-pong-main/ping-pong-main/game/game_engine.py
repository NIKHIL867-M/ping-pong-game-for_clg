import pygame
from .paddle import Paddle
from .ball import Ball
import math
import time
import random


WHITE = (255, 255, 255)
RED = (255, 0, 0)
RED_GLASS = (220, 20, 60)
BLUE_GLASS = (65, 105, 225)
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)


class GameEngine:
    def __init__(self, width, height, target_score=5):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        # Entities
        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        # Scores and font
        self.player_score = 0
        self.ai_score = 0
        self.font = pygame.font.SysFont("Arial", 30)

        # Game-over / replay state
        self.target_score = target_score
        self.game_over = False
        self.winner_text = ""
        self.game_over_time = None
        self.game_over_display_ms = 3000

        # Initialize sound channels
        pygame.mixer.set_num_channels(3)
        self.channel_wall = pygame.mixer.Channel(0)
        self.channel_paddle = pygame.mixer.Channel(1)
        self.channel_score = pygame.mixer.Channel(2)

        # Load sounds
        self.sound_paddle_hit = pygame.mixer.Sound("sounds/paddle_hit.wav")
        self.sound_wall_hit = pygame.mixer.Sound("sounds/wall_hit.wav")
        self.sound_score = pygame.mixer.Sound("sounds/score.wav")
        self.sound_paddle_hit.set_volume(0.6)
        self.sound_wall_hit.set_volume(0.4)
        self.sound_score.set_volume(0.8)

        # Background pattern animation parameters
        self.bg_start_time = time.time()
        
        # Particle effects
        self.particles = []
        
        # Screen shake effect
        self.screen_shake = 0
        self.shake_intensity = 0

    def handle_input(self):
        if self.game_over:
            return
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    def update(self):
        if self.game_over:
            return

        bounced = self.ball.move()
        if bounced and not self.channel_wall.get_busy():
            self.channel_wall.play(self.sound_wall_hit)
            # Add particles on wall hit
            self.create_particles(self.ball.x, self.ball.y, 5, (200, 200, 255))

        collided = self.ball.check_collision(self.player, self.ai)
        if collided and not self.channel_paddle.get_busy():
            self.channel_paddle.play(self.sound_paddle_hit)
            # Determine color of particles based on collision with which paddle
            color = RED if self.ball.velocity_x < 0 else BLUE
            self.create_particles(self.ball.x, self.ball.y, 10, color)
            # Screen shake on paddle hit
            self.screen_shake = 10
            self.shake_intensity = 3

        if self.ball.x <= 0:
            self.ai_score += 1
            if not self.channel_score.get_busy():
                self.channel_score.play(self.sound_score)
            self.ball.reset()
            # Explosion effect on score
            self.create_particles(self.width // 2, self.height // 2, 30, RED)
            self.screen_shake = 15
            self.shake_intensity = 5
        elif self.ball.x >= self.width:
            self.player_score += 1
            if not self.channel_score.get_busy():
                self.channel_score.play(self.sound_score)
            self.ball.reset()
            # Explosion effect on score
            self.create_particles(self.width // 2, self.height // 2, 30, BLUE)
            self.screen_shake = 15
            self.shake_intensity = 5

        self.ai.auto_track(self.ball, self.height)
        
        # Update particles
        self.update_particles()

        # Update screen shake
        if self.screen_shake > 0:
            self.screen_shake -= 1

        # Check for game over
        if self.player_score >= self.target_score:
            self._trigger_game_over("Player Wins!")
        elif self.ai_score >= self.target_score:
            self._trigger_game_over("AI Wins!")

    def _trigger_game_over(self, text):
        self.game_over = True
        self.winner_text = text
        self.game_over_time = pygame.time.get_ticks()
        # Celebration particles
        self.create_particles(self.width // 2, self.height // 2, 100, 
                              RED if text == "Player Wins!" else BLUE)

    def reset_positions(self):
        self.ball.reset()
        self.player.y = self.height // 2 - self.paddle_height // 2
        self.ai.y = self.height // 2 - self.paddle_height // 2

    def reset_game(self, new_target=None):
        self.player_score = 0
        self.ai_score = 0
        if new_target:
            self.target_score = new_target
        self.game_over = False
        self.winner_text = ""
        self.game_over_time = None
        self.reset_positions()
        self.particles = []
        self.screen_shake = 0

    def create_particles(self, x, y, count, color):
        for _ in range(count):
            particle = {
                'x': x,
                'y': y,
                'vx': random.uniform(-3, 3),
                'vy': random.uniform(-3, 3),
                'life': random.randint(20, 40),
                'color': color,
                'size': random.randint(2, 5)
            }
            self.particles.append(particle)

    def update_particles(self):
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.1  # gravity
            particle['life'] -= 1
            
            if particle['life'] <= 0:
                self.particles.remove(particle)

    def render(self, screen):
        # Calculate screen shake offset
        shake_x = 0
        shake_y = 0
        if self.screen_shake > 0:
            shake_x = random.randint(-self.shake_intensity, self.shake_intensity)
            shake_y = random.randint(-self.shake_intensity, self.shake_intensity)
        
        # Animated gradient background
        seconds = (time.time() - self.bg_start_time)
        hue = (seconds * 40) % 360  # Color hue cycling
        base_color = self.hsl_to_rgb(hue / 360.0, 0.6, 0.1)
        
        for y in range(0, self.height, 2):
            factor = y / self.height
            r = int(base_color[0] * (1 - factor * 0.3))
            g = int(base_color[1] * (1 - factor * 0.3))
            b = int(base_color[2] * (1 - factor * 0.3))
            pygame.draw.line(screen, (r, g, b), (0, y), (self.width, y))

        # Moving stars background
        star_time = time.time()
        for i in range(50):
            x = (i * 73) % self.width
            y = (i * 47) % self.height
            brightness = (math.sin(star_time * 2 + i) + 1) / 2
            size = 1 + brightness
            pygame.draw.circle(screen, (200, 200, 255, int(150 * brightness)), 
                               (x + shake_x, y + shake_y), size)

        # Draw particles with alpha fading
        for particle in self.particles:
            alpha = min(255, particle['life'] * 6)
            pygame.draw.circle(screen, (*particle['color'], alpha),
                               (int(particle['x']) + shake_x, int(particle['y']) + shake_y),
                               particle['size'])

        # Draw paddles with glow and transparency
        paddle_player_surf = pygame.Surface((self.paddle_width + 10, self.paddle_height + 10), pygame.SRCALPHA)
        for i in range(5, 0, -1):
            alpha = 50 - i * 10
            pygame.draw.rect(paddle_player_surf, (*RED, alpha), 
                             (5-i, 5-i, self.paddle_width + i*2, self.paddle_height + i*2), 
                             border_radius=3)
        pygame.draw.rect(paddle_player_surf, (*RED_GLASS, 180), (5, 5, self.paddle_width, self.paddle_height), border_radius=3)
        pygame.draw.rect(paddle_player_surf, WHITE, (5, 5, self.paddle_width, self.paddle_height), 2, border_radius=3)
        screen.blit(paddle_player_surf, (self.player.x - 5 + shake_x, self.player.y - 5 + shake_y))

        paddle_ai_surf = pygame.Surface((self.paddle_width + 10, self.paddle_height + 10), pygame.SRCALPHA)
        for i in range(5, 0, -1):
            alpha = 50 - i * 10
            pygame.draw.rect(paddle_ai_surf, (*BLUE, alpha), 
                             (5-i, 5-i, self.paddle_width + i*2, self.paddle_height + i*2), 
                             border_radius=3)
        pygame.draw.rect(paddle_ai_surf, (*BLUE_GLASS, 180), (5, 5, self.paddle_width, self.paddle_height), border_radius=3)
        pygame.draw.rect(paddle_ai_surf, WHITE, (5, 5, self.paddle_width, self.paddle_height), 2, border_radius=3)
        screen.blit(paddle_ai_surf, (self.ai.x - 5 + shake_x, self.ai.y - 5 + shake_y))

        # Draw ball with glow and trail
        ball_center_x = self.ball.x + self.ball.width // 2 + shake_x
        ball_center_y = self.ball.y + self.ball.height // 2 + shake_y

        # Ball trail
        trail_length = 5
        for i in range(trail_length, 0, -1):
            alpha = 100 - i * (100 // trail_length)
            size = self.ball.width - i
            if size > 0:
                trail_x = ball_center_x - (self.ball.velocity_x * i * 0.5)
                trail_y = ball_center_y - (self.ball.velocity_y * i * 0.5)
                pygame.draw.circle(screen, (255, 255, 255, alpha), 
                                   (int(trail_x), int(trail_y)), size)

        # Ball glow layers
        for radius, alpha in [(15, 30), (12, 60), (9, 120), (7, 255)]:
            pygame.draw.circle(screen, (255, 255, 255, alpha), (ball_center_x, ball_center_y), radius)

        # Center line with pulsing dots
        pulse = (math.sin(time.time() * 5) + 1) / 2
        alpha = int(100 + pulse * 100)
        for y in range(0, self.height, 25):
            dot_size = 3 + int(pulse * 2)
            pygame.draw.circle(screen, (*WHITE, alpha), (self.width//2 + shake_x, y + 12 + shake_y), dot_size)

        # Draw scores with glow and pulse
        def glow_text(text, pos, font, base_color, glow_color):
            glow_surf = font.render(text, True, glow_color)
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    if dx != 0 or dy != 0:
                        screen.blit(glow_surf, (pos[0]+dx + shake_x, pos[1]+dy + shake_y))
            pulse = (math.sin(time.time() * 3) + 1) / 2
            r = int(base_color[0] * (0.7 + 0.3 * pulse))
            g = int(base_color[1] * (0.7 + 0.3 * pulse))
            b = int(base_color[2] * (0.7 + 0.3 * pulse))
            base_surf = font.render(text, True, (r, g, b))
            screen.blit(base_surf, (pos[0] + shake_x, pos[1] + shake_y))

        glow_text(str(self.player_score), (self.width//4, 20), self.font, WHITE, RED)
        glow_text(str(self.ai_score), (self.width * 3//4, 20), self.font, WHITE, BLUE)

        # Game over message with enhanced effects
        if self.game_over:
            # Overlay semi-transparent black background
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            
            # Animated winner text glow
            winner_font = pygame.font.SysFont("Arial", 60, bold=True)
            pulse = (math.sin(time.time() * 4) + 1) / 2
            
            winner_surf = winner_font.render(self.winner_text, True, (255, 255, 255, 100))
            for dx in range(-4, 5):
                for dy in range(-4, 5):
                    if dx != 0 or dy != 0:
                        screen.blit(winner_surf, 
                                    (self.width // 2 - winner_surf.get_width() // 2 + dx + shake_x, 
                                     self.height // 2 - 50 + dy + shake_y))
            
            color = RED if self.winner_text == "Player Wins!" else BLUE
            r = int(color[0] * (0.7 + 0.3 * pulse))
            g = int(color[1] * (0.7 + 0.3 * pulse))
            b = int(color[2] * (0.7 + 0.3 * pulse))
            winner_surf = winner_font.render(self.winner_text, True, (r, g, b))
            screen.blit(winner_surf, 
                        (self.width // 2 - winner_surf.get_width() // 2 + shake_x, 
                         self.height // 2 - 50 + shake_y))

            now = pygame.time.get_ticks()
            if now - (self.game_over_time or 0) >= self.game_over_display_ms:
                if int(time.time() * 2) % 2 == 0:  # blinking prompt every half second
                    prompt = "Press 3, 5, or 7 to replay, ESC to quit."
                    prompt_surf = self.font.render(prompt, True, WHITE)
                    prompt_rect = prompt_surf.get_rect(center=(self.width // 2, self.height // 2 + 20))
                    screen.blit(prompt_surf, (prompt_rect.x + shake_x, prompt_rect.y + shake_y))

    def hsl_to_rgb(self, h, s, l):
        def hue2rgb(p, q, t):
            if t < 0:
                t += 1
            if t > 1:
                t -= 1
            if t < 1/6:
                return p + (q - p) * 6 * t
            if t < 1/2:
                return q
            if t < 2/3:
                return p + (q - p) * (2/3 - t) * 6
            return p

        if s == 0:
            r = g = b = l
        else:
            q = l * (1 + s) if l < 0.5 else l + s - l * s
            p = 2 * l - q
            r = hue2rgb(p, q, h + 1/3)
            g = hue2rgb(p, q, h)
            b = hue2rgb(p, q, h - 1/3)

        return (int(r * 255), int(g * 255), int(b * 255))

    def handle_game_over_event(self, event):
        if not self.game_over:
            return None
        now = pygame.time.get_ticks()
        if now - (self.game_over_time or 0) < self.game_over_display_ms:
            return None
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "quit"
            elif event.key == pygame.K_3:
                self.reset_game(new_target=3)
                return "replay"
            elif event.key == pygame.K_5:
                self.reset_game(new_target=5)
                return "replay"
            elif event.key == pygame.K_7:
                self.reset_game(new_target=7)
                return "replay"
        return None
