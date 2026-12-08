"""Step 2. Place each fiber on the slab plan with the hosted tool dfos_place_fiber.

Run after step 1:   python step2_place_fiber.py my_settings.json
                    python step2_place_fiber.py my_settings.json top        (one face only)

Settings used:   placement.grid_pitch_mm, placement.long_leg_min_mm, placement.leg_length_tolerance,
                 placement.apply_rules_1_2
Input:           results/<settings name>/step1_header_<face>.json, the answer of step 1
Answers saved:   results/<settings name>/step2_placed_top.json and step2_placed_bottom.json
"""
import json
import sys

import dfos_common as c

PLACEMENT_KEYS = ["grid_pitch_mm", "long_leg_min_mm", "leg_length_tolerance", "apply_rules_1_2"]


def main():
    c.check_python()
    settings, spath, out = c.load_settings(sys.argv)
    faces = [sys.argv[2]] if len(sys.argv) > 2 else ["top", "bottom"]
    c.require(settings, [("placement", k) for k in PLACEMENT_KEYS])
    placement = {k: c.value(settings, "placement", k) for k in PLACEMENT_KEYS}
    heads = {}
    for f in faces:
        p = out / ("step1_header_" + f + ".json")
        if not p.exists():
            c.stop("The answer of step 1 for the " + f + " fiber is missing (" + str(p) + "). Run step 1 first.", 2)
        heads[f] = json.loads(p.read_text(encoding="utf-8"))
    key = c.get_key()

    async def work(call):
        for f in faces:
            placed = await call("dfos_place_fiber", dict(placement, luna_header=heads[f]))
            p = c.save_json(out, "step2_placed_" + f + ".json", placed)
            chk = placed.get("leg_length_check", {})
            print("Step 2, " + f + " fiber: placed " + str(placed.get("placed")) + ", long legs "
                  + str(chk.get("long_legs")) + ", worst length error " + str(chk.get("worst_length_error"))
                  + ", tolerance " + str(chk.get("tolerance")))
            for leg in placed.get("legs", []):
                print("   %s to %s, Luna %.0f mm, grid %.0f mm, %s, plan [%s, %s] to [%s, %s] mm" % (
                    leg.get("from_name"), leg.get("to_name"), leg.get("chainage_mm", 0), leg.get("grid_mm", 0),
                    leg.get("status"), leg.get("from_x_mm"), leg.get("from_y_mm"), leg.get("to_x_mm"),
                    leg.get("to_y_mm")))
            for b in chk.get("beyond_tolerance", []) or []:
                print("   BEYOND TOLERANCE: " + json.dumps(b))
            for name, s in (placed.get("settings") or {}).items():
                print("   setting " + name + " = " + str(s.get("value")) + ", " + str(s.get("status")))
            print("   answer saved: " + str(p))

    c.run_calls(key, work)


if __name__ == "__main__":
    main()
