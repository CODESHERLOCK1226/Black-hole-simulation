import taichi as ti
import numpy as np
import pygame

# Initialize with CPU first for debugging
ti.init(arch=ti.cpu)

# Smaller resolution for debugging
width, height = 400, 300
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Simple Black Hole")

# Create a Taichi field for the screen
screen_pixels = ti.Vector.field(3, dtype=ti.f32, shape=(width, height))

@ti.kernel
def render_simple():
    for i, j in screen_pixels:
        # Normalized coordinates
        x = (i - width/2) / width
        y = (j - height/2) / height
        
        # Simple black hole visualization
        dist = ti.sqrt(x*x + y*y)
        
        if dist < 0.1:  # Event horizon
            screen_pixels[i, j] = [0.0, 0.0, 0.0]  # Black
        elif dist < 0.2:  # Accretion disk
            screen_pixels[i, j] = [1.0, 0.5, 0.0]  # Orange
        else:  # Background
            screen_pixels[i, j] = [0.1, 0.1, 0.2]  # Dark blue

# Main loop
clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    # Render
    render_simple()
    
    # Display
    img_np = screen_pixels.to_numpy()
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    pygame.display.flip()
    clock.tick(30)

pygame.quit()