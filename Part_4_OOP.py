# 🌸 Part 4: Object-Oriented Programming
# Classes, objects, and encapsulation in the lily animation engine

"""
CONCEPTS COVERED:
- Defining classes and creating objects
- The __init__ method and instance attributes
- Methods that operate on object data
- self parameter
- Encapsulation (grouping data + behavior)
- Docstrings for documentation
"""

# ============================================================================
# BASIC CLASS DEFINITION
# ============================================================================

class BotanicalElement:
    """
    Stores a parametric 3D surface mesh P(u, v) of shape (Nu, Nv, 3),
    vertex normals N(u, v), base diffuse RGB colors C(u, v) in [0, 1],
    and timing interval for progressive construction.
    """
    
    def __init__(self, kind, P, C, u_grid, v_grid, wire_t0, wire_t1, surf_t0, surf_t1,
                 sss_strength=0.35, spec_strength=0.25, shininess=18.0,
                 wire_color=(0.95, 0.78, 0.55), wire_stride_u=4, wire_stride_v=3,
                 is_petal=False, P_closed=None, papillae=None):
        """
        Initialize a botanical element.
        
        Parameters:
        - kind: string, type of element ("petal", "stem", "leaf", etc.)
        - P: 3D positions array of shape (Nu, Nv, 3)
        - C: Colors array of shape (Nu, Nv, 3) in [0, 1]
        - u_grid: 2D grid of u parameters
        - v_grid: 2D grid of v parameters
        - wire_t0: start time for wireframe reveal
        - wire_t1: end time for wireframe reveal
        - surf_t0: start time for surface reveal
        - surf_t1: end time for surface reveal
        - sss_strength: subsurface scattering strength
        - spec_strength: specular highlight strength
        - shininess: specular shininess exponent
        - wire_color: RGB tuple for wireframe color
        - wire_stride_u: sampling stride in u direction for wires
        - wire_stride_v: sampling stride in v direction for wires
        - is_petal: boolean, True if this is a petal
        - P_closed: closed surface variant (or None)
        - papillae: list of papilla spot specifications
        """
        self.kind = kind
        self.P = P.astype(np.float32)
        self.C = np.clip(C, 0.0, 1.0).astype(np.float32)
        self.u_grid = u_grid.astype(np.float32)
        self.v_grid = v_grid.astype(np.float32)
        self.wire_t0 = wire_t0
        self.wire_t1 = wire_t1
        self.surf_t0 = surf_t0
        self.surf_t1 = surf_t1
        self.sss_strength = sss_strength
        self.spec_strength = spec_strength
        self.shininess = shininess
        self.wire_color = np.array(wire_color, dtype=np.float32)
        self.wire_stride_u = wire_stride_u
        self.wire_stride_v = wire_stride_v
        self.is_petal = is_petal
        self.papillae = papillae or []  # Default to empty list
    
    def __repr__(self):
        """String representation for debugging."""
        return f"<BotanicalElement kind={self.kind} n_positions={self.P.shape[0]}>"
    
    def get_positions_and_normals(self, bloom_t=1.0):
        """
        Get positions and normals for this element at a given bloom time.
        
        Parameters:
        - bloom_t: 0.0 = closed, 1.0 = fully open (petals only)
        
        Returns:
        - P: positions array
        - p00, p10, p11, p01: corner positions for quads
        - normals: normalized surface normals
        """
        if self.P_closed is not None and bloom_t < 0.999:
            P = self.P_closed * (1.0 - bloom_t) + self.P * bloom_t
        else:
            P = self.P
        
        p00 = P[:-1, :-1]
        p10 = P[1:, :-1]
        p11 = P[1:, 1:]
        p01 = P[:-1, 1:]
        d_u = 0.5 * ((p10 - p00) + (p11 - p01))
        d_v = 0.5 * ((p01 - p00) + (p11 - p10))
        normals = np.cross(d_v, d_u)
        normals = normals / np.maximum(np.linalg.norm(normals, axis=-1, keepdims=True), 1e-8)
        
        return P, p00, p10, p11, p01, normals

# ============================================================================
# CREATING OBJECTS (INSTANTIATION)
# ============================================================================

# Example: Create a simple stem element
import numpy as np

# Create some simple 3D positions (2x2 grid, 3D coordinates)
P_simple = np.array([
    [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0]],
    [[0.0, 1.0, 0.0], [1.0, 1.0, 0.0]]
], dtype=np.float32)

# Create colors
C_simple = np.array([
    [[1.0, 0.5, 0.0], [1.0, 0.5, 0.0]],
    [[1.0, 0.5, 0.0], [1.0, 0.5, 0.0]]
], dtype=np.float32)

# Create grids
U_simple = np.array([[0.0, 0.5], [0.0, 0.5]], dtype=np.float32)
V_simple = np.array([[0.0, 0.0], [1.0, 1.0]], dtype=np.float32)

# Create a stem element
stem = BotanicalElement(
    kind="stem",
    P=P_simple,
    C=C_simple,
    u_grid=U_simple,
    v_grid=V_simple,
    wire_t0=0.0,
    wire_t1=2.0,
    surf_t0=1.0,
    surf_t1=3.0,
    sss_strength=0.22,
    spec_strength=0.25,
    shininess=18.0,
    wire_color=(0.38, 0.88, 0.50),
    wire_stride_u=6,
    wire_stride_v=4,
    is_petal=False
)

# Access object attributes
print("Stem kind:", stem.kind)
print("Stem positions shape:", stem.P.shape)
print("Stem wire start:", stem.wire_t0)
print("Stem wire end:", stem.wire_t1)
print("Is petal:", stem.is_petal)

# Call object method
P_pos, p00, p10, p11, p01, normals = stem.get_positions_and_normals(bloom_t=1.0)
print("\nGot positions and normals:")
print("  Positions shape:", P_pos.shape)
print("  Normals shape:", normals.shape)

# ============================================================================
# MULTIPLE OBJECTS IN A SCENE
# ============================================================================

# Create a list of different botanical elements
elements = []

# A stem
stem = BotanicalElement(
    kind="stem",
    P=np.random.rand(38, 13, 3).astype(np.float32),
    C=np.array([0.38, 0.88, 0.50]),
    u_grid=np.zeros((38, 13)),
    v_grid=np.zeros((38, 13)),
    wire_t0=0.0,
    wire_t1=1.3,
    surf_t0=0.3,
    surf_t1=2.0
)
elements.append(stem)

# A petal
petal = BotanicalElement(
    kind="petal",
    P=np.random.rand(84, 41, 3).astype(np.float32),
    C=np.array([1.0, 0.72, 0.84]),
    u_grid=np.zeros((84, 41)),
    v_grid=np.zeros((84, 41)),
    wire_t0=2.0,
    wire_t1=4.8,
    surf_t0=4.2,
    surf_t1=7.8,
    sss_strength=0.46,
    spec_strength=0.26,
    shininess=22.0,
    wire_color=(1.0, 0.72, 0.84),
    wire_stride_u=10,
    wire_stride_v=5,
    is_petal=True
)
elements.append(petal)

# A leaf
leaf = BotanicalElement(
    kind="leaf",
    P=np.random.rand(36, 17, 3).astype(np.float32),
    C=np.array([0.45, 0.92, 0.54]),
    u_grid=np.zeros((36, 17)),
    v_grid=np.zeros((36, 17)),
    wire_t0=0.75,
    wire_t1=2.10,
    surf_t0=1.35,
    surf_t1=3.15,
    sss_strength=0.30,
    spec_strength=0.35,
    shininess=24.0,
    wire_color=(0.45, 0.92, 0.54),
    wire_stride_u=7,
    wire_stride_v=4,
    is_petal=False
)
elements.append(leaf)

# Print information about each element
print("\n=== Scene Elements ===")
for i, el in enumerate(elements):
    print(f"{i+1}. {el.kind}: positions={el.P.shape}, "
          f"wire[{el.wire_t0:.1f}-{el.wire_t1:.1f}], "
          f"surf[{el.surf_t0:.1f}-{el.surf_t1:.1f}]")

# ============================================================================
# EXERCISE: Create Your Own Flower Element
# ============================================================================

"""
Exercise: Create a pistil (central female reproductive part) element

Write code to create a BotanicalElement representing the lily pistil with:
- kind = "pistil"
- Appropriate 3D position data (use np.random.rand or create a simple array)
- Green color for the style
- Reddish-purple color for the stigma
- Wire times: wire_t0=7.0, wire_t1=9.4
- Surface times: surf_t0=7.8, surf_t1=9.4 (or similar)
- sss_strength=0.30, spec_strength=0.38, shininess=28.0
- wire_color=(0.75, 0.95, 0.55)
- wire_stride_u=6, wire_stride_v=4
- is_petal=False

Use a simple 3x3 position grid for P (e.g., [[[x,y,z], [x,y,z], [x,y,z]], ...])
Print the created element's kind and wire times.
"""

# YOUR CODE HERE
# Create simple 3x3 position grid
P_pistil = np.array([
    [[0.0, 0.0, 0.0], [0.1, 0.0, 0.0], [0.2, 0.0, 0.0]],
    [[0.0, 0.1, 0.0], [0.1, 0.1, 0.0], [0.2, 0.1, 0.0]],
    [[0.0, 0.2, 0.0], [0.1, 0.2, 0.0], [0.2, 0.2, 0.0]]
], dtype=np.float32)

# Create colors - green style, purple stigma
C_pistil = np.array([
    [[0.52, 0.76, 0.30], [0.52, 0.76, 0.30], [0.52, 0.76, 0.30]],
    [[0.62, 0.18, 0.35], [0.62, 0.18, 0.35], [0.62, 0.18, 0.35]],
    [[0.62, 0.18, 0.35], [0.62, 0.18, 0.35], [0.62, 0.18, 0.35]]
], dtype=np.float32)

# Create grids
U_pistil = np.linspace(0, 1, 3).astype(np.float32)
V_pistil = np.linspace(-1, 1, 3).astype(np.float32)
U_pistil, V_pistil = np.meshgrid(U_pistil, V_pistil, indexing='ij')

# Create the pistil element
pistil = BotanicalElement(
    kind="pistil",
    P=P_pistil,
    C=C_pistil,
    u_grid=U_pistil,
    v_grid=V_pistil,
    wire_t0=7.0,
    wire_t1=9.4,
    surf_t0=7.8,
    surf_t1=9.4,
    sss_strength=0.30,
    spec_strength=0.38,
    shininess=28.0,
    wire_color=(0.75, 0.95, 0.55),
    wire_stride_u=6,
    wire_stride_v=4,
    is_petal=False
)

# Print element information
print("\nCreated pistil element:")
print(f"  Kind: {pistil.kind}")
print(f"  Wire times: [{pistil.wire_t0}, {pistil.wire_t1}]")
print(f"  Surface times: [{pistil.surf_t0}, {pistil.surf_t1}]")
print(f"  Is petal: {pistil.is_petal}")
print(f"  Positions shape: {pistil.P.shape}")

# Call method
P_pos, n00, n10, n11, n01, normals = pistil.get_positions_and_normals(bloom_t=1.0)
print(f"  Got normals shape: {normals.shape}")

# ============================================================================
# EXERCISE: Build a Mini-Scene
# ============================================================================

"""
Exercise: Create a scene with multiple element types

Create a Python script that:
1. Creates at least 3 different BotanicalElement objects:
   - A stem
   - A petal
   - A leaf
   (You can use the examples from earlier or create your own)
2. Stores them in a list called `scene`
3. Iterates through the list and prints each element's kind and wire times
4. Calls get_positions_and_normals on one element and prints the result shape

HINT: Use the class definition at the top of your script, then create instances.
"""

# YOUR CODE HERE
import numpy as np

# (Include the BotanicalElement class definition from above, or copy it)

# Create scene elements
scene = []

# Stem
stem = BotanicalElement(
    kind="stem",
    P=np.random.rand(38, 13, 3).astype(np.float32) * 0.1,
    C=np.array([0.38, 0.88, 0.50]),
    u_grid=np.zeros((38, 13)),
    v_grid=np.zeros((38, 13)),
    wire_t0=0.0,
    wire_t1=1.3,
    surf_t0=0.3,
    surf_t1=2.0
)
scene.append(stem)

# Petal
petal = BotanicalElement(
    kind="petal",
    P=np.random.rand(84, 41, 3).astype(np.float32) * 0.5,
    C=np.array([1.0, 0.72, 0.84]),
    u_grid=np.zeros((84, 41)),
    v_grid=np.zeros((84, 41)),
    wire_t0=2.0,
    wire_t1=4.8,
    surf_t0=4.2,
    surf_t1=7.8,
    sss_strength=0.46,
    spec_strength=0.26,
    shininess=22.0,
    wire_color=(1.0, 0.72, 0.84),
    wire_stride_u=10,
    wire_stride_v=5,
    is_petal=True
)
scene.append(petal)

# Leaf
leaf = BotanicalElement(
    kind="leaf",
    P=np.random.rand(36, 17, 3).astype(np.float32) * 0.3,
    C=np.array([0.45, 0.92, 0.54]),
    u_grid=np.zeros((36, 17)),
    v_grid=np.zeros((36, 17)),
    wire_t0=0.75,
    wire_t1=2.10,
    surf_t0=1.35,
    surf_t1=3.15,
    sss_strength=0.30,
    spec_strength=0.35,
    shininess=24.0,
    wire_color=(0.45, 0.92, 0.54),
    wire_stride_u=7,
    wire_stride_v=4,
    is_petal=False
)
scene.append(leaf)

# Print scene information
print("\n=== Mini-Scene ===")
for i, el in enumerate(scene):
    print(f"{i+1}. {el.kind}: wire[{el.wire_t0:.1f}-{el.wire_t1:.1f}], "
          f"surf[{el.surf_t0:.1f}-{el.surf_t1:.1f}], "
          f"is_petal={el.is_petal}")

# Access method on first element
print("\nStem method test:")
P_pos, p00, p10, p11, p01, normals = scene[0].get_positions_and_normals(bloom_t=1.0)
print(f"  Got {len(normals)} normals")

# ============================================================================
# QUICK CHECK: Test Your Understanding
# ============================================================================

"""
Quick quiz:

1. What does the __init__ method do when an object is created?
   - Initializes the object's attributes (sets up the initial state)

2. What does self refer to in a method?
   - The specific object instance that the method is called on

3. What's the difference between a class and an object?
   - Class: the blueprint/template (like a cookie cutter)
   - Object: an actual instance created from the blueprint (like a specific cookie)

4. What does the __repr__ method do?
   - Provides a string representation for debugging/display

5. If I create two stem objects from the same class, are they the same?
   - No, they're different objects with their own attribute values (though same class structure)

6. What happens if I forget to initialize an attribute in __init__?
   - I'll get an AttributeError when trying to access it later
"""

# Quick verification
print("\n=== Quick Verification ===")
print(f"stem.wire_t0 = {stem.wire_t0} (expected: 0.0)")
print(f"pistil kind = {pistil.kind} (expected: 'pistil')")
print(f"Number of scene elements: {len(scene)} (expected: 3)")

print("\n=== Part 4 Complete! ===")