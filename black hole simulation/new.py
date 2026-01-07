import taichi as ti
import numpy as np
import pygame
import math

# --- Initialization ---
ti.init(arch=ti.gpu)

# Screen resolution
width, height = 800, 600
screen_res = (width, height)
screen_pixels = ti.Vector.field(3, dtype=ti.f32, shape=screen_res)

# --- Simulation Parameters ---
M = 30.0  # Mass of the black hole
schwarzschild_radius = 2 * M
event_horizon_radius = schwarzschild_radius

disk_inner_radius = schwarzschild_radius * 1.5
disk_outer_radius = schwarzschild_radius * 10.0
disk_height = schwarzschild_radius * 0.3

camera_distance = 60.0
max_steps = 512
step_size = 1.0

# Disk color function
@ti.func
def get_disk_color(pos):
    # Calculate distance from center in disk plane
    r = ti.sqrt(pos.x**2 + pos.z**2)
    
    # Normalized radial position
    t = (r - disk_inner_radius) / (disk_outer_radius - disk_inner_radius)
    t = ti.max(0.0, ti.min(1.0, t))
    
    # Temperature gradient (hotter near the center)
    temperature = 1.0 - t
    
    # Color based on temperature
    if temperature > 0.8:
        result_color = ti.Vector([1.0, 0.9, 0.8])  # White-hot
    elif temperature > 0.6:
        result_color = ti.Vector([1.0, 0.8, 0.5])  # Yellow-hot
    elif temperature > 0.4:
        result_color = ti.Vector([1.0, 0.6, 0.3])  # Orange-hot
    elif temperature > 0.2:
        result_color = ti.Vector([1.0, 0.4, 0.2])  # Red-hot
    else:
        result_color = ti.Vector([0.8, 0.3, 0.1])  # Dark red
    
    # Add some turbulence/variation
    angle = ti.atan2(pos.z, pos.x)
    turbulence = 0.8 + 0.2 * ti.sin(angle * 8.0)
    
    return result_color * turbulence

# Gravitational deflection
@ti.func
def calculate_deflection(pos, vel):
    r = pos.norm()
    if r < 1e-10:
        return vel
    
    # Deflect toward center
    deflection_strength = 1.5 * schwarzschild_radius / (r * r + 0.1)
    center_dir = -pos.normalized()
    deflection = deflection_strength * center_dir * step_size
    
    return vel + deflection

# Generate stars
@ti.func
def generate_star(direction):
    seed = direction.dot(ti.Vector([12.9898, 78.233, 56.156])) * 43758.5453
    rand_val = ti.fract(ti.sin(seed) * 43758.5453)
    
    if rand_val > 0.997:
        color_seed = ti.fract(seed * 0.717)
        color_choice = ti.floor(color_seed * 4.0)
        
        if color_choice == 0:
            star_color = ti.Vector([0.8, 0.8, 1.0])  # Blue
        elif color_choice == 1:
            star_color = ti.Vector([1.0, 1.0, 1.0])  # White
        elif color_choice == 2:
            star_color = ti.Vector([1.0, 1.0, 0.8])  # Yellow
        else:
            star_color = ti.Vector([1.0, 0.8, 0.8])  # Red
            
        brightness = 0.7 + 0.3 * ti.fract(seed * 0.317)
        return star_color * brightness
    return ti.Vector([0.0, 0.0, 0.0])

# Main rendering function
@ti.kernel
def render():
    for i, j in screen_pixels:
        # Calculate ray direction
        u = (i + 0.5) / width - 0.5
        v = (j + 0.5) / height - 0.5
        aspect_ratio = width / height
        u *= aspect_ratio
        
        # Camera position and direction
        camera_pos = ti.Vector([-camera_distance, 0.0, 0.0])
        ray_dir = ti.Vector([1.0, v, u]).normalized()
        
        # Initialize ray
        pos = camera_pos
        final_color = ti.Vector([0.0, 0.0, 0.0])
        ray_active = True
        
        # Ray marching
        for step in range(max_steps):
            if not ray_active:
                break
                
            r = pos.norm()
            
            # Check for event horizon
            if r < event_horizon_radius:
                final_color = ti.Vector([0.0, 0.0, 0.0])
                ray_active = False
                break
                
            # Check for accretion disk intersection
            disk_r = ti.sqrt(pos.x**2 + pos.z**2)
            if disk_inner_radius <= disk_r <= disk_outer_radius and abs(pos.y) < disk_height:
                # Get disk color
                disk_color_val = get_disk_color(pos)
                final_color = disk_color_val
                ray_active = False
                break
                
            # Apply gravitational deflection
            ray_dir = calculate_deflection(pos, ray_dir).normalized()
            
            # Move along the ray
            pos += ray_dir * step_size
            
            # Check if ray escapes to infinity
            if r > 200.0:
                # Add background stars
                star_color = generate_star(ray_dir)
                if star_color.norm() > 0:
                    final_color = star_color
                else:
                    # Deep space glow
                    final_color = ti.Vector([0.02, 0.01, 0.03])
                ray_active = False
                break
        
        # Apply gamma correction
        final_color = ti.sqrt(final_color)
        screen_pixels[i, j] = final_color

# --- Main Application Loop ---
pygame.init()
screen = pygame.display.set_mode(screen_res)
pygame.display.set_caption("Black Hole Simulation")
clock = pygame.time.Clock()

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
    
    pygame.display.flip()
    clock.tick(30)

pygame.quit()