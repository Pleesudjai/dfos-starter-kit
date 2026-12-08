"""Step 1. Read the header of each Luna _gages export with the hosted tool dfos_luna_header.

Run:   python step1_read_header.py my_settings.json
       python step1_read_header.py my_settings.json top        (one face only)

Settings used:   files.top_header_file, files.bottom_header_file, header.accept_x_suffix,
                 header.send_face_from_file_key (optional)
The file is read from disk. The program sends the header lines up to and including the x-axis row after the
dashed line, with every value as in the file. A header-only file is sent whole. Scan rows below the x-axis row, when the
file has them, stay on the laptop. No value is changed.
Answers saved:   results/<settings name>/step1_header_top.json and step1_header_bottom.json
"""
import sys

import dfos_common as c


def header_part(text):
    """Return (text up to and including the x-axis row after the dashed line, True when rows were left out)."""
    lines = text.splitlines(keepends=True)
    dash = next((i for i, ln in enumerate(lines) if ln.strip().startswith("-----")), None)
    if dash is None:
        return text, False
    for i in range(dash + 1, len(lines)):
        if lines[i].split("\t", 1)[0].strip().lower() == "x-axis":
            head = "".join(lines[:i + 1])
            return head, len(head) < len(text) and bool(text[len(head):].strip())
    return text, False


def main():
    c.check_python()
    settings, spath, out = c.load_settings(sys.argv)
    faces = [sys.argv[2]] if len(sys.argv) > 2 else ["top", "bottom"]
    for f in faces:
        if f not in ("top", "bottom"):
            c.stop("The face must be top or bottom, not " + f, 2)
    c.require(settings, [("files", f + "_header_file") for f in faces] + [("header", "accept_x_suffix")])
    accept = c.value(settings, "header", "accept_x_suffix")
    send_face = c.value(settings, "header", "send_face_from_file_key")
    texts, cut = {}, {}
    for f in faces:
        whole = c.data_file(spath, c.value(settings, "files", f + "_header_file")).read_text(encoding="utf-8")
        texts[f], cut[f] = header_part(whole)
    key = c.get_key()

    async def work(call):
        for f in faces:
            print("Step 1, " + f + " file: sending %d characters, %s" % (
                len(texts[f]), "header lines only, scan rows left on the laptop" if cut[f] else "the whole file"))
            args = {"header_text": texts[f], "accept_x_suffix": accept}
            if send_face is True:
                args["face"] = f
            head = await call("dfos_luna_header", args)
            p = c.save_json(out, "step1_header_" + f + ".json", head)
            print("   sensor " + str(head.get("sensor")) + ", face " + str(head.get("face"))
                  + ", tare name " + str(head.get("tare_name")))
            for g in head.get("gages", []):
                print("   named gage %-8s kind %-10s sensor length %s m" % (g.get("name"), g.get("kind"),
                                                                       g.get("sensor_length_m")))
            print("   grid nodes: " + (", ".join(head.get("grid_nodes") or []) or "none"))
            if head.get("not_recognised"):
                print("   not recognised: " + ", ".join(map(str, head["not_recognised"])))
            for chk in head.get("checks", []):
                print("   check, " + str(chk.get("check")) + ": " + str(chk.get("result")))
            print("   placeable: " + str(head.get("placeable")))
            if head.get("face") != f:
                print("   NOTE. The tool read face " + str(head.get("face")) + " but this file is set as the "
                      + f + " file. Check the file before step 2.")
            print("   answer saved: " + str(p))

    c.run_calls(key, work)


if __name__ == "__main__":
    main()
