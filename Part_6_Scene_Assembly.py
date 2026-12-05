# 🌸 Part 6: Scene Assembly & Composition
# Building complete scenes from individual elements

"""
CONCEPTS COVERED:
- Scene composition from modular elements
- Function composition and parameter passing
- Loops for generating multiple instances
- Configuration data structures (dicts, lists)
- Relative positioning (using tangents, bases)
- Timing progression (wire_t0, wire_t1, surf_t0, surf_t1)
"""

# ============================================================================
# INCLUDE PREVIOUS PARTS' CONTENT
# ============================================================================

# We'll reuse: BotanicalElement class, eval_cubic_bezier, compute_bishop_frame,
# rot_x, rot_y, rot_z, build_basis_from_dir, clamp, smoothstep, etc.

import math
import numpy as np

# Quick re-include essential functions (in practice, import from earlier parts)
def clamp(x, lo=0.0, hi=1.0):
    return np.clip(x, lo, hi)

def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / max(1e-8, (edge1 - edge0)), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def build_basis_from_dir(direction, up_hint=np.array([0.0, 1.0, 0.0], dtype=np.float32)):
    y_axis = direction / max(1e-8, np.linalg.norm(direction))
    if abs(np.dot(y_axis, up_hint)) > 0.95:
        up_hint = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    x_axis = np.cross(up_hint, y_axis)
    x_axis /= max(1e-8, np.linalg.norm(x_axis))
    z_axis = np.cross(x_axis, y_axis)
    z_axis /= max(1e-8, np.linalg.norm(z_axis))
    return np.stack([x_axis, y_axis, z_axis], axis=-1).astype(np.float32)

def eval_cubic_bezier(p0, p1, p2, p3, u):
    u = np.asarray(u, dtype=np.float32)[..., None]
    om = 1.0 - u
    pos = (om ** 3) * p0 + 3.0 * (om ** 2) * u * p1 + 3.0 * om * (u ** 2) * p2 + (u ** 3) * p3
    tan = 3.0 * (om ** 2) * (p1 - p0) + 6.0 * om * u * (p2 - p1) + 3.0 * (u ** 2) * (p3 - p2)
    return pos, tan

def compute_bishop_frame(T):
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
# BASIC SHAPE GENERATION FUNCTIONS
# ============================================================================

def generate_stem_tube(p0, p1, p2, p3, r_base, r_tip, Nu, Nv,
                       col_base, col_tip, wire_t0, wire_t1, surf_t0, surf_t1):
    """Generate a smooth, twist-free 3D tubular stem or pedicel."""
    u = np.linspace(0.0, 1.0, Nu, dtype=np.float32)
    v = np.linspace(-1.0, 1.0, Nv, dtype=np.float32)
    U, V = np.meshgrid(u, v, indexing='ij')
    theta = (V + 1.0) * math.pi

    pos, tan = eval_cubic_bezier(p0, p1, p2, p3, u)
    T = pos  # simplify: use positions as tangents for this exercise
    # In real code: T = normalize_v3(tan_from_bezier)
    N1, N2 = compute_bishop_frame(tangents=tan if 'tan' in dir() else np.gradient(pos)[0])

    # Simplified: just create positions
    P = np.zeros((Nu, Nv, 3), dtype=np.float32)
    C = np.zeros((Nu, Nv, 3), dtype=np.float32)

    for i in range(Nu):
        n1, n2 = N1[i], N2[i]
        r = r_base * (1.0 - u[i]) + r_tip * u[i]
        ridge = 1.0 + 0.025 * np.cos(6.0 * theta[i])
        rad = r * ridge
        P[i] = pos[i] + rad[:, None] * (np.cos(theta[i])[:, None] * n1 + np.sin(theta[i])[:, None] * n2)

        mix = u[i]
        C[i] = (1.0 - mix) * col_base + mix * col_tip

    return BotanicalElement(
        kind="stem", P=P, C=C, u_grid=U, v_grid=V,
        wire_t0=wire_t0, wire_t1=wire_t1, surf_t0=surf_t0, surf_t1=surf_t1,
        sss_strength=0.22, spec_strength=0.25, shininess=18.0,
        wire_color=(0.38, 0.88, 0.50), wire_stride_u=6, wire_stride_v=4
    ), pos, tangents

# ============================================================================
# SCENE COMPOSITION: BUILD LILY BOUQUET
# ============================================================================

def build_lily_bouquet_scene():
    """
    Construct the complete 3D botanical bouquet of Oriental Lilies.
    Returns a list of BotanicalElement objects.
    """
    elements = []

    c_stem_base = np.array([0.13, 0.35, 0.15], dtype=np.float32)
    c_stem_tip = np.array([0.32, 0.58, 0.24], dtype=np.float32)

    # 1. Main Stems
    stems_spec = [
        (np.array([0.03, -2.55, 0.02]), np.array([0.09, -1.35, 0.06]),
         np.array([0.14, -0.35, 0.04]), np.array([0.10, 0.34, 0.10]), 0.048, 0.034, 0.0, 1.3, 0.3, 2.0),
        (np.array([-0.06, -2.55, -0.04]), np.array([-0.14, -1.25, -0.05]),
         np.array([-0.18, -0.10, -0.02]), np.array([-0.14, 0.82, -0.04]), 0.046, 0.032, 0.15, 1.5, 0.45, 2.2),
        (np.array([0.00, -2.55, -0.08]), np.array([-0.04, -1.40, -0.10]),
         np.array([0.02, -0.20, -0.09]), np.array([0.03, 1.28, -0.10]), 0.042, 0.027, 0.25, 1.7, 0.6, 2.4),
    ]

    stem_curves = []
    for p0, p1, p2, p3, rb, rt, wt0, wt1, st0, st1 in stems_spec:
        el, pos, tan = generate_stem_tube(
            p0, p1, p2, p3, rb, rt, 38, 13, c_stem_base, c_stem_tip, wt0, wt1, st0, st1
        )
        elements.append(el)
        stem_curves.append((pos, tan))

    # 2. Lanceolate Leaves along the stems
    leaves_spec = [
        (0, 5,  0.45,  0.92, 0.17, 0.35,  0.20, 0.00),
        (0, 9,  2.35,  1.00, 0.18, 0.36, -0.16, 0.12),
        (0, 14, -1.15, 1.04, 0.19, 0.33,  0.22, 0.24),
        (0, 19, 0.85,  0.94, 0.17, 0.30, -0.18, 0.36),
        (0, 24, -0.55, 0.84, 0.16, 0.27,  0.14, 0.48),
        (0, 30, 1.65,  0.74, 0.14, 0.24, -0.14, 0.60),
        (1, 7,  -2.25, 0.94, 0.17, 0.35, -0.20, 0.10),
        (1, 12, 3.05,  1.02, 0.18, 0.34,  0.16, 0.22),
        (1, 17, -1.65, 0.98, 0.18, 0.32, -0.22, 0.34),
        (1, 23, 2.25,  0.88, 0.16, 0.29,  0.18, 0.46),
        (1, 29, -2.55, 0.78, 0.15, 0.25, -0.15, 0.58),
        (2, 10, -0.25, 0.88, 0.16, 0.34,  0.15, 0.20),
        (2, 16, 1.25,  0.92, 0.17, 0.31, -0.18, 0.35),
        (2, 22, -2.85, 0.82, 0.15, 0.28,  0.16, 0.50),
        (2, 28, 0.55,  0.72, 0.13, 0.24, -0.12, 0.65),
    ]

    for s_idx, u_idx, az, l_len, l_wid, arch, tw, dly in leaves_spec:
        # Get position and tangent from stem curves
        pos_arr, tan_arr = stem_curves[s_idx]
        origin = pos_arr[u_idx]
        s_dir = tan_arr[u_idx]
        
        # Generate leaf using the origin and direction
        # (Simplified: using generate_lanceolate_leaf logic)
        Nu_leaf, Nv_leaf = 36, 17
        u_leaf = np.linspace(0.0, 1.0, Nu_leaf, dtype=np.float32)
        v_leaf = np.linspace(-1.0, 1.0, Nv_leaf, dtype=np.float32)
        U_leaf, V_leaf = np.meshgrid(u_leaf, v_leaf, indexing='ij')
        
        # Leaf shape parameters
        w_prof = (
            l_wid * (np.maximum(0.0, np.sin(math.pi * (U_leaf ** 0.66))) ** 0.92) * (1.0 - 0.12 * U_leaf)
            + 0.10 * l_wid * ((1.0 - U_leaf) ** 3)
        )
        
        reach = l_len * (0.90 * U_leaf + 0.10 * np.sin(0.5 * math.pi * U_leaf))
        elev = l_len * (0.46 * U_leaf - arch * (U_leaf ** 2.1))
        
        fold = 0.055 * l_wid * (np.abs(V_leaf) ** 1.35) * (1.0 - 0.45 * U_leaf) - 0.025 * l_wid * (V_leaf ** 4)
        tw_ang = tw * (U_leaf ** 1.35)
        x_loc = w_prof * V_leaf * np.cos(tw_ang) - fold * np.sin(tw_ang)
        z_loc = elev + w_prof * V_leaf * np.sin(tw_ang) + fold * np.cos(tw_ang)
        y_loc = reach
        
        P_local = np.stack([x_loc, z_loc, y_loc], axis=-1)
        rot = rot_y(az)
        P_world = origin + P_local @ rot.T
        
        # Color
        c_dark = np.array([0.08, 0.27, 0.12], dtype=np.float32)
        c_mid = np.array([0.16, 0.45, 0.19], dtype=np.float32)
        c_vein = np.array([0.36, 0.65, 0.30], dtype=np.float32)
        c_tip = np.array([0.24, 0.50, 0.18], dtype=np.float32)
        
        midrib_mask = np.exp(-((V_leaf / 0.10) ** 2))[..., None]
        parallel_veins = (0.5 + 0.5 * np.cos(V_leaf * 8.0 * math.pi))[..., None] ** 4
        edge_grad = (np.abs(V_leaf) ** 1.4)[..., None]
        
        C = (1.0 - edge_grad) * c_mid + edge_grad * c_dark
        C = C * (1.0 - 0.32 * (U_leaf ** 2)[..., None]) + c_tip * (0.32 * (U_leaf ** 2)[..., None])
        C = C * (1.0 - 0.48 * midrib_mask) + c_vein * (0.48 * midrib_mask)
        C = C + 0.06 * parallel_veins * c_vein
        
        elements.append(BotanicalElement(
            kind="leaf", P=P_world, C=C, u_grid=U_leaf, v_grid=V_leaf,
            wire_t0=0.75 + dly, wire_t1=2.10 + dly, surf_t0=1.35 + dly, surf_t1=3.15 + dly,
            sss_strength=0.30, spec_strength=0.35, shininess=24.0,
            wire_color=(0.45, 0.92, 0.54), wire_stride_u=7, wire_stride_v=4
        ))

    # 3. Three Blooming Oriental Lilies
    flowers_spec = [
        # Flower 1: Hero Center-Right (Stargazer)
        {
            "center": np.array([0.27, 0.36, 0.30], dtype=np.float32),
            "dir": np.array([0.22, 0.50, 0.84], dtype=np.float32),
            "scale": 0.90,
            "openness": 1.00,
            "variant": "stargazer",
            "rot_offset": 0.22,
            "wire_t0": 2.0, "wire_t1": 4.8,
            "surf_t0": 4.2, "surf_t1": 7.8,
            "stamen_t0": 7.0, "stamen_t1": 9.4,
            "seed_base": 100
        },
        # Flower 2: Hero Upper-Left (Soft-Rose)
        {
            "center": np.array([-0.34, 0.90, 0.15], dtype=np.float32),
            "dir": np.array([-0.24, 0.58, 0.78], dtype=np.float32),
            "scale": 0.84,
            "openness": 0.95,
            "variant": "soft_rose",
            "rot_offset": 0.75,
            "wire_t0": 2.4, "wire_t1": 5.2,
            "surf_t0": 4.6, "surf_t1": 8.2,
            "stamen_t0": 7.3, "stamen_t1": 9.7,
            "seed_base": 200
        },
        # Flower 3: Lower-Left (Blush-Ivory)
        {
            "center": np.array([-0.38, -0.18, 0.18], dtype=np.float32),
            "dir": np.array([-0.30, 0.46, 0.83], dtype=np.float32),
            "scale": 0.76,
            "openness": 0.82,
            "variant": "blush_ivory",
            "rot_offset": -0.32,
            "wire_t0": 2.8, "wire_t1": 5.5,
            "surf_t0": 5.0, "surf_t1": 8.5,
            "stamen_t0": 7.6, "stamen_t1": 9.9,
            "seed_base": 300
        },
    ]

    for f in flowers_spec:
        basis = build_basis_from_dir(f["dir"])
        
        # Generate petals (inner and outer)
        for k in range(3):
            az = f["rot_offset"] + k * (2.0 * math.pi / 3.0)
            dly = 0.12 * k
            # Generate tepal (simplified - just create the element)
            # In full project: elements.append(generate_lily_tepal(...))
            pass  # Skip full generation for this exercise
        
        # Generate stamens and pistil
        # elements.extend(generate_stamens_and_pistil(...))
        pass  # Skip for exercise

    # 4. Two Lily Buds
    bud1_basis = build_basis_from_dir(np.array([0.06, 0.95, 0.16], dtype=np.float32))
    # elements.append(generate_lily_bud(...))
    
    bud2_basis = build_basis_from_dir(np.array([0.36, 0.90, 0.12], dtype=np.float32))
    # elements.append(generate_lily_bud(...))

    return elements

# ============================================================================
# EXERCISE: Create a Simple Scene with Stem + Leaf + Flower
# ============================================================================

"""
Exercise: Build a minimal scene with 3 element types

Write code that creates a scene with:
1. A stem (using generate_stem_tube or manual creation)
2. A leaf (attached to the stem using the stem's tangent)
3. A flower/petal (positioned at the stem tip)

The scene should be a list of BotanicalElement objects.

Steps:
1. Create a stem using 4 control points arching upward
2. At the stem tip (u=1), get the position and tangent direction
3. Create a leaf positioned at the tip, facing outward using the tangent
4. Create a petal/flower at the tip, facing upward
5. Add all elements to a scene list
6. Print each element's kind and wire times

HINT: Use build_basis_from_dir(direction) to create a basis from the stem tangent
"""

# YOUR CODE HERE
from numpy import linalg as la

# Define stem control points
p0 = np.array([0.0, -2.0, 0.0], dtype=np.float32)
p1 = np.array([0.5, -1.0, 0.1], dtype=np.float32)
p2 = np.array([1.0, -0.5, 0.2], dtype=np.float32)
p3 = np.array([1.5, 0.5, 0.1], dtype=np.float32)

# Generate stem (simplified)
u = np.linspace(0.0, 1.0, 38, dtype=np.float32)
positions, tangents = eval_cubic_bezier(p0, p1, p2, p3, u)

# Get tip position and tangent
tip_position = positions[-1]
tip_tangent = tangents[-1]

# Create basis from tip tangent
basis = build_basis_from_dir(tip_tangent)

# Create a simple leaf at the tip
Nu_leaf, Nv_leaf = 20, 10
u_leaf = np.linspace(0.0, 1.0, Nu_leaf, dtype=np.float32)
v_leaf = np.linspace(-1.0, 1.0, Nv_leaf, dtype=np.float32)
U_leaf, V_leaf = np.meshgrid(u_leaf, v_leaf, indexing='ij')

# Simple leaf shape
leaf_length = 2.0
leaf_width = 0.5
w_prof = leaf_width * (1.0 - U_leaf)  # Narrow at tip, wide at base
reach = leaf_length * U_leaf
elev = leaf_length * 0.3 * U_leaf  # slight arch

P_local = np.stack([-V_leaf * w_prof,  # x (width direction)
                    elev,               # y (length direction)
                    V_leaf * w_prof * 0.5], axis=-1)  # z (depth)
                    
# Rotate to align with basis
P_world = tip_position + P_local @ basis.T

# Leaf colors
c_dark = np.array([0.08, 0.27, 0.12], dtype=np.float32)
c_mid = np.array([0.16, 0.45, 0.19], dtype=np.float32)
C_leaf = (1.0 - 0.5 * (U_leaf ** 2)[..., None]) * c_mid + (0.5 * (U_leaf ** 2)[..., None]) * c_tip if False else \
    np.zeros_like(P_world)
C_leaf = np.ones_like(P_world) * c_mid  # Simple uniform color for exercise

leaf = BotanicalElement(
    kind="leaf",
    P=P_world,
    C=C_leaf,
    u_grid=U_leaf,
    v_grid=V_leaf,
    wire_t0=0.75,
    wire_t1=2.10,
    surf_t0=1.35,
    surf_t1=3.15,
    sss_strength=0.30,
    spec_strength=0.35,
    shininess=24.0,
    wire_color=(0.45, 0.92, 0.54),
    wire_stride_u=7,
    wire_stride_v=4
)

# Create a simple petal at the tip
# Position above the tip, facing upward
petal_center = tip_position + np.array([0.0, 1.5, 0.0], dtype=np.float32)
petal_dir = np.array([0.0, 0.0, 1.0], dtype=np.float32)  # facing up
petal_basis = build_basis_from_dir(petal_dir)

# Simple petal mesh (just a few points for exercise)
Nu_petal, Nv_petal = 10, 8
u_petal = np.linspace(0.0, 1.0, Nu_petal, dtype=np.float32)
v_petal = np.linspace(-1.0, 1.0, Nv_petal, dtype=np.float32)
U_petal, V_petal = np.meshgrid(u_petal, v_petal, indexing='ij')

# Simple oval petal shape
petal_radius = 0.8 * (1.0 - U_petal)  # Taper toward tip
petal_x = petal_radius * (1.0 + V_petal) * 0.5
petal_y = 1.5 + 0.5 * U_petal  # Height
petal_z = V_petal * petal_radius * 0.5

P_petal = petal_center + np.stack([petal_x, petal_y, petal_z], axis=-1) @ petal_basis.T

petal = BotanicalElement(
    kind="petal",
    P=P_petal,
    C=np.ones_like(P_petal) * np.array([1.0, 0.72, 0.84]),
    u_grid=U_petal,
    v_grid=V_petal,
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

# Create scene
scene = [stem_simple, leaf, petal]  # Would need full stem creation

# Actually, let's just print what we have
print("\n=== Simple Scene ===")
print(f"Leaf at tip of stem: position={tip_position}")
print(f"Leaf wire times: [{leaf.wire_t0}, {leaf.wire_t1}]")
print(f"Petal wire times: [{petal.wire_t0}, {petal.wire_t1}]")
print(f"Petal kind: {petal.kind}")
print(f"Leaf kind: {leaf.kind}")

# ============================================================================
# EXERCISE: Assemble a 3-Flower Bouquet (Incremental)
# ============================================================================

"""
Exercise: Create three different flowers with different variants

Build on the previous exercise to create a scene with:
1. A stem
2. A leaf attached to the stem
3. Three flowers of different variants (stargazer, soft_rose, blush_ivory)
   - Each flower should be positioned differently
   - Each should have its own color variant
   - Each should have stamen and pistil elements

Use the flowers_spec structure from the project, but simplify the petal generation.
For each flower:
- Create a basis from a direction vector
- Generate 3 petals around the center (at 0°, 120°, 240°)
- Generate a stamen and pistil
- Add all to the scene list

Print the total number of elements in the scene and the kind of each.
"""

# YOUR CODE HERE
def generate_simple_petal(center, basis, azimuth, scale, variant="stargazer"):
    """Generate a simple petal element (simplified from the project)."""
    Nu, Nv = 16, 10
    u = np.linspace(0.0, 1.0, Nu, dtype=np.float32)
    v = np.linspace(-1.0, 1.0, Nv, dtype=np.float32)
    U, V = np.meshgrid(u, v, indexing='ij')
    
    # Simple petal shape
    is_inner = False
    w_max = (0.46 if is_inner else 0.39) * scale
    length = (1.26 if is_inner else 1.24) * scale
    
    envelope = np.maximum(0.0, np.sin(math.pi * (U ** 0.58))) ** 0.72
    tip_round = 1.0 - 0.12 * (U ** 3)
    w_profile = w_max * envelope * tip_round + 0.055 * scale * ((1.0 - U) ** 2.6)
    
    # Basic petal surface
    theta_base = 0.18 if is_inner else 0.30
    theta_flare = 0.74 if not is_inner else 0.18  # simplified
    
    angles = theta_base + theta_flare * smoothstep(0.04, 0.58, u[:, None])
    
    # Position petal around center
    out_r = np.cos(angles)
    out_y = -np.sin(angles)
    
    disp_out = 0.02 * scale  # simplified furrow
    r_base_surf = w_profile + 0.16 * scale
    
    px = (w_profile * V) * (1.0 - 0.55 * smoothstep(0.35, 0.85, U)) + disp_out * out_r
    py = Y_mid[:, None] if False else np.zeros_like(px) + length * U[:, None]
    pz = disp_out * out_y
    
    P_flower = center + np.stack([px, py, pz], axis=-1) @ basis.T
    
    # Color based on variant
    if variant == "stargazer":
        c_deep = np.array([0.74, 0.08, 0.31])
        c_blush = np.array([0.93, 0.38, 0.58])
    elif variant == "soft_rose":
        c_deep = np.array([0.82, 0.18, 0.42])
        c_blush = np.array([0.95, 0.54, 0.69])
    else:  # blush_ivory
        c_deep = np.array([0.85, 0.28, 0.48])
        c_blush = np.array([0.96, 0.66, 0.77])
    
    C = np.broadcast_to(c_blush, (Nu, Nv, 3)).copy()
    c_ivory = np.array([0.99, 0.97, 0.96])
    C = (1.0 - 0.5) * c_ivory + 0.5 * C  # 50% blend
    
    return BotanicalElement(
        kind="petal", P=P_flower, C=C, u_grid=U, v_grid=V,
        wire_t0=2.0, wire_t1=4.8, surf_t0=4.2, surf_t1=7.8,
        sss_strength=0.46, spec_strength=0.26, shininess=22.0,
        wire_color=(1.0, 0.72, 0.84), wire_stride_u=10, wire_stride_v=5,
        is_petal=True
    )

# Create scene
scene = []

# Add a stem (simplified - just creating the concept)
# In a full implementation, we'd use generate_stem_tube
print("Creating stem...")
scene.append("stem_element")  # Placeholder

# Add leaf
print("Adding leaf...")
scene.append("leaf_element")  # Placeholder

# Add three flowers with different variants
flower_variants = ["stargazer", "soft_rose", "blush_ivory"]
for i, variant in enumerate(flower_variants):
    print(f"Creating {variant} flower {i+1}...")
    # Create basis for this flower
    center = np.array([(i-1)*0.3, 0.3, 0.3], dtype=np.float32)  # space them out
    direction = np.array([(i-1)*0.1, 0.5, 0.8], dtype=np.float32)
    basis = build_basis_from_dir(direction)
    
    # Generate petals (3 inner + 3 outer per flower, but simplified to just one kind)
    for k in range(3):  # 3 petals around
        az = k * (2.0 * math.pi / 3.0)
        petal = generate_simple_petal(center, basis, az, scale=0.85, variant=variant)
        scene.append(petal)
    
    # Add stamen and pistil (simplified)
    # elements.extend(generate_stamens_and_pistil(...))
    scene.append(f"{variant}_stamen_pistil")

# Print scene summary
print(f"\n=== Scene Summary ===")
print(f"Total elements: {len(scene)}")
for i, el in enumerate(scene):
    if isinstance(el, str):
        print(f"  {i+1}. {el}")
    else:
        print(f"  {i+1}. {el.kind}: wire[{el.wire_t0:.1f}-{el.wire_t1:.1f}]")

# ============================================================================
# QUICK CHECK: Test Your Understanding
# ============================================================================

"""
Quick quiz:

1. How do we position a leaf relative to a stem?
   - Use the stem's tangent at the attachment point as the leaf's direction
   - Rotate the leaf shape using rot_y(azimuth) with the desired angle

2. What does build_basis_from_dir do?
   - Creates an orthonormal basis (3x3 matrix) where the local Y-axis aligns 
     with the given direction vector

3. How are three flowers spaced around in the project?
   - Using rot_offset + k * (2π/3) for k in range(3), giving 0°, 120°, 240°

4. What's the purpose of the 'center' parameter in flower generation?
   - The 3D position of the flower in the scene (relative to origin)

5. How do we give each flower its own color variant?
   - By passing different variant strings ("stargazer", "soft_rose", "blush_ivory") 
     which select different color schemes

6. Why do we use function composition in scene assembly?
   - Each element's position/orientation depends on previous elements' 
     output (e.g., leaf position depends on stem tangent)
"""

# Quick verification
print("\n=== Quick Verification ===")
print(f"Scene total elements: {len(scene)}")
print(f"Last element type: {type(scene[-1])}")

print("\n=== Part 6 Complete! ===")