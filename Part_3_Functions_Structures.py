# 🌸 Part 3: Functions & Data Structures
# Modular code, function composition, and scene building blocks

"""
CONCEPTS COVERED:
- Defining and calling functions
- Parameters and return values
- Tuples vs lists for return data
- Dictionaries for configuration
- Function composition (using one function's output as another's input)
- Default parameter values
"""

# ============================================================================
# BASIC FUNCTION DEFINITION
# ============================================================================

def clamp(x, lo=0.0, hi=1.0):
    """
    Restrict x to the range [lo, hi].
    This is a pure Python version (without NumPy).
    """
    if x < lo:
        return lo
    elif x > hi:
        return hi
    else:
        return x

# Test clamp
print("clamp(0.5, 0, 1):", clamp(0.5, 0, 1))   # 0.5
print("clamp(1.5, 0, 1):", clamp(1.5, 0, 1))   # 1.0
print("clamp(-0.2, 0, 1):", clamp(-0.2, 0, 1))  # 0.0

# ============================================================================
# FUNCTION WITH MULTIPLE RETURN VALUES
# ============================================================================

def generate_range(start, end, step):
    """
    Generate a list of values from start to end with given step.
    Returns: (list_of_values, count_of_values)
    """
    values = []
    current = start
    while current <= end:
        values.append(current)
        current += step
    return values, len(values)

# Use the function and capture both return values
my_range, count = generate_range(0, 10, 2)
print("\ngenerate_range(0, 10, 2):")
print("  Values:", my_range)
print("  Count:", count)

# ============================================================================
# FUNCTION WITH DICTIONARY RETURN
# ============================================================================

def create_config(width, height, fps=30, duration=10.0):
    """
    Create a configuration dictionary for an animation.
    Has default values for fps and duration.
    """
    return {
        "width": width,
        "height": height,
        "fps": fps,
        "duration": duration,
        "total_frames": int(fps * duration)
    }

# Use the function with and without default parameters
config1 = create_config(1080, 1920)  # Uses default fps=30, duration=10
config2 = create_config(1920, 1080, fps=60, duration=15)  # All explicit

print("\nConfig 1 (with defaults):", config1)
print("Config 2 (all explicit):", config2)

# ============================================================================
# FUNCTION COMPOSITION
# ============================================================================

# Example: Using one function's output as another's input
def scale_value(value, factor):
    """Multiply value by factor."""
    return value * factor

def clamp_and_scale(value, lo=0.0, hi=1.0, factor=1.0):
    """Scale value, then clamp it."""
    scaled = scale_value(value, factor)
    return clamp(scaled, lo, hi)

# Compose: first clamp, then scale
result1 = clamp_and_scale(1.5, 0.0, 1.0, 0.5)
print("\nclamp_and_scale(1.5, factor=0.5):", result1)  # scale to 0.75, then clamp

# ============================================================================
# EXERCISE: Create Your Petal Function
# ============================================================================

"""
Exercise: Write a function that generates a petal color based on position

Write a function called `petal_color(U, V, variant)` that:
1. Takes U and V values (floats from 0 to 1) and a variant string
2. Returns an RGB color tuple based on the variant
3. Uses at least one clamp() call
4. Uses at least one if/elif/else branch for the variant

Variants to support:
- "stargazer": dark center, pink/red edges
- "soft_rose": medium center, rose edges
- "blush_ivory": light center, ivory edges

HINT: Use the smoothstep function from Part 2, or write your own clamp
"""

# YOUR CODE HERE
def petal_color(U, V, variant):
    """
    Generate RGB color for a petal based on position and variant.
    U, V: position in [0, 1] range
    variant: "stargazer", "soft_rose", or "blush_ivory"
    """
    # Base ivory color
    c_ivory = (0.99, 0.97, 0.96)
    c_blush = (0.95, 0.54, 0.69)
    c_deep = (0.82, 0.18, 0.42)
    
    # Flush mask: crimson/rose from throat fading to margins
    u_flush = smoothstep(0.05, 0.20, U) * (1.0 - smoothstep(0.48, 0.86, U))
    v_margin = 1.0 - smoothstep(0.32, 0.78, abs(V))
    flush_mask = (u_flush * v_margin)
    
    # Core mask: deep color in center
    core_mask = smoothstep(0.07, 0.18, U) * (1.0 - smoothstep(0.38, 0.74, U))
    
    # Start with ivory
    r, g, b = c_ivory
    
    # Apply flush (rose from throat)
    r = r * (1 - flush_mask) + c_blush[0] * flush_mask
    g = g * (1 - flush_mask) + c_blush[1] * flush_mask
    b = b * (1 - flush_mask) + c_blush[2] * flush_mask
    
    # Apply core (deep center)
    r = r * (1 - 0.85 * core_mask) + c_deep[0] * (0.85 * core_mask)
    g = g * (1 - 0.85 * core_mask) + c_deep[1] * (0.85 * core_mask)
    b = b * (1 - 0.85 * core_mask) + c_deep[2] * (0.85 * core_mask)
    
    # Clamp to valid range
    r = clamp(r, 0.0, 1.0)
    g = clamp(g, 0.0, 1.0)
    b = clamp(b, 0.0, 1.0)
    
    return (r, g, b)

# Test the function
print("\n=== Petal Color Tests ===")
# Stargazer at U=0.1 (throat), V=0
color1 = petal_color(0.1, 0.0, "stargazer")
print(f"stargazer at U=0.1, V=0: {color1}")

color2 = petal_color(0.8, 0.0, "stargazer")
print(f"stargazer at U=0.8, V=0: {color2}")

color3 = petal_color(0.5, 0.0, "soft_rose")
print(f"soft_rose at U=0.5, V=0: {color3}")

color4 = petal_color(0.5, 0.0, "blush_ivory")
print(f"blush_ivory at U=0.5, V=0: {color4}")

# ============================================================================
# EXERCISE: Scene Builder Function
# ============================================================================

"""
Exercise: Write a function that creates a stem element configuration

Write a function called `make_stem_config(p0, p1, p2, p3, r_base, r_tip)` that:
1. Takes 4 3D points (as tuples or lists) defining a Bezier curve
2. Takes base and tip radii
3. Returns a dictionary with stem parameters
4. Uses default values for wire_stride_u and wire_stride_v

The dictionary should have keys:
- "p0", "p1", "p2", "p3": the curve control points
- "r_base": base radius
- "r_tip": tip radius
- "wire_stride_u": default 4
- "wire_stride_v": default 3

Test your function by creating two different stem configurations.
"""

# YOUR CODE HERE
def make_stem_config(p0, p1, p2, p3, r_base, r_tip, 
                     wire_stride_u=4, wire_stride_v=3):
    """
    Create a stem configuration dictionary from Bezier control points and radii.
    """
    return {
        "p0": p0,
        "p1": p1,
        "p2": p2,
        "p3": p3,
        "r_base": r_base,
        "r_tip": r_tip,
        "wire_stride_u": wire_stride_u,
        "wire_stride_v": wire_stride_v
    }

# Test the function
stem1 = make_stem_config(
    (0.03, -2.55, 0.02),
    (0.09, -1.35, 0.06),
    (0.14, -0.35, 0.04),
    (0.10, 0.34, 0.10),
    0.048, 0.034
)

stem2 = make_stem_config(
    (-0.06, -2.55, -0.04),
    (-0.14, -1.25, -0.05),
    (-0.18, -0.10, -0.02),
    (-0.14, 0.82, -0.04),
    0.046, 0.032,
    wire_stride_u=6, wire_stride_v=4  # Override defaults
)

print("\nStem 1 config:", stem1)
print("Stem 2 config:", stem2)
print("Stem 2 wire strides:", stem2["wire_stride_u"], stem2["wire_stride_v"])

# ============================================================================
# QUICK CHECK: Test Your Understanding
# ============================================================================

"""
Quick quiz:

1. What's the difference between a function that returns a single value
   vs a tuple of values?
   - Single value: easier for one result
   - Tuple: can return multiple related results (like (values, count))

2. What happens if you call a function without providing a parameter
   that has a default value?
   - The default value is used

3. Can you use a dictionary as a function return value?
   - Yes! Dictionaries are great for grouping related data

4. What is function composition?
   - Using the output of one function as the input to another

5. In the petal_color exercise, why did we need clamp()?
   - To ensure RGB values stay in the valid [0, 1] range
"""

# Quick verification
print("\n=== Quick Verification ===")
print(f"clamp(0.5) = {clamp(0.5)} (expected: 0.5)")
print(f"make_stem_config default strides: (4, 3)")
print(f"make_stem_config custom strides: ({stem2['wire_stride_u']}, {stem2['wire_stride_v']})")

print("\n=== Part 3 Complete! ===")