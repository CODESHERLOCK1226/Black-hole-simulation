import taichi as ti
import numpy as np
import pygame

# --- Initialization ---
ti.init(arch=ti.cpu)  # Use CPU for guaranteed compatibility

# Screen resolution
width, height = 800, 600
screen_res = (width, height)
screen_pixels = ti.Vector.field(3, dtype=ti.f32, shape=screen_res)

# --- Simulation Parameters ---
M = 30.0
schwarzschild_radius = 2 * M
event_horizon_radius = schwarzschild_radius

disk_inner_radius = schwarzschild_radius * 1.5
disk_outer_radius = schwarzschild_radius * 8.0
disk_height = schwarzschild_radius * 0.5

camera_distance = 50.0

# Simple disk color function
@ti.func
def get_disk_color(pos):
    r = ti.sqrt(pos.x**2 + pos.z**2)
    angle = ti.atan2(pos.z, pos.x)
    
    # Create colorful pattern
    red = 0.8 + 0.2 * ti.sin(angle * 5.0)
    green = 0.6 + 0.4 * ti.sin(angle * 3.0 + 1.0)
    blue = 0.4 + 0.6 * ti.sin(angle * 7.0 + 2.0)
    
    return ti.Vector([red, green, blue])

# Very simple gravitational effect
@ti.func
def simple_gravity(pos, ray_dir):
    r = pos.norm()
    if r > 5.0:  # Only apply gravity outside a certain radius
        gravity_strength = 10.0 * schwarzschild_radius / (r * r)
        toward_center = -pos.normalized()
        return (ray_dir + toward_center * gravity_strength * 0.01).normalized()
    return ray_dir

# Main rendering function - SIMPLIFIED
@ti.kernel
def render():
    for i, j in screen_pixels:
        # Calculate pixel coordinates
        u = (i - width/2.0) / width
        v = (j - height/2.0) / height
        
        # Camera setup
        camera_pos = ti.Vector([-camera_distance, 0.0, 0.0])
        ray_dir = ti.Vector([1.0, v, u]).normalized()
        
        pos = camera_pos
        color = ti.Vector([0.1, 0.1, 0.2])  # Default: dark blue background
        
        # Simple ray marching
        for step in range(100):
            # Check for black hole
            if pos.norm() < event_horizon_radius:
                color = ti.Vector([0.0, 0.0, 0.0])  # Black hole
                break
            
            # Check for accretion disk
            disk_r = ti.sqrt(pos.x**2 + pos.z**2)
            if disk_inner_radius < disk_r < disk_outer_radius and abs(pos.y) < disk_height:
                color = get_disk_color(pos)
                break
            
            # Simple gravity effect
            ray_dir = simple_gravity(pos, ray_dir)
            
            # Move forward
            pos += ray_dir * 2.0
            
            # Check if we've gone too far
            if pos.norm() > 200.0:
                # Add some stars
                if ti.random() > 0.995:
                    color = ti.Vector([1.0, 1.0, 1.0]) * (0.7 + 0.3 * ti.random())
                break
        
        screen_pixels[i, j] = color

# --- Main Application Loop ---
pygame.init()
screen = pygame.display.set_mode(screen_res)
pygame.display.set_caption("Black Hole Visualization")
clock = pygame.time.Clock()

# Test if we can render a simple gradient first
@ti.kernel
def test_render():
    for i, j in screen_pixels:
        r = i / width
        g = j / height
        b = 0.5
        screen_pixels[i, j] = ti.Vector([r, g, b])

print("Testing basic rendering...")
test_render()
img_np = screen_pixels.to_numpy()
pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
pygame.display.flip()
pygame.time.wait(1000)  # Show test for 1 second

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    # Render the black hole
    render()
    
    # Display the image
    img_np = screen_pixels.to_numpy()
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    
    # Add info text
    font = pygame.font.SysFont('Arial', 16)
    info_text = f"Black Hole - R_s = {schwarzschild_radius:.1f}"
    text_surface = font.render(info_text, True, (255, 255, 255))
    screen.blit(text_surface, (10, 10))
    
    pygame.display.flip()
    clock.tick(30)

pygame.quit()