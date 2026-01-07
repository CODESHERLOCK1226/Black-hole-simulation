import taichi as ti
import numpy as np
import pygame

# --- Initialization ---
ti.init(arch=ti.cpu)

# Screen resolution
width, height = 800, 600
screen_res = (width, height)
screen_pixels = ti.Vector.field(3, dtype=ti.f32, shape=screen_res)

# --- Simulation Parameters ---
M = 30.0
schwarzschild_radius = 2 * M
disk_inner_radius = schwarzschild_radius * 1.5
disk_outer_radius = schwarzschild_radius * 8.0

@ti.kernel
def render_simple():
    for i, j in screen_pixels:
        # Normalized coordinates
        x = (i - width/2) / width
        y = (j - height/2) / height
        
        # Simple black hole visualization
        dist = ti.sqrt(x*x + y*y)
        
        if dist < 0.05:  # Event horizon
            screen_pixels[i, j] = [0.0, 0.0, 0.0]  # Black
        elif dist < 0.15:  # Accretion disk
            # Simple disk with color variation
            angle = ti.atan2(y, x)
            r = 0.8 + 0.2 * ti.sin(angle * 10.0)
            g = 0.5 + 0.3 * ti.sin(angle * 8.0 + 1.0)
            b = 0.3 + 0.2 * ti.sin(angle * 6.0 + 2.0)
            screen_pixels[i, j] = [r, g, b]
        else:  # Background
            screen_pixels[i, j] = [0.1, 0.1, 0.2]  # Dark blue

# --- Main Application Loop ---
pygame.init()
screen = pygame.display.set_mode(screen_res)
pygame.display.set_caption("Simple Black Hole")
clock = pygame.time.Clock()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    render_simple()
    
    img_np = screen_pixels.to_numpy()
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    pygame.display.flip()
    clock.tick(30)

pygame.quit()