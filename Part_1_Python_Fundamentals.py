# 🌸 Part 1: Python Fundamentals
# Learn Python basics through the lily animation project

"""
CONCEPTS COVERED:
- Shebang line and running Python scripts
- Importing modules
- Constants and configuration variables
- Basic data types (int, float, str, tuple, list, bool)
- Comments and documentation strings
"""

# ============================================================================
# SHEBANG LINE (line 1)
# ============================================================================
#!/usr/bin/env python3
"""3D Lily Animation - Part 1: Python Fundamentals"""
# This is a docstring - it becomes the module's __doc__ attribute

# ============================================================================
# IMPORTS (line 3-4)
# ============================================================================
# Always put imports at the top of your file
import math  # For trigonometry (sin, cos, pi)
import numpy as np  # For numerical operations (arrays, matrices)

# ============================================================================
# CONFIGURATION CONSTANTS (line 6-11)
# ============================================================================
# Constants are written in UPPER_CASE by convention
# They should not change during program execution

WIDTH = 1080       # Canvas width in pixels
HEIGHT = 1920      # Canvas height in pixels
FPS = 30           # Frames per second
DURATION = 13.0    # Animation duration in seconds

# Derived constant (computed from other constants)
TOTAL_FRAMES = int(FPS * DURATION)  # Total number of frames to generate

# ============================================================================
# BASIC DATA TYPES DEMONSTRATION
# ============================================================================

# Integer: whole numbers
frame_number = 5
petal_count = 6

# Float: decimal numbers
angle = 1.57  # radiants
opacity = 0.75  # 0.0 to 1.0

# String: text data
project_name = "Oriental Lily Animation"
author = "You"

# Boolean: True or False
is_rendering = True
is_complete = False

# Tuple: immutable ordered collection (use for fixed-size data)
canvas_size = (WIDTH, HEIGHT)  # Fixed dimensions
color_white = (1.0, 1.0, 1.0)  # RGB color in float [0,1]

# List: mutable ordered collection (use for growing/sorting data)
frame_indices = [0, 1, 2, 3, 4, 5]  # Can be modified later
stem_parameters = [0.048, 0.034, 0.0, 1.3, 0.3, 2.0]  # Multiple related values

# Dictionary: key-value pairs (use for configuration)
config = {
    "width": WIDTH,
    "height": HEIGHT,
    "fps": FPS,
    "duration": DURATION,
    "title": project_name
}

# ============================================================================
# SIMPLE OPERATIONS
# ============================================================================

# Arithmetic operations
width_half = WIDTH // 2  # Integer division (gives 540)
fps_float = FPS / 30.0   # Float division (gives 1.0)

# Using math functions
radians = math.pi / 2  # 90 degrees in radians
sine_value = math.sin(radians)  # 1.0
cosine_value = math.cos(radians)  # 6.12e-17 (essentially 0)

# String concatenation
greeting = "Hello, " + project_name  # "Hello, Oriental Lily Animation"

# List operations
first_frame = frame_indices[0]  # Get first element (0)
frame_indices.append(6)  # Add 6 to the end

# ============================================================================
# EXERCISE: Create Your Configuration
# ============================================================================

"""
Exercise: Create a configuration for a different animation
1. Change WIDTH and HEIGHT to create a horizontal (16:9) animation
2. Set FPS to 60 and DURATION to 10.0
3. Add a new constant called COLOR_THEME that is a tuple of 3 floats
4. Add a dictionary called ANIMATION_SETTINGS with at least 3 key-value pairs
5. Print out your new configuration to verify it works
"""

# YOUR CODE HERE - Replace this comment with your exercise code
WIDTH = 1920   # Horizontal orientation
HEIGHT = 1080
FPS = 60
DURATION = 10.0
TOTAL_FRAMES = int(FPS * DURATION)

COLOR_THEME = (0.1, 0.2, 0.8)  # Dark blue theme

ANIMATION_SETTINGS = {
    "fps": FPS,
    "duration": DURATION,
    "theme": COLOR_THEME
}

# Print configuration
print("=== Animation Configuration ===")
print(f"Resolution: {WIDTH}x{HEIGHT}")
print(f"Frame rate: {FPS} FPS")
print(f"Duration: {DURATION} seconds")
print(f"Total frames: {TOTAL_FRAMES}")
print(f"Color theme: {COLOR_THEME}")
print(f"Settings: {ANIMATION_SETTINGS}")
print("==============================")

# ============================================================================
# EXERCISE: Data Type Operations
# ============================================================================

"""
Exercise: Practice working with different data types
1. Create a list of 5 different color tuples (RGB floats)
2. Create a dictionary mapping flower names to their petal counts
3. Access and print the second color in your list
4. Look up and print the petal count for "stargazer"
5. Add a new flower type to your dictionary
"""

# YOUR CODE HERE
colors = [
    (1.0, 0.0, 0.0),    # Red
    (0.0, 1.0, 0.0),    # Green
    (0.0, 0.0, 1.0),    # Blue
    (1.0, 1.0, 0.0),    # Yellow
    (1.0, 0.5, 0.0),    # Orange
]

print("\nFirst color:", colors[0])
print("Second color:", colors[1])

flower_petals = {
    "stargazer": 6,
    "soft_rose": 6,
    "blush_ivory": 6,
    "trumpet": 6
}

print("Stargazer petals:", flower_petals["stargazer"])

# Add a new flower type
flower_petals["oriental_crown"] = 6
print("After adding oriental_crown:", flower_petals)

# ============================================================================
# QUICK CHECK: Test Your Understanding
# ============================================================================

"""
Quick quiz - answer these questions by running code:

1. What will `TOTAL_FRAMES` be if FPS=30 and DURATION=13.0?
   Answer: 390

2. What does `WIDTH // 2` do vs `WIDTH / 2`?
   // = integer division (floor division)
   / = regular division (gives float)

3. Can you change a tuple element like `color_white[0] = 0.5`?
   No - tuples are IMMUTABLE (cannot be changed)

4. What's the difference between a list and a tuple?
   - List: mutable (can add/remove/change), good for growing data
   - Tuple: immutable (fixed), good for fixed-size data like coordinates
"""

# Run a quick verification
print("\n=== Quick Verification ===")
print(f"TOTAL_FRAMES = {TOTAL_FRAMES} (expected: 390)")
print(f"WIDTH // 2 = {WIDTH // 2} (expected: 540)")
print(f"WIDTH / 2 = {WIDTH / 2} (expected: 540.0)")

# Tuple immutability test - this should fail:
try:
    color_white[0] = 0.5
    print("Tuple was modified (unexpected!)")
except TypeError as e:
    print(f"Tuple is immutable: {e}")

print("=== Part 1 Complete! ===")