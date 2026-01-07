import taichi as ti
import numpy as np
import pygame

# --- Initialization ---
ti.init(arch=ti.gpu)

# Screen resolution
width, height = 800, 600
screen_res = (width, height)
screen_pixels = ti.Vector.field(3, dtype=ti.f32, shape=screen_res)

# --- Simulation Parameters (ADJUSTED FOR VISIBILITY) ---
M = 30.0  # Mass of the black hole (Increased from 15 to 30)
schwarzschild_radius = 2 * M
event_horizon_sq = schwarzschild_radius**2
disk_inner_radius = schwarzschild_radius * 2.5
disk_outer_radius = schwarzschild_radius * 6.0
camera_pos = ti.Vector([-50.0, 0.0, 0.0])  # Moved camera closer
step_size = 0.5  # Reduced step size for better accuracy
max_steps = 2000  # Increased max steps

# --- Helper function for the GPU Kernel ---
@ti.func
def rand3(n):
    val = ti.sin(n * ti.Vector([12.9898, 4.1414, 23.1234])) * 43758.5453
    return val - ti.floor(val)

# --- The GPU Kernel (The Core Simulation Logic) ---
@ti.kernel
def render():
    for i, j in screen_pixels:
        aspect_ratio = width / height
        uv_x = (i - width / 2.0) / width
        uv_y = (j - height / 2.0) / height
        
        # Camera position and direction
        pos = camera_pos
        d = ti.Vector([1.0, uv_x * aspect_ratio, uv_y]).normalized()
        
        screen_pixels[i, j] = ti.Vector([0.0, 0.0, 0.0])
        
        ray_hit_something = False
        hit_disk = False

        for step in range(max_steps):
            dist_sq = pos.dot(pos)
            
            # Check if ray hit the event horizon
            if dist_sq < event_horizon_sq:
                screen_pixels[i, j] = ti.Vector([0.0, 0.0, 0.0])
                ray_hit_something = True
                break
            
            # Check if ray hit the accretion disk
            disk_dist_sq = pos.x**2 + pos.z**2
            if disk_inner_radius**2 < disk_dist_sq < disk_outer_radius**2 and abs(pos.y) < 0.5:
                # Calculate checker pattern
                checker = (ti.floor(pos.x * 0.1) + ti.floor(pos.z * 0.1)) % 2.0
                color = ti.Vector([1.0, 0.5, 0.1]) * (0.6 + 0.4 * checker)
                screen_pixels[i, j] = color
                ray_hit_something = True
                hit_disk = True
                break
            
            # Calculate gravitational deflection
            r = ti.sqrt(dist_sq)
            if r > 0.0:
                # Simplified gravitational deflection
                deflection_factor = schwarzschild_radius / (2.0 * r)
                d += deflection_factor * (-pos / r) * step_size
            
            # Move ray forward
            pos += d * step_size
            
            # Check if ray escaped to infinity
            if dist_sq > 10000.0:
                # Add stars to background
                if not hit_disk:
                    star_seed = rand3(ti.Vector([uv_x, uv_y, 0.0]) * 1000.0)
                    if star_seed.x > 0.998:  # Sparse stars
                        brightness = star_seed.y * 0.8 + 0.2
                        screen_pixels[i, j] = ti.Vector([1.0, 1.0, 0.9]) * brightness
                ray_hit_something = True
                break

# --- Main Application Loop ---
pygame.init()
screen = pygame.display.set_mode(screen_res)
pygame.display.set_caption("Black Hole Lensing Simulation")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    render()
    
    img_np = screen_pixels.to_numpy()
    
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    pygame.display.flip()

pygame.quit()