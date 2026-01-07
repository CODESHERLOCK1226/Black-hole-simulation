import taichi as ti
import numpy as np
import pygame

# --- Initialization ---
ti.init(arch=ti.cpu)

width, height = 800, 600
screen_res = (width, height)
screen_pixels = ti.Vector.field(3, dtype=ti.f32, shape=screen_res)

# Create a simple black hole image without any complex functions
@ti.kernel
def render_simple():
    for i, j in screen_pixels:
        # Center of screen
        center_x = width / 2
        center_y = height / 2
        
        # Distance from center
        dx = i - center_x
        dy = j - center_y
        dist = ti.sqrt(dx*dx + dy*dy) / min(width, height) * 2.0
        
        # Black hole
        if dist < 0.1:
            color = ti.Vector([0.0, 0.0, 0.0])
        # Accretion disk
        elif dist < 0.3:
            angle = ti.atan2(dy, dx)
            r = 0.8 + 0.2 * ti.sin(angle * 8.0)
            g = 0.5 + 0.3 * ti.sin(angle * 6.0 + 1.0)
            b = 0.3 + 0.2 * ti.sin(angle * 10.0 + 2.0)
            color = ti.Vector([r, g, b])
        # Background with stars
        else:
            if ti.random() > 0.995:
                color = ti.Vector([1.0, 1.0, 1.0]) * (0.7 + 0.3 * ti.random())
            else:
                color = ti.Vector([0.1, 0.1, 0.2])
            
        screen_pixels[i, j] = color

# Main loop
pygame.init()
screen = pygame.display.set_mode(screen_res)
pygame.display.set_caption("Simple Black Hole")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    render_simple()
    
    img_np = screen_pixels.to_numpy()
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    
    # Add info text
    font = pygame.font.SysFont('Arial', 16)
    info_text = "Simple Black Hole Simulation"
    text_surface = font.render(info_text, True, (255, 255, 255))
    screen.blit(text_surface, (10, 10))
    
    pygame.display.flip()

pygame.quit()
