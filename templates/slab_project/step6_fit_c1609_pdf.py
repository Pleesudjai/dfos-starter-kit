"""Step 6. Fit an ASTM C1609 load-deflection plot or table from a PDF with the hosted tools. Draft, preview only.

Run in two passes:
   python step6_fit_c1609_pdf.py my_settings.json              pass 1, the server reads the PDF and PROPOSES the
                                                               record. Nothing is fitted. One paid read per run.
   python step6_fit_c1609_pdf.py my_settings.json --confirm    pass 2, after the engineer has checked the record of
                                                               pass 1. The PDF is not read again.

Pass 1 uses   c1609.pdf_file. Tool preview_c1609_record_from_pdf.
Pass 2 uses   the saved answer of pass 1, and c1609.E, c1609.xi, c1609.eps_cy and c1609.eps_cu, the four held values
              the server never reads from a sheet. The engineer types them in the settings file. Geometry L, b, h and
              S2 come from the sheet where it prints them. c1609_geometry.* fills only a value the sheet does not
              print, and the program stops when a typed value differs from a printed one.
              Tools preview_c1609_fit_from_sheet, preview_job_status (polled every 2 s), preview_c1609_report.
Answers saved:   results/<settings name>/step6_record_read.json (pass 1), step6_fit.json, step6_report.md,
                 step6_report.html, step6_fig_<name>.svg (pass 2)
"""
import asyncio
import base64
import hashlib
import json
import sys
import time

import dfos_common as c

DRAFT = "DRAFT. Preview only, not for design. Not verified and not stamped by the author."
HELD = ["E", "xi", "eps_cy", "eps_cu"]
GEOMETRY = ["L", "b", "h", "S2"]
POLL_S = 2
WAIT_LIMIT_S = 900


def read_pass(out, pdf):
    data = pdf.read_bytes()
    key = c.get_key()
    print("Step 6, pass 1, %s, %d bytes, sha256 %s" % (pdf.name, len(data), hashlib.sha256(data).hexdigest()[:16]))

    async def work(call):
        ans = await call("preview_c1609_record_from_pdf", {"inputs_json": json.dumps(
            {"name": pdf.name, "data_base64": base64.b64encode(data).decode("ascii")})})
        p = c.save_json(out, "step6_record_read.json", ans)
        prop = ans.get("proposal") or {}
        rec = prop.get("record") or {}
        rows = rec.get("rows") or []
        units = rec.get("units") or {}
        print("   " + str(ans.get("status_line")))
        print("   route " + str(prop.get("route")) + ", rows " + str(len(rows)) + ", deflection in "
              + str(units.get("deflection")) + ", load in " + str(units.get("load")))
        if rows:
            peak = max(rows, key=lambda r: r["load"])
            print("   first row     %s, %s" % (rows[0]["deflection"], rows[0]["load"]))
            print("   largest load  %s at %s" % (peak["load"], peak["deflection"]))
            print("   last row      %s, %s" % (rows[-1]["deflection"], rows[-1]["load"]))
        if rec.get("approximate"):
            print("   " + str((rec.get("digitized") or {}).get("label", "APPROXIMATION")))
            if rec.get("ordering"):
                print("   " + str(rec["ordering"].get("sentence")))
        geo = prop.get("geometry_mm") or {}
        print("   geometry printed on the sheet: " + (", ".join("%s = %s mm" % kv for kv in geo.items()) or "none"))
        for m in prop.get("missing") or []:
            print("   not read: " + str(m.get("field")) + ", " + str(m.get("reason")))
        print("   flagged rows: " + str(len(prop.get("flagged_rows") or [])))
        usd = sum(u.get("usd", 0) for u in ans.get("usage") or [])
        print("   cost of the read, as the server states it: %.4f USD" % usd)
        print("   " + str(ans.get("note")))
        print("   answer saved: " + str(p))
        print("   Nothing is fitted. Check the record in the answer file, then type the four held values in the")
        print("   settings file and run again with --confirm.")
        print("   " + DRAFT)

    c.run_calls(key, work)


def fit_pass(settings, out, pdf):
    saved = out / "step6_record_read.json"
    if not saved.exists():
        c.stop("The answer of pass 1 is missing (" + str(saved) + "). Run the program once without --confirm.", 2)
    read = json.loads(saved.read_text(encoding="utf-8"))
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if (read.get("file") or {}).get("sha256") not in (None, digest):
        c.stop("The saved record was read from another file than " + pdf.name + ". Run pass 1 again on this file.", 2)
    prop = read.get("proposal") or {}
    rec = prop.get("record") or {}
    rows = rec.get("rows") or []
    if not rows:
        c.stop("Pass 1 proposed no record, nothing to fit. The server said: " + str(read.get("status_line")), 2)
    c.require(settings, [("c1609", k) for k in HELD])
    held = {k: c.value(settings, "c1609", k) for k in HELD}
    printed = prop.get("geometry_mm") or {}
    geometry, missing = {}, []
    for k in GEOMETRY:
        typed = c.value(settings, "c1609_geometry", k)
        if k in printed and printed[k] is not None:
            if typed is not None and float(typed) != float(printed[k]):
                c.stop("c1609_geometry.%s is %s but the sheet prints %s mm. Leave it null or make them agree."
                       % (k, typed, printed[k]), 2)
            geometry[k] = printed[k]
        elif typed is not None:
            geometry[k] = typed
        else:
            missing.append("c1609_geometry." + k)
    if missing:
        c.stop("The sheet does not print these values and the settings file leaves them empty. The engineer must "
               "supply each one:\n  " + "\n  ".join(missing), 2)
    units = rec.get("units") or {}
    sheet = {"file_name": pdf.stem,
             "record": {"rows": [[r["deflection"], r["load"]] for r in rows],
                        "deflection_unit": units.get("deflection"), "load_unit": units.get("load"),
                        "approximate": bool(rec.get("approximate"))},
             "geometry": geometry, "held": held}
    print("Step 6, pass 2, %d confirmed rows of %s" % (len(rows), pdf.name))
    print("   geometry " + ", ".join("%s = %s mm" % kv for kv in geometry.items()))
    print("   held values typed by the engineer " + ", ".join("%s = %s" % kv for kv in held.items()))
    key = c.get_key()

    async def work(call):
        sub = await call("preview_c1609_fit_from_sheet", {"inputs_json": json.dumps(sheet)})
        jid = sub.get("job_id")
        if not jid:
            c.stop("The fit was not started. The server answered: " + json.dumps(sub)[:800], 4)
        print("   fit job started, the server expects %s s" % sub.get("expected_s"))
        t0 = time.time()
        while True:
            st = await call("preview_job_status", {"job_id": jid})
            if st.get("state") not in ("queued", "running", "pending"):
                break
            if time.time() - t0 > WAIT_LIMIT_S:
                c.stop("The fit job is still %s after %d s. Run pass 2 again later." % (st.get("state"), WAIT_LIMIT_S), 4)
            await asyncio.sleep(POLL_S)
        print("   job state %s after %.1f s" % (st.get("state"), time.time() - t0))
        p = c.save_json(out, "step6_fit.json", st)
        if st.get("state") != "done":
            c.stop("The fit did not finish. See " + str(p), 4)
        res = st.get("result") or {}
        print("   " + str(res.get("status")))
        print("   " + str(res.get("trust")))
        print("   parameter        value           identification")
        for prm in res.get("parameters") or []:
            v = prm.get("value")
            vs = "%.6g" % v if isinstance(v, (int, float)) else str(v)
            print("   %-16s %-15s %s" % (prm.get("name"), vs, prm.get("status")))
        law = (res.get("card") or {}).get("tension") or {}
        if law:
            print("   tension law, beta = " + ", ".join("%.4g" % b for b in law.get("beta", [])))
            print("                mu   = " + ", ".join("%.4g" % m for m in law.get("mu", [])))
        fit = res.get("fit") or {}
        if fit:
            print("   fit error RMS %.1f N = %.3f %% of P1, P1 %.1f N, window %s to %s mm" % (
                fit.get("rms_N"), fit.get("rms_pct_P1"), fit.get("P1_record_N"),
                (fit.get("window_mm") or [None, None])[0], (fit.get("window_mm") or [None, None])[1]))
        rep = await call("preview_c1609_report", {"job_id": jid})
        (out / "step6_report.md").write_text(rep.get("report_markdown") or "", encoding="utf-8")
        (out / "step6_report.html").write_text(rep.get("report_html") or "", encoding="utf-8")
        figs = []
        for name, svg in (rep.get("figures") or {}).items():
            fp = out / ("step6_fig_" + name + ".svg")
            fp.write_text(svg, encoding="utf-8")
            figs.append(fp.name)
        print("   draft card saved on the server: " + str(rep.get("card_id")))
        print("   report saved: " + str(out / "step6_report.md") + " and step6_report.html")
        if figs:
            print("   figures saved: " + ", ".join(figs))
        print("   answer saved: " + str(p))
        print("   " + DRAFT)

    c.run_calls(key, work)


def main():
    c.check_python()
    settings, spath, out = c.load_settings(sys.argv)
    c.require(settings, [("c1609", "pdf_file")])
    pdf = c.data_file(spath, c.value(settings, "c1609", "pdf_file"))
    if "--confirm" in sys.argv[2:]:
        fit_pass(settings, out, pdf)
    else:
        read_pass(out, pdf)


if __name__ == "__main__":
    main()
