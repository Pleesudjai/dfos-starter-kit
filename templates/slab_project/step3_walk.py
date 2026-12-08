"""Step 3. Walk each placed fiber, leg by leg, with the hosted tool dfos_walk.

Run after step 2:   python step3_walk.py my_settings.json
                    python step3_walk.py my_settings.json top        (one face only)

Settings used:   none beyond step 2. The walk reads the answer of step 2.
Input:           results/<settings name>/step2_placed_<face>.json
Answers saved:   results/<settings name>/step3_walk_top.json and step3_walk_bottom.json
"""
import json
import sys

import dfos_common as c


def main():
    c.check_python()
    settings, spath, out = c.load_settings(sys.argv)
    faces = [sys.argv[2]] if len(sys.argv) > 2 else ["top", "bottom"]
    placed = {}
    for f in faces:
        p = out / ("step2_placed_" + f + ".json")
        if not p.exists():
            c.stop("The answer of step 2 for the " + f + " fiber is missing (" + str(p) + "). Run step 2 first.", 2)
        placed[f] = json.loads(p.read_text(encoding="utf-8"))
    key = c.get_key()

    async def work(call):
        for f in faces:
            walk = await call("dfos_walk", {"placed": placed[f]})
            p = c.save_json(out, "step3_walk_" + f + ".json", walk)
            for face, body in (walk.get("faces") or {}).items():
                print("Step 3, " + face + " fiber, " + str(body.get("sensor")) + ", usable " + str(body.get("usable")))
                for st in body.get("steps", []):
                    line = "   step %s, %s, %s to %s, %s to %s m" % (
                        st.get("step"), st.get("part"), st.get("from"), st.get("to"),
                        st.get("start_sensor_length_m"), st.get("end_sensor_length_m"))
                    extra = [st.get(k) for k in ("direction", "run", "length", "status", "what") if st.get(k)]
                    print(line + (", " + ", ".join(map(str, extra)) if extra else ""))
            print("   answer saved: " + str(p))

    c.run_calls(key, work)


if __name__ == "__main__":
    main()
