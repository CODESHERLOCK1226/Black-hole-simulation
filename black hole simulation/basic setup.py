import taichi as ti
import pygame
import numpy as np

print("Testing Taichi installation...")
ti.init(arch=ti.cpu)  # Start with CPU for debugging
print("Taichi initialized successfully!")

print("Testing Pygame installation...")
pygame.init()
print("Pygame initialized successfully!")

# Create a simple Taichi field
test_field = ti.Vector.field(3, dtype=ti.f32, shape=(10, 10))
test_field.fill([1.0, 0.0, 0.0])  # Fill with red
print("Taichi field created successfully!")

# Test Pygame window
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("Test Window")
screen.fill((0, 100, 200))  # Blue background
pygame.display.flip()
print("Pygame window created successfully!")

print("All tests passed! Press any key to exit...")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or event.type == pygame.KEYDOWN:
            running = False

pygame.quit()
print("Test completed!")