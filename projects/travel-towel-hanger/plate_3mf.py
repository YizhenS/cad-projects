"""Write several meshes to one 3MF as separate, named objects.

trimesh's own writer is avoided: it can flip the normals of internal pockets.
"""
import re
import zipfile
from xml.sax.saxutils import quoteattr

import numpy as np
import trimesh

NS = "http://schemas.openxmlformats.org/3markup/core/2015/02"
TYPES = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/'
         'content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.'
         'relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.'
         '3dmanufacturing-3dmodel+xml"/></Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/'
        '2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.'
        'com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')


def write_plate(path, parts, bed=(256, 256)):
    """parts: {name: mesh already placed on the plate}. Centres them on the bed."""
    lo = np.min([m.bounds[0] for m in parts.values()], axis=0)
    hi = np.max([m.bounds[1] for m in parts.values()], axis=0)
    assert all(hi[:2] - lo[:2] < np.array(bed) - 10), "does not fit the bed"
    shift = np.r_[np.array(bed) / 2 - (lo + hi)[:2] / 2, 0]
    objs, items = [], []
    for i, (name, m) in enumerate(parts.items(), 1):
        assert m.is_watertight, name
        v = "".join(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in m.vertices + shift)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        objs.append(f'<object id="{i}" name={quoteattr(name)} type="model"><mesh><vertices>{v}</vertices>'
                    f'<triangles>{t}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}"/>')
    model = (f'<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="{NS}">'
             f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("3D/3dmodel.model", model)
    verify(path, parts)


def verify(path, parts):
    """Read the file back: every object present, closed and the right volume."""
    s = zipfile.ZipFile(path).read("3D/3dmodel.model").decode()
    found = re.findall(r'<object id="\d+" name="([^"]*)"[^>]*>(.*?)</object>', s, re.S)
    assert [n for n, _ in found] == list(parts), "objects missing"
    for name, body in found:
        v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body), float)
        f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', body), int)
        m = trimesh.Trimesh(v, f, process=False)
        assert m.is_watertight and abs(m.volume / parts[name].volume - 1) < 1e-3, name
        assert v.min() > -0.02 and v[:, 2].min() < 0.02, f"{name} is off the bed"
    print(f"{path.name}: {len(found)} separate objects verified: {', '.join(parts)}")
