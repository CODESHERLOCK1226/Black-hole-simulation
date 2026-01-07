import taichi as ti
import numpy as np
import pygame

# --- Initialization ---
ti.init(arch=ti.gpu)

# Screen resolution
width, height = 800, 600
screen_res = (width, height)
screen_pixels = ti.Vector.field(3, dtype=ti.f32, shape=screen_res)

# --- Simulation Parameters ---
M = 30.0
schwarzschild_radius = 2 * M
event_horizon_sq = schwarzschild_radius**2
disk_inner_radius = schwarzschild_radius * 2.5
disk_outer_radius = schwarzschild_radius * 6.0
camera_pos = ti.Vector([-200.0, 0.0, 0.0])
step_size = 1.0
max_steps = 1000

# --- Helper function ---
@ti.func
def rand3(n):
    val = ti.sin(n * ti.Vector([12.9898, 4.1414, 23.1234])) * 43758.5453
    return val - ti.floor(val)

# --- The GPU Kernel ---
@ti.kernel
def render():
    for i, j in screen_pixels:
        aspect_ratio = width / height
        uv_x = (i - width / 2.0) / width
        uv_y = (j - height / 2.0) / height
        
        pos = camera_pos
        d = ti.Vector([1.0, uv_y * 2.0, uv_x * 2.0 * aspect_ratio]).normalized()
        
        screen_pixels[i, j] = ti.Vector([0.0, 0.0, 0.0])
        ray_hit_something = False

        for step in range(max_steps):
            dist_sq = pos.dot(pos)
            
            if dist_sq < event_horizon_sq:
                screen_pixels[i, j] = ti.Vector([0.0, 0.0, 0.0])
                ray_hit_something = True
                break

            if pos.y * (pos + d * step_size).y < 0:
                intersect_pos = pos - d * (pos.y / d.y)
                intersect_dist_sq = intersect_pos.x**2 + intersect_pos.z**2
                
                if disk_inner_radius**2 < intersect_dist_sq < disk_outer_radius**2:
                    checker = (ti.floor(intersect_pos.x * 0.05) + ti.floor(intersect_pos.z * 0.05)) % 2.0
                    color = ti.Vector([1.0, 0.5, 0.1]) * (0.6 + 0.4 * checker)
                    screen_pixels[i, j] = color
                    ray_hit_something = True
                    break
            
            # --- DEBUGGING STEP ---
            # The complex gravitational lensing formula is temporarily disabled.
            # We are now just moving the ray in a straight line.
            pos += step_size * d.normalized()

            if dist_sq > 500**2:
                star_seed = rand3(d * 1000.0)
                if star_seed.x > 0.995:
                    brightness = star_seed.y * 0.8 + 0.2
                    screen_pixels[i, j] = ti.Vector([1.0, 1.0, 0.9]) * brightness
                ray_hit_something = True
                break
        
        if not ray_hit_something:
            screen_pixels[i, j] = ti.Vector([0.0, 0.0, 0.0])

# --- Main Application Loop ---
pygame.init()
screen = pygame.display.set_mode(screen_res)
pygame.display.set_caption("Black Hole Lensing Simulation (DEBUG - NO GRAVITY)")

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