"""Tube with an external printed thread, built directly as a watertight mesh.

A radius field r(angle, z) is sampled on a grid, which avoids the fragile
helix sweeps in OpenCASCADE. Combine with other parts via trimesh booleans.
"""
import numpy as np
import trimesh


def threaded_tube(z0, z1, bore_r, base_r, crest_r, pitch, phase_z, limit_r=None,
                  ridge_w=1.74, crest_w=0.16, start_z=None, lead=1.0, n=240, dz=0.1):
    """Right-handed thread. All mm.

    crest_r   callable z -> crest radius, so one tube can carry two thread sizes
    phase_z   height of a crest at angle 0
    limit_r   optional callable z -> largest radius allowed (seats, chamfers)
    start_z   thread begins here; it also fades in/out over `lead`
    """
    start_z = z0 if start_z is None else start_z
    th = np.arange(n) * 2 * np.pi / n
    z = np.linspace(z0, z1, int(round((z1 - z0) / dz)) + 1)
    T, Z = np.meshgrid(th, z)
    off = (Z - phase_z - pitch * T / (2 * np.pi) + pitch / 2) % pitch - pitch / 2
    ridge = np.clip((ridge_w / 2 - abs(off)) / ((ridge_w - crest_w) / 2), 0, 1)
    fade = np.clip((Z - start_z) / lead, 0, 1) * np.clip((z1 - Z) / lead, 0, 1)
    R = base_r + ridge * fade * (np.vectorize(crest_r)(Z) - base_r)
    if limit_r is not None:
        R = np.minimum(R, np.vectorize(limit_r)(Z))
    assert R.min() > bore_r + 1.2, "wall under 1.2 mm"
    outer = np.c_[(R * np.cos(T)).ravel(), (R * np.sin(T)).ravel(), Z.ravel()]
    inner = np.vstack([np.c_[bore_r * np.cos(th), bore_r * np.sin(th), np.full(n, h)] for h in (z0, z1)])
    m, i, j = len(z), np.arange(n), (np.arange(n) + 1) % n
    f = []
    for k in range(m - 1):
        a, b = k * n, (k + 1) * n
        f += [np.c_[a + i, a + j, b + j], np.c_[a + i, b + j, b + i]]
    lo, hi, top = m * n, m * n + n, (m - 1) * n
    f += [np.c_[lo + i, hi + j, lo + j], np.c_[lo + i, hi + i, hi + j]]      # bore
    f += [np.c_[i, lo + j, j], np.c_[i, lo + i, lo + j]]                     # bottom
    f += [np.c_[top + i, top + j, hi + j], np.c_[top + i, hi + j, hi + i]]   # top
    mesh = trimesh.Trimesh(np.vstack([outer, inner]), np.vstack(f))
    assert mesh.is_watertight and mesh.volume > 0
    return mesh
