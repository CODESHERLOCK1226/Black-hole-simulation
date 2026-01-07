import pygame
import numpy as np
import math
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

# Initialize Pygame and OpenGL
pygame.init()
WIDTH, HEIGHT = 1000, 800
pygame.display.set_mode((WIDTH, HEIGHT), DOUBLEBUF | OPENGL)
pygame.display.set_caption("3D Gravity Simulation")

# Set up OpenGL
glEnable(GL_DEPTH_TEST)
glEnable(GL_LIGHTING)
glEnable(GL_LIGHT0)
glEnable(GL_COLOR_MATERIAL)
glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

# Set up perspective
glMatrixMode(GL_PROJECTION)
gluPerspective(45, (WIDTH / HEIGHT), 0.1, 50000.0)
glMatrixMode(GL_MODELVIEW)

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
    def __init__(self, position, velocity, mass, density=3344, color=(1.0, 0.0, 0.0, 1.0), glow=False):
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
        self.quadric = gluNewQuadric()
        
    def update_radius(self):
        self.radius = (3 * self.mass / (self.density * 4 * math.pi)) ** (1/3) / SIZE_RATIO
        
    def update_position(self):
        if not paused and not self.initalizing:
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
            return 0.1  # Collision detected - bounce factor
        return 1.0  # No collision
    
    def draw(self):
        glPushMatrix()
        glTranslatef(self.position[0], self.position[1], self.position[2])
        
        if self.glow:
            # Add glow effect for stars
            glDisable(GL_LIGHTING)
            glColor4f(self.color[0], self.color[1], self.color[2], 0.3)
            gluSphere(self.quadric, self.radius * 1.5, 32, 32)
            glEnable(GL_LIGHTING)
        
        glColor4f(*self.color)
        gluSphere(self.quadric, self.radius, 32, 32)
        glPopMatrix()

# Create objects
objects = [
    Object([-5000, 650, -350], [0, 0, 1500], 5.97219e22, 5515, (0.0, 1.0, 1.0, 1.0)),
    Object([5000, 650, -350], [0, 0, -1500], 5.97219e22, 5515, (0.0, 1.0, 1.0, 1.0)),
    Object([0, 0, -350], [0, 0, 0], 1.989e25, 5515, (1.0, 0.93, 0.18, 1.0), True)
]

# Font
font = pygame.font.SysFont('Arial', 16)

def draw_grid():
    glBegin(GL_LINES)
    glColor3f(0.5, 0.5, 0.5)  # Grid color
    
    grid_size = 10000
    grid_step = 1000
    
    # Draw grid lines in X direction
    for i in range(-grid_size, grid_size + grid_step, grid_step):
        glVertex3f(i, 0, -grid_size)
        glVertex3f(i, 0, grid_size)
    
    # Draw grid lines in Z direction
    for i in range(-grid_size, grid_size + grid_step, grid_step):
        glVertex3f(-grid_size, 0, i)
        glVertex3f(grid_size, 0, i)
    
    glEnd()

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
    elif key == pygame.K_r and objects and objects[-1].initalizing:
        objects[-1].mass *= 1.2
        objects[-1].update_radius()
    
    return True

def render_text(text, x, y):
    text_surface = font.render(text, True, (255, 255, 255))
    text_data = pygame.image.tostring(text_surface, "RGBA", True)
    
    glWindowPos2d(x, HEIGHT - y - 20)
    glDrawPixels(text_surface.get_width(), text_surface.get_height(), 
                 GL_RGBA, GL_UNSIGNED_BYTE, text_data)

# Set up lighting
glLightfv(GL_LIGHT0, GL_POSITION, [0, 1000, 1000, 1])
glLightfv(GL_LIGHT0, GL_AMBIENT, [0.2, 0.2, 0.2, 1])
glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 1.0, 1])
glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 1.0, 1.0, 1])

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
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and objects and objects[-1].initalizing:
                objects[-1].initalizing = False
                objects[-1].launched = True
    
    # Clear screen
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    # Set up camera
    glLoadIdentity()
    gluLookAt(camera_pos[0], camera_pos[1], camera_pos[2],
              camera_pos[0] + camera_front[0], camera_pos[1] + camera_front[1], camera_pos[2] + camera_front[2],
              camera_up[0], camera_up[1], camera_up[2])
    
    # Draw grid
    draw_grid()
    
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
                        collision_factor = obj.check_collision(other)
                        if collision_factor < 1.0:
                            # Simple collision response
                            obj.velocity *= collision_factor
                            other.velocity *= collision_factor
            
            # Update position
            obj.update_position()
    
    # Draw objects
    for obj in objects:
        obj.draw()
    
    # Draw UI
    glDisable(GL_LIGHTING)
    render_text(f"Objects: {len(objects)}", 10, 10)
    render_text(f"Camera: {camera_pos[0]:.1f}, {camera_pos[1]:.1f}, {camera_pos[2]:.1f}", 10, 40)
    render_text("WASD: Move camera", 10, 70)
    render_text("Mouse: Look around", 10, 100)
    render_text("Left click: Add object", 10, 130)
    render_text("R: Increase mass (while adding)", 10, 160)
    render_text("P: Pause/Resume", 10, 190)
    render_text("Q: Quit", 10, 220)
    
    if paused:
        render_text("PAUSED", WIDTH - 100, 10)
    
    glEnable(GL_LIGHTING)
    
    # Update display
    pygame.display.flip()
    clock.tick(60)

pygame.quit()