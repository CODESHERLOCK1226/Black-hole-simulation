import pygame
import math
import random
import numpy as np
from pygame.locals import *

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 1000, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("3D Gravity Simulation")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)

# Physics constants
G = 6.6743e-11  # Gravitational constant
C = 299792458.0  # Speed of light
INIT_MASS = 10**22
SIZE_RATIO = 30000.0

# Camera settings
camera_pos = np.array([0.0, 1000.0, 5000.0])
camera_front = np.array([0.0, 0.0, -1.0])
camera_up = np.array([0.0, 1.0, 0.0])
yaw = -90.0
pitch = 0.0
last_x, last_y = WIDTH / 2, HEIGHT / 2
first_mouse = True

# Simulation control
running = True
paused = False
delta_time = 0.0
last_frame = 0.0

class Object:
    def __init__(self, position, velocity, mass, density=3344, color=RED, glow=False):
        self.position = np.array(position, dtype=float)
        self.velocity = np.array(velocity, dtype=float)
        self.mass = mass
        self.density = density
        self.color = color
        self.glow = glow
        self.initalizing = False
        self.launched = False
        self.target = False
        self.last_pos = np.array(position, dtype=float)
        self.update_radius()
        
    def update_radius(self):
        self.radius = (3 * self.mass / (self.density * 4 * math.pi)) ** (1/3) / SIZE_RATIO
        
    def update_position(self):
        if not paused:
            self.position += self.velocity / 94
            self.update_radius()
            
    def accelerate(self, acceleration):
        self.velocity += acceleration / 96
        
    def check_collision(self, other):
        dx = other.position[0] - self.position[0]
        dy = other.position[1] - self.position[1]
        dz = other.position[2] - self.position[2]
        distance = math.sqrt(dx*dx + dy*dy + dz*dz)
        
        if other.radius + self.radius > distance:
            return -0.2  # Collision detected
        return 1.0  # No collision

# Create objects
objects = [
    Object([-5000, 650, -350], [0, 0, 1500], 5.97219e22, 5515, CYAN),
    Object([5000, 650, -350], [0, 0, -1500], 5.97219e22, 5515, CYAN),
    Object([0, 0, -350], [0, 0, 0], 1.989e25, 5515, YELLOW, True)
]

# Font
font = pygame.font.SysFont('Arial', 16)

def spherical_to_cartesian(r, theta, phi):
    x = r * math.sin(theta) * math.cos(phi)
    y = r * math.cos(theta)
    z = r * math.sin(theta) * math.sin(phi)
    return np.array([x, y, z])

def draw_sphere(screen, center, radius, color):
    # Simple 2D projection of a sphere
    x, y, z = center
    # Perspective projection
    scale = 1000 / (z + 1000) if z > -1000 else 0.1
    screen_x = int(WIDTH/2 + x * scale)
    screen_y = int(HEIGHT/2 - y * scale)
    screen_radius = max(2, int(radius * scale))
    
    # Draw the sphere
    pygame.draw.circle(screen, color, (screen_x, screen_y), screen_radius)
    
    # Add glow effect if needed
    if color == YELLOW:  # Sun-like object
        for i in range(1, 4):
            glow_radius = screen_radius + i*3
            alpha = 100 - i*30
            glow_surface = pygame.Surface((glow_radius*2, glow_radius*2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*color, alpha), (glow_radius, glow_radius), glow_radius)
            screen.blit(glow_surface, (screen_x - glow_radius, screen_y - glow_radius))

def draw_grid(screen):
    # Draw a simple grid
    grid_size = 10000
    grid_step = 1000
    
    for i in range(-grid_size, grid_size+1, grid_step):
        # X-axis lines
        x1, y1, z1 = i, 0, -grid_size
        x2, y2, z2 = i, 0, grid_size
        
        # Perspective projection
        scale1 = 1000 / (z1 + 1000) if z1 > -1000 else 0.1
        scale2 = 1000 / (z2 + 1000) if z2 > -1000 else 0.1
        
        screen_x1 = int(WIDTH/2 + x1 * scale1)
        screen_y1 = int(HEIGHT/2 - y1 * scale1)
        screen_x2 = int(WIDTH/2 + x2 * scale2)
        screen_y2 = int(HEIGHT/2 - y2 * scale2)
        
        pygame.draw.line(screen, (100, 100, 100), (screen_x1, screen_y1), (screen_x2, screen_y2), 1)
        
        # Z-axis lines
        x1, y1, z1 = -grid_size, 0, i
        x2, y2, z2 = grid_size, 0, i
        
        scale1 = 1000 / (z1 + 1000) if z1 > -1000 else 0.1
        scale2 = 1000 / (z2 + 1000) if z2 > -1000 else 0.1
        
        screen_x1 = int(WIDTH/2 + x1 * scale1)
        screen_y1 = int(HEIGHT/2 - y1 * scale1)
        screen_x2 = int(WIDTH/2 + x2 * scale2)
        screen_y2 = int(HEIGHT/2 - y2 * scale2)
        
        pygame.draw.line(screen, (100, 100, 100), (screen_x1, screen_y1), (screen_x2, screen_y2), 1)

def handle_mouse_move(x, y):
    global first_mouse, last_x, last_y, yaw, pitch, camera_front
    
    if first_mouse:
        last_x, last_y = x, y
        first_mouse = False
        
    x_offset = x - last_x
    y_offset = last_y - y
    last_x, last_y = x, y
    
    sensitivity = 0.1
    x_offset *= sensitivity
    y_offset *= sensitivity
    
    yaw += x_offset
    pitch += y_offset
    
    if pitch > 89.0:
        pitch = 89.0
    if pitch < -89.0:
        pitch = -89.0
        
    front_x = math.cos(math.radians(yaw)) * math.cos(math.radians(pitch))
    front_y = math.sin(math.radians(pitch))
    front_z = math.sin(math.radians(yaw)) * math.cos(math.radians(pitch))
    
    camera_front = np.array([front_x, front_y, front_z])
    camera_front /= np.linalg.norm(camera_front)

def handle_key_press(key):
    global camera_pos, paused, objects, INIT_MASS
    
    camera_speed = 10000.0 * delta_time
    
    if key == pygame.K_w:
        camera_pos += camera_speed * camera_front
    elif key == pygame.K_s:
        camera_pos -= camera_speed * camera_front
    elif key == pygame.K_a:
        camera_pos -= camera_speed * np.cross(camera_front, camera_up)
    elif key == pygame.K_d:
        camera_pos += camera_speed * np.cross(camera_front, camera_up)
    elif key == pygame.K_SPACE:
        camera_pos += camera_speed * camera_up
    elif key == pygame.K_LSHIFT:
        camera_pos -= camera_speed * camera_up
    elif key == pygame.K_p:
        paused = not paused
    elif key == pygame.K_q:
        return False
    elif key == pygame.K_n:
        # Add new object
        new_obj = Object([0, 0, 0], [0, 0, 0], INIT_MASS)
        new_obj.initalizing = True
        objects.append(new_obj)
    
    return True

# Main game loop
clock = pygame.time.Clock()

while running:
    current_frame = pygame.time.get_ticks() / 1000.0
    delta_time = current_frame - last_frame
    last_frame = current_frame
    
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            running = handle_key_press(event.key)
        elif event.type == pygame.MOUSEMOTION:
            handle_mouse_move(event.pos[0], event.pos[1])
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                new_obj = Object([0, 0, 0], [0, 0, 0], INIT_MASS)
                new_obj.initalizing = True
                objects.append(new_obj)
            elif event.button == 3:  # Right click
                if objects and objects[-1].initalizing:
                    objects[-1].mass *= 1.2
                    objects[-1].update_radius()
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and objects and objects[-1].initalizing:
                objects[-1].initalizing = False
                objects[-1].launched = True
    
    # Clear screen
    screen.fill(BLACK)
    
    # Draw grid
    draw_grid(screen)
    
    # Update physics
    if not paused:
        for i, obj in enumerate(objects):
            for j, other in enumerate(objects):
                if i != j and not obj.initalizing and not other.initalizing:
                    # Calculate gravitational force
                    dx = other.position[0] - obj.position[0]
                    dy = other.position[1] - obj.position[1]
                    dz = other.position[2] - obj.position[2]
                    distance = math.sqrt(dx*dx + dy*dy + dz*dz)
                    
                    if distance > 0:
                        direction = np.array([dx/distance, dy/distance, dz/distance])
                        distance_m = distance * 1000
                        g_force = (G * obj.mass * other.mass) / (distance_m * distance_m)
                        
                        acceleration = g_force / obj.mass
                        acc_vector = direction * acceleration
                        obj.accelerate(acc_vector)
                        
                        # Handle collisions
                        obj.velocity *= obj.check_collision(other)
            
            # Update position
            obj.update_position()
    
    # Draw objects
    for obj in objects:
        draw_sphere(screen, obj.position, obj.radius, obj.color)
    
    # Draw UI
    info_text = [
        f"Objects: {len(objects)}",
        f"Camera: {camera_pos[0]:.1f}, {camera_pos[1]:.1f}, {camera_pos[2]:.1f}",
        "WASD: Move camera",
        "Mouse: Look around",
        "Left click: Add object",
        "Right click: Increase mass",
        "P: Pause/Resume",
        "Q: Quit"
    ]
    
    for i, text in enumerate(info_text):
        text_surface = font.render(text, True, WHITE)
        screen.blit(text_surface, (10, 10 + i * 20))
    
    # Update display
    pygame.display.flip()
    clock.tick(60)

pygame.quit()