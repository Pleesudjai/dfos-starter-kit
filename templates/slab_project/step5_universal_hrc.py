"""Step 5. Moment-curvature response of a section with the hosted Universal HRC tools. Draft, preview only.

Run:   python step5_universal_hrc.py my_settings.json            (runs the card named in the settings)
       python step5_universal_hrc.py my_settings.json --list     (lists the draft cards of your key, runs nothing)
       python step5_universal_hrc.py my_settings.json --card <id>   (runs one server card as an extra example, for
                                    instance the synthetic I-section TYPE_VI_PS_DEMO, saved as step5_card_*)

On the sample the settings run a slab strip, b = 1000 mm and h = 150 mm, with the draft card saved by step 6 on the
synthetic C1609 plot. Every value of it is synthetic, measured on nothing. See the _source lines of the sample.

The program holds no material value. The material comes from a card the server holds, in one of two ways.
Set exactly one of them in the settings file.
  universal_hrc.server_card     the id of a card the server offers, run with the hosted tool preview_universal_hrc.
                                The tool description names one synthetic demonstration card, used by the sample.
  universal_hrc.draft_card_id   the id of a draft card of your key, for example the card saved by step 6, run with
                                preview_universal_hrc_from_card. It needs universal_hrc.section, the section of
                                the card prism {"prism": true}, a rectangle {"b": .., "h": ..} in mm, or
                                {"vertices": [[x, y], ...]} in mm. universal_hrc.bars is optional.
universal_hrc.max_points is optional. Left null, the server returns every point of the envelope.

Answers saved:   results/<settings name>/step5_uhrc.json, step5_envelope.csv (every returned point, in order),
                 step5_section.svg when the server draws the section, step5_cards.json for --list
"""
import json
import sys

import dfos_common as c

DRAFT = "DRAFT. Preview only, not for design. Not verified and not stamped by the author."


def list_cards(out, key):
    async def work(call):
        ans = await call("preview_cards_list", {})
        p = c.save_json(out, "step5_cards.json", ans)
        cards = ans.get("cards") or []
        print("Step 5, draft cards of your key: %d" % len(cards))
        for cd in cards:
            print("   %s   record %s, fit error %s %% of P1, made %s, %s" % (
                cd.get("id"), cd.get("record_file"), cd.get("rms_pct_P1"), cd.get("created_utc"), cd.get("status")))
        print("   answer saved: " + str(p))
        print("   " + DRAFT)

    c.run_calls(key, work)


def main():
    c.check_python()
    settings, spath, out = c.load_settings(sys.argv)
    if "--list" in sys.argv[2:]:
        list_cards(out, c.get_key())
        return
    prefix = "step5_"
    server_card = c.value(settings, "universal_hrc", "server_card")
    draft_card = c.value(settings, "universal_hrc", "draft_card_id")
    if "--card" in sys.argv[2:]:
        i = sys.argv.index("--card")
        if i + 1 >= len(sys.argv):
            c.stop("Give the id of a server card after --card, for example --card TYPE_VI_PS_DEMO.", 2)
        server_card, draft_card, prefix = sys.argv[i + 1], None, "step5_card_"
    if (server_card is None) == (draft_card is None):
        c.stop("Set exactly one of universal_hrc.server_card and universal_hrc.draft_card_id in the settings file. "
               "The program has no default card. Run with --list to see the draft cards of your key.", 2)
    max_points = c.value(settings, "universal_hrc", "max_points")
    if draft_card is not None:
        c.require(settings, [("universal_hrc", "section")])
        tool = "preview_universal_hrc_from_card"
        inputs = {"card_id": draft_card, "section": c.value(settings, "universal_hrc", "section")}
        bars = c.value(settings, "universal_hrc", "bars")
        if bars is not None:
            inputs["bars"] = bars
    else:
        tool = "preview_universal_hrc"
        inputs = {"card": server_card}
    if max_points is not None:
        inputs["max_points"] = max_points
    key = c.get_key()

    async def work(call):
        ans = await call(tool, {"inputs_json": json.dumps(inputs)})
        p = c.save_json(out, prefix + "uhrc.json", ans)
        res = ans.get("result") or {}
        mat = res.get("material") or {}
        env = res.get("envelope") or {}
        print("Step 5, " + tool + ", card " + str(mat.get("card")) + ", status " + str(res.get("status")))
        print("   material characterized: " + str(mat.get("characterized")))
        units = res.get("units") or {}
        print("   units of the answer: M in %s, phi in %s" % (units.get("M"), units.get("phi")))
        for s in (ans.get("display") or {}).get("summary") or []:
            print("   %s = %s %s" % (s.get("label"), s.get("text"), s.get("unit") or ""))
        for ev in (res.get("events") or {}).get("rows") or []:
            print("   event %-28s M %s N-mm, phi %s 1/mm, beta %s" % (ev.get("label"), ev.get("M"), ev.get("phi"),
                                                                   ev.get("beta")))
        term = res.get("terminated") or {}
        if term:
            print("   envelope ends by " + str(term.get("by")) + ", beta " + str(term.get("beta")))
        print("   points returned %s of %s computed" % (env.get("n_points_returned"), env.get("n_points_computed")))
        for w in (res.get("warnings") or []) + (res.get("out_of_range") or []):
            print("   warning: " + (w if isinstance(w, str) else json.dumps(w)))
        cols = [k for k in ("beta", "k", "phi", "M", "strain_top", "strain_bot") if isinstance(env.get(k), list)]
        if cols:
            rows = zip(*[env[k] for k in cols])
            csv = out / (prefix + "envelope.csv")
            csv.write_text(",".join(cols) + "\n" + "\n".join(",".join(map(str, r)) for r in rows) + "\n",
                           encoding="utf-8")
            print("   envelope saved: " + str(csv) + ", plot every point joined in order")
        svg = (ans.get("section_drawing") or {}).get("svg")
        if isinstance(svg, str) and svg.lstrip().startswith("<svg"):
            sp = out / (prefix + "section.svg")
            sp.write_text(svg, encoding="utf-8")
            print("   section drawing saved: " + str(sp))
        print("   answer saved: " + str(p))
        print("   " + DRAFT)

    c.run_calls(key, work)


if __name__ == "__main__":
    main()
