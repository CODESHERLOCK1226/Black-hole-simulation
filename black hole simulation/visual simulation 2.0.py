import taichi as ti
import numpy as np
import pygame

# --- Initialization ---
ti.init(arch=ti.cpu)  # Try CPU first for debugging

# Screen resolution
width, height = 400, 300  # Smaller resolution for debugging
screen_res = (width, height)
screen_pixels = ti.Vector.field(3, dtype=ti.f32, shape=screen_res)

# --- Simulation Parameters ---
M = 30.0
schwarzschild_radius = 2 * M
event_horizon_radius = schwarzschild_radius
disk_inner_radius = schwarzschild_radius * 2.5
disk_outer_radius = schwarzschild_radius * 6.0
camera_distance = 50.0

@ti.func
def is_in_disk(pos):
    r_sq = pos.x**2 + pos.z**2
    return (disk_inner_radius**2 <= r_sq <= disk_outer_radius**2) and abs(pos.y) < 1.0

@ti.func
def disk_color(pos):
    checker = (ti.floor(pos.x * 0.1) + ti.floor(pos.z * 0.1)) % 2.0
    return ti.Vector([1.0, 0.5, 0.1]) * (0.6 + 0.4 * checker)

@ti.kernel
def render():
    for i, j in screen_pixels:
        u = (i + 0.5) / width - 0.5
        v = (j + 0.5) / height - 0.5
        aspect_ratio = width / height
        u *= aspect_ratio
        
        camera_pos = ti.Vector([-camera_distance, 0.0, 0.0])
        ray_dir = ti.Vector([1.0, v, u]).normalized()
        
        pos = camera_pos
        color = ti.Vector([0.2, 0.2, 0.3])  # Dark blue background
        
        for step in range(100):
            dist = pos.norm()
            
            if dist < event_horizon_radius:
                color = ti.Vector([0.0, 0.0, 0.0])  # Black hole
                break
                
            if is_in_disk(pos):
                color = disk_color(pos)
                break
                
            center_dir = -pos.normalized()
            bend_strength = 0.5 * schwarzschild_radius / (dist + 0.1)
            ray_dir += bend_strength * center_dir
            ray_dir = ray_dir.normalized()
            pos += ray_dir * 0.5
            
            if dist > 80.0:
                break
        
        screen_pixels[i, j] = color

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
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    render()
    
    img_np = screen_pixels.to_numpy()
    pygame.surfarray.blit_array(screen, (np.clip(img_np, 0, 1) * 255).astype(np.uint8))
    pygame.display.flip()
    clock.tick(30)

pygame.quit()