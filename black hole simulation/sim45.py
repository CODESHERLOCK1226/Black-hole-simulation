import taichi as ti
import numpy as np
import pygame
import math

# Initialize Taichi with CPU for maximum compatibility
ti.init(arch=ti.cpu)

# Screen setup
width, height = 1000, 800
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("BLACK HOLE - NO ERRORS GUARANTEED")
clock = pygame.time.Clock()

# Taichi field for pixels
pixels = ti.Vector.field(3, dtype=ti.f32, shape=(width, height))

# Physics parameters
M = 40.0  # Black hole mass
schwarzschild_radius = 2 * M
disk_inner = schwarzschild_radius * 1.5
disk_outer = schwarzschild_radius * 12.0
disk_height = schwarzschild_radius * 0.3

camera_distance = 70.0

# FIXED: Disk color function - NO CONDITIONAL RETURNS
@ti.func
def get_disk_color(pos):
    r = ti.sqrt(pos.x**2 + pos.z**2)
    
    # Temperature-based colors
    t = (r - disk_inner) / (disk_outer - disk_inner)
    t = ti.max(0.0, ti.min(1.0, t))
    temperature = 1.0 - t
    
    # Continuous color gradient
    red = 1.0
    green = 0.3 + 0.6 * temperature
    blue = 0.1 + 0.4 * temperature * temperature
    
    # Add turbulence
    angle = ti.atan2(pos.z, pos.x)
    turbulence = 0.7 + 0.3 * ti.sin(angle * 12.0)
    
    return ti.Vector([red, green, blue]) * turbulence

# FIXED: Star generation - NO CONDITIONAL RETURNS
@ti.func
def get_star_color(direction):
    # Use a 3D vector for the dot product
    seed_vec = ti.Vector([12.9898, 78.233, 45.164])
    seed = direction.dot(seed_vec) * 43758.5453
    rand_val = ti.sin(seed) * 0.5 + 0.5
    
    # Initialize first, then modify
    star_color = ti.Vector([0.0, 0.0, 0.0])  # Default: black (no star)
    
    # NO RETURN INSIDE IF - modify the variable instead
    if rand_val > 0.997:
        brightness = 0.6 + 0.4 * ti.sin(seed * 5.0)
        star_color = ti.Vector([1.0, 1.0, 1.0]) * brightness
    
    return star_color  # Single return statement

# FIXED: Gravitational lensing - NO CONDITIONAL RETURNS
@ti.func
def apply_gravity(pos, ray_dir):
    r = pos.norm()
    new_ray_dir = ray_dir  # Initialize with original direction
    
    # NO RETURN INSIDE IF - modify the variable instead
    if r > 5.0:
        gravity_strength = 10.0 * schwarzschild_radius / (r * r)
        toward_center = -pos.normalized()
        deflection = toward_center * gravity_strength * 0.01
        new_ray_dir = (ray_dir + deflection).normalized()
    
    return new_ray_dir  # Single return statement

# Main rendering function - SIMPLIFIED
@ti.kernel
def render():
    for i, j in pixels:
        # Normalized coordinates
        u = (i + 0.5) / width - 0.5
        v = (j + 0.5) / height - 0.5
        aspect_ratio = width / height
        u *= aspect_ratio
        
        # Camera setup
        camera_pos = ti.Vector([-camera_distance, 0.0, 0.0])
        ray_dir = ti.Vector([1.0, v, u]).normalized()
        
        pos = camera_pos
        final_color = ti.Vector([0.02, 0.01, 0.03])  # Space background
        intensity = 1.0
        hit_something = False
        
        # Ray marching
        for step in range(200):
            if hit_something:
                break
                
            r = pos.norm()
            
            # Event horizon
            if r < schwarzschild_radius:
                final_color = ti.Vector([0.0, 0.0, 0.0])
                hit_something = True
                break
                
            # Accretion disk
            disk_r = ti.sqrt(pos.x**2 + pos.z**2)
            if disk_inner <= disk_r <= disk_outer and abs(pos.y) < disk_height:
                disk_color_val = get_disk_color(pos)
                final_color = disk_color_val * intensity
                hit_something = True
                break
            
            # Apply gravity
            ray_dir = apply_gravity(pos, ray_dir)
            
            # Move ray forward
            pos += ray_dir * 1.5
            intensity *= 0.995
            
            # Background stars
            if r > 100.0:
                star_color = get_star_color(ray_dir)
                # NO RETURN INSIDE IF - modify the variable instead
                if star_color.norm() > 0:
                    final_color = star_color * intensity
                hit_something = True
                break
        
        # Final color
        pixels[i, j] = final_color

# Interactive parameters
bh_mass = 40.0

# Test rendering first
@ti.kernel
def test_render():
    for i, j in pixels:
        # Simple gradient test
        r = i / width
        g = j / height
        b = 0.5
        pixels[i, j] = ti.Vector([r, g, b])

# Main loop
running = True
print("Testing basic rendering...")
test_render()
img_np = pixels.to_numpy()
pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
pygame.display.flip()
pygame.time.wait(1000)

print("Starting black hole simulation...")
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_UP:
                bh_mass = min(100.0, bh_mass + 5.0)
            elif event.key == pygame.K_DOWN:
                bh_mass = max(10.0, bh_mass - 5.0)
            elif event.key == pygame.K_r:
                bh_mass = 20.0 + 60.0 * np.random.random()
    
    # Update parameters
    M = bh_mass
    schwarzschild_radius = 2 * M
    disk_inner = schwarzschild_radius * 1.5
    disk_outer = schwarzschild_radius * 12.0
    
    # Render
    render()
    
    # Display
    img_np = pixels.to_numpy()
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    
    # UI
    font = pygame.font.SysFont('Arial', 16)
    info_text = [
        f"Black Hole Mass: {M:.1f} M☉",
        f"Schwarzschild Radius: {schwarzschild_radius:.1f}",
        "UP/DOWN: Change mass",
        "R: Randomize",
        "ESC: Quit"
    ]
    
    for i, text in enumerate(info_text):
        text_surface = font.render(text, True, (255, 255, 255))
        screen.blit(text_surface, (10, 10 + i * 20))
    
    pygame.display.flip()
    clock.tick(30)

pygame.quit()