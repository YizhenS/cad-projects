"""Turn a plain 3MF into a real Bambu Studio project, and prove it by slicing.

A 3MF that only holds parts opens with whatever filaments the user has set up,
so its colours are lost. Bambu Studio's own command line adds the printer,
process and filament settings; the result opens with its colours in place.

Bambu Studio: official AppImage, unpacked in ~/.local/opt/bambu-studio
(./BambuStudio_*.AppImage --appimage-extract).
"""
import json
import os
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

APP = Path.home() / ".local/opt/bambu-studio/squashfs-root"
PROFILES = APP / "resources/profiles/BBL"
META = {"name", "inherits", "type", "from", "instantiation", "setting_id", "filament_id", "include"}


def preset(kind, name):
    """A system preset with everything it inherits filled in."""
    table = preset.cache.setdefault(kind, {})
    if not table:
        for f in (PROFILES / kind).rglob("*.json"):
            d = json.loads(f.read_text())
            if "name" in d:
                table[d["name"]] = d
    d = table[name]
    out = preset(kind, d["inherits"]) if d.get("inherits") else {}
    for inc in d.get("include", []):
        out |= {k: v for k, v in preset(kind, inc).items() if k not in META}
    out |= d
    return out | {"inherits": "", "from": "system"}


preset.cache = {}


def run(args, cwd):
    p = subprocess.run([str(APP / "AppRun"), "--debug", "1", *map(str, args)], cwd=cwd, capture_output=True, text=True,
                       timeout=600)
    res = Path(cwd) / "result.json"
    msg = json.loads(res.read_text()).get("error_string") if res.exists() else p.stdout[-500:]
    assert p.returncode == 0, f"Bambu Studio failed ({p.returncode}): {msg}"


def make_project(src, dst, colours, filaments="Bambu PLA Basic @BBL P2S",
                 printer="Bambu Lab P2S 0.4 nozzle", process="0.20mm Standard @BBL P2S",
                 bed="Textured PEI Plate", unused=(), **process_overrides):
    """colours: hex per AMS slot, in order; filaments: one preset name, or one per slot; unused: slots kept only to match the AMS order. Returns {time, grams, changes} from a test slice."""
    dst = Path(dst).resolve()
    names = [filaments] * len(colours) if isinstance(filaments, str) else list(filaments)
    assert len(names) == len(colours)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "machine.json").write_text(json.dumps(preset("machine", printer)))
        (tmp / "process.json").write_text(json.dumps(
            preset("process", process) | {"curr_bed_type": bed} | process_overrides))
        for i, (c, filament) in enumerate(zip(colours, names)):
            (tmp / f"f{i}.json").write_text(json.dumps(preset("filament", filament) | {"filament_colour": [c]}))
        run(["--load-settings", "machine.json;process.json", "--load-filaments",
             ";".join(f"f{i}.json" for i in range(len(colours))), "--outputdir", tmp, "--export-3mf", "project.3mf",
             Path(src).resolve()], tmp)
        # open the project with nothing else supplied, as a user would, and slice it
        run(["--slice", "0", "--outputdir", tmp, "--export-3mf", "sliced.3mf", "project.3mf"], tmp)
        with zipfile.ZipFile(tmp / "project.3mf") as z:
            conf = json.loads(z.read("Metadata/project_settings.config"))
            root = ET.fromstring(z.read("Metadata/model_settings.config"))

        def meta(e, key):
            return next((m.get("value") for m in e.findall("metadata") if m.get("key") == key), None)
        # a part without its own filament uses its object's
        parts = [(meta(q, "name"), meta(q, "extruder") or meta(o, "extruder")) for o in root.findall("object")
                 for q in o.findall("part")]
        assert conf["filament_colour"] == list(colours) and conf["filament_settings_id"] == names and conf["printer_settings_id"] == printer
        assert {int(e) for _, e in parts} == set(range(1, len(colours) + 1)) - set(unused), f"colours lost: {parts}"
        g = (tmp / "plate_1.gcode").read_text()
        tools = [int(t) for t in re.findall(r"^T(\d+)$", g, re.M) if int(t) < len(colours)]
        order = [t for i, t in enumerate(tools) if i == 0 or t != tools[i - 1]]
        grams = re.search(r"total filament weight \[g\] : ([\d.,]+)", g).group(1).split(",")
        assert sum(float(x) > 0 for x in grams) == len(colours) - len(unused), f"filament use is wrong: {grams}"
        os.replace(tmp / "project.3mf", dst) if dst.parent.stat().st_dev == tmp.stat().st_dev else \
            dst.write_bytes((tmp / "project.3mf").read_bytes())
        info = {"time": re.search(r"total estimated time: ([^\n;]+)", g).group(1).strip(),
                "grams": round(sum(map(float, grams)), 1), "changes": len(order)}
    print(f"{dst.name}: opens and slices with {len(colours)} filaments, {info}")
    return info
