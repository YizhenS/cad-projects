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


def write_color_plate(path, objects, bed=(256, 256)):
    """objects: {name: [(part name, mesh placed on the plate, filament number)]}.

    Each object imports as one piece whose parts carry their own AMS filament,
    using the part settings Bambu Studio itself writes (model_settings.config).
    Not yet confirmed in Bambu Studio: part names should say the colour.
    """
    parts = [(o, n, m, f) for o, ps in objects.items() for n, m, f in ps]
    lo = np.min([m.bounds[0] for _, _, m, _ in parts], axis=0)
    hi = np.max([m.bounds[1] for _, _, m, _ in parts], axis=0)
    assert all(hi[:2] - lo[:2] < np.array(bed) - 10), "does not fit the bed"
    shift = np.r_[np.array(bed) / 2 - (lo + hi)[:2] / 2, 0]
    objs, combos, items, conf, i = [], [], [], [], 0
    for name, ps in objects.items():
        assert abs(min(m.bounds[0][2] for _, m, _ in ps)) < 0.02, f"{name} is off the bed"
        ids = []
        meta = ""
        for pn, m, fil in ps:
            i += 1
            ids.append(i)
            assert m.is_watertight, pn
            v = "".join(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in m.vertices + shift)
            t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
            objs.append(f'<object id="{i}" name={quoteattr(pn)} type="model"><mesh><vertices>{v}</vertices>'
                        f'<triangles>{t}</triangles></mesh></object>')
            meta += (f'<part id="{i}" subtype="normal_part"><metadata key="name" value={quoteattr(pn)}/>'
                     f'<metadata key="extruder" value="{fil}"/></part>')
        i += 1
        combos.append(f'<object id="{i}" name={quoteattr(name)} type="model"><components>'
                      + "".join(f'<component objectid="{k}"/>' for k in ids) + "</components></object>")
        items.append(f'<item objectid="{i}"/>')
        conf.append(f'<object id="{i}"><metadata key="name" value={quoteattr(name)}/>'
                    f'<metadata key="extruder" value="{ps[0][2]}"/>{meta}</object>')
    model = (f'<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="{NS}" '
             'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">'
             '<metadata name="Application">BambuStudio-02.03.01.51</metadata>'
             '<metadata name="BambuStudio:3mfVersion">1</metadata>'
             f'<resources>{"".join(objs + combos)}</resources><build>{"".join(items)}</build></model>')
    types = TYPES.replace("</Types>", '<Default Extension="config" ContentType="text/xml"/></Types>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", RELS)
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config",
                   f'<?xml version="1.0" encoding="UTF-8"?><config>{"".join(conf)}</config>')
    back = trimesh.load(path)                              # independent reader
    want = sum(m.volume for _, _, m, _ in parts)
    got = sum(back.geometry[back.graph[n][1]].volume for n in back.graph.nodes_geometry)
    assert len(back.graph.nodes_geometry) == len(parts) and abs(got / want - 1) < 1e-3, "read-back differs"
    print(f"{path.name}: {len(objects)} pieces, {len(parts)} coloured parts verified")
