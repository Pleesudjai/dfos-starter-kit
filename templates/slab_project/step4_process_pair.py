"""Step 4. Process one top and bottom profile pair with the hosted tool dfos_process_profile_pair.

Run:   python step4_process_pair.py my_settings.json

The tool returns raw strain beside clean strain, the pairing of the two fibers on one line, curvature from
bottom minus top, crack zones found on raw strain, and moment ONLY when the settings name a moment-curvature
table of the caller. Every processing setting comes from the settings file. None has a default.

Settings used:   files.odisi_scan_file, line.*, processing.*, optional.* (see my_settings_TEMPLATE.json)
Input, if present: results/<settings name>/step2_placed_top.json and step2_placed_bottom.json. Their segment
                 tables are sent, so each reading is tagged with its leg and plan position.
The scan file is read from disk and sent unchanged when it holds one scan row. When it holds several,
line.scan_row picks one, and the program keeps the header lines and that row only, with every value as in the file.
Answers saved:   results/<settings name>/step4_pair.json and the returned figures as step4_<name>.png
"""
import json
import sys

import dfos_common as c

LINE_KEYS = ["bottom_sensor_range", "top_sensor_range", "top_direction"]
PROCESSING_KEYS = ["spike_rule", "spike_gradient_limit", "spike_median_window", "spike_median_tolerance",
                   "spike_max_passes", "gap_limit", "gap_refill", "min_piece_length", "edge_length",
                   "trim_end_gaps", "lowpass_cutoff", "lowpass_order", "top_fiber_depth", "bottom_fiber_depth",
                   "curvature_sign_convention", "curvature_every_nth_reading", "curvature_max_gap",
                   "crack_threshold", "crack_bridge_readings"]
HEADER_ROWS = ("x-axis", "tare", "gage/segment name")


def one_scan_row(text, scan_row):
    """Return the text with its header lines and one scan row. No value is changed."""
    lines = text.splitlines(keepends=True)
    dash = next((i for i, ln in enumerate(lines) if ln.strip().startswith("-----")), None)
    if dash is None:
        c.stop("The scan file has no dashed line. Use the ODiSI text export of the scan.", 2)
    rows = [i for i in range(dash + 1, len(lines))
            if lines[i].strip() and lines[i].split("\t", 1)[0].strip().lower() not in HEADER_ROWS]
    if not rows:
        c.stop("The scan file holds no scan row after its x-axis and Tare rows.", 2)
    if len(rows) == 1:
        return text, 1, 1
    if scan_row is None:
        c.stop("The scan file holds %d scan rows and the tool takes one. Set line.scan_row to the row to "
               "process, 1 to %d, counted from the first scan row after the Tare row." % (len(rows), len(rows)), 2)
    if not isinstance(scan_row, int) or not 1 <= scan_row <= len(rows):
        c.stop("line.scan_row must be a whole number from 1 to %d." % len(rows), 2)
    keep = lines[:rows[0]] + [lines[rows[scan_row - 1]]]
    return "".join(keep), scan_row, len(rows)


def main():
    c.check_python()
    settings, spath, out = c.load_settings(sys.argv)
    c.require(settings, [("files", "odisi_scan_file")] + [("line", k) for k in LINE_KEYS]
              + [("processing", k) for k in PROCESSING_KEYS])
    args = {k: c.value(settings, "processing", k) for k in PROCESSING_KEYS}
    args.update({k: c.value(settings, "line", k) for k in LINE_KEYS})

    scan_path = c.data_file(spath, c.value(settings, "files", "odisi_scan_file"))
    text, row, nrows = one_scan_row(scan_path.read_text(encoding="utf-8"), c.value(settings, "line", "scan_row"))
    args["odisi_text"] = text

    tables = []
    for f in ("bottom", "top"):
        p = out / ("step2_placed_" + f + ".json")
        if p.exists():
            tables += json.loads(p.read_text(encoding="utf-8")).get("segment_table", [])
    if tables:
        args["segment_table"] = tables

    lp = c.value(settings, "optional", "load_point_mm")
    if lp is not None:
        args["load_point_mm"] = lp
    label = c.value(settings, "optional", "data_label")
    if label is not None:
        args["data_label"] = label
    mc = c.value(settings, "optional", "moment_curvature_file")
    if mc is not None:
        args["moment_curvature"] = json.loads(c.data_file(spath, mc).read_text(encoding="utf-8"))
    args["include_figures"] = True
    key = c.get_key()

    async def work(call):
        ans = await call("dfos_process_profile_pair", args)
        p = c.save_json(out, "step4_pair.json", ans)
        print("Step 4, scan row %d of %d, %s, segment tables of step 2 %s" % (
            row, nrows, scan_path.name, "sent" if tables else "not found, not sent"))
        for face in ("bottom", "top"):
            fb = (ans.get("fibers") or {}).get(face, {})

            def pk(k):
                v = fb.get(k) or {}
                return "%s at %s m" % (v.get("microstrain"), v.get("position_m"))

            print("   %s fiber, %s readings: raw peak %s, clean peak %s, raw min %s, clean min %s" % (
                face, fb.get("readings"), pk("peak_raw"), pk("peak_clean"), pk("min_raw"), pk("min_clean")))
            print("      flag counts " + json.dumps(fb.get("flag_counts")))
            for piece in fb.get("pieces", []) or []:
                print("      " + json.dumps(piece))
        cv = ans.get("curvature") or {}
        raw, cl = cv.get("peak_raw") or {}, cv.get("peak_clean") or {}
        print("   curvature, %s: raw peak %s at %s m, clean peak %s at %s m, separation %s mm" % (
            cv.get("unit"), raw.get("phi"), raw.get("position_m"), cl.get("phi"), cl.get("position_m"),
            cv.get("separation_mm")))
        for face, zones in ((ans.get("crack_zones") or {}).items()):
            if not isinstance(zones, list):
                continue
            print("   crack zones, %s: %d" % (face, len(zones)))
            for z in zones:
                print("      %s to %s m, width %s mm, peak %s microstrain, labelled %s" % (
                    z.get("start_m"), z.get("end_m"), z.get("width_mm"), z.get("peak_microstrain"), z.get("labelled")))
        m = ans.get("moment")
        if isinstance(m, dict) and not m.get("given"):
            print("   moment: " + str(m.get("note")))
        elif m is not None:
            print("   moment: returned from your table, see the key moment in step4_pair.json.")
        print("   settings status: " + str(ans.get("settings_status")))
        for note in ans.get("notes", []) or []:
            print("   tool note: " + str(note))
        for fig in c.save_figures(out, "step4", ans):
            print("   figure saved: " + str(fig))
        print("   answer saved: " + str(p))

    c.run_calls(key, work)


if __name__ == "__main__":
    main()
