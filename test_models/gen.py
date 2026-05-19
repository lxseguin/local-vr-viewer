#!/usr/bin/env python3
"""
Generates test_scene.obj + test_scene.mtl
A simple open-air VR test space: floor, coloured pillars, a central platform.
Run once:  python3 gen.py
"""
from pathlib import Path

OUT = Path(__file__).parent

# ── Geometry helpers ───────────────────────────────────────────────────────

verts   = []   # (x, y, z)
normals = []   # (nx, ny, nz)
faces   = []   # (v0,v1,v2, n_idx, material)

def v(x, y, z):
    verts.append((x, y, z))
    return len(verts) - 1

def n(nx, ny, nz):
    normals.append((nx, ny, nz))
    return len(normals) - 1

def quad(a, b, c, d, ni, mat):
    faces.append((a, b, c, ni, mat))
    faces.append((a, c, d, ni, mat))

def box(cx, y0, cz, w, h, d, mat):
    x0, x1 = cx - w/2, cx + w/2
    z0, z1 = cz - d/2, cz + d/2
    y1 = y0 + h

    # bottom
    quad(v(x0,y0,z0), v(x1,y0,z0), v(x1,y0,z1), v(x0,y0,z1), n(0,-1,0), mat)
    # top
    quad(v(x0,y1,z1), v(x1,y1,z1), v(x1,y1,z0), v(x0,y1,z0), n(0, 1,0), mat)
    # front +z
    quad(v(x0,y0,z1), v(x1,y0,z1), v(x1,y1,z1), v(x0,y1,z1), n(0, 0,1), mat)
    # back  -z
    quad(v(x1,y0,z0), v(x0,y0,z0), v(x0,y1,z0), v(x1,y1,z0), n(0, 0,-1), mat)
    # left  -x
    quad(v(x0,y0,z0), v(x0,y0,z1), v(x0,y1,z1), v(x0,y1,z0), n(-1,0,0), mat)
    # right +x
    quad(v(x1,y0,z1), v(x1,y0,z0), v(x1,y1,z0), v(x1,y1,z1), n( 1,0,0), mat)

# ── Scene ──────────────────────────────────────────────────────────────────

# Floor  (20 × 20 m, 0.05 m thick so it has visible edges)
box(0, -0.05, 0, 20, 0.05, 20, 'floor')

# Coloured pillars — give scale and help with orientation
box(-6,  0, -6, 0.6, 4.0, 0.6, 'red')
box( 6,  0, -6, 0.6, 3.0, 0.6, 'blue')
box(-6,  0,  6, 0.6, 2.0, 0.6, 'yellow')
box( 6,  0,  6, 0.6, 5.0, 0.6, 'green')

# Mid-distance markers (thinner, so depth is obvious)
box(-3,  0, -3, 0.3, 2.0, 0.3, 'blue')
box( 3,  0, -3, 0.3, 1.5, 0.3, 'red')
box(-3,  0,  3, 0.3, 1.0, 0.3, 'green')
box( 3,  0,  3, 0.3, 2.5, 0.3, 'yellow')

# Central spawn marker — flat slab so you can see where (0,0,0) is
box(0, 0, 0, 1.5, 0.08, 1.5, 'white')

# Low walls on two sides — something to look at
box( 0, 0, -9.5, 20, 2.0, 0.3, 'wall')
box(-9.5, 0,  0, 0.3, 2.0, 20, 'wall')

# ── Write MTL ─────────────────────────────────────────────────────────────

mtl_lines = [
    "# test_scene.mtl",
    "",
    "newmtl floor",   "Kd 0.30 0.50 0.30", "Ka 0.05 0.08 0.05", "Ks 0.0 0.0 0.0", "",
    "newmtl wall",    "Kd 0.65 0.65 0.75", "Ka 0.10 0.10 0.12", "Ks 0.0 0.0 0.0", "",
    "newmtl red",     "Kd 0.85 0.20 0.20", "Ka 0.15 0.03 0.03", "Ks 0.1 0.0 0.0", "",
    "newmtl blue",    "Kd 0.20 0.35 0.85", "Ka 0.03 0.05 0.15", "Ks 0.0 0.0 0.1", "",
    "newmtl yellow",  "Kd 0.90 0.80 0.15", "Ka 0.15 0.12 0.02", "Ks 0.0 0.0 0.0", "",
    "newmtl green",   "Kd 0.20 0.75 0.30", "Ka 0.03 0.12 0.05", "Ks 0.0 0.0 0.0", "",
    "newmtl white",   "Kd 0.95 0.95 0.95", "Ka 0.15 0.15 0.15", "Ks 0.2 0.2 0.2", "",
]
(OUT / "test_scene.mtl").write_text("\n".join(mtl_lines))

# ── Write OBJ ─────────────────────────────────────────────────────────────

obj_lines = ["# test_scene.obj  —  simple VR test space", "mtllib test_scene.mtl", ""]
for x, y, z in verts:
    obj_lines.append(f"v {x:.4f} {y:.4f} {z:.4f}")
obj_lines.append("")
for nx, ny, nz in normals:
    obj_lines.append(f"vn {nx:.4f} {ny:.4f} {nz:.4f}")
obj_lines.append("")

cur_mat = None
for a, b, c, ni, mat in faces:
    if mat != cur_mat:
        obj_lines.append(f"usemtl {mat}")
        cur_mat = mat
    obj_lines.append(f"f {a+1}//{ni+1} {b+1}//{ni+1} {c+1}//{ni+1}")

(OUT / "test_scene.obj").write_text("\n".join(obj_lines))

print(f"Written {len(verts)} vertices, {len(normals)} normals, {len(faces)} triangles")
print(f"  {OUT / 'test_scene.obj'}")
print(f"  {OUT / 'test_scene.mtl'}")
print("\nLaunch with:")
print(f"  python3 server.py {OUT / 'test_scene.obj'}")
