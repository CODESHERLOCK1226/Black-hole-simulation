import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# Define constants
G = 6.67430e-11  # Gravitational constant (m^3 kg^-1 s^-2)
M_BLACK_HOLE = 1.989e30 * 1000  # Mass of the black hole (e.g., 1000 solar masses) in kg
# S is a vector [x, y, vx, vy]
def gravity_model(t, S):
    x, y, vx, vy = S
    
    # Distance from the black hole to the planet
    r = np.sqrt(x**2 + y**2)
    
    # Gravitational acceleration components
    ax = -G * M_BLACK_HOLE * x / r**3
    ay = -G * M_BLACK_HOLE * y / r**3
    
    return [vx, vy, ax, ay]
# Initial conditions for the planet
# Let's place it some distance away on the x-axis
x_initial = 1.5e11  # 1 Astronomical Unit (AU), distance from Earth to Sun
y_initial = 0
# Give it an initial velocity in the y-direction to create an orbit
vx_initial = 0
vy_initial = 2.5e4  # 25 km/s

# Initial state vector
S_initial = [x_initial, y_initial, vx_initial, vy_initial]

# Define the time span for the simulation
# Let's simulate for two years
t_start = 0
t_end = 2 * 3.154e7 # 2 years in seconds
t_eval = np.linspace(t_start, t_end, 10000) # Points at which to store the solution

# --- SOLVE THE ODE ---
# This is where the magic happens!
solution = solve_ivp(
    fun=gravity_model, 
    t_span=(t_start, t_end), 
    y0=S_initial, 
    t_eval=t_eval
)

# Extract the results
x_solution = solution.y[0]
y_solution = solution.y[1]
# --- PLOT THE RESULTS ---
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(8, 8))

# Plot the orbit path
ax.plot(x_solution, y_solution, color='cyan', label='Planet Orbit')

# Plot the black hole at the center
ax.plot(0, 0, 'o', markersize=12, color='black',
        markeredgecolor='yellow', label='Black Hole')

# Plot the starting point
ax.plot(x_initial, y_initial, 'o', color='lime', label='Start Position')

# Set plot properties
ax.set_xlabel('X Position (meters)')
ax.set_ylabel('Y Position (meters)')
ax.set_title('Planet Orbiting a Black Hole (Newtonian Simulation)')
ax.set_aspect('equal', 'box') # This makes the orbit look correct, not stretched
ax.legend()
plt.grid(True, linestyle='--', alpha=0.5)
plt.show()