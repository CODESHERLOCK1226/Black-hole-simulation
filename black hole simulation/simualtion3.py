import taichi as ti
import numpy as np
import pygame
import math

# --- Initialization ---
ti.init(arch=ti.gpu, default_fp=ti.f64)

# Screen resolution
width, height = 1200, 900
screen_res = (width, height)
screen_pixels = ti.Vector.field(3, dtype=ti.f32, shape=screen_res)

# --- Simulation Parameters ---
M = 30.0  # Mass of the black hole
G = 1.0   # Gravitational constant
c = 1.0   # Speed of light

schwarzschild_radius = 2 * G * M / (c**2)
event_horizon_radius = schwarzschild_radius
photon_sphere_radius = 1.5 * schwarzschild_radius

disk_inner_radius = schwarzschild_radius * 1.5
disk_outer_radius = schwarzschild_radius * 15.0
disk_height = schwarzschild_radius * 0.3

camera_distance = 80.0
max_steps = 1024
step_size = 0.8

# Camera parameters
camera_pos = ti.Vector([-camera_distance, 0.0, 0.0])
look_at = ti.Vector([0.0, 0.0, 0.0])
up_vector = ti.Vector([0.0, 1.0, 0.0])

# Precompute camera basis vectors
@ti.func
def get_camera_basis():
    forward = (look_at - camera_pos).normalized()
    right = up_vector.cross(forward).normalized()
    up = forward.cross(right).normalized()
    return forward, right, up

# Disk texture with realistic temperature gradient
@ti.func
def disk_texture(pos):
    # Calculate distance from center in disk plane
    r = ti.sqrt(pos.x**2 + pos.z**2)
    
    # Normalized radial position (0 at inner edge, 1 at outer edge)
    t = (r - disk_inner_radius) / (disk_outer_radius - disk_inner_radius)
    t = ti.max(0.0, ti.min(1.0, t))
    
    # Temperature gradient (hotter near the center)
    temperature = 1.0 - t  # Higher temperature near center
    
    # Color based on temperature (blackbody radiation approximation)
    if temperature > 0.8:
        color = ti.Vector([1.0, 0.9, 0.8])  # White-hot
    elif temperature > 0.6:
        color = ti.Vector([1.0, 0.8, 0.5])  # Yellow-hot
    elif temperature > 0.4:
        color = ti.Vector([1.0, 0.6, 0.3])  # Orange-hot
    elif temperature > 0.2:
        color = ti.Vector([1.0, 0.4, 0.2])  # Red-hot
    else:
        color = ti.Vector([0.8, 0.3, 0.1])  # Dark red
    
    # Add some turbulence/variation
    angle = ti.atan2(pos.z, pos.x)
    turbulence = 0.8 + 0.2 * ti.sin(angle * 8.0 + r * 0.5)
    
    return color * turbulence

# Gravitational deflection using simplified General Relativity
@ti.func
def calculate_deflection(pos, vel):
    r = pos.norm()
    if r < 1e-10:
        return vel
    
    # Simplified GR deflection (proportional to 1/r^2)
    rs = schwarzschild_radius
    deflection_strength = 1.5 * rs / (r * r)
    
    # Deflect toward center
    center_dir = -pos.normalized()
    deflection = deflection_strength * center_dir * step_size
    
    return vel + deflection

# Generate realistic star field
@ti.func
def generate_star(direction):
    # Use direction to seed random star positions
    seed = direction.dot(ti.Vector([12.9898, 78.233, 56.156])) * 43758.5453
    rand_val = ti.fract(ti.sin(seed) * 43758.5453)
    
    if rand_val > 0.997:  # Sparse stars
        # Star color variations (blue, white, yellow, red)
        color_seed = ti.fract(seed * 0.717)
        color_choice = ti.floor(color_seed * 4.0)
        
        if color_choice == 0:
            color = ti.Vector([0.8, 0.8, 1.0])  # Blue
        elif color_choice == 1:
            color = ti.Vector([1.0, 1.0, 1.0])  # White
        elif color_choice == 2:
            color = ti.Vector([1.0, 1.0, 0.8])  # Yellow
        else:
            color = ti.Vector([1.0, 0.8, 0.8])  # Red
            
        brightness = 0.7 + 0.3 * ti.fract(seed * 0.317)
        return color * brightness
    return ti.Vector([0.0, 0.0, 0.0])

# Main rendering function
@ti.kernel
def render():
    for i, j in screen_pixels:
        # Get camera basis vectors
        forward, right, up = get_camera_basis()
        
        # Calculate ray direction
        uv_x = (i + 0.5) / width - 0.5
        uv_y = (j + 0.5) / height - 0.5
        aspect_ratio = width / height
        ray_dir = (forward + uv_x * right * aspect_ratio + uv_y * up).normalized()
        
        # Initialize ray
        pos = camera_pos
        color = ti.Vector([0.0, 0.0, 0.0])  # Start with black
        ray_active = True
        
        # Ray marching
        for step in range(max_steps):
            if not ray_active:
                break
                
            r = pos.norm()
            
            # Check for event horizon
            if r < event_horizon_radius:
                color = ti.Vector([0.0, 0.0, 0.0])  # Black hole
                ray_active = False
                break
                
            # Check for accretion disk intersection
            disk_r = ti.sqrt(pos.x**2 + pos.z**2)
            if disk_inner_radius <= disk_r <= disk_outer_radius and abs(pos.y) < disk_height:
                # Get disk color
                disk_color = disk_texture(pos)
                
                # Add Doppler effect (blue shift on approaching side)
                view_dir = (camera_pos - pos).normalized()
                disk_velocity_dir = ti.Vector([-pos.z, 0.0, pos.x]).normalized()  # Tangential velocity
                doppler = 1.0 + 0.3 * disk_velocity_dir.dot(view_dir)
                
                color = disk_color * doppler
                ray_active = False
                break
                
            # Apply gravitational deflection
            ray_dir = calculate_deflection(pos, ray_dir).normalized()
            
            # Move along the ray
            pos += ray_dir * step_size
            
            # Check if ray escapes to infinity
            if r > 500.0:
                # Add background stars
                star_color = generate_star(ray_dir)
                if star_color.norm() > 0:
                    color = star_color
                else:
                    # Deep space glow
                    color = ti.Vector([0.02, 0.01, 0.03])
                ray_active = False
                break
        
        # Apply gamma correction
        color = ti.sqrt(color)
        screen_pixels[i, j] = color

# --- Main Application Loop ---
pygame.init()
screen = pygame.display.set_mode(screen_res, pygame.HWSURFACE | pygame.DOUBLEBUF)
pygame.display.set_caption("Realistic Black Hole Simulation")
clock = pygame.time.Clock()

# Font for information display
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
    info_text = f"Black Hole Mass: {M} | Schwarzschild Radius: {schwarzschild_radius:.2f}"
    text_surface = font.render(info_text, True, (255, 255, 255))
    screen.blit(text_surface, (10, 10))
    
    pygame.display.flip()
    clock.tick(30)

pygame.quit()