# 🌸 Part 5: 3D Geometry & Parametric Shapes
# Parametric equations, mesh generation, and 3D curve construction

"""
CONCEPTS COVERED:
- Parametric equations (functions of parameter u, v)
- NumPy meshgrid for 2D parameter space
- Cubic Bezier curves
- Bishop frame for twist-free framing
- Surface and wireframe generation
- Coordinate transformations (rotation, basis)
"""

# ============================================================================
# HELPER FUNCTIONS FROM PART 2 & 3
# ============================================================================

import math
import numpy as np

def clamp(x, lo=0.0, hi=1.0):
    return np.clip(x, lo, hi)

def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / max(1e-8, (edge1 - edge0)), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def rot_x(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=np.float32)

def rot_y(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=np.float32)

def rot_z(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=np.float32)

def build_basis_from_dir(direction, up_hint=np.array([0.0, 1.0, 0.0], dtype=np.float32)):
    """Construct an orthonormal 3x3 basis matrix."""
    y_axis = direction / max(1e-8, np.linalg.norm(direction))
    if abs(np.dot(y_axis, up_hint)) > 0.95:
        up_hint = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    x_axis = np.cross(up_hint, y_axis)
    x_axis /= max(1e-8, np.linalg.norm(x_axis))
    z_axis = np.cross(x_axis, y_axis)
    z_axis /= max(1e-8, np.linalg.norm(z_axis))
    return np.stack([x_axis, y_axis, z_axis], axis=-1).astype(np.float32)

# ============================================================================
# CUBIC BEZIER CURVES
# ============================================================================

def eval_cubic_bezier(p0, p1, p2, p3, u):
    """
    Evaluate 3D cubic Bezier curve and its tangent at parameter u in [0, 1].
    
    Parameters:
    - p0, p1, p2, p3: 3D control points (arrays of shape (3,))
    - u: parameter in [0, 1] (can be array)
    
    Returns:
    - pos: position array
    - tan: tangent array
    """
    u = np.asarray(u, dtype=np.float32)[..., None]  # Add dimension for broadcasting
    om = 1.0 - u
    pos = (om ** 3) * p0 + 3.0 * (om ** 2) * u * p1 + 3.0 * om * (u ** 2) * p2 + (u ** 3) * p3
    tan = 3.0 * (om ** 2) * (p1 - p0) + 6.0 * om * u * (p2 - p1) + 3.0 * (u ** 2) * (p3 - p2)
    return pos, tan

# ============================================================================
# EXERCISE: Create a Simple Bezier Curve
# ============================================================================

"""
Exercise: Generate a simple 3D cubic Bezier curve

Write code that:
1. Defines 4 control points p0, p1, p2, p3 as 3D tuples/arrays
   - p0 = (0, 0, 0) - start
   - p1 = (1, 0, 0) - control 1
   - p2 = (2, 1, 0) - control 2
   - p3 = (3, 1, 0) - end
2. Creates 10 evenly spaced u values from 0 to 1 using np.linspace
3. Calls eval_cubic_bezier with these u values
4. Prints the position at u=0 (should be p0) and u=1 (should be p3)
5. Prints all 10 positions

HINT: Use u = np.linspace(0, 1, 10)
"""

# YOUR CODE HERE
p0 = np.array([0.0, 0.0, 0.0], dtype=np.float32)
p1 = np.array([1.0, 0.0, 0.0], dtype=np.float32)
p2 = np.array([2.0, 1.0, 0.0], dtype=np.float32)
p3 = np.array([3.0, 1.0, 0.0], dtype=np.float32)

u = np.linspace(0.0, 1.0, 10)

positions, tangents = eval_cubic_bezier(p0, p1, p2, p3, u)

print("Control points:")
print(f"  p0 = {p0}")
print(f"  p1 = {p1}")
print(f"  p2 = {p2}")
print(f"  p3 = {p3}")

print("\nBezier curve positions (10 points):")
for i, (pos, u_val) in enumerate(zip(positions, u)):
    print(f"  u={u_val:.1f}: pos={pos}")

print(f"\nAt u=0: position should be p0 = {positions[0]} (expected: {p0})")
print(f"At u=1: position should be p3 = {positions[-1]} (expected: {p3})")

# ============================================================================
# EXERCISE: 2D Meshgrid and Parametric Surface
# ============================================================================

"""
Exercise: Create a 2D parametric surface grid

Write code that:
1. Creates u = np.linspace(0, 1, 5) and v = np.linspace(-1, 1, 3)
2. Uses np.meshgrid(u, v, indexing='ij') to create U, V grids
3. Computes a simple parametric surface: P = [cos(2πU) * (1+V), sin(2πU) * (1+V), V]
   (This creates a twisted cylinder/surface)
4. Prints the shape of U, V, and P
5. Prints the position at grid corner (0,0), (0,2), (4,0), (4,2)

HINT: The surface formula gives 3 coordinates per (U,V) point, so P shape will be (Nu, Nv, 3)
"""

# YOUR CODE HERE
u = np.linspace(0.0, 1.0, 5, dtype=np.float32)
v = np.linspace(-1.0, 1.0, 3, dtype=np.float32)

U, V = np.meshgrid(u, v, indexing='ij')

# Parametric surface: twisted cylinder
# x = cos(2πu) * (1+v)
# y = sin(2πu) * (1+v) 
# z = v
P_surface = np.stack([
    np.cos(2 * math.pi * U) * (1.0 + V),
    np.sin(2 * math.pi * U) * (1.0 + V),
    V
], axis=-1)

print("u values:", u)
print("v values:", v)
print("\nU grid shape:", U.shape)
print("V grid shape:", V.shape)
print("P surface shape:", P_surface.shape)

print("\nCorner positions:")
print(f"  P[0,0] (u=0,v=-1): {P_surface[0,0]}")
print(f"  P[0,2] (u=0,v=1): {P_surface[0,2]}")
print(f"  P[4,0] (u=1,v=-1): {P_surface[4,0]}")
print(f"  P[4,2] (u=1,v=1): {P_surface[4,2]}")

# ============================================================================
# BISHOP FRAME (TWIST-FREE FRAMING)
# ============================================================================

def compute_bishop_frame(T):
    """
    Compute a twist-free Bishop parallel transport frame (N1, N2) 
    along tangent array T (Nu, 3).
    """
    Nu = len(T)
    N1 = np.zeros_like(T)
    N2 = np.zeros_like(T)
    t0 = T[0]
    ref = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    if abs(np.dot(t0, ref)) > 0.9:
        ref = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    n1 = np.cross(t0, ref)
    n1 /= max(1e-8, np.linalg.norm(n1))
    n2 = np.cross(t0, n1)
    N1[0], N2[0] = n1, n2

    for i in range(1, Nu):
        ti = T[i]
        n1_proj = n1 - np.dot(n1, ti) * ti
        norm_n1 = np.linalg.norm(n1_proj)
        if norm_n1 < 1e-6:
            n1_proj = np.cross(ti, n2)
            norm_n1 = np.linalg.norm(n1_proj)
        n1 = n1_proj / max(1e-8, norm_n1)
        n2 = np.cross(ti, n1)
        N1[i], N2[i] = n1, n2
    return N1, N2

# ============================================================================
# EXERCISE: Tangent and Bishop Frame
# ============================================================================

"""
Exercise: Compute tangents and Bishop frame for a Bezier curve

Write code that:
1. Uses the same 4 control points from the earlier exercise (p0-p3)
2. Creates 20 u values from 0 to 1
3. Evaluates the Bezier curve to get tangents
4. Computes the Bishop frame (N1, N2) from the tangents
5. Prints the first tangent and first frame vectors
6. Prints the last tangent and last frame vectors

This shows how the frame stays perpendicular to the curve direction
without twisting as we move along the curve.
"""

# YOUR CODE HERE
u = np.linspace(0.0, 1.0, 20)
positions, tangents = eval_cubic_bezier(p0, p1, p2, p3, u)

N1, N2 = compute_bishop_frame(tangents)

print("First tangent (at u=0):", tangents[0])
print("First N1 frame vector:", N1[0])
print("First N2 frame vector:", N2[0])

print("\nLast tangent (at u=1):", tangents[-1])
print("Last N1 frame vector:", N1[-1])
print("Last N2 frame vector:", N2[-1])

# ============================================================================
# EXERCISE: Create a Stem Using Bishop Framing
# ============================================================================

"""
Exercise: Generate stem P and C arrays using Bezier + Bishop frame

Write code that generates stem geometry similar to the project's generate_stem_tube function,
but simplified:

1. Define 4 control points for a stem curve (arching upward):
   - p0 = (0.03, -2.5, 0.02) - base
   - p1 = (0.09, -1.3, 0.06) - control 1
   - p2 = (0.14, -0.3, 0.04) - control 2
   - p3 = (0.10, 0.3, 0.10) - tip

2. Create 38 u values from 0 to 1

3. Evaluate the Bezier curve to get positions and tangents

4. Compute Bishop frame (N1, N2) from tangents

5. For each position i:
   - Create a circular cross-section in the N1-N2 plane
   - Radius varies from r_base (at u=0) to r_tip (at u=1)
   - Use Nv=13 v values from -1 to 1
   - Store position P[i] and color C[i]

6. Return or print the shapes of P and C arrays (should be (38, 13, 3))

Use r_base=0.048, r_tip=0.034, Nv=13
"""

# YOUR CODE HERE
p0 = np.array([0.03, -2.5, 0.02], dtype=np.float32)
p1 = np.array([0.09, -1.3, 0.06], dtype=np.float32)
p2 = np.array([0.14, -0.3, 0.04], dtype=np.float32)
p3 = np.array([0.10, 0.3, 0.10], dtype=np.float32)

Nu = 38  # Number of u divisions
Nv = 13  # Number of v divisions

u = np.linspace(0.0, 1.0, Nu, dtype=np.float32)
v = np.linspace(-1.0, 1.0, Nv, dtype=np.float32)
U, V = np.meshgrid(u, v, indexing='ij')

# Evaluate Bezier curve
positions, tangents = eval_cubic_bezier(p0, p1, p2, p3, u)

# Compute Bishop frame
N1, N2 = compute_bishop_frame(tangents)

# Initialize P and C arrays
P = np.zeros((Nu, Nv, 3), dtype=np.float32)
C = np.zeros((Nu, Nv, 3), dtype=np.float32)

r_base = 0.048
r_tip = 0.034

print("Stem generation:")
for i in range(Nu):
    n1, n2 = N1[i], N2[i]
    r = r_base * (1.0 - u[i]) + r_tip * u[i]  # Interpolate radius
    
    # Create circular cross-section
    theta = (V + 1.0) * math.pi  # theta from v in [-1, 1]
    
    P[i] = positions[i] + r * (np.cos(theta)[:, None] * n1 + np.sin(theta)[:, None] * n2)
    
    # Color: greenish, fading from base to tip
    mix = u[i]
    C[i] = (1.0 - mix) * np.array([0.38, 0.88, 0.50]) + mix * np.array([0.32, 0.58, 0.24])

print(f"  Positions shape: {P.shape} (expected: ({Nu}, {Nv}, 3))")
print(f"  Colors shape: {C.shape} (expected: ({Nu}, {Nv}, 3))")
print(f"  First position P[0] base radius: radius at u=0")
print(f"  Last position P[-1] tip radius: radius at u=1")

# ============================================================================
# QUICK CHECK: Test Your Understanding
# ============================================================================

"""
Quick quiz:

1. What does eval_cubic_bezier return?
   - (pos, tan) - position and tangent arrays

2. What does compute_bishop_frame need as input?
   - Tangent array T of shape (Nu, 3)

3. What's the purpose of the Bishop frame?
   - Provides twist-free perpendicular vectors (N1, N2) for creating 
     tube-like geometry along a curve

4. In the stem exercise, what does V control?
   - The v parameter controls the circular cross-section angle 
     (from -1 to 1 maps to 0 to 2π)

5. How does the radius interpolation work?
   - r = r_base * (1 - u[i]) + r_tip * u[i] 
   - Linear interpolation between base and tip radius

6. What would P.shape be with Nu=38 and Nv=13?
   - (38, 13, 3) - 38 positions along the curve, 13 cross-section points, 3D coordinates
"""

# Quick verification
print("\n=== Quick Verification ===")
print(f"positions shape: {positions.shape}")
print(f"P shape: {P.shape}")
print(f"First tangent: {tangents[0]}")
print(f"First N1: {N1[0]}")

print("\n=== Part 5 Complete! ===")