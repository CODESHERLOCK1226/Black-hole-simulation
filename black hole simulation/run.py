import pygame
import numpy as np
import math

# Initialize Pygame
pygame.init()
width, height = 800, 600
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Black Hole Simulation")

# Create a surface for drawing
surface = pygame.Surface((width, height))

clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    # Clear screen
    surface.fill((0, 0, 0))
    
    # Draw simple black hole
    center_x, center_y = width // 2, height // 2
    pygame.draw.circle(surface, (100, 100, 200), (center_x, center_y), 150)  # Background
    pygame.draw.circle(surface, (255, 150, 50), (center_x, center_y), 100, 20)  # Accretion disk
    pygame.draw.circle(surface, (0, 0, 0), (center_x, center_y), 50)  # Black hole
    
    # Add some stars
    for i in range(100):
        x = np.random.randint(0, width)
        y = np.random.randint(0, height)
        brightness = np.random.randint(200, 255)
        pygame.draw.circle(surface, (brightness, brightness, brightness), (x, y), 1)
    
    # Display
    screen.blit(surface, (0, 0))
    pygame.display.flip()
    clock.tick(30)

pygame.quit()