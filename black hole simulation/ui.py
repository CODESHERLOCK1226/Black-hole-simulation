import pygame
import numpy as np
import math

# Initialize pygame
pygame.init()

# Screen setup
width, height = 800, 600
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("SIMPLE BLACK HOLE")
clock = pygame.time.Clock()

# Black hole parameters
bh_radius = 50
disk_inner = 70
disk_outer = 200

# Create a surface for drawing
surface = pygame.Surface((width, height))

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_UP:
                bh_radius = min(100, bh_radius + 5)
            elif event.key == pygame.K_DOWN:
                bh_radius = max(20, bh_radius - 5)
            elif event.key == pygame.K_r:
                bh_radius = 30 + int(40 * np.random.random())
    
    # Clear screen
    surface.fill((5, 5, 10))  # Dark blue-black
    
    # Draw stars
    for _ in range(5):  # Add a few stars each frame
        x = np.random.randint(0, width)
        y = np.random.randint(0, height)
        brightness = 150 + int(105 * np.random.random())
        pygame.draw.circle(surface, (brightness, brightness, brightness), (x, y), 1)
    
    # Draw accretion disk
    center = (width // 2, height // 2)
    for r in range(disk_inner, disk_outer, 2):
        angle = pygame.time.get_ticks() / 1000 * (100 / r)  # Rotate faster near center
        color_angle = (angle * 10) % 360
        # Create colorful gradient
        red = 128 + int(127 * math.sin(math.radians(color_angle)))
        green = 128 + int(127 * math.sin(math.radians(color_angle + 120)))
        blue = 128 + int(127 * math.sin(math.radians(color_angle + 240)))
        pygame.draw.circle(surface, (red, green, blue), center, r, 1)
    
    # Draw black hole
    pygame.draw.circle(surface, (0, 0, 0), center, bh_radius)
    
    # Draw to screen
    screen.blit(surface, (0, 0))
    
    # Add text
    font = pygame.font.SysFont('Arial', 16)
    text = font.render("Simple Black Hole - UP/DOWN: Size, R: Random", True, (255, 255, 255))
    screen.blit(text, (10, 10))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()