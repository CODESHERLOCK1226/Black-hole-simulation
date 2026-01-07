import taichi as ti
import numpy as np
import pygame

# Initialize everything
ti.init(arch=ti.cpu)
pygame.init()

# Screen setup
width, height = 800, 600
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("BLACK HOLE SIMULATION - WORKING")
clock = pygame.time.Clock()

# Taichi field for pixels
pixels = ti.Vector.field(3, dtype=ti.f32, shape=(width, height))

# Black hole parameters
bh_radius = 50.0
disk_inner = 70.0
disk_outer = 200.0

@ti.kernel
def render_black_hole():
    for i, j in pixels:
        # Center of screen
        center_x = width / 2
        center_y = height / 2
        
        # Distance from center
        dx = i - center_x
        dy = j - center_y
        dist = ti.sqrt(dx*dx + dy*dy)
        
        # Black hole
        if dist < bh_radius:
            pixels[i, j] = ti.Vector([0.0, 0.0, 0.0])  # Pure black
        
        # Accretion disk - colorful and glowing
        elif disk_inner <= dist <= disk_outer:
            angle = ti.atan2(dy, dx)
            
            # Create fiery colors
            r = 0.9 + 0.1 * ti.sin(angle * 8.0)
            g = 0.5 + 0.3 * ti.sin(angle * 6.0 + 2.0)
            b = 0.3 + 0.2 * ti.sin(angle * 10.0 + 4.0)
            
            # Make it brighter near the black hole
            intensity = 1.0 - (dist - disk_inner) / (disk_outer - disk_inner)
            intensity = intensity * 0.8 + 0.2
            
            pixels[i, j] = ti.Vector([r, g, b]) * intensity
        
        # Background with stars
        else:
            if ti.random() > 0.998:  # Few stars
                brightness = 0.7 + 0.3 * ti.random()
                pixels[i, j] = ti.Vector([1.0, 1.0, 1.0]) * brightness
            else:
                pixels[i, j] = ti.Vector([0.05, 0.05, 0.1])  # Dark space

# Main fucking loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_r:  # Randomize on R key
                bh_radius = 30.0 + 40.0 * ti.random()
                disk_inner = bh_radius * 1.4
                disk_outer = bh_radius * 4.0

    # Render that shit
    render_black_hole()
    
    # Display it
    img_np = pixels.to_numpy()
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    
    # Add some info text
    font = pygame.font.SysFont('Arial', 18)
    text = font.render("Press R to randomize black hole size", True, (255, 255, 255))
    screen.blit(text, (10, 10))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()