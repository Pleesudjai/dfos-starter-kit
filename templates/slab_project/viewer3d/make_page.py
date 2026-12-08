"""make_page.py, writes the offline 3D viewer page. Display only, no method inside.

Ported from dfos_viewer3d.py of the dfos-digital-twin skill. The port keeps the parts that DRAW strain, the segment
table, the slab outline, the grid and the page writer. It leaves out the cleaning (spike rules, gap refill, low pass)
and the ODiSI file reader, which stay on the hosted service. Strain arrives here already as numbers, one list per
load step, and is drawn as given. Plain Python, no numpy, no install.

Inputs, as CSV files in the same columns as the skill:
    segments.csv  cable, seq, s0_m, s1_m, X0_site_m, Y0_site_m, Z0_m, X1_site_m, Y1_site_m, Z1_m, and optional
                  version, slab, run, source, from_label, to_label. X, Y in plan (m), Z height above the slab bottom (m).
    slabs.csv     slab, thickness_m, outline as "x y; x y; ...". Required here, the kit draws no slab it was not given.
    grid.csv      optional. axis (x or y), name, pos_m, kind.
"""
import base64
import csv
import html
import io
import json
import math
import os
import shutil
import struct
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
REQUIRED = ["cable", "seq", "s0_m", "s1_m", "X0_site_m", "Y0_site_m", "Z0_m", "X1_site_m", "Y1_site_m", "Z1_m"]
VENDOR = ("three.min.js", "OrbitControls.js", "CSS2DRenderer.js", "LICENSE")


def b64(values):
    """Little endian float32, base64, NaN kept, the record format of the viewer."""
    return base64.b64encode(struct.pack("<%df" % len(values), *values)).decode("ascii")


def read_csv(path):
    with io.open(path, encoding="utf-8-sig", newline="") as fh:
        return [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh)]


def load_segments(path):
    rows = read_csv(path)
    if not rows:
        raise ValueError("segments file %s is empty" % path)
    missing = [c for c in REQUIRED if c not in rows[0]]
    if missing:
        raise ValueError("segments file lacks columns %s" % missing)
    out = []
    for r in rows:
        for k, d in (("version", "design"), ("source", "odisi"), ("slab", "slab")):
            r[k] = r.get(k) or d
        for k in ("from_label", "to_label", "run"):
            r.setdefault(k, "")
        f = {k: float(r[k]) for k in REQUIRED[2:]}
        dx, dy = f["X1_site_m"] - f["X0_site_m"], f["Y1_site_m"] - f["Y0_site_m"]
        if r["run"] == "turn" or math.hypot(dx, dy) < 1e-6:
            r["run"], d = "turn", "turn"
        else:      # the drawing direction of a run, from the angle of its two ends in plan
            ang = abs(math.degrees(math.atan2(dy, dx))) % 180
            d = "x" if (ang < 20 or ang > 160) else ("y" if 70 < ang < 110 else "diagonal")
            r["run"] = r["run"] or ("along x" if d == "x" else "along y" if d == "y" else "diagonal")
        if f["s1_m"] < f["s0_m"]:
            raise ValueError("segment %s seq %s has s1 < s0" % (r["cable"], r["seq"]))
        r["_dir"], r["_f"] = d, f
        out.append(r)
    return out


def load_slabs(path, segs):
    slabs = {}
    for r in read_csv(path):
        pts = [[float(v) for v in p.split()] for p in r["outline"].split(";") if p.strip()]
        if len(pts) < 3:
            raise ValueError("slab %s outline needs three points or more" % r["slab"])
        slabs[r["slab"]] = dict(slab=r["slab"], thickness=float(r["thickness_m"]), outline=pts,
                                basis=r.get("where_from") or "slabs.csv")
    lost = sorted({s["slab"] for s in segs} - set(slabs))
    if lost:
        raise ValueError("slabs.csv has no row for slab %s, the kit draws no slab it was not given" % lost)
    for s in segs:          # top or bottom face, from the height of the run against half the slab thickness
        t = slabs[s["slab"]]["thickness"]
        z = 0.5 * (s["_f"]["Z0_m"] + s["_f"]["Z1_m"])
        s["_face"] = "turn" if s["_dir"] == "turn" else ("bottom" if z <= 0.5 * t else "top")
    return slabs


def load_grid(path):
    if not path or not os.path.exists(path):
        return []
    out = []
    for r in read_csv(path):
        if r.get("axis") not in ("x", "y"):
            raise ValueError("grid.csv axis must be x or y, got %r" % r.get("axis"))
        out.append(dict(axis=r["axis"], name=r["name"], pos=float(r["pos_m"]), slab=r.get("slab", ""),
                        kind=r.get("kind", "")))
    return out


def build(out, title, segments_csv, slabs_csv, grid_csv, records, clean=None, clean_name="none"):
    """records: list of dict(name, files=[dict(cable, sensor, tare_name, x0, dx, n, steps, optional x)]).
    steps: list of (label, time, raw values) or (label, time, raw values, clean values). Values are drawn as given.
    No clean version is made here. Clean values are drawn only when they arrive from the hosted service, and `clean`
    then holds the settings the service echoed, dict(values=dict(cutoff_m, spike_rule), rulings=dict(...))."""
    segs = load_segments(segments_csv)
    slabs = load_slabs(slabs_csv, segs)
    cables = {s["cable"] for s in segs}
    os.makedirs(os.path.join(out, "data"), exist_ok=True)
    tests = []
    for k, rec in enumerate(records):
        rid = "rec_%03d" % (k + 1)
        files = []
        for f in rec["files"]:
            steps = []
            for st in f["steps"]:
                row = dict(label=st[0], t=st[1], r=b64(st[2]))
                if len(st) > 3 and st[3] is not None:
                    row["c"] = b64(st[3])
                steps.append(row)
            g = dict(cable=f["cable"], file=f["cable"], sensor=f["sensor"], tare=1, tare_name=f["tare_name"],
                     n=f["n"], x0=f["x0"], dx=f["dx"], placed=f["cable"] in cables, duplicates=0, steps=steps)
            if f.get("x"):
                g["x"] = b64(f["x"])
            files.append(g)
        with io.open(os.path.join(out, "data", rid + ".js"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("DFOS_REC(%s, %s);\n" % (json.dumps(rid), json.dumps(dict(files=files), separators=(",", ":"))))
        tests.append(dict(id=rid, name=rec["name"], nsteps=max(len(f["steps"]) for f in files),
                          files=[dict(cable=f["cable"], placed=f["placed"], tare=1) for f in files]))
    seg_out = [dict(v=s["version"], c=s["cable"], seq=int(float(s["seq"])), s0=s["_f"]["s0_m"], s1=s["_f"]["s1_m"],
                    X0=s["_f"]["X0_site_m"], Y0=s["_f"]["Y0_site_m"], Z0=s["_f"]["Z0_m"], X1=s["_f"]["X1_site_m"],
                    Y1=s["_f"]["Y1_site_m"], Z1=s["_f"]["Z1_m"], run=s["run"], dir=s["_dir"], face=s["_face"],
                    slab=s["slab"], a=s["from_label"], b=s["to_label"], src=s["source"]) for s in segs]
    manifest = dict(title=title, built=datetime.now().strftime("%Y-%m-%d %H:%M"), clean=clean, clean_name=clean_name,
                    group_by="record", slabs=list(slabs.values()), segs=seg_out, grid=load_grid(grid_csv),
                    versions=sorted({s["version"] for s in segs}, key=lambda v: (v != "design", v)),
                    tests=tests, skipped=[])
    write_page(out, manifest)
    return manifest


def write_page(out, manifest):
    vend = os.path.join(out, "vendor")
    os.makedirs(vend, exist_ok=True)
    for name in VENDOR:
        shutil.copyfile(os.path.join(HERE, "vendor", name), os.path.join(vend, name))
    for name in ("strain_core.js", "viewer3d.js"):
        shutil.copyfile(os.path.join(HERE, name), os.path.join(out, name))
    tpl = io.open(os.path.join(HERE, "viewer.html"), encoding="utf-8").read()
    data = json.dumps(manifest, separators=(",", ":")).replace("</", "<\\/")
    page = tpl.replace("{{TITLE}}", html.escape(manifest["title"])).replace("{{MANIFEST}}", data)
    with io.open(os.path.join(out, "index.html"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)
