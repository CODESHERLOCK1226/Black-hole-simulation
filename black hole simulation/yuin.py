import taichi as ti
import numpy as np
import pygame
import math

# Initialize Taichi with CPU for maximum compatibility
ti.init(arch=ti.cpu)

# Screen setup
width, height = 1000, 800
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("ADVANCED BLACK HOLE - NO BULLSHIT")
clock = pygame.time.Clock()

# Taichi field for pixels
pixels = ti.Vector.field(3, dtype=ti.f32, shape=(width, height))

# Physics parameters
M = 40.0  # Black hole mass
schwarzschild_radius = 2 * M
photon_sphere = 1.5 * schwarzschild_radius
disk_inner = schwarzschild_radius * 1.5
disk_outer = schwarzschild_radius * 12.0
disk_height = schwarzschild_radius * 0.3

camera_distance = 70.0

# FIXED: Disk color function without scope issues
@ti.func
def get_disk_color(pos):
    r = ti.sqrt(pos.x**2 + pos.z**2)
    
    # Temperature-based colors - NO FUCKING CONDITIONALS
    t = (r - disk_inner) / (disk_outer - disk_inner)
    t = ti.max(0.0, ti.min(1.0, t))
    temperature = 1.0 - t
    
    # Continuous color gradient (no conditionals to cause scope issues)
    red = 1.0
    green = 0.3 + 0.6 * temperature
    blue = 0.1 + 0.4 * temperature * temperature
    
    # Add turbulence
    angle = ti.atan2(pos.z, pos.x)
    turbulence = 0.7 + 0.3 * ti.sin(angle * 12.0)
    
    return ti.Vector([red, green, blue]) * turbulence

# FIXED: Star generation without scope issues
@ti.func
def get_star_color(direction):
    seed = direction.dot(ti.Vector([12.9898, 78.233])) * 43758.5453
    rand_val = ti.sin(seed) * 0.5 + 0.5
    
    star_color = ti.Vector([0.0, 0.0, 0.0])  # Initialize first
    
    if rand_val > 0.997:
        color_val = ti.sin(seed * 0.873) * 0.5 + 0.5
        brightness = 0.6 + 0.4 * ti.sin(seed * 5.0)
        
        if color_val > 0.66:
            star_color = ti.Vector([0.8, 0.8, 1.0]) * brightness  # Blue
        elif color_val > 0.33:
            star_color = ti.Vector([1.0, 1.0, 0.9]) * brightness  # Yellow
        else:
            star_color = ti.Vector([1.0, 0.9, 0.8]) * brightness  # Orange
    
    return star_color

# FIXED: Gravitational lensing without early returns
@ti.func
def apply_gravitational_lensing(pos, ray_dir):
    r = pos.norm()
    new_ray_dir = ray_dir  # Initialize with original direction
    
    if r > 0.1:
        deflection = 1.5 * schwarzschild_radius * (-pos) / (r**3) * 0.5
        new_ray_dir = (ray_dir + deflection).normalized()
    
    return new_ray_dir

# Main rendering function - SIMPLIFIED BUT ADVANCED
@ti.kernel
def render():
    for i, j in pixels:
        # Normalized coordinates with anti-aliasing
        u = (i + ti.random()) / width - 0.5
        v = (j + ti.random()) / height - 0.5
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
        for step in range(512):  # Reduced steps for performance
            if hit_something:
                break
                
            r = pos.norm()
            
            # Event horizon - fucking black
            if r < schwarzschild_radius:
                final_color = ti.Vector([0.0, 0.0, 0.0])
                hit_something = True
                break
                
            # Accretion disk
            disk_r = ti.sqrt(pos.x**2 + pos.z**2)
            if disk_inner <= disk_r <= disk_outer and abs(pos.y) < disk_height:
                disk_color_val = get_disk_color(pos)
                
                # Doppler effect
                view_dir = (camera_pos - pos).normalized()
                rotation_dir = ti.Vector([-pos.z, 0.0, pos.x]).normalized()
                doppler = 1.0 + 0.2 * rotation_dir.dot(view_dir)
                
                final_color = disk_color_val * doppler * intensity
                hit_something = True
                break
            
            # Gravitational lensing
            ray_dir = apply_gravitational_lensing(pos, ray_dir)
            
            # Move ray forward
            pos += ray_dir * 0.8
            intensity *= 0.999
            
            # Background stars
            if r > 150.0:
                star_color = get_star_color(ray_dir)
                if star_color.norm() > 0:
                    final_color = star_color * intensity
                hit_something = True
                break
        
        # Tone mapping
        final_color = ti.sqrt(final_color)
        pixels[i, j] = final_color

# Interactive parameters
bh_mass = 40.0
camera_dist = 70.0

# Main fucking loop
running = True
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
            elif event.key == pygame.K_LEFT:
                camera_dist = max(30.0, camera_dist - 10.0)
            elif event.key == pygame.K_RIGHT:
                camera_dist = min(150.0, camera_dist + 10.0)
            elif event.key == pygame.K_r:
                bh_mass = 20.0 + 60.0 * np.random.random()
    
    # Update parameters
    M = bh_mass
    camera_distance = camera_dist
    schwarzschild_radius = 2 * M
    disk_inner = schwarzschild_radius * 1.5
    disk_outer = schwarzschild_radius * 12.0
    
    # Render that shit
    render()
    
    # Display it
    img_np = pixels.to_numpy()
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    
    # UI info
    font = pygame.font.SysFont('Arial', 16)
    info_text = [
        f"Black Hole Mass: {M:.1f} M☉",
        f"Schwarzschild Radius: {schwarzschild_radius:.1f}",
        "UP/DOWN: Change mass",
        "LEFT/RIGHT: Camera distance",
        "R: Randomize",
        "ESC: Quit"
    ]
    
    for i, text in enumerate(info_text):
        text_surface = font.render(text, True, (255, 255, 255))
        screen.blit(text_surface, (10, 10 + i * 20))
    
    pygame.display.flip()
    clock.tick(30)

pygame.quit()