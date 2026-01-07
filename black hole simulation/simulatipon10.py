import taichi as ti
import numpy as np
import pygame
import math

# Initialize with GPU for performance
ti.init(arch=ti.gpu, default_fp=ti.f32)

# Screen setup
width, height = 1200, 900
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("REALISTIC BLACK HOLE SIMULATION")
clock = pygame.time.Clock()

# Taichi field
pixels = ti.Vector.field(3, dtype=ti.f32, shape=(width, height))

# Physics parameters
M = 40.0  # Black hole mass
G = 1.0   # Gravitational constant
c = 1.0   # Speed of light

schwarzschild_radius = 2 * G * M / (c ** 2)
photon_sphere = 1.5 * schwarzschild_radius
disk_inner = schwarzschild_radius * 1.8
disk_outer = schwarzschild_radius * 12.0
disk_height = schwarzschild_radius * 0.4

camera_distance = 80.0
max_steps = 2048

# Star texture
@ti.func
def get_star_color(direction):
    seed = direction.dot(ti.Vector([12.9898, 78.233, 56.156])) * 43758.5453
    rand_val = ti.fract(ti.sin(seed) * 43758.5453)
    
    if rand_val > 0.998:
        # Different colored stars
        color_seed = ti.fract(seed * 0.717)
        if color_seed > 0.75:
            color = ti.Vector([0.8, 0.8, 1.0])  # Blue
        elif color_seed > 0.5:
            color = ti.Vector([1.0, 1.0, 0.9])  # Yellow
        elif color_seed > 0.25:
            color = ti.Vector([1.0, 0.9, 0.8])  # Orange
        else:
            color = ti.Vector([1.0, 0.8, 0.8])  # Red
            
        brightness = 0.7 + 0.3 * ti.fract(seed * 0.317)
        return color * brightness
    return ti.Vector([0.0, 0.0, 0.0])

# Accretion disk texture
@ti.func
def get_disk_color(pos):
    r = ti.sqrt(pos.x**2 + pos.z**2)
    t = (r - disk_inner) / (disk_outer - disk_inner)
    t = ti.max(0.0, ti.min(1.0, t))
    
    # Temperature-based colors (hotter near center)
    temperature = 1.0 - t
    
    # Blackbody radiation approximation
    if temperature > 0.8:
        color = ti.Vector([1.0, 0.9, 0.8])  # White-hot
    elif temperature > 0.6:
        color = ti.Vector([1.0, 0.8, 0.5])  # Yellow-hot
    elif temperature > 0.4:
        color = ti.Vector([1.0, 0.6, 0.3])  # Orange-hot
    else:
        color = ti.Vector([1.0, 0.4, 0.2])  # Red-hot
    
    # Add turbulence
    angle = ti.atan2(pos.z, pos.x)
    turbulence = 0.7 + 0.3 * ti.sin(angle * 12.0 + r * 0.5)
    return color * turbulence

# Gravitational lensing - Schwarzschild metric
@ti.func
def gravitate(pos, direction):
    r = pos.norm()
    if r > 0.001:
        # Christoffel symbols for light bending
        deflection = 1.5 * schwarzschild_radius * (-pos) / (r**3)
        return (direction + deflection * 0.5).normalized()
    return direction

# Main raymarching function
@ti.kernel
def render():
    for i, j in pixels:
        # Camera setup
        uv_x = (i + 0.5) / width - 0.5
        uv_y = (j + 0.5) / height - 0.5
        aspect_ratio = width / height
        uv_x *= aspect_ratio
        
        camera_pos = ti.Vector([-camera_distance, 0.0, 0.0])
        ray_dir = ti.Vector([1.0, uv_y, uv_x]).normalized()
        
        pos = camera_pos
        color = ti.Vector([0.02, 0.01, 0.03])  # Space background
        intensity = 1.0
        
        # Ray marching
        for step in range(max_steps):
            r = pos.norm()
            
            # Event horizon
            if r < schwarzschild_radius:
                color = ti.Vector([0.0, 0.0, 0.0])
                break
            
            # Accretion disk
            disk_r = ti.sqrt(pos.x**2 + pos.z**2)
            if disk_inner <= disk_r <= disk_outer and abs(pos.y) < disk_height:
                disk_color_val = get_disk_color(pos)
                
                # Doppler effect (blue/red shift)
                view_dir = (camera_pos - pos).normalized()
                rotation_dir = ti.Vector([-pos.z, 0.0, pos.x]).normalized()
                doppler = 1.0 + 0.3 * rotation_dir.dot(view_dir)
                
                color = disk_color_val * doppler * intensity
                break
            
            # Gravitational lensing
            ray_dir = gravitate(pos, ray_dir)
            
            # Move ray
            pos += ray_dir * 0.8
            intensity *= 0.999
            
            # Background stars
            if r > 150.0:
                star_color = get_star_color(ray_dir)
                if star_color.norm() > 0:
                    color = star_color * intensity
                break
        
        # Tone mapping
        color = ti.sqrt(color)
        pixels[i, j] = color

# Interactive parameters
bh_mass = 40.0
camera_rot = 0.0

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
                camera_rot -= 0.1
            elif event.key == pygame.K_RIGHT:
                camera_rot += 0.1

    # Update physics parameters
    M = bh_mass
    schwarzschild_radius = 2 * G * M / (c ** 2)
    photon_sphere = 1.5 * schwarzschild_radius
    disk_inner = schwarzschild_radius * 1.8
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
        "LEFT/RIGHT: Rotate view",
        "ESC: Quit"
    ]
    
    for i, text in enumerate(info_text):
        text_surface = font.render(text, True, (255, 255, 255))
        screen.blit(text_surface, (10, 10 + i * 20))
    
    pygame.display.flip()
    clock.tick(30)

pygame.quit()