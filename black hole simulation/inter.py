import pygame
import numpy as np
import math
import random
from pygame.locals import *

# Initialize Pygame
pygame.init()
WIDTH, HEIGHT = 1200, 900
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Interstellar Black Hole Simulation")

# Physics constants
G = 6.67430e-11  # Gravitational constant
C = 299792458.0  # Speed of light
M_sun = 1.989e30  # Solar mass

# Black hole parameters (Gargantua from Interstellar)
bh_mass = 100e6 * M_sun  # 100 million solar masses
schwarzschild_radius = 2 * G * bh_mass / (C**2)
gravitational_radius = G * bh_mass / (C**2)
iskowski_radius = 6 * G * bh_mass / (C**2)  # Innermost stable circular orbit

# Scale factor to make the black hole visible on screen
scale_factor = 1e-7  # Adjusted to make the black hole visible

# Camera settings
camera_distance = 200 * gravitational_radius
camera_angle = 0
camera_elevation = math.radians(15)

# Simulation control
running = True
paused = False
time_scale = 1.0
last_frame = 0.0

# Create surfaces for effects
disk_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
lensing_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

# Star field
stars = []
for _ in range(500):
    angle = random.uniform(0, 2 * math.pi)
    dist = random.uniform(0.8, 1.0) * WIDTH/2
    brightness = random.uniform(0.5, 1.0)
    stars.append((angle, dist, brightness))

def draw_black_hole(screen, time):
    # Clear the screen
    screen.fill((0, 0, 0))
    
    # Draw star field
    for angle, dist, brightness in stars:
        x = WIDTH/2 + dist * math.cos(angle + time * 0.0001)
        y = HEIGHT/2 + dist * math.sin(angle + time * 0.0001)
        color_val = int(255 * brightness)
        pygame.draw.circle(screen, (color_val, color_val, color_val), (int(x), int(y)), 1)
    
    # Calculate black hole position (center of screen)
    bh_x, bh_y = WIDTH/2, HEIGHT/2
    
    # Draw gravitational lensing effect (Einstein ring)
    for i in range(5):
        radius = int((schwarzschild_radius * scale_factor) + i * 15)  # FIXED: Convert to int
        alpha = 100 - i * 20
        color = (40, 40, 60)  # Removed alpha from color tuple
        pygame.draw.circle(screen, color, (int(bh_x), int(bh_y)), radius, 1)
    
    # Draw photon sphere
    photon_radius = int(1.5 * schwarzschild_radius * scale_factor)  # FIXED: Convert to int
    pygame.draw.circle(screen, (80, 80, 120), (int(bh_x), int(bh_y)), photon_radius, 1)
    
    # Draw event horizon (black hole itself)
    event_horizon_radius = int(schwarzschild_radius * scale_factor)  # FIXED: Convert to int
    pygame.draw.circle(screen, (0, 0, 0), (int(bh_x), int(bh_y)), event_horizon_radius)
    
    # Draw accretion disk
    draw_accretion_disk(screen, bh_x, bh_y, time)
    
    # Draw gravitational lensing effects on background stars
    draw_gravitational_lensing(screen, bh_x, bh_y)

def draw_accretion_disk(screen, center_x, center_y, time):
    # Clear the disk surface
    disk_surface.fill((0, 0, 0, 0))
    
    # Draw the accretion disk
    inner_radius = int(1.5 * schwarzschild_radius * scale_factor)  # FIXED: Convert to int
    outer_radius = int(6 * schwarzschild_radius * scale_factor)    # FIXED: Convert to int
    
    for r in range(inner_radius, outer_radius, 2):
        # Calculate color based on temperature (blue is hotter)
        t = (r - inner_radius) / (outer_radius - inner_radius)
        blue = int(255 * (1 - t))
        red = int(255 * t)
        green = int(128 * t)
        
        # Draw the ring on the disk surface (which supports alpha)
        pygame.draw.circle(disk_surface, (red, green, blue, 200), 
                          (WIDTH//2, HEIGHT//2), r, 1)
        
        # Add some bright spots (hot regions)
        if random.random() < 0.1:
            angle = random.uniform(0, 2 * math.pi)
            spot_x = center_x + r * math.cos(angle)
            spot_y = center_y + r * math.sin(angle)
            pygame.draw.circle(disk_surface, (255, 255, 200, 255), 
                              (int(spot_x), int(spot_y)), 3)
    
    # Draw the Doppler effect (brighter on approaching side)
    for angle in np.linspace(0, 2 * math.pi, 100):
        # Calculate Doppler factor (1 + v/c) for relativistic effects
        doppler_factor = 1.0 + 0.6 * math.cos(angle)
        
        # Draw brighter on approaching side
        if math.cos(angle) > 0:
            r = outer_radius - 5
            x = center_x + r * math.cos(angle)
            y = center_y + r * math.sin(angle)
            pygame.draw.circle(disk_surface, (255, 200, 100, 255), 
                              (int(x), int(y)), 4)
    
    # Blit the disk surface onto the screen
    screen.blit(disk_surface, (0, 0))

def draw_gravitational_lensing(screen, bh_x, bh_y):
    # Clear the lensing surface
    lensing_surface.fill((0, 0, 0, 0))
    
    # Draw distorted background (gravitational lensing)
    for angle, dist, brightness in stars:
        # Calculate original star position
        orig_x = WIDTH/2 + dist * math.cos(angle)
        orig_y = HEIGHT/2 + dist * math.sin(angle)
        
        # Calculate vector from black hole to star
        dx = orig_x - bh_x
        dy = orig_y - bh_y
        distance = math.sqrt(dx*dx + dy*dy)
        
        # Apply gravitational lensing (light bending)
        if distance > schwarzschild_radius * scale_factor:
            # Calculate deflection angle (simplified)
            deflection = 4 * G * bh_mass / (C**2 * distance * 1000)
            
            # Calculate new position
            new_x = orig_x + deflection * dx
            new_y = orig_y + deflection * dy
            
            # Draw the lensed star on the lensing surface
            color_val = int(255 * brightness)
            pygame.draw.circle(lensing_surface, (color_val, color_val, color_val, 200), 
                              (int(new_x), int(new_y)), 2)
            
            # Draw multiple images for strong lensing
            if distance < 2 * schwarzschild_radius * scale_factor:
                for i in range(1, 4):
                    angle_offset = i * math.pi / 2
                    new_x2 = orig_x + deflection * dx * math.cos(angle_offset)
                    new_y2 = orig_y + deflection * dy * math.sin(angle_offset)
                    pygame.draw.circle(lensing_surface, (color_val, color_val, color_val, 150), 
                                      (int(new_x2), int(new_y2)), 1)
    
    # Blit the lensing surface onto the screen
    screen.blit(lensing_surface, (0, 0))

def draw_ui(screen, time):
    font = pygame.font.SysFont('Arial', 16)
    
    # Display black hole information
    info_text = [
        f"Black Hole Mass: {bh_mass/M_sun:.1e} Solar Masses",
        f"Schwarzschild Radius: {schwarzschild_radius/1000:.1f} km",
        f"Gravitational Radius: {gravitational_radius/1000:.1f} km",
        f"ISCO: {iskowski_radius/1000:.1f} km",
        "",
        "Controls:",
        "P: Pause/Resume simulation",
        "+/-: Adjust time scale",
        "R: Reset view",
        "ESC: Quit"
    ]
    
    for i, text in enumerate(info_text):
        text_surface = font.render(text, True, (255, 255, 255))
        screen.blit(text_surface, (20, 20 + i * 25))
    
    # Display time scale
    time_text = f"Time Scale: {time_scale:.1f}x"
    time_surface = font.render(time_text, True, (255, 255, 255))
    screen.blit(time_surface, (WIDTH - 200, 20))
    
    # Display pause status
    if paused:
        pause_text = "PAUSED"
        pause_surface = font.render(pause_text, True, (255, 100, 100))
        screen.blit(pause_surface, (WIDTH - 200, 50))

# Main game loop
clock = pygame.time.Clock()
start_time = pygame.time.get_ticks()

while running:
    current_time = pygame.time.get_ticks()
    elapsed_time = (current_time - start_time) * time_scale
    
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_p:
                paused = not paused
            elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                time_scale *= 1.5
            elif event.key == pygame.K_MINUS:
                time_scale /= 1.5
                time_scale = max(0.1, time_scale)
            elif event.key == pygame.K_r:
                # Reset view
                camera_distance = 200 * gravitational_radius
                camera_angle = 0
                camera_elevation = math.radians(15)
    
    # Update camera position if not paused
    if not paused:
        camera_angle += 0.001 * time_scale
    
    # Draw the black hole
    draw_black_hole(screen, elapsed_time)
    
    # Draw UI
    draw_ui(screen, elapsed_time)
    
    # Update display
    pygame.display.flip()
    clock.tick(60)

pygame.quit()