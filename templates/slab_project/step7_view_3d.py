"""Step 7. See the fibers and their strain in 3D, on the laptop. No key, nothing is sent to the service.

Run after step 4:   python step7_view_3d.py my_settings.json
The demo slab:      python step7_view_3d.py my_settings.json --demo

Own slab.  The slab geometry comes from the engineer, in the tables of viewer3d_inputs/ beside the settings file,
           slabs.csv, segments.csv, records.csv and the optional grid.csv. VIEWER_INPUTS.md explains every column.
           The strain drawn is the step 4 answer of the service, raw and clean, as it was returned.
Demo.      When the settings file has no viewer3d_inputs/ folder beside it, as for sample/sample_settings.json, or
           with --demo, the page shows an invented demo slab. Every value of the demo is invented.
Settings used:   line.bottom_sensor_range, line.top_sensor_range, line.top_direction (own slab only)
Input:           results/<settings name>/step4_pair.json (own slab only)
Page written:    results/<settings name>/viewer3d/index.html, open it with a double click, it works offline.
"""
import json
import math
import statistics
import sys
from pathlib import Path

import dfos_common as c

sys.path.insert(0, str(c.HERE / "viewer3d"))
import demo_slab  # noqa: E402
import make_page  # noqa: E402

TABLES = {
    "slabs.csv": ["slab", "thickness_m", "outline"],
    "segments.csv": ["slab", "cable", "seq", "s0_m", "s1_m", "X0_site_m", "Y0_site_m", "Z0_m", "X1_site_m",
                     "Y1_site_m", "Z1_m"],
    "records.csv": ["cable", "face"],
}
NUMBERS = {"thickness_m", "seq", "s0_m", "s1_m", "X0_site_m", "Y0_site_m", "Z0_m", "X1_site_m", "Y1_site_m", "Z1_m",
           "pos_m"}


def check_python():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.version_info < (3, 11):
        c.stop("Python 3.11 or newer is needed. This is Python %d.%d." % sys.version_info[:2], 1)


def missing_inputs(folder):
    """Every table or value still to come from the engineer, one line each."""
    gaps = []
    for name, cols in list(TABLES.items()) + [("grid.csv", None)]:
        p = folder / name
        if not p.exists():
            if cols:
                gaps.append("%s is missing" % name)
            continue
        rows = make_page.read_csv(str(p))
        if cols and not rows:
            gaps.append("%s has no row yet" % name)
        for i, r in enumerate(rows, start=2):
            for k in (cols or ["axis", "name", "pos_m"]):
                v = r.get(k, "")
                if v == "":
                    gaps.append("%s line %d, %s is empty" % (name, i, k))
                elif k in NUMBERS:
                    try:
                        float(v)
                    except ValueError:
                        gaps.append("%s line %d, %s is not a number: %s" % (name, i, k, v))
            if name == "records.csv" and r.get("face") not in ("", "top", "bottom"):
                gaps.append("records.csv line %d, face shall be top or bottom, not %s" % (i, r.get("face")))
    return gaps


def sensor_length(face, p, line):
    """Position along the line of step 4, back to the sensor length of the fiber, from the line settings."""
    if face == "bottom":
        return line["bottom_sensor_range"][0] + p
    if line["top_direction"] == "reversed":
        return line["top_sensor_range"][1] - p
    return line["top_sensor_range"][0] + p


def tie_check(face, s, raw, answer):
    """The placed readings of the step 4 answer carry the sensor length and the raw strain. Every one found must agree."""
    placed = (((answer.get("placement") or {}).get("faces") or {}).get(face) or {}).get("readings") or []
    table = {round(r[0] * 10000): r[1] for r in placed}
    found = agree = 0
    for si, v in zip(s, raw):
        k = round(si * 10000)
        for kk in (k, k - 1, k + 1):
            if kk in table:
                found += 1
                w = table[kk]       # a dropped reading is null on both sides and agrees
                agree += (v is None and w is None) or (v is not None and w is not None and abs(w - v) <= 0.051)
                break
    return found, agree, len(placed)


def own_slab(settings, spath, out, folder):
    gaps = missing_inputs(folder)
    if gaps:
        c.stop("The 3D view of the own slab needs geometry that only the engineer can give. These tables or values "
               "in " + str(folder) + " are still missing:\n  " + "\n  ".join(gaps) + "\nFill them as "
               "VIEWER_INPUTS.md says, one value at a time, or see the invented demo slab with   python "
               "step7_view_3d.py " + spath.name + " --demo", 2)
    c.require(settings, [("line", "bottom_sensor_range"), ("line", "top_sensor_range"), ("line", "top_direction")])
    line = c.section(settings, "line")
    p4 = out / "step4_pair.json"
    if not p4.exists():
        c.stop("The answer of step 4 is missing (" + str(p4) + "). Run step 4 first.", 2)
    answer = json.loads(p4.read_text(encoding="utf-8"))
    files = []
    for r in make_page.read_csv(str(folder / "records.csv")):
        fib = (answer.get("fibers") or {}).get(r["face"])
        if not fib:
            c.stop("The step 4 answer holds no " + r["face"] + " fiber.", 2)
        s = [sensor_length(r["face"], p, line) for p in fib["position_m"]]
        raw, cln = fib["raw_microstrain"], fib["clean_microstrain"]
        found, agree, total = tie_check(r["face"], s, raw, answer)
        print("Step 7, %s fiber drawn as cable %s, %d readings, sensor length %.4f to %.4f m"
              % (r["face"], r["cable"], len(s), min(s), max(s)))
        print("   tie check, %d of %d placed readings of step 4 found at the same sensor length, %d agree"
              % (found, total, agree))
        if found < 50 or agree < found:
            c.stop("The step 4 positions of the " + r["face"] + " fiber do not tie to its sensor length through the "
                   "line settings. Check line.bottom_sensor_range, line.top_sensor_range and line.top_direction.", 2)
        order = sorted(range(len(s)), key=lambda i: s[i])
        nan = float("nan")
        x = [s[i] for i in order]
        files.append(dict(cable=r["cable"], sensor=str(fib.get("sensor") or r["face"] + " fiber"),
                          tare_name="tare of the scan file", x0=x[0], dx=statistics.median(
                              [b - a for a, b in zip(x, x[1:])]), n=len(x), x=x,
                          steps=[("the scan of step 4", "no time in the answer",
                                  [nan if raw[i] is None else raw[i] for i in order],
                                  [nan if cln[i] is None else cln[i] for i in order])]))
    st = answer.get("settings") or {}
    status = str(answer.get("settings_status", ""))
    clean = dict(values=dict(cutoff_m=(st.get("lowpass_cutoff") or {}).get("value", math.nan),
                             spike_rule=(st.get("spike_rule") or {}).get("value", "")),
                 rulings=dict(settings="not ruled" if "not ruled" in status else status))
    label = str(answer.get("data_label") or "")
    rec = [dict(name="step 4 answer" + (", " + label if label else ""), files=files)]
    page = out / "viewer3d"
    make_page.build(str(page), spath.stem + ", DFOS strain along the fiber path, draft",
                    str(folder / "segments.csv"), str(folder / "slabs.csv"), str(folder / "grid.csv"), rec,
                    clean=clean, clean_name="step 4 answer of the service")
    return page


def demo(out):
    print("Step 7, the DEMO slab. Every value of the demo is invented. It is measured on nothing.")
    page = out / "viewer3d"
    p = demo_slab.write_inputs(str(page / "inputs"))
    make_page.build(str(page), "DEMO slab, every value invented", p["segments"], p["slabs"], p["grid"],
                    demo_slab.records())
    print("   demo tables written: " + str(page / "inputs"))
    return page


def main():
    check_python()
    args = [a for a in sys.argv if a != "--demo"]
    settings, spath, out = c.load_settings(args)
    print("Step 7 runs on this laptop. No key is used and nothing is sent to the service.")
    folder = spath.parent / "viewer3d_inputs"
    if "--demo" in sys.argv:
        page = demo(out)
    elif not folder.exists():
        print("There is no folder viewer3d_inputs beside " + spath.name + ". No slab geometry was given.")
        print("The run of steps 1 to 4 is not drawn, because a slab outline and thickness would have to be invented.")
        page = demo(out)
    else:
        try:
            page = own_slab(settings, spath, out, folder)
        except ValueError as e:
            c.stop("A table of viewer3d_inputs could not be read. " + str(e), 2)
        print("Draft. Preview only, not for design.")
    print("page written: " + str(page / "index.html"))
    print("Open it with a double click. It works offline. Drag to orbit, click a fiber for its strain.")


if __name__ == "__main__":
    main()
