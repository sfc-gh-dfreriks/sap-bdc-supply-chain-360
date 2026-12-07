"""Three-slide SC360 governance pitch (vs SAP-only and Dremio) with speaker notes."""
import pathlib
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Pt

TPL = pathlib.Path.home() / "Downloads" / "Snowflake_Template_2025.pptx"
OUT = pathlib.Path(__file__).with_name("SC360_Governance_3_Slides.pptx")
BLUE, NAVY, GREY, WHITE = (RGBColor(0x29, 0xB5, 0xE8), RGBColor(0x11, 0x56, 0x7F),
                           RGBColor(0x5B, 0x5B, 0x5B), RGBColor(0xFF, 0xFF, 0xFF))
LIGHT = RGBColor(0xF0, 0xF7, 0xFB)

prs = Presentation(str(TPL))
lst = prs.slides._sldIdLst
for sid in list(lst):                      # drop the template's sample slides
    prs.part.drop_rel(sid.rId)
    lst.remove(sid)
LAYOUT = prs.slide_layouts[26]             # CUSTOM: title only
W, H = prs.slide_width, prs.slide_height
IN = 914400


def box(s, x, y, w, h, fill=None, line=None):
    sh = s.shapes.add_shape(1, Emu(x), Emu(y), Emu(w), Emu(h))
    if fill:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = line; sh.line.width = Pt(1)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def text(s, x, y, w, h, lines, size=11, color=GREY, fill=None, line=None):
    """lines: list of (text, bold, size|None, color|None)."""
    sh = box(s, x, y, w, h, fill, line)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(int(0.1 * IN))
    tf.margin_top = tf.margin_bottom = Emu(int(0.06 * IN))
    tf.vertical_anchor = 1
    for i, ln in enumerate(lines):
        t, b, sz, c = (ln + (None, None, None))[:4] if isinstance(ln, tuple) else (ln, False, None, None)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(3)
        p.alignment = 1
        r = p.add_run(); r.text = t
        r.font.size = Pt(sz or size); r.font.bold = bool(b)
        r.font.color.rgb = c or color
    return sh


def slide(title, kicker, notes):
    s = prs.slides.add_slide(LAYOUT)
    s.shapes.title.text = title
    for p in s.shapes.title.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(24); r.font.color.rgb = NAVY; r.font.bold = True
    s.notes_slide.notes_text_frame.text = notes
    return s


# ---------------------------------------------------------------- slide 1
s = slide("Supply Chain 360: SAP data, governed once",
          "SUPPLY CHAIN 360  |  WHAT IT IS",
          "TALK TRACK (about 2 min)\n\n"
          "Start with the business, not the tech. This is Supply Chain 360: production, inventory, "
          "logistics, supplier quality, equipment health and order fulfilment for a five-plant "
          "manufacturer, in one app, with a plain-English agent on top.\n\n"
          "The key point: the data comes straight from SAP Business Data Cloud as standard data "
          "products, shared into Snowflake with zero copy. No extraction, no pipeline, nothing "
          "to reconcile. OEE, on-time delivery and inventory turns arrive as SAP defines them.\n\n"
          "SAP stays the system of record, and we're not asking them to change that. What Snowflake "
          "adds is one place where SAP data sits next to everything else (sensor, supplier, "
          "logistics, finance) under a single set of governance controls. That's the theme for the "
          "next two slides.\n\n"
          "Be upfront: the demo rows are synthetic (Apex Manufacturing, Jan to Sep 2025). The "
          "architecture, semantic view, agent and app are the real deliverable.")
y0 = int(1.25 * IN)
stages = [("SAP BDC", "21 standard data products\nzero-copy share"),
          ("Gold layer", "15 dynamic tables\nauto-refreshed"),
          ("Semantic view", "one metric definition\n55 facts / 107 dims"),
          ("Cortex Agent", "answers only from\nthe governed view"),
          ("Native App", "16 pages, 3 regions\nnothing to configure")]
bw, gap = int(1.62 * IN), int(0.18 * IN)
for i, (h_, b_) in enumerate(stages):
    x = int(0.45 * IN) + i * (bw + gap)
    text(s, x, y0, bw, int(1.0 * IN),
         [(h_, True, 13, WHITE)] + [(l, False, 10, WHITE) for l in b_.split("\n")],
         fill=NAVY if i != 2 else BLUE)
text(s, int(0.45 * IN), int(2.5 * IN), int(8.9 * IN), int(1.15 * IN), [
    ("Business outcome", True, 12, NAVY),
    "Ops, planning and execs go from 'whose number is right?' to 'what do we do?': OTIF and "
    "late-order cost by root cause, 48-hour equipment failure risk, component cover against "
    "supplier lead time.",
], fill=LIGHT)
text(s, int(0.45 * IN), int(3.8 * IN), int(8.9 * IN), int(0.75 * IN), [
    ("Zero ETL. Zero copy. SAP business context preserved, governed in one place "
     "alongside non-SAP data.", True, 13, WHITE)])

# ---------------------------------------------------------------- slide 2
s = slide("Governance built in, not bolted on",
          "SUPPLY CHAIN 360  |  HOW IT IS GOVERNED",
          "TALK TRACK (about 3 min). This is the slide to win on.\n\n"
          "Walk the four boxes left to right.\n\n"
          "1) Data never leaves governance. BDC shares are zero copy, so there's no extract "
          "sitting in a lake or a cache outside the controls. Fewer copies means fewer things to "
          "secure and audit.\n\n"
          "2) One definition of every metric. The semantic view is the contract. The agent, the app "
          "and any BI tool all read the same definition of OEE. That's governance of meaning, not "
          "just access.\n\n"
          "3) AI is governed. The Cortex Agent only answers through that semantic view, uses the "
          "user's role, and shows its SQL. If you can't see a row in Snowsight, the agent can't "
          "show it to you. Models run inside the Snowflake boundary.\n\n"
          "4) Policy and audit in one place. Roles, masking, row-access policies, tags and access "
          "history apply the same way to SQL, the agent and the app. Each region's install stays "
          "in-region for residency.\n\n"
          "BE ACCURATE: in this demo, boxes 1-3 plus app roles and regional installs are built. "
          "Masking, row-access and tag policies are standard Snowflake features but are NOT "
          "configured in the demo dataset. Say 'here is where you'd apply your plant-level "
          "row-access policy', and offer to add one live if the customer cares.")
cols = [("1  No copies", ["BDC zero-copy shares", "No extracts, no caches", "Fewer copies to secure"]),
        ("2  One metric definition", ["Semantic view is the contract", "Agent, app and BI share it",
                                      "OEE means SAP's OEE"]),
        ("3  Governed AI", ["Agent bound to semantic view", "Runs as the user's role",
                            "Shows its SQL; models stay in-boundary"]),
        ("4  Policy + audit, once", ["RBAC, masking, row access, tags", "Access history and lineage",
                                     "Regional installs for residency"])]
cw = int(2.12 * IN)
for i, (hd, items) in enumerate(cols):
    x = int(0.45 * IN) + i * (cw + int(0.14 * IN))
    text(s, x, int(1.2 * IN), cw, int(0.5 * IN), [(hd, True, 13, WHITE)], fill=NAVY)
    text(s, x, int(1.7 * IN), cw, int(1.5 * IN),
         [("•  " + it, False, 11, GREY) for it in items], fill=LIGHT)
text(s, int(0.45 * IN), int(3.45 * IN), int(8.9 * IN), int(1.0 * IN), [
    ("The test to give the customer", True, 12, NAVY),
    "Pick one sensitive field, such as supplier price or plant margin. Ask each vendor: where is "
    "the policy defined, does it follow the data into the AI answer, and where is the audit "
    "trail? On Snowflake the answer is one place, every time.",
], fill=LIGHT, line=BLUE)

# ---------------------------------------------------------------- slide 3
s = slide("Why Snowflake: governance beyond SAP data",
          "SUPPLY CHAIN 360  |  COMPETITIVE",
          "TALK TRACK (about 3 min). Stay factual. SAP is a partner, so this is about scope, "
          "not attacking SAP.\n\n"
          "Versus SAP alone (BDC / Datasphere / SAP Databricks): SAP governs SAP data very well, and "
          "we build on that. The gap is everything else a supply chain runs on, like IoT, carrier "
          "feeds, supplier portals and non-SAP ERPs from acquisitions. Ask: when you join SAP with "
          "non-SAP data and put AI on it, which platform enforces one policy across both? With "
          "BDC Connect the SAP data products come to Snowflake zero copy, so the customer keeps "
          "SAP's semantics AND gets one governance plane for the whole estate.\n\n"
          "Versus Dremio: Dremio is a strong query and semantic layer over a lake, often federating "
          "to sources. The governance question is where enforcement lives. Federation means "
          "controls are spread across the engine, the catalog, the object store and each source, "
          "and AI usually sits in yet another tool. Snowflake keeps storage, compute, policy, AI "
          "and audit under one control plane, and still reads open Iceberg tables through Horizon "
          "Catalog if openness comes up.\n\n"
          "Close: 'Let's prove it on your data. Pick one SAP data product and one non-SAP source, "
          "and we'll show one policy, one metric and one audit trail in a short working session.'\n\n"
          "CAUTION: check competitor claims against current Dremio and SAP documentation before "
          "a customer meeting. The comparison is a positioning view, not a feature audit.")
hdr = ["Governance question", "SAP-only stack", "Dremio", "Snowflake + SC360"]
rows = [["One policy across SAP and non-SAP data", "SAP-scoped", "Split across engine, catalog, sources", "Yes, Horizon"],
        ["Metric definition shared by BI and AI", "Within SAP tools", "Semantic layer; AI often external", "Semantic view drives both"],
        ["AI answers run under user's access", "Within SAP apps", "Depends on external AI tool", "Cortex Agent as user's role"],
        ["Copies to secure", "Extracts for non-SAP joins", "Reflections and caches", "Zero-copy BDC share"],
        ["Single audit trail", "Per system", "Per layer", "Access history, one place"]]
tw = [int(2.5 * IN), int(2.0 * IN), int(2.2 * IN), int(2.2 * IN)]
tb = s.shapes.add_table(len(rows) + 1, 4, Emu(int(0.45 * IN)), Emu(int(1.15 * IN)),
                        Emu(sum(tw)), Emu(int(2.6 * IN))).table
for c, w in enumerate(tw):
    tb.columns[c].width = Emu(w)
for r, row in enumerate([hdr] + rows):
    for c, val in enumerate(row):
        cell = tb.cell(r, c)
        cell.text = val
        para = cell.text_frame.paragraphs[0]
        para.runs[0].font.size = Pt(10 if r else 11)
        para.runs[0].font.bold = r == 0 or c == 3
        para.runs[0].font.color.rgb = WHITE if r == 0 else (NAVY if c == 3 else GREY)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r == 0 else (LIGHT if c == 3 else WHITE)
text(s, int(0.45 * IN), int(3.95 * IN), int(8.9 * IN), int(0.6 * IN), [
    ("Keep SAP's semantics. Add one governance plane for the whole supply chain, "
     "including the AI.", True, 13, WHITE)])

prs.save(OUT)
print(OUT)
