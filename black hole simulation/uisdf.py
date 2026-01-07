import taichi as ti
import numpy as np
import pygame
import math

# Initialize Taichi with GPU acceleration
ti.init(arch=ti.gpu, default_fp=ti.f32)

# Screen setup
width, height = 1200, 900
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("ADVANCED BLACK HOLE SIMULATION")
clock = pygame.time.Clock()

# Taichi field for pixels
pixels = ti.Vector.field(3, dtype=ti.f32, shape=(width, height))

# Physics parameters
M = 40.0  # Black hole mass (solar masses)
G = 1.0   # Gravitational constant
c = 1.0   # Speed of light

schwarzschild_radius = 2 * G * M / (c ** 2)
photon_sphere = 1.5 * schwarzschild_radius
disk_inner = schwarzschild_radius * 1.5
disk_outer = schwarzschild_radius * 15.0
disk_height = schwarzschild_radius * 0.3

camera_distance = 80.0
max_steps = 1024

# Precompute camera basis vectors
@ti.func
def get_camera_rays(u, v):
    aspect_ratio = width / height
    u *= aspect_ratio
    
    camera_pos = ti.Vector([-camera_distance, 0.0, 0.0])
    look_at = ti.Vector([0.0, 0.0, 0.0])
    up = ti.Vector([0.0, 1.0, 0.0])
    
    forward = (look_at - camera_pos).normalized()
    right = up.cross(forward).normalized()
    up_dir = forward.cross(right).normalized()
    
    ray_dir = (forward + u * right + v * up_dir).normalized()
    return camera_pos, ray_dir

# Star field generation
@ti.func
def get_star_color(direction):
    seed = direction.dot(ti.Vector([12.9898, 78.233, 56.156])) * 43758.5453
    rand_val = ti.sin(seed) * 0.5 + 0.5
    
    if rand_val > 0.997:
        # Different colored stars
        color_seed = ti.sin(seed * 0.873)
        if color_seed > 0.66:
            color = ti.Vector([0.8, 0.8, 1.0])  # Blue
        elif color_seed > 0.33:
            color = ti.Vector([1.0, 1.0, 0.9])  # Yellow
        else:
            color = ti.Vector([1.0, 0.9, 0.8])  # Orange
            
        brightness = 0.6 + 0.4 * ti.sin(seed * 5.0)
        return color * brightness
    return ti.Vector([0.0, 0.0, 0.0])

# Accretion disk with temperature-based colors
@ti.func
def get_disk_color(pos):
    r = ti.sqrt(pos.x**2 + pos.z**2)
    t = (r - disk_inner) / (disk_outer - disk_inner)
    t = ti.max(0.0, ti.min(1.0, t))
    
    # Temperature gradient (hotter near center)
    temperature = 1.0 - t
    
    # Blackbody radiation colors
    if temperature > 0.8:
        color = ti.Vector([1.0, 0.9, 0.8])  # White-hot
    elif temperature > 0.6:
        color = ti.Vector([1.0, 0.8, 0.5])  # Yellow-hot
    elif temperature > 0.4:
        color = ti.Vector([1.0, 0.6, 0.3])  # Orange-hot
    else:
        color = ti.Vector([1.0, 0.4, 0.2])  # Red-hot
    
    # Add turbulence patterns
    angle = ti.atan2(pos.z, pos.x)
    turbulence = 0.7 + 0.3 * ti.sin(angle * 12.0 + r * 0.5)
    return color * turbulence

# Gravitational lensing effect
@ti.func
def apply_gravitational_lensing(pos, ray_dir):
    r = pos.norm()
    new_ray_dir = ray_dir
    
    if r > 0.1:
        # Simplified general relativity effect
        deflection = 1.5 * schwarzschild_radius * (-pos) / (r**3) * 0.5
        new_ray_dir = (ray_dir + deflection).normalized()
    
    return new_ray_dir

# Main rendering function with ray marching
@ti.kernel
def render():
    for i, j in pixels:
        # Calculate normalized coordinates
        u = (i + 0.5) / width - 0.5
        v = (j + 0.5) / height - 0.5
        
        # Get camera rays
        camera_pos, ray_dir = get_camera_rays(u, v)
        
        pos = camera_pos
        color = ti.Vector([0.02, 0.01, 0.03])  # Space background
        intensity = 1.0
        hit_something = False
        
        # Ray marching
        for step in range(max_steps):
            if hit_something:
                break
                
            r = pos.norm()
            
            # Check for event horizon
            if r < schwarzschild_radius:
                color = ti.Vector([0.0, 0.0, 0.0])  # Black hole
                hit_something = True
                break
                
            # Check for accretion disk
            disk_r = ti.sqrt(pos.x**2 + pos.z**2)
            if disk_inner <= disk_r <= disk_outer and abs(pos.y) < disk_height:
                disk_color_val = get_disk_color(pos)
                
                # Doppler effect (blue/red shift)
                view_dir = (camera_pos - pos).normalized()
                rotation_dir = ti.Vector([-pos.z, 0.0, pos.x]).normalized()
                doppler = 1.0 + 0.3 * rotation_dir.dot(view_dir)
                
                color = disk_color_val * doppler * intensity
                hit_something = True
                break
            
            # Apply gravitational lensing
            ray_dir = apply_gravitational_lensing(pos, ray_dir)
            
            # Move ray forward
            pos += ray_dir * 0.8
            intensity *= 0.999  # Light attenuation
            
            # Check if ray escapes to infinity
            if r > 200.0:
                # Add background stars
                star_color = get_star_color(ray_dir)
                if star_color.norm() > 0:
                    color = star_color * intensity
                hit_something = True
                break
        
        # Apply tone mapping and gamma correction
        color = ti.sqrt(color)
        pixels[i, j] = color

# Interactive parameters
bh_mass = 40.0
camera_distance_val = 80.0

# Main loop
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
                camera_distance_val = max(30.0, camera_distance_val - 10.0)
            elif event.key == pygame.K_RIGHT:
                camera_distance_val = min(150.0, camera_distance_val + 10.0)
            elif event.key == pygame.K_r:
                bh_mass = 20.0 + 60.0 * np.random.random()
    
    # Update physics parameters
    M = bh_mass
    camera_distance = camera_distance_val
    schwarzschild_radius = 2 * G * M / (c ** 2)
    photon_sphere = 1.5 * schwarzschild_radius
    disk_inner = schwarzschild_radius * 1.5
    disk_outer = schwarzschild_radius * 15.0
    
    # Render frame
    render()
    
    # Display image
    img_np = pixels.to_numpy()
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    
    # UI information
    font = pygame.font.SysFont('Arial', 16)
    info_text = [
        f"Black Hole Mass: {M:.1f} M☉",
        f"Schwarzschild Radius: {schwarzschild_radius:.1f}",
        f"Camera Distance: {camera_distance:.1f}",
        "UP/DOWN: Change mass",
        "LEFT/RIGHT: Change camera distance",
        "R: Randomize mass",
        "ESC: Quit"
    ]
    
    for i, text in enumerate(info_text):
        text_surface = font.render(text, True, (255, 255, 255))
        screen.blit(text_surface, (10, 10 + i * 20))
    
    pygame.display.flip()
    clock.tick(30)

pygame.quit()