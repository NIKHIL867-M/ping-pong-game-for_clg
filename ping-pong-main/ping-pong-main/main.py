import pygame
from game.game_engine import GameEngine

# Initialize pygame and mixer for sound
pygame.init()
pygame.mixer.init()

# Screen setup
WIDTH, HEIGHT = 800, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ping Pong - Pygame Version")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Clock and frame rate
clock = pygame.time.Clock()
FPS = 60

# Instantiate GameEngine
engine = GameEngine(WIDTH, HEIGHT)

def main():
    running = True
    while running:
        SCREEN.fill(BLACK)

        # Event handling loop
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Pass events for game over and replay handling
            action = engine.handle_game_over_event(event)
            if action == "quit":
                running = False
            elif action == "replay":
                # The engine.reset_game() is already called within handle_game_over_event()
                pass

        # Game input, logic update, and rendering
        engine.handle_input()
        engine.update()
        engine.render(SCREEN)

        # Display update and frame rate control
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
