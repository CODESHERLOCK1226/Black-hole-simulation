import taichi as ti
import numpy as np
import pygame

# --- Initialization ---
ti.init(arch=ti.gpu)  # Now we can try GPU again

# Screen resolution
width, height = 1000, 800
screen_res = (width, height)
screen_pixels = ti.Vector.field(3, dtype=ti.f32, shape=screen_res)

# --- Simulation Parameters ---
M = 40.0  # Mass of the black hole
schwarzschild_radius = 2 * M
event_horizon_radius = schwarzschild_radius
photon_sphere_radius = 1.5 * schwarzschild_radius

disk_inner_radius = schwarzschild_radius * 1.5
disk_outer_radius = schwarzschild_radius * 12.0
disk_height = schwarzschild_radius * 0.4

camera_distance = 70.0
max_steps = 1024
step_size = 0.8

# --- Improved Disk Color Function ---
@ti.func
def get_disk_color(pos):
    # Calculate distance from center in disk plane
    r = ti.sqrt(pos.x**2 + pos.z**2)
    
    # Normalized radial position
    t = (r - disk_inner_radius) / (disk_outer_radius - disk_inner_radius)
    t = ti.max(0.0, ti.min(1.0, t))
    
    # Temperature gradient (hotter near the center)
    temperature = 1.0 - t
    
    # Realistic blackbody radiation colors
    # Blue-white (hottest) to red (coolest)
    red = ti.min(1.0, 0.8 + 0.4 * temperature)
    green = ti.min(1.0, 0.4 + 0.6 * temperature * temperature)
    blue = ti.min(1.0, 0.6 + 0.6 * temperature * temperature * temperature)
    
    result_color = ti.Vector([red, green, blue])
    
    # Add turbulence patterns
    angle = ti.atan2(pos.z, pos.x)
    turbulence = 0.7 + 0.3 * ti.sin(angle * 15.0 + r * 0.8) * ti.cos(r * 1.2)
    
    return result_color * turbulence

# --- Improved Gravitational Lensing ---
@ti.func
def apply_gravitational_lensing(pos, ray_dir):
    r = pos.norm()
    new_ray_dir = ray_dir
    
    # Only apply lensing if not too close to center
    if r > 1e-5:
        # Schwarzschild metric approximation
        rs = schwarzschild_radius
        deflection = 1.5 * rs * (-pos) / (r * r * r) * step_size
        new_ray_dir = (ray_dir + deflection).normalized()
    
    return new_ray_dir

# --- Improved Star Field ---
@ti.func
def generate_star(direction):
    # Use direction to seed random star positions
    seed = direction.dot(ti.Vector([12.9898, 78.233, 45.164])) * 43758.5453
    rand_val = ti.sin(seed) * 0.5 + 0.5
    
    star_color = ti.Vector([0.0, 0.0, 0.0])
    
    if rand_val > 0.996:  # Sparse stars
        # Star color variations
        color_seed = ti.sin(seed * 0.873)
        if color_seed > 0.66:
            star_color = ti.Vector([0.8, 0.8, 1.0])  # Blue
        elif color_seed > 0.33:
            star_color = ti.Vector([1.0, 1.0, 0.9])  # Yellow
        else:
            star_color = ti.Vector([1.0, 0.9, 0.8])  # Orange
            
        brightness = 0.6 + 0.4 * ti.sin(seed * 5.0)
        star_color = star_color * brightness
    
    return star_color

# --- Main Rendering Function ---
@ti.kernel
def render():
    for i, j in screen_pixels:
        # Calculate ray direction with anti-aliasing
        u = (i + ti.random()) / width - 0.5
        v = (j + ti.random()) / height - 0.5
        aspect_ratio = width / height
        u *= aspect_ratio
        
        # Camera setup
        camera_pos = ti.Vector([-camera_distance, 0.0, 0.0])
        ray_dir = ti.Vector([1.0, v, u]).normalized()
        
        # Initialize ray
        pos = camera_pos
        final_color = ti.Vector([0.0, 0.0, 0.0])
        intensity = 1.0
        hit_something = False
        
        # Ray marching
        for step in range(max_steps):
            if hit_something:
                break
                
            r = pos.norm()
            
            # Check for event horizon
            if r < event_horizon_radius:
                final_color = ti.Vector([0.0, 0.0, 0.0])
                hit_something = True
                break
                
            # Check for accretion disk intersection
            disk_r = ti.sqrt(pos.x**2 + pos.z**2)
            if disk_inner_radius <= disk_r <= disk_outer_radius and abs(pos.y) < disk_height:
                # Get disk color with Doppler effect
                disk_color_val = get_disk_color(pos)
                
                # Simple Doppler effect (blue shift on approaching side)
                view_dir = (camera_pos - pos).normalized()
                disk_rot_dir = ti.Vector([-pos.z, 0.0, pos.x]).normalized()
                doppler = 1.0 + 0.2 * disk_rot_dir.dot(view_dir)
                
                final_color = disk_color_val * doppler * intensity
                hit_something = True
                break
                
            # Apply gravitational lensing
            ray_dir = apply_gravitational_lensing(pos, ray_dir)
            
            # Move along the ray
            pos += ray_dir * step_size
            
            # Light intensity attenuation
            intensity *= 0.998
            
            # Check if ray escapes to infinity
            if r > 300.0:
                # Add background stars
                star_color = generate_star(ray_dir)
                if star_color.norm() > 0:
                    final_color = star_color * intensity
                else:
                    # Deep space glow
                    final_color = ti.Vector([0.02, 0.015, 0.03]) * intensity
                hit_something = True
                break
        
        # Apply tone mapping and gamma correction
        final_color = ti.sqrt(final_color)
        screen_pixels[i, j] = final_color

# --- Main Application Loop ---
pygame.init()
screen = pygame.display.set_mode(screen_res)
pygame.display.set_caption("Advanced Black Hole Simulation")
clock = pygame.time.Clock()

# Font for information
font = pygame.font.SysFont('Arial', 16)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    # Render the scene
    render()
    
    # Display the image
    img_np = screen_pixels.to_numpy()
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    
    # Display information
    info_text = f"Black Hole Mass: {M} M☉ | Schwarzschild Radius: {schwarzschild_radius:.1f}"
    text_surface = font.render(info_text, True, (255, 255, 255))
    screen.blit(text_surface, (10, 10))
    
    pygame.display.flip()
    clock.tick(30)

pygame.quit()