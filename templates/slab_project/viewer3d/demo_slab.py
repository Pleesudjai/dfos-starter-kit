"""demo_slab.py, an invented slab with two fibers and one load ramp, to see the 3D viewer before real data.

EVERY VALUE HERE IS INVENTED. It is a demo, never a result, and it is measured on nothing.

Ported from make_viewer_demo.py of the dfos-digital-twin skill, same slab, grid, cables and load ramp. The slab is
6.0 x 4.0 m and 150 mm thick. Grid columns 1 to 6 at x = 0.5 to 5.5 m, rows A to E at y = 0.5 to 3.5 m. Cable F1_1
runs along row C on the bottom, turns up and comes back on the top. Cable F2_1 does the same along column 3. The
record is a point load ramp at node C3 to 150 kN in 12 scans. Bottom in tension, top in compression.
Two changes against the skill demo. The values are made in memory, no Luna file is written. No spikes are planted,
because the kit holds no cleaning, and the lead and turn read the same small noise as the legs.
"""
import io
import math
import os
import random
from datetime import datetime, timedelta

PITCH = 0.0026
ZB, ZT = 0.025, 0.125
LOAD = (2.5, 2.0)        # node C3
COLUMNS = [(str(k + 1), 0.5 + k) for k in range(6)]
ROWS = [(r, 0.5 + 0.75 * k) for k, r in enumerate("ABCDE")]
SEGMENTS = [
    # cable, seq, from, to, s0, s1, X0, Y0, Z0, X1, Y1, Z1, run
    ("F1_1", 1, "C1B", "C6B", 1.0, 6.0, 0.5, 2.0, ZB, 5.5, 2.0, ZB, "along x"),
    ("F1_1", 2, "C6B", "C6T", 6.0, 6.2, 5.5, 2.0, ZB, 5.5, 2.0, ZT, "turn"),
    ("F1_1", 3, "C6T", "C1T", 6.2, 11.2, 5.5, 2.0, ZT, 0.5, 2.0, ZT, "along x"),
    ("F2_1", 1, "A3B", "E3B", 1.0, 4.0, 2.5, 0.5, ZB, 2.5, 3.5, ZB, "along y"),
    ("F2_1", 2, "E3B", "E3T", 4.0, 4.2, 2.5, 3.5, ZB, 2.5, 3.5, ZT, "turn"),
    ("F2_1", 3, "E3T", "A3T", 4.2, 7.2, 2.5, 3.5, ZT, 2.5, 0.5, ZT, "along y"),
]
LENGTH = {"F1_1": 12.0, "F2_1": 8.0}
BASIS = "the demo, every value invented"


def write_inputs(folder):
    """The three input tables of the viewer, written for the engineer to see their columns."""
    os.makedirs(folder, exist_ok=True)
    p = {k: os.path.join(folder, k + ".csv") for k in ("segments", "slabs", "grid")}
    with io.open(p["segments"], "w", encoding="utf-8", newline="\n") as fh:
        fh.write("version,cable,source,slab,seq,from_label,to_label,s0_m,s1_m,X0_site_m,Y0_site_m,Z0_m,"
                 "X1_site_m,Y1_site_m,Z1_m,run\n")
        for c, q, a, b, s0, s1, x0, y0, z0, x1, y1, z1, run in SEGMENTS:
            fh.write("design,%s,odisi,DEMO,%d,%s,%s,%.4f,%.4f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%s\n"
                     % (c, q, a, b, s0, s1, x0, y0, z0, x1, y1, z1, run))
    with io.open(p["slabs"], "w", encoding="utf-8", newline="\n") as fh:
        fh.write("slab,thickness_m,outline,where_from\nDEMO,0.150,0 0; 6 0; 6 4; 0 4,%s\n" % BASIS)
    with io.open(p["grid"], "w", encoding="utf-8", newline="\n") as fh:
        fh.write("axis,name,pos_m,kind\n")
        fh.writelines("x,%s,%.3f,column\n" % c for c in COLUMNS)
        fh.writelines("y,%s,%.3f,row\n" % r for r in ROWS)
    return p


def _place(cable, s):
    for c, _, _, _, s0, s1, x0, y0, z0, x1, y1, z1, run in SEGMENTS:
        if c == cable and run != "turn" and s0 <= s <= s1:
            t = (s - s0) / (s1 - s0)
            return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
    return None


def records():
    """One record, the invented point load ramp, raw strain only."""
    rng = random.Random(7)
    t0 = datetime(2026, 12, 8, 9, 0, 0)
    files = []
    for cable, L in LENGTH.items():
        n = int(round((L - 0.05) / PITCH))
        s = [0.05 + i * PITCH for i in range(n)]
        shape = []
        for si in s:
            p = _place(cable, si)
            if p is None:
                shape.append(0.0)
                continue
            r = math.hypot(p[0] - LOAD[0], p[1] - LOAD[1])
            bowl = math.exp(-(r / 0.45) ** 2) - 0.25 * math.exp(-(r / 1.6) ** 2)
            shape.append((1.0 if p[2] < 0.075 else -0.6) * bowl)
        steps = []
        for k in range(12):
            P = 150.0 * k / 11
            row = [v * 0.75 * P + rng.gauss(0, 1.5) for v in shape]
            row = [float("nan") if rng.random() < 0.004 else v for v in row]
            steps.append(("scan %d of 12, %.0f kN" % (k + 1, P),
                          (t0 + timedelta(seconds=5 * k)).isoformat(" ", "seconds"), row))
        files.append(dict(cable=cable, sensor="DEMO %dm %s" % (L, cable), tare_name="before load",
                          x0=s[0], dx=PITCH, n=n, steps=steps))
    return [dict(name="DEMO, point load at C3 to 150 kN, invented", files=files)]
