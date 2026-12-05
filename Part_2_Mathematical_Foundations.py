# 🌸 Part 2: Mathematical Foundations
# NumPy arrays, trigonometry, and easing functions for lily animation

"""
CONCEPTS COVERED:
- NumPy import and array creation
- Trigonometric functions (sin, cos, pi)
- Meshgrid for 2D parameter space
- Clamping values to ranges
- Easing functions for smooth animation
"""

# ============================================================================
# IMPORTS AND SETUP
# ============================================================================
import math
import numpy as np

# ============================================================================
# CORE MATHEMATICAL UTILITIES (from the project)
# ============================================================================

def clamp(x, lo=0.0, hi=1.0):
    """
    Restrict x to the range [lo, hi].
    Uses NumPy's clip function for array efficiency.
    """
    return np.clip(x, lo, hi)

def smoothstep(edge0, edge1, x):
    """
    Smooth Hermite interpolation between 0 and 1.
    Creates a smooth transition that starts and ends slowly.
    
    Formula: t*t*(3.0 - 2.0*t) where t = clamp((x-edge0)/(edge1-edge0))
    """
    t = np.clip((x - edge0) / max(1e-8, (edge1 - edge0)), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def smootherstep(edge0, edge1, x):
    """
    Higher-order smoothstep for even smoother transitions.
    Creates a more gradual start and end.
    """
    t = np.clip((x - edge0) / max(1e-8, (edge1 - edge0)), 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)

# ============================================================================
# BASIC TRIGONOMETRY WITH NUMPY
# ============================================================================

# Pi constant
pi = math.pi
half_pi = pi / 2   # 90 degrees
full_circle = 2 * pi  # 360 degrees

# Create arrays of values using np.linspace
u = np.linspace(0.0, 1.0, 5, dtype=np.float32)
# u = [0.0, 0.25, 0.5, 0.75, 1.0]  (5 equally spaced values)

# Trigonometry on arrays
sine_values = np.sin(u * full_circle)
# sine_values = [0.0, ~0.59, ~0.95, ~0.59, 0.0]

cosine_values = np.cos(u * full_circle)
# cosine_values = [1.0, ~0.81, ~0.0, ~-0.81, -1.0]

# ============================================================================
# MESHGRID FOR 2D SURFACES
# ============================================================================

# Generate 2D parameter grids for parametric surfaces
Nu = 9  # Number of u divisions
Nv = 5  # Number of v divisions

u = np.linspace(0.0, 1.0, Nu, dtype=np.float32)
v = np.linspace(-1.0, 1.0, Nv, dtype=np.float32)

# Create 2D grid using meshgrid (indexing='ij' means row-major)
U, V = np.meshgrid(u, v, indexing='ij')

# U shape: (Nu, Nv) - each row has the same u value
# V shape: (Nu, Nv) - each column has the same v value

print("U grid (rows):")
print(U)
print("\nV grid (columns):")
print(V)

# ============================================================================
# EASING FUNCTION DEMONSTRATION
# ============================================================================

# Generate a progress value from 0 to 1 over 10 steps
steps = 10
progress_values = np.linspace(0.0, 1.0, steps)

print("\n=== Easing Comparison ===")
print("t (linear):   ", progress_values)
print("smoothstep:   ", smoothstep(0.0, 1.0, progress_values))
print("smootherstep: ", smootherstep(0.0, 1.0, progress_values))

# ============================================================================
# EXERCISE: Create Your Easing Animation
# ============================================================================

"""
Exercise: Visualize the difference between easing functions

1. Create progress values from 0 to 1 with 20 steps
2. Apply smoothstep and smootherstep to your progress values
3. Print the first 5 and last 5 values of each to see the difference
4. Try edge0=0.2, edge1=0.8 with some progress values to see localized smoothing

HINT: Use np.linspace(0, 1, 20) for progress values
"""

# YOUR CODE HERE
progress = np.linspace(0.0, 1.0, 20)

print("\nProgress values (0 to 1 over 20 steps):")
print(progress)

print("\nsmoothstep(0, 1, progress):")
print(smoothstep(0.0, 1.0, progress))

print("\nsmootherstep(0, 1, progress):")
print(smootherstep(0.0, 1.0, progress))

# ============================================================================
# EXERCISE: Trigonometric Patterns
# ============================================================================

"""
Exercise: Create sinusoidal patterns

1. Create a u array from 0 to 1 with 50 steps
2. Compute sin(2 * pi * u) - this gives one full cycle
3. Compute sin(6 * pi * u) - this gives three full cycles (like venation!)
4. Compute cos(pi * u**0.5) - square root variation
5. Print the first 10 and last 10 values of each

HINT: Use np.linspace(0, 1, 50) for u
"""

# YOUR CODE HERE
u = np.linspace(0.0, 1.0, 50)

sin_one_cycle = np.sin(2 * pi * u)
sin_three_cycles = np.sin(6 * pi * u)
sqrt_variation = np.cos(pi * u**0.5)

print("\nSinusoidal patterns (first 10 values):")
print("sin(2πu) first 10:", sin_one_cycle[:10])
print("sin(6πu) first 10:", sin_three_cycles[:10])
print("cos(πu^0.5) first 10:", sqrt_variation[:10])

# ============================================================================
# QUICK CHECK: Test Your Understanding
# ============================================================================

"""
Quick quiz:

1. What does np.linspace(0, 1, 5) produce?
   Answer: [0.0, 0.25, 0.5, 0.75, 1.0]

2. What's the difference between np.sin() and math.sin()?
   - np.sin() works on arrays (vectorized)
   - math.sin() works on single numbers

3. What does meshgrid do?
   - Creates 2D grids from 1D arrays for parametric surface generation

4. What does smoothstep ensure?
   - A value starts at 0, ends at 1, and transitions smoothly

5. Why do we use max(1e-8, edge1 - edge0) in smoothstep?
   - To avoid division by zero if edge0 == edge1
"""

# Quick verification
print("\n=== Quick Verification ===")
print(f"np.linspace(0, 1, 5) = {np.linspace(0, 1, 5)}")
print(f"sin(2π * 0.25) = {math.sin(2 * pi * 0.25):.4f} (expected: ~1.0)")
print(f"smoothstep(0, 1, 0.5) = {smoothstep(0.0, 1.0, 0.5):.4f} (expected: 0.75)")

print("\n=== Part 2 Complete! ===")