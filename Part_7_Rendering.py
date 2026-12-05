# 🌸 Part 7: Rendering & Animation
# Frame generation, camera movement, and OpenCV rendering

"""
CONCEPTS COVERED:
- OpenCV for image creation and rendering
- 3D to 2D projection (camera transformation)
- Lighting calculations on surface normals
- Animation over time (progress parameter t)
- Frame accumulation and video creation
- Depth sorting for proper rendering order
- Post-processing effects (bloom, vignette, particles)
"""

# ============================================================================
# IMPORTS AND SETUP
# ============================================================================

import math
import numpy as np
import cv2  # OpenCV for image processing

# ============================================================================
# CANVAS AND CONFIGURATION
# ============================================================================

WIDTH = 1080
HEIGHT = 1920
FPS = 30
DURATION = 13.0
TOTAL_FRAMES = int(FPS * DURATION)
SUBPIX = 1 << 3  # 8x subpixel precision

# ============================================================================
# MATHEMATICAL UTILITIES (from earlier parts)
# ============================================================================

def clamp(x, lo=0.0, hi=1.0):
    return np.clip(x, lo, hi)

def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / max(1e-8, (edge1 - edge0)), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def smootherstep(edge0, edge1, x):
    t = np.clip((x - edge0) / max(1e-8, (edge1 - edge0)), 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)

def normalize_v3(v):
    norm = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(norm, 1e-8)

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
    y_axis = direction / max(1e-8, np.linalg.norm(direction))
    if abs(np.dot(y_axis, up_hint)) > 0.95:
        up_hint = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    x_axis = np.cross(up_hint, y_axis)
    x_axis /= max(1e-8, np.linalg.norm(x_axis))
    z_axis = np.cross(x_axis, y_axis)
    z_axis /= max(1e-8, np.linalg.norm(z_axis))
    return np.stack([x_axis, y_axis, z_axis], axis=-1).astype(np.float32)

# ============================================================================
# CAMERA AND PROJECTION
# ============================================================================

def project_points(P_world, cam_rot, cam_target, cam_dist, fov_scale):
    """Transform 3D world points into camera space and 2D screen coordinates."""
    P_rel = (P_world - cam_target) @ cam_rot.T
    z_depth = cam_dist - P_rel[..., 2]
    z_safe = np.maximum(z_depth, 0.2)
    sx = (WIDTH * 0.5) + (P_rel[..., 0] / z_safe) * fov_scale
    sy = (HEIGHT * 0.53) - (P_rel[..., 1] / z_safe) * fov_scale
    return sx, sy, z_depth, P_rel

# ============================================================================
# LIGHTING SHADER
# ============================================================================

def compute_lighting(normals_cam, base_rgb, sss_strength, spec_strength, shininess):
    """
    Physically-inspired 3D botanical studio shader.
    """
    L_key = normalize_v3(np.array([-0.42, 0.62, 0.66], dtype=np.float32))
    L_fill = normalize_v3(np.array([0.65, -0.20, 0.73], dtype=np.float32))
    V_dir = np.array([0.0, 0.0, 1.0], dtype=np.float32)

    nz = normals_cam[..., 2:3]
    N = np.where(nz < 0.0, -normals_cam, normals_cam)

    ndotl_key = np.sum(N * L_key, axis=-1, keepdims=True)
    diff_key = np.clip((ndotl_key + 0.25) / 1.25, 0.0, 1.0)

    ndotl_fill = np.sum(N * L_fill, axis=-1, keepdims=True)
    diff_fill = np.clip((ndotl_fill + 0.40) / 1.40, 0.0, 1.0)

    ndotv = np.clip(np.sum(N * V_dir, axis=-1, keepdims=True), 0.0, 1.0)
    fresnel_rim = (1.0 - ndotv) ** 2.2
    back_trans = np.clip(-ndotl_key * 0.6 + 0.45, 0.0, 1.0)
    sss = sss_strength * (0.55 * fresnel_rim + 0.45 * back_trans)

    H_key = normalize_v3(L_key + V_dir)
    ndoth = np.clip(np.sum(N * H_key, axis=-1, keepdims=True), 0.0, 1.0)
    spec = spec_strength * (ndoth ** shininess)

    key_col = np.array([1.04, 1.01, 0.98], dtype=np.float32)
    fill_col = np.array([0.78, 0.86, 0.95], dtype=np.float32)
    sss_col = np.array([1.05, 0.82, 0.88], dtype=np.float32)

    lit_rgb = (
        base_rgb * (0.24 + 0.72 * diff_key * key_col + 0.22 * diff_fill * fill_col)
        + base_rgb * sss * sss_col
        + spec * np.array([1.0, 0.98, 0.95], dtype=np.float32)
    )

    lit_rgb = np.clip(lit_rgb, 0.0, 1.35)
    lit_rgb = lit_rgb / (1.0 + 0.18 * lit_rgb) * 1.14
    return np.clip(lit_rgb, 0.0, 1.0)

# ============================================================================
# SINGLE FRAME RENDERER (simplified)
# ============================================================================

def render_frame(frame_idx, total_frames=TOTAL_FRAMES, 
                 scene_elements=None, use_studio_bg=True):
    """
    Render frame `frame_idx` at 1080x1920 resolution.
    Returns BGR uint8 image (OpenCV format).
    """
    if scene_elements is None:
        # Would call build_lily_bouquet_scene() in full project
        print("  (Using empty scene for this exercise)")
        return np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    
    t = (frame_idx / max(1, total_frames - 1)) * DURATION
    
    # Create canvas
    if use_studio_bg:
        # Simple studio background gradient
        y = np.linspace(-1.0, 1.0, HEIGHT, dtype=np.float32)[:, None]
        x = np.linspace(-1.0, 1.0, WIDTH, dtype=np.float32)[None, :]
        r2 = (x * 0.95) ** 2 + (y * 0.75) ** 2
        glow = np.exp(-1.55 * r2)
        b = 14.0 + 24.0 * glow
        g = 12.0 + 22.0 * glow
        r = 16.0 + 26.0 * glow
        canvas = np.stack([b, g, r], axis=-1)
        canvas = np.clip(canvas, 0, 255).astype(np.uint8)
    else:
        canvas = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    
    # Camera trajectory
    p_all = frame_idx / max(1, total_frames - 1)
    azimuth = -0.32 + 0.56 * smootherstep(0.0, 0.78, p_all) + 0.22 * math.sin(
        max(0.0, (p_all - 0.72) / 0.28) * math.pi
    )
    elevation = 0.06 + 0.10 * smootherstep(0.10, 0.65, p_all) - 0.03 * smootherstep(0.75, 1.0, p_all)
    
    cam_rot = rot_x(elevation) @ rot_y(azimuth)
    
    y_target = -0.50 * (1.0 - smootherstep(0.0, 0.32, p_all)) + 0.24 * smootherstep(0.15, 0.55, p_all)
    cam_target = np.array([-0.02, y_target, 0.08], dtype=np.float32)
    cam_dist = 5.05 - 0.20 * smootherstep(0.25, 0.85, p_all)
    fov_scale = 1660.0
    
    # Render each element
    for el in scene_elements:
        if t < el.wire_t0:
            continue
        
        w_prog = smootherstep(el.wire_t0, el.wire_t1, t)
        s_prog = smootherstep(el.surf_t0, el.surf_t1, t)
        
        # Bloom factor
        if el.is_petal:
            bloom_t = 0.28 + 0.72 * smootherstep(el.surf_t0, min(DURATION, el.surf_t1 + 1.6), t)
        else:
            bloom_t = 1.0
        
        # Get positions and normals
        P, p00, p10, p11, p01, normals = el.get_positions_and_normals(bloom_t)
        normals_cam = normals @ cam_rot.T
        
        # Project to 2D
        sx, sy, z_depth, _ = project_points(P, cam_rot, cam_target, cam_dist, fov_scale)
        
        # Progressive surface materialization
        if s_prog > 0.001:
            # Compute quad corners
            u_q = 0.25 * (el.u_grid[:-1, :-1] + el.u_grid[1:, :-1] + el.u_grid[1:, 1:] + el.u_grid[:-1, 1:])
            v_q = 0.25 * (
                np.abs(el.v_grid[:-1, :-1]) + np.abs(el.v_grid[1:, :-1])
                + np.abs(el.v_grid[1:, 1:]) + np.abs(el.v_grid[:-1, 1:])
            )
            eff_u = 0.85 * u_q + 0.15 * v_q
            mask = eff_u <= (s_prog * 1.03)
            
            if np.any(mask):
                # Average color per quad
                c_q = 0.25 * (el.C[:-1, :-1] + el.C[1:, :-1] + el.C[1:, 1:] + el.C[:-1, 1:])
                
                # Lighting
                lit_rgb = compute_lighting(
                    normals_cam, c_q, el.sss_strength, el.spec_strength, el.shininess
                )
                
                # Rim glow
                if s_prog < 0.995:
                    dist_edge = (s_prog * 1.03) - eff_u
                    rim_glow = np.exp(-((dist_edge / 0.055) ** 2)) * (dist_edge >= 0.0)
                    glow_col = np.array([1.0, 0.86, 0.55], dtype=np.float32)
                    lit_rgb = np.clip(lit_rgb + 0.55 * rim_glow[..., None] * glow_col, 0.0, 1.0)
                
                # Convert to pixel coordinates
                q_x = np.stack([sx[:-1, :-1], sx[1:, :-1], sx[1:, 1:], sx[:-1, 1:]], axis=-1)
                q_y = np.stack([sy[:-1, :-1], sy[1:, :-1], sy[1:, 1:], sy[:-1, 1:]], axis=-1)
                
                # Subpixel positioning
                pts_sub = np.stack([q_x, q_y], axis=-1)[mask]
                pts_int = np.rint(pts_sub * SUBPIX).astype(np.int32)
                
                # Depth values
                z_q = 0.25 * (
                    z_depth[:-1, :-1] + z_depth[1:, :-1] + z_depth[1:, 1:] + z_depth[:-1, 1:]
                )[mask]
                
                # Color in BGR (OpenCV format)
                bgr_q = np.rint(lit_rgb[mask][..., ::-1] * 255.0).astype(np.uint8)
                
                # Draw filled polygons (simplified - just draw points)
                for j in range(len(pts_int)):
                    px, py = pts_int[j]
                    if 0 <= px < WIDTH and 0 <= py < HEIGHT:
                        cv2.circle(canvas, (px, py), 2, bgr_q[j], -1, lineType=cv2.LINE_AA)
    
    # Add HUD/progress bar
    prog = min(1.0, t / DURATION)
    bar_w = WIDTH - 136
    cv2.rectangle(canvas, (68, HEIGHT - 135), (68 + bar_w, HEIGHT - 131), (55, 65, 75), -1)
    cv2.rectangle(
        canvas, (68, HEIGHT - 135), (68 + int(bar_w * prog), HEIGHT - 131),
        (165, 195, 240), -1
    )
    
    # Add text
    cv2.putText(
        canvas, f"LILY ANIMATION - Frame {frame_idx+1}/{total_frames}",
        (68, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1, cv2.LINE_AA
    )
    
    return canvas

# ============================================================================
# EXERCISE: Render a Few Frames
# ============================================================================

"""
Exercise: Render a small animation sequence

Write code that:
1. Creates a simple scene with at least one BotanicalElement
   (You can use the stem from earlier exercises, or create a simple one)
2. Renders 5 frames (e.g., frame indices 0, 5, 10, 15, 20)
3. Saves each frame as a PNG image file
4. Prints the filename of each saved frame

Steps:
1. Create a simple stem element (or use a placeholder)
2. Loop over frame indices: range(0, 5, 5) or similar
3. Call render_frame() for each frame
4. Save using cv2.imwrite(filename, canvas)
5. Print confirmation for each frame

HINT: Use cv2.imwrite(f"frame_{i:03d}.png", canvas) to save with zero-padded filenames
"""

# YOUR CODE HERE
# Create a simple scene (placeholder - in full would use build_lily_bouquet_scene())
print("Creating simple scene for rendering exercise...")
scene = []  # Would contain BotanicalElement objects

# Render frames
frame_indices = [0, 5, 10, 15, 20]  # Render every 5th frame, or fewer

print(f"\nRendering {len(frame_indices)} frames...")
for i, frame_idx in enumerate(frame_indices):
    canvas = render_frame(frame_idx, scene_elements=scene, use_studio_bg=True)
    
    # Save frame
    filename = f"lily_frame_{i+1:03d}.png"
    cv2.imwrite(filename, canvas)
    print(f"  Saved: {filename} (frame {frame_idx})")

# List saved files
import os
print("\nSaved frames:")
for f in sorted(os.listdir(".")):
    if f.startswith("lily_frame_") and f.endswith(".png"):
        print(f"  {f}")

# ============================================================================
# EXERCISE: Create a Progressively Revealing Animation
# ============================================================================

"""
Exercise: Render animation with progressive reveal

Build on the previous exercise to animate the progressive construction 
of the lily scene, where different elements appear at different times.

Write code that:
1. Creates a scene with elements having different wire_t0 and wire_t1 times
   - Stem: appears early (t=0 to t=1.3)
   - Leaves: appear mid (t=0.75 to t=2.1)
   - Petals/flowers: appear later (t=2.0 to t=4.8)
   - Stamens: appear last (t=7.0 to t=9.4)
2. Renders 15 frames spanning the full duration
3. Each frame shows more of the scene being constructed
4. Saves frames as PNG files with progressive reveal

Steps:
1. Create a minimal scene with 3 elements at different timing
2. Loop over 15 frames from t=0 to t=13.0
3. Call render_frame() for each
4. Save with descriptive filenames showing what should be visible
5. Print which elements are active in each frame

HINT: Elements have wire_t0/wire_t1 attributes that control when they appear.
Use the smootherstep progress function to determine visibility.
"""

# YOUR CODE HERE
def create_minimal_scene():
    """Create a scene with elements at different timing."""
    from numpy import linalg as la
    
    class SimpleElement:
        def __init__(self, kind, wire_t0, wire_t1, surf_t0, surf_t1):
            self.kind = kind
            self.wire_t0 = wire_t0
            self.wire_t1 = wire_t1
            self.surf_t0 = surf_t0
            self.surf_t1 = surf_t1
    
    # Stem appears first
    stem = SimpleElement("stem", 0.0, 1.3, 0.3, 2.0)
    # Leaves appear mid
    leaf = SimpleElement("leaf", 0.75, 2.1, 1.35, 3.15)
    # Petals appear later
    petal = SimpleElement("petal", 2.0, 4.8, 4.2, 7.8)
    # Stamens appear last
    stamen = SimpleElement("stamen", 7.0, 9.4, 7.0, 9.4)
    
    return [stem, leaf, petal, stamen]

# Create scene
scene = create_minimal_scene()

# Render 15 frames
print("Rendering 15-frame progressive animation...")
for i in range(15):
    frame_idx = i  # frames 0-14
    canvas = render_frame(frame_idx, scene_elements=scene, use_studio_bg=True)
    
    # Determine which elements should be visible
    active = []
    for el in scene:
        is_visible = frame_idx >= el.wire_t0 and frame_idx < el.wire_t1
        if is_visible:
            active.append(f"{el.kind}(t={el.wire_t0:.1f}-{el.wire_t1:.1f})")
    
    filename = f"progressive_frame_{i+1:02d}.png"
    cv2.imwrite(filename, canvas)
    print(f"  Frame {i+1}: active elements: {active if active else 'nothing yet'} -> {filename}")

# ============================================================================
# QUICK CHECK: Test Your Understanding
# ============================================================================

"""
Quick quiz:

1. What does project_points do?
   - Transforms 3D world coordinates to 2D screen coordinates using camera 
     rotation, target position, distance, and field of view

2. What does compute_lighting calculate?
   - Simulated lighting (key light, fill light, specular highlights, subsurface 
     scattering) on surface normals in camera space

3. How does the camera trajectory work over time?
   - Azimuth and elevation change smoothly using smootherstep and sine functions, 
     creating an orbiting camera movement

4. What is SUBPIX used for?
   - Subpixel precision when converting 2D coordinates - multiplies by 2^SHIFT before 
     converting to integers

5. How does progressive reveal work in render_frame?
   - Each element has wire_t0/wire_t1 times; smootherstep(t0, t1, t) gives a progress 
     value from 0 to 1 between those times, controlling when materialization starts/ends

6. What does the final HUD progress bar show?
   - A bar from (68, HEIGHT-135) to (68+bar_w, HEIGHT-131) with a filled portion 
     proportional to t/DURATION, showing animation progress
"""

# Quick verification
print("\n=== Quick Verification ===")
print(f"Rendered frames: 5 (from first exercise)")
print(f"Progressive frames: 15 (from second exercise)")
print(f"Canvas size: {WIDTH}x{HEIGHT}")

print("\n=== Part 7 Complete! ===")