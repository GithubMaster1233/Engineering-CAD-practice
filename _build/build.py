"""Build the Engineering CAD training site.

Run:  python "_build/build.py"
Reads source PDFs from _build/src and writes index.html, days/day-NN/..., pdf/..., data/.

Add a test: add an entry to TESTS (give it a `level` on the 1-10 scale and an `expert` time
in minutes). The schedule is generated: tests and Weekday Weekend parts (difficulty >= 3) are
sorted by level and split into consecutive days of 2-3 hours, and target times tighten from
3x expert time at the start to 1.3x at the end.
"""
import base64, datetime as dt, html, json, math, os, re, shutil, time
import fitz  # PyMuPDF
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from methods import METHODS, part_methods
from guides import part_guides
from more_tests import NEW_TESTS, NEW_PDIFF, NEW_DRAWINGS
from more_tests2 import NEW_TESTS2, NEW_PDIFF2, NEW_DRAWINGS2
from content import DRAWINGS, MM, EXTRA, SPEED, PEL, PEL_DATA, PEL_GUIDE, PDIFF, ACADEMY, LESSON_TESTS, RESOURCES

PDIFF.update(NEW_PDIFF); DRAWINGS.update(NEW_DRAWINGS)
PDIFF.update(NEW_PDIFF2); DRAWINGS.update(NEW_DRAWINGS2)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_build", "src")
E = html.escape
# The calendar is numbered Day 1 … Day NDAYS with no real dates. ID_EPOCH only seeds each day's internal date
# (e.g. 2026-12-19-b1) that saved progress is keyed on; changing it would orphan everyone's saved progress.
ID_EPOCH = dt.date(2026, 12, 19)
NDAYS = 39
# Library tests taken off the calendar so it ends by the student's competition (2026-12-17: Day 5 to Day 48 is Dec 17 to
# Jan 29). They stay in the practice library. To put one back, remove it here and add a day to NDAYS.
# hh26 is off it because its assembly can't be done: the provided cup sits in a private document, and the key document
# is view-only, so it can't be copied (found 2026-12-17). V-Block took its place on Day 5, and its two parts follow as
# an extra block (EXTRA_BLOCK).
# 2026-12-19: the student asked to cut every library test after Day 7 as too easy, so six more went and 48 days became 42.
OFF_CALENDAR = ["hh26", "pel_lamp", "pel_valve", "pel_arbor", "pel_glue", "pel_monitor", "pel_piston", "pel_extruder", "pel_bitset", "pel_toggle",
                # 2026-12-26: the student found these too hard. They made room for the 12 easier tests in more_tests.py.
                "atx", "ggso", "cornell", "usc", "rsoi", "lasso", "mvso", "rickards", "mit"]
# 2026-12-26 (later): the student asked to put the new regional-level tests (more_tests2.py) on the calendar in place of easy
# tests and low-quality hard ones. None of the tests taken off had any saved work.
OFF_CALENDAR += ["mso1", "ntso", "ssss", "nv", "gripper", "bots", "mso2",      # easy: level 3.6 to 3.9
                 "mason", "utinv27", "carmel",                                 # hard, with no answer key for any part
                 "milpitas", "gyro", "whaleso", "table", "valve", "latch",     # new, but easy or with no assembly key
                 "hoop", "padlock", "vehicle"]                                 # new, but several parts have no key
# 2026-12-27: the student asked to delete Days 9, 10 and 11 with their tests (hatch, purdue26, crank: see EXCLUDED), so 42 days
# became 39. Their practice parts moved to other days.
# Saved clocks and answers are stored under a block's id, so an id belongs to what is IN the block, never to its day: a test
# keeps its id wherever a re-plan puts it. block_ids.json holds the ids handed out up to 2026-12-26 (they look like dates);
# everything scheduled later is named after its content. Never edit or reuse an id.
BLOCK_IDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "block_ids.json"), encoding="utf8"))


def block_id(B):
    key = "parts:" + ",".join(sorted(B["parts"])) if B["kind"] == "practice" else ("retest:" if B["kind"] == "retest" else "test:") + B["test"]
    return BLOCK_IDS.get(key) or key.replace("parts:", "p-").replace("retest:", "r-").replace("test:", "t-").replace(",", "-")


EXTRA_BLOCK = {"pel_vblock": "hh26"}   # full test -> parts drill added at the end of its day (asked for; that day may run past 3 hours)
# Days the student has already reached stay exactly as they are, in this order, however the rest is packed.
# (Days 1-8 were done on 2026-12-27.) Move this list forward before the next re-plan.
FROZEN = [("pel_caster", ["tp_highlander_3"]), ("pel_mic", ["044"]), ("pel_jack", ["tp_highlander_1"]), ("pel_ujoint", ["041"]), ("pel_vblock", ["mm2017"]),
          ("westottawa", ["mm2014"]), ("plymouth", ["mm2011"]), ("haslett", ["mm2015"])]
# The days after the frozen ones, written out in order: (full test or None, practice parts). While this list is filled, plan() uses it
# as it is and packs nothing. 2026-12-27: Days 9-11 were deleted, so the other days moved up three places with their own parts, and
# mm2014p2, mm2007 and 007 went to days with room (043 and mm2015p2 also moved, to keep days under 3 hours).
# To let the planner pack the days again, empty this list.
FIXED = [
    ("colthornet", ["009"]), ("ucsb", ["036"]), ("spinner", []), ("nv26", ["013"]), ("newtrier", ["mm2011p2"]), ("desk", ["054"]),
    ("measure", ["021"]), ("chen", ["030"]), ("fomo", ["mm2013"]), ("swhs26", ["mm2001"]), ("swhs", ["mm2003"]), ("riohondo", ["mm2023", "043"]),
    ("uc", ["ttt2502", "mm2024"]), (None, ["mm2005", "tp_highlander_2", "mm2012", "007"]), ("iolani", ["063"]), ("utreg", ["mm2025"]),
    ("slhs", ["mm2010"]), ("yuso", ["mm2006"]), ("jordan", ["mm2009"]), ("trophy", ["mm2004"]), ("sharpener", ["mm2022"]), ("vise", ["os2021"]),
    ("gull", ["mm2021", "ttt2511e"]), ("pcinv", ["059"]), (None, ["mm2012p2", "029", "038", "mm2007"]), ("multimeter", ["ttt2511a"]),
    (None, ["mm2001p2", "019", "061", "mm2014p2"]), ("greatoak", ["cswp2"]), ("stuy", []), (None, ["mm2002", "mm2008", "mm2025p2", "mm2015p2"]),
    ("chs", ["037"])]
UNRANKED = ["044", "041"]           # parts left out when Weekday Weekend parts are given their levels (keeps everyone's levels the same)
RETESTS = []                        # benchmark retests of a keyed test at a faster clock. The last one (colthornet) made room for a new test
RETEST_BUMP = 1.5                   # a retest is placed (and counted) this many levels above the test: same drawings, faster clock
M_START, M_END = 3.0, 1.3          # target = expert time x multiplier, tightening from novice to state pace
DAY_LO, DAY_MID, DAY_HI = 70, 110, 145    # timed modeling minutes per day; REVIEW is added on top (max 3 h a day)
PRACTICE_PAD = 25                   # a day without a full test is planned this much longer, so it stays 2+ hours once retimed
FINAL_DAYS = 16                     # the last 16 days all have a full test
REVIEW = 35                         # minutes of review at the end of each day
DAY_MAX_TOTAL = 180                 # no day (modeling + review) longer than 3 hours ...
DAY_SLACK = 5                       # ... give or take a few minutes of rounding
EARLY_FILL = 19                     # packing slots after the frozen days (to about Day 24): each one without a practice part gets a short one
WD_MIN = 4                          # Weekday Weekend parts start at site difficulty 4/10 (raised from 3 so the first weeks start harder)

def od(did, wid, eid=None):
    return f"https://cad.onshape.com/documents/{did}/w/{wid}" + (f"/e/{eid}" if eid else "")

# ---------------------------------------------------------------- tests
# key units: mass lb / oz / g / kg ; length in / mm.  No key -> you compare with the answer model (or self-check).
TESTS = {
 "hylas": dict(
   name="Camera Tripod", event="Hylas SO · Dec 7, 2025", units="millimeters", limit=50, level=1.8, expert=15, kind="test",
   viewer=dict(mode="embed", src="https://docs.google.com/document/d/1FlmYnc3TYdPWz4Siqj2_jIgqBXJE5eiqZxVt7db_6VI/preview"),
   why="Three blocky parts (a U-shaped foot, a cap and a spoked wheel) dropped into a provided camera assembly. Gentle first full test.",
   parts=[dict(name="Tripod Feet", mat="300 Series Stainless Steel"), dict(name="Cap", mat="300 Series Stainless Steel"),
          dict(name="Handle Wheel", mat="300 Series Stainless Steel")],
   asm=dict(key=None, note="Place your three parts in the provided Camera Assembly (4 feet, 2 wheels)."),
   links=[("Drawings (Google Doc)", "https://docs.google.com/document/d/1FlmYnc3TYdPWz4Siqj2_jIgqBXJE5eiqZxVt7db_6VI/edit", "drawings"),
          ("Starting document: provided camera, legs, film wheels", od("dbd7367af639aa5748081e2d", "7610270e7c780da09bff87c9", "3ea2c4409bdf0cb79ae70a2f"), "start"),
          ("Answer key (Onshape)", od("0d6a1e3f4efb0033cc1b7a64", "e30d227e03fddb3641c44e56", "575d45755761cd62ef7c4a26"), "key")],
   setup=["Open the starting document, then <b>Make a copy</b> (top-left document menu). Work only in your copy.",
          "Find the part studios for Tripod feet, Cap and Wheel. They're empty, ready for you."],
   skills=["Units: millimeters", "Extrude + cut to make a U-channel with a cross-hole", "Revolve with an end fillet", "Spoked wheel: one cut-out, circular pattern ×6"],
   tips=["Every part is 300 Series Stainless Steel. Assign it before you check anything.",
         "Handle Wheel: extrude the Ø150 disc, cut one spoke window, circular-pattern it 6 times.",
         "Compare with the answer key: select a part, then Mass properties (the scale icon at the bottom right)."]),
 "phone": dict(
   name="Phone Stand (parts drill)", event="Practice packet · Phone Stand", units="inches", limit=50, level=2.0, expert=12, kind="drill",
   viewer=dict(mode="pdf", pages=[("phone_base", 0), ("phone_body", 0), ("phone_asm", 0), ("phone_asm", 1)]),
   why="Two parts drawn from single sketches. The packet has no drawing for the vertical rod, so this is a parts-only drill.",
   parts=[dict(name="Phone Stand Base", mat="Carbon Steel"), dict(name="Phone Stand Body", mat="Carbon Steel")],
   asm=None, noasm="The vertical rod in the assembly has no drawing in this packet, so there's no assembly today. The two parts are fully dimensioned.",
   links=[], setup=["Create a new Onshape document (inches)."],
   skills=["Revolve a half-profile (base)", "Thin bent profile extruded to width (body)", "Fillets and chamfers from detail views"],
   tips=["Base: sketch half of Section A–A including the 75° edge, then revolve 360°.",
         "Body: draw Section A–A as one closed thin profile, extrude 2.500, then round the corners (R.300 / R.150) and cut the .500 × .700 window."]),
 "miniphone": dict(
   name="Mini SciOly Phone Holder", event="CAD practice test (Onshape)", units="inches", limit=50, level=2.3, expert=20, kind="test",
   viewer=dict(mode="links"),
   why="Four small parts, with the drawings inside the Onshape document. Adds embossed text ('SCIOLY HOLDER') and a simple assembly.",
   parts=[dict(name="Base Plate", mat="per drawing"), dict(name="Stand", mat="Carbon Steel"), dict(name="Holder", mat="per drawing"),
          dict(name="Top Grabber", mat="per drawing")],
   asm=dict(key=None, note="Mini Phone Stand assembly."),
   links=[("Test + drawings (submission document)", od("6ce6d33370efb9df915ad90f", "d889dcbfee5279be386eb54b", "40fd5faade142270842ec9ea"), "test"),
          ("Answer key (Onshape)", od("f12f9398e6aea29adc888357", "104de95be717b15365477ab5", "021e25b98c1af81e149e1fb9"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. The drawings are the tabs named Base Plate, Stand, Holder and Top Grabber (drawing icon).",
          "The part studio tabs with the same names are empty. Model into those."],
   skills=["Embossed text (Sketch → Text, font Inter, bold, centered)", "Angled walls from a front view", "Reading drawings inside Onshape (zoom in on dimensions)"],
   tips=["Text: sketch it on the face, extrude it as a separate small feature, and add it to the part. Font and size change the mass slightly.",
         "Check each part against the key as soon as it's done."]),
 # ---- 2026-27 invitationals found in public Onshape documents (keys read from the answer-key models on 2026-12-09).
 # Their levels are estimates from part count, materials and masses: the feature lists couldn't be read yet.
 "haslett": dict(
   name="Syringe", event="Haslett Invitational 2026", units="see drawings", limit=50, level=2.5, expert=15, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="Two round parts (plunger and barrel) assembled with a provided cap and gasket. A short, clean test: good for a fast, accurate first tournament run.",
   parts=[dict(name="Plunger", mat="Polypropylene", key=(6.42073, "g")), dict(name="Barrel", mat="Polypropylene", key=(5.51586, "g"))],
   asm=dict(key=dict(mass=(13.5843, "g"), com=(0.0, 0.0, 54.7647), unit="mm"), note="Syringe Assembly: cap, gasket, barrel and plunger."),
   links=[("Test + drawings (submission document)", od("a295b97e93ed65a9df882476", "b2e443da244e3923d55f6d58"), "test"),
          ("Answer key (Onshape)", od("bf6f00fba698053d53ba4c91", "b29e3c698179dfcadee59764", "64915adbd10a07fa00f5ef2e"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. The drawings are the PDF tabs (Plunger, Barrel, Syringe Assembly).",
          "Model into the empty Plunger and Barrel part studios, then mate them in Syringe Assembly."],
   skills=["Revolve from a half-section", "Read units and material from the title block", "Concentric mates along one axis"],
   tips=["Both parts are polypropylene. Set the material: it doesn't change the volume, but the assembly's center of mass needs it.",
         "The assembly's center of mass lies on the syringe axis, so X and Y should come out as (almost) zero."]),
 "westottawa": dict(
   name="Chest of Drawers", event="West Ottawa Invitational", units="see drawings", limit=50, level=2.7, expert=18, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="A drawer and a brass handle, then three of each go into a provided chest with standard screws. Practice for repeated instances and standard content.",
   # The official key's Handle (142.86 g) has its feet below the 1.0000 height instead of inside it, so it is .25 in taller
   # than the Handle drawing. Both keys here follow the drawing: 129.234 g, and the assembly with those handles
   # (official: 23101.1 g, COM 0, 154.299, -5.05697).
   parts=[dict(name="Handle", mat="Yellow Brass", key=(129.234, "g"),
               note="The official answer model doesn't match this drawing: its handle is 0.25 in taller. This site checks the size on the drawing."), dict(name="Drawer", mat="Maple, Hard", key=(2145.52, "g"))],
   asm=dict(key=dict(mass=(23060.2, "g"), com=(0.0, 154.704, -5.06593), unit="mm"), note="Three drawers and three handles in the provided chest, six 3/8-16 fillister-head screws."),
   links=[("Test + drawings (submission document)", od("23884e6055aa3c17413c86e8", "b95fd8a2dabe32c96f377b11"), "test"),
          ("Answer key (Onshape)", od("f07342c2d6bb011221437037", "704dce8235abc8c67981914a", "0fc4f293a87bf12beb3a2145"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. The drawings are the PDF tabs (Drawer, Handle, Chest of Drawers Assembly).",
          "Model into the empty Drawer and Handle part studios, then build the assembly with three of each."],
   skills=["Hollow box: extrude, then shell or pocket", "Standard content screws (Insert → Standard content)", "Several instances of one part, mated the same way"],
   tips=["Two different materials: hard maple for the drawer, yellow brass for the handle.",
         "Insert the drawer three times; a wrong count moves the assembly's center of mass a lot."]),
 "plymouth": dict(
   name="Ring-light Mirror", event="Plymouth Canton Invitational", units="see drawings", limit=50, level=3.0, expert=20, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="Three parts (a back face, a stainless front face and a stainless stand) around a provided mirror and swivel rod.",
   parts=[dict(name="Back Face", mat="per drawing"), dict(name="Front Face", mat="Stainless Steel", key=(194.908, "g")),
          dict(name="Mirror Stand", mat="Stainless Steel", key=(2199.85, "g"))],
   asm=dict(key=None, note="The answer key's Back Face has no material, so the assembly's center of mass can't be checked here. Compare it with the answer model."),
   links=[("Test + drawings (submission document)", od("fcf9a5b6e15ac4cbd0915e0e", "2abc239fa97b47bbc998687f"), "test"),
          ("Answer key (Onshape)", od("a873edf851ac74efba8359e2", "6bb9f2f42d91ccd0b4620241", "ad9ef356c99264960a03a411"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. The drawings are the PDF tabs (Back Face, Front Face, Mirror Stand, Ringlight Mirror Assembly).",
          "Model into the empty part studios with the same names, then finish Mirror Stand Assembly."],
   skills=["Thin round faces: revolve or extrude-and-cut", "A stand with a swivel: revolute mate", "Reading a material from each drawing"],
   tips=["Back Face: the drawing gives no material and neither does the key model. Its volume is still checked."]),
 "colthornet": dict(
   name="Tape Dispenser", event="Colt and Hornet Invitational 2027", units="see drawings", limit=50, level=3.5, expert=25, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="Four polypropylene parts (the dispenser body, two tape holders and the tape) around a provided tape roll. The body is the real work.",
   parts=[dict(name="Tape Dispenser Body", mat="Polypropylene", key=(218.001, "g")), dict(name="Outer Tape Holder", mat="Polypropylene", key=(5.30092, "g")),
          dict(name="Inner Tape Holder", mat="Polypropylene", key=(6.39644, "g")), dict(name="Tape", mat="Polypropylene", key=(30.0137, "g"))],
   asm=dict(key=dict(mass=(264.116, "g"), com=(-1.72201, -0.0113404, -12.3166), unit="mm"), note="Tape Dispenser Assembly with the provided tape roll."),
   links=[("Test + drawings (submission document)", od("93826f9b64256415d32125cd", "9cdd81de57367826775b35f7"), "test"),
          ("Answer key (Onshape)", od("438a92b0f3008502d4b3371f", "57a7e9fadefea96212912f02", "667e3bd2b090c2024a5d4c43"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. The drawings are the PDF tabs, one per part plus the assembly.",
          "Model into the four empty part studios, then build Tape Dispenser Assembly."],
   skills=["A curved body from a side profile, then shell or cut", "Two nested holders: revolve and concentric mates", "Planning four parts in 50 minutes"],
   tips=["Do the three small round parts first (they're quick and safe points), then spend the rest on the body.",
         "Everything is polypropylene."]),
 "swhs": dict(
   name="Gramophone", event="SWHS Scioly Invitational", units="see drawings", limit=50, level=4.0, expert=30, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="Three small parts (horn neck, crank, base) placed among the provided horn, needle, record, record turntable and neck mount. Placement matters: the assembly is called 'CarefullyPositionedAssembly'.",
   parts=[dict(name="Horn Neck", mat="Aluminum", key=(4.27945, "g")), dict(name="Crank", mat="Aluminum", key=(0.136099, "g")),
          dict(name="Base", mat="Oak, Red", key=(22.2098, "g"))],
   asm=dict(key=dict(mass=(88.5234, "g"), com=(10.3932, -57.2157, 45.9981), unit="mm"), note="CarefullyPositionedAssembly: every part, provided ones included."),
   start_from_key=True,
   links=[("Answer key document (drawings and provided parts are in it)", od("60f1f8a74d77f78292d3cbae", "d348a3e5272354f08bf51af3", "911913b02502dfbe42a8bbdc"), "key")],
   setup=["The drawings (Neck Assembly, Crank and Base drawing tabs) and the provided SOURCE parts exist only in the answer-key document. <b>Make a copy</b> of it and rename it.",
          "In <b>your copy</b>, open Horn Neck, Crank and Base, select every feature and delete it. Try not to study the features first. Leave the Record Turntable: it was provided at the tournament too.",
          "Model the three parts in those now-empty tabs. CarefullyPositionedAssembly updates to your geometry."],
   skills=["Tiny parts: watch units and decimal places", "Wood and aluminum in one assembly", "Positioning parts exactly where the drawing puts them"],
   tips=["The crank weighs about a tenth of a gram, so a small slip is a big percentage. Check it carefully.",
         "Compare with the <b>original</b> key document's Mass properties, not your copy."]),
 # ---- more keyed tests found in public Onshape answer-key documents (masses read from the key models on 2026-12-09; levels are estimates).
 "oakbox": dict(
   name="Oak Box", event="ECAD practice test (public key)", units="see drawings", limit=50, level=2.3, expert=12, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="A red-oak box and its lid: two blocky parts and a two-part assembly. A quick warm-up test that rewards a clean, fast workflow.",
   parts=[dict(name="Box", mat="Oak, Red", key=(668.756, "g")), dict(name="Lid", mat="Oak, Red", key=(296.524, "g"))],
   asm=dict(key=dict(mass=(965.280, "g"), com=(0.0, 0.0, 14.5676), unit="mm"), note="Oak Box Assembly: the lid on the box. The center of mass only matches if the box is fixed at the origin like the key's."),
   links=[("Drawings (Box, in the answer-key document)", od("dec6c41173020c377d2cac9f", "367272ef1a91f23048818c2f", "566d7e9cd5baaf8e19c02c1d"), "drawings"),
          ("Drawings (Lid)", od("dec6c41173020c377d2cac9f", "367272ef1a91f23048818c2f", "cb33cfac29a9207de7caf344"), "drawings"),
          ("Answer key (Onshape)", od("dec6c41173020c377d2cac9f", "367272ef1a91f23048818c2f", "df4766fa0c7538599356b2ea"), "key")],
   setup=["Drawings are tabs in the answer-key document. Open <b>only the drawing tabs</b> (the part studios there are the answer), and model in a new document of your own.", "Create Box and Lid part studios and an assembly with the box fixed at the origin."],
   skills=["Hollow box: extrude, then shell", "A lid that fits: offset or matching profile", "Wood materials (Oak, Red)"],
   tips=["Both parts are red oak. Check each volume against the key before you start the assembly."]),
 "hatch": dict(
   name="Hatch", event="West eCAD practice test", units="see drawings", limit=50, level=2.8, expert=18, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="A polycarbonate mount plate, an ABS flipper and its bracket, bolted together with standard screws and nuts. Practice for patterning a finished corner in an assembly.",
   # The drawing rounds 3/16 to .188, so sizes typed as printed come out .253% over the key.
   parts=[dict(name="Mount Plate", mat="Polycarbonate", key=(93.2529, "g"), tol=0.003), dict(name="Flipper", mat="ABS", key=(19.1437, "g")),
          dict(name="Flipper Bracket", mat="ABS", key=(11.8918, "g"))],
   asm=dict(key=dict(mass=(275.522, "g"), com=(-0.0030041, -3.74379, -0.0030042), unit="mm"), note="Hatch Assembly: one mount plate, four brackets, four flippers, and standard screws and nuts."),
   links=[("Test + drawings (practice test document)", od("a974a2b48bbeb61e5c873b61", "0a50e63c737cabf29001eda1"), "test"),
          ("Answer key (Onshape)", od("feb59166cb4f824275cf0143", "650e497c4397e9b8c0ebb8a9", "6772ac263436bedbcaf7823b"), "key")],
   setup=["Open the practice test document and <b>Make a copy</b>. The drawings are the PDF tabs (Flipper Bracket, Flipper, Mount Plate, Hatch Assembly).",
          "Model into the empty part studios, then mate them in Hatch Assembly. That assembly starts empty: no parts are provided.",
          "The screws and nuts come from Onshape's standard content (Insert → Standard content): four #10-32 × 1 and eight #10-32 × 0.5 button head screws, and twelve #10-32 hex nuts."],
   skills=["Plates with hole patterns", "Two plastics in one test (ABS, polycarbonate)", "Revolute mate for a flipper"],
   tips=["Mount Plate is polycarbonate; Flipper and Flipper Bracket are ABS."]),
 "boom": dict(
   name="Boom", event="2026 Engineering CAD practice test (public key)", units="see drawings", limit=50, level=4.0, expert=30, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="Seven carbon-steel parts (pipe, brace, swivel, swivel adapter and fasteners) in three sub-assemblies. Practice for sub-assemblies and small hardware.",
   parts=[dict(name="Pipe", mat="Carbon Steel", key=(119.300, "g")), dict(name="Brace", mat="Carbon Steel", key=(265.198, "g")),
          dict(name="Swivel", mat="Carbon Steel", key=(48.2615, "g")), dict(name="Swivel Adapter", mat="Carbon Steel", key=(63.1750, "g")),
          dict(name="Cap Screw", mat="Carbon Steel", key=(20.6260, "g")), dict(name="Nut", mat="Carbon Steel", key=(20.2414, "g")),
          dict(name="Washer", mat="Carbon Steel", key=(2.46024, "g"))],
   asm=dict(key=dict(mass=(2070.39, "g"), com=(-0.423013, 160.930, 24.5600), unit="mm"), note="Top Assembly from the Boom, Brace and Fastener sub-assemblies. The center of mass only matches with the key's placement."),
   links=[("Drawings (in the answer-key document)", od("2dba469007a1226bb4ad553b", "c3b218471d11dd19b42a2015", "0aeab14c3e4122f08968f00d"), "drawings"),
          ("Answer key (Onshape)", od("2dba469007a1226bb4ad553b", "c3b218471d11dd19b42a2015", "6ab7af365d5321b06ced96ea"), "key")],
   setup=["Drawings are tabs in the answer-key document. Open <b>only the drawing tabs</b> (the part studios there are the answer), and model in a new document of your own.", "The drawings are Drawing 1, Drawing 3 and Drawing 4."],
   skills=["Sub-assemblies inside a top assembly", "Fasteners: screw, nut, washer", "Tube and swivel geometry"],
   tips=["All seven parts are carbon steel, so one wrong dimension on the brace or pipe shows up as a big volume error.",
         "The drawings have gaps: there is no washer drawing and the swivel adapter has no lengths. Skip those two or treat them as estimates."]),
 "ggso": dict(
   name="Suspension Bridge", event="GGSO Invitational", units="see drawings", limit=50, level=4.3, expert=30, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="A PETG base, roadway, two towers and two spline cables. The cables need splines through given points; the towers and cables are mirrored pairs.",
   parts=[dict(name="base", mat="PETG", key=(1018.53, "g")), dict(name="roadway", mat="PETG", key=(436.185, "g")),
          dict(name="south_tower", mat="PETG", key=(127.410, "g")), dict(name="north_tower", mat="PETG", key=(127.410, "g")),
          dict(name="cable_east", mat="PETG", key=(30.9108, "g")), dict(name="cable_west", mat="PETG", key=(30.9108, "g"))],
   asm=dict(key=dict(mass=(1771.35, "g"), com=(30.0, 655.0, 43.1381), unit="mm"), note="The bridge assembly: base, roadway, both towers and both cables."),
   links=[("Submission document (empty part studios)", od("51b545b3385e1c4192d34f3b", "2c9621a3b177410b39c2e60a"), "test"),
          ("Drawings (roadway, in the answer-key document)", od("7376b66eee102af11f427a87", "71b156d0556d58a14fbda84e", "abbbc829cda181a98bbe1766"), "drawings"),
          ("Answer key (Onshape)", od("7376b66eee102af11f427a87", "71b156d0556d58a14fbda84e", "f5b14c18ad85161e5182332c"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. The <b>base is provided</b>, so don't model it: open it, check its material is PETG, and enter its volume. The other five part studios are empty, ready for you.",
          "The drawings show on the session page. They're also tabs in the answer-key document: there, open <b>only the drawing tabs</b> (the part studios are the answer)."],
   skills=["Splines through points (cables)", "Mirrored pairs: model one, mirror or copy for the other", "Long thin parts and a big base"],
   tips=["The two towers have the same volume, and so do the two cables: a quick check that the mirror is right.",
         "Do the roadway and towers first; the spline cables are the slowest part."]),
 "greatoak": dict(
   name="Hovercraft Fan Mount", event="Great Oak Invitational 2026", units="see drawings", limit=50, level=4.6, expert=35, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="Six aluminum parts: a base, two fan adapters, a stabilizer, a penny holder and a centrifugal fan (impeller) with curved blades.",
   parts=[dict(name="Base", mat="Aluminum - 6061", key=(575.708, "g")), dict(name="Thrust Fan Adapter", mat="Aluminum - 6061", key=(15.2575, "g")),
          dict(name="Lift Fan Adapter", mat="Aluminum - 6061", key=(18.3023, "g")), dict(name="Stabilizer", mat="Aluminum - 6061", key=(51.7718, "g")),
          dict(name="Penny Holder", mat="Aluminum - 6061", key=(26.8108, "g")), dict(name="Lift Fan", mat="Aluminum - 6061", key=(153.948, "g"))],
   asm=dict(key=None, note="The key's assembly reports no mass (its source parts have no material), so the assembly can't be checked here. Compare it with the answer model."),
   links=[("Test + drawings (submission document)", od("5ee97614b767648248f69f91", "245a7887a89e9f2aa38d42d2"), "test"),
          ("Answer key (Onshape)", od("1783973cdf4237251bf63cbd", "f473ea4e28d4c5939cc39467", "c44beb469480348b723cc1b5"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. The drawings are the PDF tabs (Base, TFA, CFA, Stabilizer, PH, CI, Assembly).",
          "Model into the six empty part studios (CI = the centrifugal impeller, the Lift Fan part), then build the Assembly."],
   skills=["Curved fan blades: sketch one, circular pattern", "Adapters: revolve plus cut", "Planning six parts in 50 minutes"],
   tips=["Everything is 6061 aluminum.", "Leave the impeller (Lift Fan) for last: it's the slowest part and the base is worth more points per minute."]),
 "rickards": dict(
   name="LEGO Technic Car", event="Rickards Invitational", units="see drawings", limit=50, level=5.0, expert=40, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="Eight LEGO Technic parts (beams, peg, axle, motor, wheel frame, rubber tread) assembled into a small car. Many tiny, exact features; the tread is silicone rubber.",
   parts=[dict(name="Technic Piece (7)", mat="ABS", key=(0.429299, "g")), dict(name="Technic Piece (H)", mat="ABS", key=(2.78482, "g")),
          dict(name="Technic Piece (5 x 3)", mat="ABS", key=(0.424713, "g")), dict(name="Technic Wheel Frame", mat="ABS", key=(16.9747, "g")),
          dict(name="Technic Wheel Treads", mat="Silicone Rubber", key=(10.1194, "g")), dict(name="Motor", mat="ABS", key=(63.5031, "g")),
          dict(name="Axle", mat="ABS", key=(1.02435, "g")), dict(name="Technic Peg", mat="ABS", key=(0.0458393, "g"))],
   asm=dict(key=dict(mass=(195.494, "g"), com=(94.9834, -60.0162, 7.45176), unit="mm"), note="Lego Car assembly. The center of mass only matches with the key's placement of the first part."),
   links=[("Drawings (first part, in the answer-key document)", od("63dcae20ecad7f4bdfdfc2e4", "262cd0c946489c72c8ed3d63", "2e122f1917e7031c5aa80ea8"), "drawings"),
          ("Drawings (car assembly)", od("63dcae20ecad7f4bdfdfc2e4", "262cd0c946489c72c8ed3d63", "26e0487e23cbdd3cb3dba3bd"), "drawings"),
          ("Answer key (Onshape)", od("63dcae20ecad7f4bdfdfc2e4", "262cd0c946489c72c8ed3d63", "ce4db5f01b457af70ff63e18"), "key")],
   setup=["Drawings are tabs in the answer-key document. Open <b>only the drawing tabs</b> (the part studios there are the answer), and model in a new document of your own.", "There's one drawing tab per part plus Lego Car Drawing."],
   skills=["Tiny exact features (pin holes, cross axles)", "Linear patterns of holes along a beam", "Many instances: pegs and axles"],
   tips=["Several parts weigh under 1 g, so a small hole-size error is a big percentage. Read every hole diameter twice.",
         "The tread is silicone rubber, not ABS."]),

 "crank": dict(
   name="Linear Crank", event="ECAD practice test (public key)", units="see drawings", limit=50, level=2.6, expert=15, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="Four small parts (an ABS wheel and pin, a stainless link and shaft) on a provided acrylic base: a crank-slider you can actually move. Three materials to get right.",
   parts=[dict(name="Wheel", mat="ABS", key=(6.39154, "g")), dict(name="Pin", mat="ABS", key=(0.152119, "g")),
          dict(name="Link", mat="300 Series Stainless Steel", key=(9.29266, "g")), dict(name="Shaft", mat="400 Series Stainless Steel", key=(3.25990, "g"))],
   asm=dict(key=dict(mass=(21.7146, "g"), com=(-4.65151, -0.361228, 16.7156), unit="mm"), note="Full assembly with the provided bases. The center of mass depends on the crank angle: match the assembly drawing's position."),
   links=[("Test + drawings (submission document)", od("ac0ea7dc749efba911145992", "f32ce114f9412cec3ec18dbe"), "test"),
          ("Answer key (Onshape)", od("0451f03f8cb2dd7c96d03443", "ba8c03560c08e2ec4f9c96d4", "f184ee9d963bb5d9b595884e"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. The drawings are the drawing tabs (Wheel, Pin, Linkage, Shaft, Full assembly).",
          "The Bases are provided. Model the other four parts in new part studios, then build Full assembly."],
   skills=["Small revolved parts", "Revolute and slider mates (a mechanism that moves)", "Two different stainless steels"],
   tips=["Link is 300 Series stainless, Shaft is 400 Series: different densities.",
         "The pin weighs 0.15 g, so a tiny diameter error is a big percentage."]),
 "purdue26": dict(
   name="Nail Clipper", event="Purdue Invitational 2026", units="inches", limit=50, level=3.8, expert=25, kind="test", conf=0.5,
   viewer=dict(mode="pdf", pages=[("purdue", i) for i in range(6)]),
   why="Three parts (bent aluminum blades, an aluminum pin and a brass lever) from a big invitational. The keys are the median of three competitors' models, and they match the official answer key (0.375, 0.025 and 0.515 lb).",
   parts=[dict(name="Blades", mat="Aluminum - 1100", key=(169.637, "g")), dict(name="Pin", mat="Aluminum - 6061", key=(11.4879, "g")),
          dict(name="Lever", mat="Brass", key=(233.649, "g"), tol=0.03)],
   asm=dict(key=None, note="No assembly key: the three reference models don't share one placement. Compare your assembly with the exam's assembly drawing."),
   links=[("Exam PDF on the Science Olympiad Test Exchange (free scioly.org account)", "https://scioly.org/tests/7cxmATRCtsw", "drawings"),
          ("Reference model (a competitor's solution)", od("a34977f9a3d59a6aa836193e", "b9afa6d50da1408c5480184b"), "key")],
   setup=["The exam PDF shows on the session page. Model in a new document of your own (inches).",
          "Name the parts Blades, Pin and Lever, set each material from the drawing, then assemble them."],
   skills=["Fan blades: one blade, then a circular pattern", "Three materials (two aluminums, brass)", "Reading a full tournament exam packet"],
   tips=["Keys are the median of three independent student models: Blades and Pin agreed within 1%, the Lever within 4%, so the Lever check is looser (±3%).",
         "The lever is brass: by far the heaviest part, so its dimensions matter most."]),
 # ---- invitationals with public drawings but no answer key: self-check against the drawings (no ELO change from mass)
 "mason": dict(
   name="Fly Machine", event="Mason Invitational 2026-27", units="see drawings", limit=50, level=5.0, expert=40, kind="test", conf=0.3,
   viewer=dict(mode="links"),
   why="Eight parts (body, upper arm, two lower arms, handle, arm mount, legs, seat) in one 50-minute test: a current-season invitational. No answer key is public, so you check each part against its drawing yourself.",
   parts=[dict(name=n, mat="per drawing") for n in ["Body", "Upper Arm", "Lower Arm Left", "Lower Arm Right", "Handle", "Arm Mount", "Legs", "Seat"]],
   asm=dict(key=None, note="No key: build Fly Machine Assembly and compare it with the assembly drawing."),
   links=[("Test + drawings (submission document)", od("5f8ba9ce2ca52940a31c36b3", "b2c78ce232399c0f5c7d4ccd"), "test")],
   setup=["Open the submission document and <b>Make a copy</b>. The drawings are the PDF tabs, one per part plus the assembly.",
          "Model into the eight empty part studios, then build Fly Machine Assembly."],
   skills=["Planning eight parts in 50 minutes", "Mirrored left/right parts", "Reading a full invitational packet with no key to lean on"],
   tips=["No key: before you call a part done, check three dimensions on it against the drawing (Measure tool).",
         "Lower Arm Left and Right are mirror images: model one, then mirror or derive the other."]),
 "iolani": dict(
   name="Bottle Cap", event="'Iolani Invitational 2025-26", units="inches", limit=50, level=4.5, expert=30, kind="test", conf=0.3,
   viewer=dict(mode="links"),
   why=("A bottle cap with a carry handle, the bottle lip and two rubber seals, all stacked on a provided bottle. "
        "No official key is public, so the site checks you against volumes calculated from the drawings."),
   # No official key: these were calculated from the drawings (2026-12-21) two ways that agree within 0.02% (cap) or better.
   # The sizes in the notes are missing from the drawings and were measured off their vector lines. The assembly uses the
   # provided bottle (15.167 in³, center z 3.187, standing on the origin) read in Onshape's viewer; the lip rubber's slanted
   # edge seats on the bottle's rim (bottom at z 7.5625), which matches the assembled view on the Assembly sheet.
   calc=True,
   parts=[dict(name="Bottle Cap", mat="PTFE", key=(5.087, "in³"), note="The drawing doesn't say how deep the letters are cut. Use .067."),
          dict(name="Bottle Lip", mat="Acrylic", key=(3.5766, "in³"),
               note="Two diameters are missing from the drawing. The wide inside bore is Ø2.0625 and the bottom flange is Ø2.375."),
          dict(name="Bottle Inside Rubber", mat="Silicone Rubber", key=(0.45265, "in³")),
          dict(name="Bottle Lip Rubber", mat="Silicone Rubber", key=(0.42025, "in³"), note="The drawing doesn't label the two outside rounds. Use R.0625.")],
   asm=dict(key=dict(com=(0.0, 0.0, 4.6453), unit="in"),
            note="Keep the provided bottle where it is, standing on the origin. The lip rubber's slanted edge sits on the bottle's slanted rim."),
   links=[("Test + drawings (submission document)", od("a739b125039c85203601e6e6", "77e3bacad8c46fd35abb89c8"), "test")],
   setup=["Open the submission document and <b>Make a copy</b>. The drawings are the PDF tabs (Bottle Cap, Bottle Lip, both rubbers, Assembly).",
          "Model into the four empty part studios, then build the Assembly. The bottle is already in it."],
   skills=["Stepped revolves from a section view", "A handle cut from a round body, with rounds on its edges", "Stacking parts on one axis"],
   tips=["Do the two rubbers and the lip first. Each one is a single revolve.",
         "The drawings leave out a few sizes. The site gives them next to each part."]),
 "cornell": dict(
   name="Clock Tower", event="Cornell Invitational 2026 (McGraw Clock Tower)", units="see drawings", limit=50, level=6.2, expert=45, kind="test", conf=0.3,
   viewer=dict(mode="links"),
   why="A brick clock tower body with hundreds of faces of windows and trim, a detailed clock face, two hands, a top and a pumpkin, in brick, fiberboard and steel. No answer key is public.",
   parts=[dict(name=n, mat="per drawing") for n in ["Clock Tower Body", "Clock Tower Top", "Clock Face", "Minute Hand", "Hour Hand", "Pumpkin"]],
   asm=dict(key=None, note="No key: build on the provided Tower Base and compare your assembly with the exploded assembly drawing."),
   links=[("Drawings (PDF tabs in a team's public submission)", od("63f9825571389d103a691192", "5bbb51e79c4816449982d2b1", "9db158fad6f3b6fde8f9c13a"), "drawings"),
          ("The same team's copy, which has the provided Tower Base. Clear that team's parts first (setup step 2)", od("63f9825571389d103a691192", "5bbb51e79c4816449982d2b1", "9db158fad6f3b6fde8f9c13a"), "start")],
   setup=["The only public copy with the provided <b>Tower Base</b> is one team's submission: open it and <b>Make a copy</b>.",
          "In <b>your copy</b>, open Clock Tower Body, Clock Tower Top, Clock Face, both Clock Face Hand tabs and Pumpkin, select every feature and delete it. Those are that team's own models: not an answer key, and they may be wrong.",
          "Model the six parts in those emptied tabs (millimeters). In Clock Tower Full Assembly, leave the Tower Base where it is and fix the rest."],
   skills=["Large patterned detail (windows, bricks, clock ticks)", "Three materials: brick, HDF, carbon steel", "Choosing what to pattern vs model once"],
   tips=["Pattern everything that repeats; never model a window twice.", "Hands and top are quick: bank them early."]),
 "hh26": dict(
   name="Stanley Cup Lid (parts only)", event="Hawk & Hornet (HH) Invitational 2025", units="inches", limit=50, level=2.6, expert=16, kind="drill",
   viewer=dict(mode="pdf", pages=[("hh26", i) for i in range(4)]),
   why="Two user-created parts, mostly revolves. The straw holder looks like a bent strap, but it's a revolved dish trimmed to a strip, with two snap legs. The provided cup can't be copied, so there is no assembly.",
   # keys: each part's mass in the official key document (metadata, read 2026-12-17)
   parts=[dict(name="Lid", mat="Polypropylene", key=(46.586723, "g")), dict(name="Straw Holder", mat="Polypropylene", key=(11.486006, "g"))],
   asm=None, noasm="The provided cup and O-ring are in a private Onshape document, so the assembly can't be built. The assembly page is for reference.",
   links=[("Answer key (Onshape, view only)", od("cf66ef558f31c79c1e34a903", "c971252edd72cb79bf1b4c6c", "86bef0674d58596d692de800"), "key")],
   setup=["Create a new Onshape document and set its units to inches.", "Make one part studio for the Lid and one for the Straw Holder. The tournament's document is view only, so there is nothing to copy."],
   skills=["Revolve with steps, then cut features", "Read Section A–A for hidden depths", "Circular cut with a 45° wedge"],
   tips=["Lid: one revolve of the Section A–A profile, then cut the drink slot from the top face."]),
 "wichita": dict(
   name="Small Clamp (parts drill)", event="Wichita Heights Invitational 2026", units="millimeters", limit=50, level=3.0, expert=18, kind="drill",
   viewer=dict(mode="pdf", pages=[("wichita", i) for i in range(7)]),
   why="Four prismatic parts with small details (serrations, a 6-slot knob). The provided beam, screw and pin aren't in your files, so this is a parts-only drill.",
   parts=[dict(name="Fixed Jaw", mat="Nylon"), dict(name="Fixed Jaw Tip", mat="Nitrile"), dict(name="Moving Jaw", mat="ABS"), dict(name="Screw Knob", mat="Nylon")],
   asm=None, noasm="The clamp beam, adjustable screw and steel pin are 'Provided' parts that only existed in the tournament's Onshape classroom. The assembly pages are for reference.",
   links=[], setup=["Create a new Onshape document (millimeters)."],
   skills=["Linear pattern of a profile cut (jaw tip serrations, 'pattern 5×')", "Slots and square holes", "Revolve + circular pattern (knob: 6× slots at 40°/20°)"],
   tips=["The knob is a revolve (Section A–A) plus one notch patterned 6 times.",
         "Nitrile may not be in Onshape's library. Pick the closest rubber, or define a custom material."]),
 "cu": dict(
   name="Toy Truck", event="Columbia University Invitational (CUSO) 2026", units="millimeters", limit=45, level=3.2, expert=25, kind="test",
   viewer=dict(mode="pdf", pages=[("cu_exam", 0), ("cu_exam", 1)] + [("cu_draw", i) for i in range(6)]),
   why="Five small parts, but the wheels are identical and the hitch parts are tiny prisms. The body is a moderate shell with window cuts.",
   parts=[dict(name="Body", mat="Aluminum", key=(82.24106, "g")), dict(name="Front Wheel and Rod", mat="Nylon", key=(2.052, "g")),
          dict(name="Back Wheel and Rod", mat="Nylon", key=(2.052, "g")), dict(name="Trailer Hitch Part 1", mat="Aluminum", key=(0.14957, "g")),
          dict(name="Trailer Hitch Part 2", mat="Aluminum", key=(0.02081, "g"))],
   asm=dict(key=dict(com=(0.253, -0.112, 6.367), unit="mm")),
   links=[("Starting document (mounting block + empty part studios)", od("459bb9c5443effc12ce20c8e", "578591997de12540289a98a0", "0f22b71af746a1cef5bd9cb1"), "start")],
   setup=["Open the starting document and <b>Make a copy</b>. Don't touch 'Mounting Block DO NOT TOUCH'.",
          "Part studios for Car Body, both wheels and both hitch parts are already there, empty."],
   skills=["Units: millimeters", "Shell a body and cut windows", "Reuse a part (front and back wheels are identical)", "Tiny parts at 8:1 and 10:1 drawing scale"],
   tips=["Model the front wheel, then copy its features into the back-wheel studio (or copy the sketch). Same drawing, same volume.",
         "Set the document units to mm before you sketch."]),
 "nv": dict(
   name="Holiday Scene", event="Northview Invitational · Dec 6, 2025", units="inches", limit=50, level=3.5, expert=25, kind="test",
   viewer=dict(mode="pdf", pages=[("nv_test", 0), ("nv_test", 1), ("nv_tree", 0), ("nv_star", 0), ("nv_snow", 0), ("nv_asm", 0)]),
   why="Three revolve-heavy parts (tree, snowman) and a star with a chamfer, mated to a provided base and hat.",
   parts=[dict(name="Part 1 · Tree", mat="Douglas Fir", key=(2.7852155, "lb")), dict(name="Part 2 · Star", mat="Gold", key=(1.658094, "lb")),
          dict(name="Part 3 · Snowman", mat="Glass", key=(2.1032741, "lb"))],
   asm=dict(key=dict(com=(-0.2656, -0.163772, 2.507051), unit="in")),
   links=[("Provided parts document (base + hat, starting assembly)", od("30332ae1bb8f9f931db0e39d", "ca3ee6065b34aefb7ba9caba", "0663d11e6efaf9ade048a07a"), "start"),
          ("Answer model (Onshape)", od("69412c82d0ac7b09228ac8ea", "f884350095a094b1bf5a5cc9", "d9323bef8178a80df35725f7"), "key")],
   setup=["Open the provided-parts document ('N winter V Prov') and <b>Make a copy</b>.",
          "Leave the base where it is. The assembly origin is the bottom center of the base."],
   skills=["Revolve stacked cones with rounds", "Star polygon + chamfer", "Spheres from revolved arcs", "Mating to provided parts"],
   tips=["The key lists the COM as three 'Center of Mass X' lines. They're really X, Y and Z."]),
 "jordan": dict(
   name="Robot Showcase", event="Jordan Invitational · Feb 2026", units="see drawings", limit=50, level=4.8, expert=40, kind="test", conf=0.4,
   viewer=dict(mode="links"),
   why="Five parts a 'kid drew' (coat rack, robot base, motor, torch, filament spool) placed among a provided table, belt and cubes. Reviewers called some drawings good and some bad, so reading them is half the test.",
   parts=[dict(name="Coat Rack", mat="Stainless Steel", key=(948684.3987, "g")), dict(name="Robot Base", mat="3D Printed PLA", key=(126.6065, "g")),
          dict(name="Motor", mat="Aluminum", key=(2454.909, "g")), dict(name="Torch", mat="Oak, Red", key=(29.2883, "g")),
          dict(name="Filament", mat="PLA", key=(760.253, "g"))],
   asm=dict(key=None, note="Self-check: place your five parts with the provided table, belt and cubes as Assembly.pdf shows."),
   links=[("Submission document (drawings are its PDF tabs)", od("30206b3113945ae3f9ee1d6e", "f2826fe981019007d0f444a5", "c26075fac5ed17518f9eed86"), "start"),
          ("Answer key document", od("adf7b94c8ce59dbd2deaf9dc", "fdf638bdc4a68e7177977dfa"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. Read <b>Intro.pdf</b> first: the story says what each drawing is.",
          "Model Coat Rack, Robot Base, Motor, Torch and Filament in their part studios and set each material, then build the Assembly tab."],
   skills=["Reading uneven, hand-made drawings", "A filament spool: revolve plus a wound sweep", "Placing parts among provided ones"],
   tips=["When a drawing is unclear, model what the other views agree on and move on: don't burn five minutes on one dimension.",
         "Keys come from the writers' answer-key document; check each part by volume."]),
 "usc": dict(
   name="Power Drill", event="USC Invitational 2026", units="millimeters", limit=50, level=6.5, expert=60, kind="test", conf=0.5,
   viewer=dict(mode="pdf", pages=[("usc", i) for i in range(11)]),
   why="Six organic parts: a shelled, filleted main body, a lofted torque collar with a circular pattern, and a drill bit made by sweeping along a helix. The packet's recommended times add up to 95 minutes for a pair.",
   parts=[dict(name="Main Body", mat="HDPE (High-Density Polyethylene)", key=(113.583, "g")), dict(name="Torque Control", mat="Aluminum - 6061", key=(38.81, "g")),
          dict(name="Chuck Clamp", mat="HDPE (High-Density Polyethylene)", key=(20.304, "g")), dict(name="Drill Bit", mat="Hardened Carbon Steel", key=(24.291, "g")),
          dict(name="Battery Pack", mat="HDPE (High-Density Polyethylene)", key=(106.659, "g")), dict(name="Power Button", mat="HDPE (High-Density Polyethylene)", key=(11.353, "g"))],
   asm=dict(key=None, note="Self-check against the assembly sheets (last three pages). The tournament provided a Placeholder Chuck that isn't in your files: leave it out."),
   links=[],
   setup=["Create a new Onshape document (millimeters). Page 1 gives a time budget per part: keep to it.",
          "Model the six parts, set each material, then assemble them as the last three pages show."],
   skills=["Fillet order on a shelled body", "Helix + sweep for a drill bit's flutes", "Loft from a hexagon to a circle", "Circular patterns of cut-outs"],
   tips=["The drawings carry modeling hints (which fillet first, where to put a plane): read every note before you start a part.",
         "Keys are the official answer key's masses, checked here by volume."]),
 "nv26": dict(
   name="Travel Mug", event="Northview Invitational · Dec 5, 2026", units="millimeters", limit=50, level=4.0, expert=30, kind="test", conf=0.3,
   viewer=dict(mode="pdf", pages=[("nv26", k) for k in range(7)]),
   why=("Four parts around a provided, fixed mug: a lid with a stepped snap rim and slots, a sliding closure with two snap hooks, "
        "a hollow U-shaped handle and a grooved silicone seal. A current-season invitational whose small dimensions live in section "
        "and detail views (up to 4:1). No official key is public, so the site checks you against volumes calculated from the drawings."),
   # No official key: these were calculated from the packet's sizes (2026-12-21) two ways that agree within 0.04%. The mug's
   # volume (121133.608 mm³), center (50.578, 90, 68.683) and place were read in Onshape's viewer at the 'Start' version.
   calc=True,
   parts=[dict(name="Handle", mat="Polypropylene", key=(13641.07, "mm³")), dict(name="Lid", mat="Polypropylene", key=(17593.91, "mm³")),
          dict(name="Lid Slider", mat="Polypropylene", key=(2128.205, "mm³")), dict(name="Rubber Seal", mat="Silicone Rubber", key=(1321.563, "mm³"))],
   asm=dict(key=dict(com=(51.3656, 90.0, 70.6859), unit="mm"),
            note="Mate the four parts to the fixed mug as sheet 2 shows. Don't move the mug: the origin isn't on it."),
   links=[("Blank test document (a tournament copy at its \u2018Start\u2019 version)",
           "https://cad.onshape.com/documents/0b4ca13d322fdde4afcdc5ce/v/30291d907a36ed6af79c5abf/e/8d9fe30e50b160773357b4f7", "start")],
   setup=["The drawings (the scanned packet, 7 pages) show on the session page. Online, sign in to this site to see them.",
          "Open the blank test document. It opens at its <b>Start</b> version: four empty part studios and the fixed mug. <b>Make a copy</b> while you're on that version, not the later team submission.",
          "Model Handle, Lid, Lid Slider and Rubber Seal in their part studios, then mate them to the mug in the Travel Mug assembly."],
   skills=["Reading section and detail views at 2:1 to 4:1", "A hollow U-shaped handle: a rounded-rectangle tube swept along a U path",
           "Snap hooks and a seal groove from small profile sketches", "Mating to a fixed provided part"],
   tips=["Do the seal and the slider first (small, quick parts), then the lid, then the handle.",
         "Rubber Seal is silicone rubber; the other three are polypropylene.",
         "The tiny sizes (0.35, 0.50, 0.65 mm) are only in the detail views: read them there, don't eyeball."]),
 "newtrier": dict(
   name="Dining Set", event="New Trier Tryouts · Oct 2026", units="inches", limit=50, level=4.0, expert=30, kind="test", conf=0.4,
   viewer=dict(mode="pdf", pages=[("newtrier", k) for k in (1, 2, 3, 4, 0)]),
   why=("Four pieces of furniture (an armchair, a hollow spline stool, a table and a rounded chair) placed seven times around a provided wall outlet. "
        "The parts are big and quick except the stool, which is one spline shelled to a thin wall. The assembly is the real test: the main view "
        "looks up from below, and every distance is measured from the outlet's corner."),
   parts=[dict(name="Armchair (key: Kid Chair)", mat="ABS", key=(4182.519416, "in³")),
          dict(name="Stool (key: Modern Chair)", mat="300 Series Stainless Steel", key=(102.105123, "in³")),
          dict(name="Table", mat="Poplar", key=(5055.744834, "in³")),
          dict(name="Rounded Chair (key: Toad Chair)", mat="Cork", key=(8541.817994, "in³"),
               note="Not on the drawing: the back is 30 in wide and the front arc is R12.")],
   asm=dict(key=dict(com=(-26.282568, 30.208496, 3.751708), unit="in"),
            note="Two armchairs, two stools, two rounded chairs, one table and the provided wall outlet, which stays where it is. Not on the drawing: the floor is 10 in below the outlet's top edge (the origin)."),
   links=[("Starting document (provided wall outlet)", od("f04ea2223f9e0cd697278cd9", "6636e66b27244a468b2eff33", "afa3262c07c28edcf13a8514"), "start")],
   setup=["Open the starting document and <b>Make a copy</b>. The wall outlet is already in <b>Assembly 1</b> with its corner on the origin: don't move it.",
          "Make one new part studio per part, in inches, and set each material.",
          "The packet leaves out three sizes. The rounded chair is <b>30 in wide at the back</b> and its front arc is <b>R12</b>. In the assembly, the floor is <b>10 in below the origin</b> (the outlet's top edge). These were measured from the drawing lines; the first two reproduce the key's volume."],
   skills=["A spline revolve shelled to 0.1 in", "Loft or draft for tapered square legs", "A ball-shaped cut centered outside the face", "Reading a bottom view", "Placing repeated parts from one origin"],
   tips=["Every part of the stool is hollow, even the ring and the four bars, and the bottom is open.",
         "The assembly's main view is from <b>below</b> (you can see the table's feet), so down on the page is +Y.",
         "The keys come from the tryout's own score sheet. This site checked the table, the stool and the rounded chair against the drawings."]),
 "carmel": dict(
   name="Bathroom Sink", event="Carmel HS Tryouts 2026–27", units="inches", limit=50, level=3.9, expert=30, kind="test",
   viewer=dict(mode="links"),
   why="Eight parts (sink body, faucet, mirror, screw, door frame, door, knob, knob lock), in 50 minutes. Most are quick, but the drafted, shelled basin and the swept faucet are real work: it trains pace and feature order.",
   parts=[dict(name=n, mat="per drawing") for n in ["Body", "Faucet", "Mirror", "Screw", "Door Frame", "Door", "Door Knob", "Door Knob Lock"]],
   asm=dict(key=None, note="Sink Assembly with the provided Room."),
   links=[("Test document (drawings are image tabs)", od("25e6d24cdc6233a8908bbbda", "2516a7ca94489d44da58bc06", "3a217275800fbc5c0094ed1d"), "test"),
          ("Answer key (Onshape)", od("143ac63fcfb7b7a6c5f60e7f", "7d71345b508cd5ba37f6ca2e", "9d74474cf2e8b4a66a24dd5b"), "key")],
   setup=["<b>Sign in to Onshape first.</b> The drawing tabs are images that don't show when you're signed out.",
          "Open the test document and <b>Make a copy</b>. Each part has a part-studio tab next to its 'Drawing' tab."],
   skills=["Draft and shell (sink basin)", "Many small parts: name and save each before moving on", "Fastened mates against a provided room"],
   tips=["Do the quick parts first (screw, mirror, door). Bank them, then do the body and faucet.",
         "The answer key's Body uses Extrude → Draft → Shell. Think about that order for the basin."]),
 "purdue": dict(
   name="Nail Clipper", event="Purdue University Invitational 2026", units="inches", limit=50, level=4.3, expert=25, kind="test",
   viewer=dict(mode="pdf", pages=[("purdue", i) for i in range(6)]),
   why="Only three parts, but the blades are a bent, tapered strip and the lever has an angled arm. It's harder to read than to draw.",
   parts=[dict(name="Blades", mat="Aluminum 1100", key=(0.375, "lb")), dict(name="Pin", mat="Aluminum 6061", key=(0.025, "lb")),
          dict(name="Lever", mat="Brass", key=(0.515, "lb"))],
   asm=dict(key=dict(com=(-0.113, 3.744, 1.126), unit="in"), tol=0.03,
            note="The key's COM includes a small given split ring at the blade end that isn't in your files, so this check allows ±3%."),
   links=[], setup=["Create a new Onshape document (inches). The tournament's submission document isn't in your files. Build all three parts and the assembly yourself."],
   skills=["Thin bent profile with a taper", "Angled notch on a pin", "Angled arm at 35°", "Section-view mates"],
   tips=["Blades: sketch the side profile (jaws meeting at the R.050 hinge), extrude 1.440, then cut the taper from the top view.",
         "Lever: draw the side view as a 0.180 thin profile with the 35° bend, extrude 1.220, then cut the U slot."]),
 "uc": dict(
   name="Laser-Cut Frame", event="UChicago Invitational 2026 (drawings by TJSO)", units="inches", limit=50, level=4.8, expert=35, kind="test",
   viewer=dict(mode="pdf", pages=[("uc_sheet", 0), ("uc_tube", 0), ("uc_frame", 0), ("uc_asm", 0)]),
   why="Simple flat plates and a square tube, but lots of finger-joint tabs and slots to count. A test of patterns and speed.",
   parts=[dict(name="Square Tube", mat="Steel", key=(370.179, "oz")), dict(name="Frame (arrangement)", mat="Steel", key=(1034.992, "oz"))],
   asm=dict(key=dict(com=(0.101, 3.756, 7.246), unit="in", mass=(1956.892, "oz"))),
   links=[("Starting parts (bottom sheet)", od("86df66c088b5383d359a6895", "734c16adb8f358476d202cfd", "cd195d40b7281b7f4f4c94cb"), "start"),
          ("Answer model: full assembly", od("20e644a24d0c02933bfd5310", "2120244c593ab3ae07121b5b", "4c7e841c04abd840fee55088"), "key")],
   setup=["Open the starting-parts document and <b>Make a copy</b>, or insert its part into your own assembly.",
          "Supervisor info given to every team: frame plates are <b>0.5 in</b> thick, the bottom sheet is <b>0.25 in</b>, and the <b>y-axis is up</b>."],
   skills=["Linear patterns for finger-joint tabs", "Plates of known thickness", "Y-up assembly", "Assembly mass + COM with many instances"],
   tips=["Count the tabs on each edge and use one linear pattern per edge.",
         "The assembly drawing also shows thin Ø0.25 steel rods through the frame's Ø.25 holes (8 in across in the front view). They're only about 0.1% of the mass, but model them so your assembly is complete.",
         "The published key lists masses in ounce-mass; the site turned them into volumes with Onshape Steel (7850 kg/m³ = 4.538 oz/in³)."]),
 "bevel": dict(
   name="Bevel Gearbox (parts drill)", event="Onshape × Science Olympiad practice (PTC26-INV4)", units="inches", limit=50, level=5.1, expert=25, kind="drill",
   viewer=dict(mode="pdf", pages=[("bevel", i) for i in range(7)]),
   why="Three precise parts with hole patterns, counterbores and mixed inch/mm holes. The provided gears, bearings and baseplate aren't in your files.",
   parts=[dict(name="Housing", mat="Aluminum 6061"), dict(name="Internal Adapter", mat="Stainless Steel"), dict(name="Mounting Block", mat="Carbon Steel")],
   asm=None, noasm="The baseplate, bearings, AM 20T bevel gears and screws were provided in the tournament's Onshape classroom, which isn't in your files. The assembly pages are for reference.",
   links=[], setup=["Create a new Onshape document (inches)."],
   skills=["Hollow cube: box minus box, then holes on every face", "Hole feature: tapped #10-32, counterbores, Ø21/22/26 mm holes in an inch part", "Slots and chamfers on a thin adapter"],
   tips=["Type '22 mm' straight into an inch dimension and Onshape converts it.",
         "There's no key, so recheck every dimension once at the end before you mark a part done."]),
 "highlander": dict(
   name="Roller Conveyor Stand (parts drill)", event="UCR Highlander Invitational · Jan 24, 2026 (PTC26-INV5)", units="inches", limit=50, level=4.4, expert=25, kind="drill",
   viewer=dict(mode="pdf", pages=[("highlander", i) for i in range(8)]),
   why="Three steel and aluminum parts: a leg with a patterned hole column, a welded adjustable middle, and a bent flange with slots.",
   parts=[dict(name="Attachment Leg", mat="Aluminum - 6061"), dict(name="Adjustable Middle", mat="Aluminum - 6061"), dict(name="Conveyor Flange", mat="Stainless Steel")],
   asm=None, noasm="The fixed base, flanged nuts, washers and bolts were provided only in the tournament's Onshape classroom.",
   links=[], setup=["Create a new Onshape document (inches)."],
   skills=["Linear hole patterns", "Section views of a welded frame", "Bent plate with slots"], tips=["Check the pattern count and spacing twice: it's where points go."]),
 "boyce": dict(
   name="Toggle Clamp (parts drill)", event="Boyceville Satellite Invitational · Dec 6, 2025 (PTC26-INV3)", units="inches", limit=53, level=5.6, expert=30, kind="drill",
   viewer=dict(mode="pdf", pages=[("boyce_asm", i) for i in range(4)] + [("boyce_" + n, 0) for n in ["top_arm", "bottom_arm", "linkage", "plunger", "rubber_cap", "short_pin"]]),
   why="Six linkage parts: handle arms, plunger, rubber cap, pins. The provided base, handle and pins were only in the tournament's Onshape classroom, so this is a parts drill.",
   parts=[dict(name=n, mat=m) for n, m in [("Top Handle Arm", "Carbon Steel"), ("Bottom Handle Arm", "Carbon Steel"), ("Linkage Piece", "Carbon Steel"),
                                          ("Plunger", "Stainless Steel"), ("Rubber Cap", "Nitrile"), ("Short Linkage Pin", "Carbon Steel")]],
   asm=None, noasm="Base, Handle, Stopper Pin, Long Linkage Pin and the screw are 'Provided' in the assembly drawing but aren't available to you.",
   links=[],
   setup=["Create a new Onshape document (inches). The assembly drawing comes first, then one sheet per part."],
   skills=["Linkage arms with clevis ends", "Revolved plunger and rubber cap", "Small pins with chamfers"],
   tips=["Open 'Push Pull Horizontal Toggle Clamp Drawing' first to see how the parts fit."]),
 "utreg": dict(
   name="Craft Knife", event="UT Austin Regional · Mar 7, 2026", units="inches", limit=50, level=4.6, expert=35, kind="test",
   viewer=dict(mode="pdf", pages=[("utreg", i) for i in range(7)]),
   why="Four revolved parts that slide together into a craft knife: a knurled aluminum shaft, a spacer, a perforated silicone grip and a slotted blade chuck. The knurl (a square section swept half a turn each way, 40×) is the hard part.",
   parts=[dict(name="Shaft", mat="Aluminum - 6061"), dict(name="Spacer", mat="Aluminum - 6061"), dict(name="Grip", mat="Silicone Rubber"),
          dict(name="Blade Chuck", mat="Steel 1010 (not in Onshape's library: custom material, 7870 kg/m³)")],
   asm=dict(key=None, note="Self-check: no key was published. Assemble the four parts as the assembly pages show (concentric, coincident and flush mates)."),
   links=[], setup=["Create a new Onshape document (inches). All four parts are user-created and each has its own drawing, so nothing is provided."],
   skills=["Revolves and grooves", "Knurl: square profile swept along helices both ways, then patterned", "Hole pattern around a tube", "Slotted chuck with a 45° cone"],
   tips=["Do the knurl last: get the plain shaft right first, then add the knurl and check the mass changes the way you expect.",
         "No answer key: recheck every dimension once at the end."]),
 "utinv27": dict(
   name="Phone Holder", event="UT Austin Invitational · Nov 14, 2026", units="inches", limit=50, level=5.6, expert=45, kind="test",
   viewer=dict(mode="pdf", pages=[("utinv27", i) for i in range(10)]),
   why="Six PLA parts (base, shaft, shaft cover, shaft lock, knob ×2, board) for an adjustable phone holder that sits on a provided base plate and dowel. Thin shelled walls, snap details and parts set at angles in the assembly.",
   parts=[dict(name=n, mat="PLA") for n in ["Base", "Shaft Cover", "Shaft Lock", "Shaft", "Knob", "Board"]],
   asm=dict(key=None, note="Self-check: no key was published. Place your parts on the provided Base Plate (don't move it) at the angles the assembly page gives (40° and 10°)."),
   links=[("A team's public copy, which has the provided Base Plate and Dowel. Clear that team's parts first (setup step 2)", od("adff2a0e17d67b95445cc02e", "1cda4f254964b0f59c013ccb", "3738c60ff947b880f8de4edd"), "start")],
   setup=["The tournament's own starting document isn't public. The only public copy with the provided <b>Base Plate</b> and <b>Dowel</b> is one team's submission: open it and <b>Make a copy</b>.",
          "In <b>your copy</b>, open Base, Shaft Cover, Shaft Lock, Shaft, Knob and Board, select every feature and delete it. Those are that team's own models: not an answer key, and they may be wrong. Leave Base Plate and Dowel alone.",
          "Model the six parts in those emptied tabs, then fix the assembly."],
   skills=["Shell with a uniform thin wall", "Small snap and lock details from detail views", "Parts at angles in an assembly", "Reusing one part twice (the knob)"],
   tips=["The knob is used twice: model it once and insert two instances.", "No answer key: recheck every dimension once at the end."]),
 "atx": dict(
   name="Toggle Switch", event="UT Austin (ATX) Invitational · Oct 25, 2025", units="millimeters", limit=50, level=6.0, expert=35, kind="test",
   viewer=dict(mode="pdf", pages=[("atx", i) for i in range(6)]),
   why="Four small, dense parts: a shelled box with tiny features, a 120-tooth knurled tower, a chamfered hex nut and a revolved toggle.",
   parts=[dict(name="Switch Base", mat="ABS", key=(5.422, "g")), dict(name="Switch Tower", mat="Aluminum 1060", key=(1.257, "g")),
          dict(name="Hexagonal Nut", mat="300 Series Stainless Steel", key=(0.776, "g")), dict(name="Toggle Switch", mat="Silicone Rubber", key=(1.191, "g"))],
   asm=dict(key=dict(com=None, unit="mm", mass=(8.645, "g"))),
   links=[], setup=["Create a new Onshape document (millimeters). All four parts are user-created. Nothing is provided."],
   skills=["Shell AFTER the rest of the model", "Circular pattern of 120 teeth", "Hexagon + double chamfer", "Pin mate to origin, fastened mates"],
   tips=["The title blocks print each part's WEIGHT in grams; the site turned those into volumes with Onshape's densities. There is no COM key.",
         "Assign every material. This test gives zero points for parts without one."]),
 "gull": dict(
   name="Suspension Corner", event="GullSO 2026", units="millimeters", limit=50, level=6.5, expert=35, kind="test",
   viewer=dict(mode="links"),
   why="Three organic parts (ribbed wishbone, shock mount, knuckle) mated to provided rods at a 25° angle. Curved, filleted geometry.",
   parts=[dict(name="Wishbone", mat="per drawing", key=(0.4980, "kg")), dict(name="Shock Mount", mat="per drawing", key=(0.0496, "kg")),
          dict(name="Knuckle", mat="per drawing", key=(0.8887, "kg"))],
   asm=dict(key=dict(com=(12.612, 8.641, -21.426), unit="mm")),
   links=[("Test + submission document (drawings are PDF tabs)", od("4a46f3a2e41ebf095e5702a4", "08a765538bebc78139095a61", "ea4298358ceaa453b4dad238"), "test"),
          ("Answer key (Onshape)", od("40722bf0d00726cfd1b3bf87", "c807943207a4652d8ccd3978", "2deaeacdaab169553ae5075d"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. 'Fixed Rods' is provided.",
          "The drawings are the PDF tabs (Wishbone, Shock Mount, Knuckle, Assembly). Click a tab, then Download to open it."],
   skills=["Curved arms: sketch the outline, extrude, then pocket the ribs", "Fillet strategy on organic parts", "Angled mates (25°)"],
   tips=["Assembly note: 'centroid of bottom rod is fixed at −80, 0, −100 from origin'. Get that right or the COM will be off.",
         "The COM is in mm."]),
 "rsoi": dict(
   name="Ball Valve", event="Rickards (RSOI) 2025–26", units="millimeters", limit=50, level=7.0, expert=40, kind="test",
   viewer=dict(mode="pdf", pages=[("rsoi", i) for i in range(7)]),
   why="Heavy flanged inlet and outlet with bolt circles, revolves and internal fillets, plus three smaller parts and a provided mount plate with bolts.",
   parts=[dict(name="Inlet", mat="Carbon Steel"), dict(name="Outlet", mat="Carbon Steel"), dict(name="Handle", mat="Aluminum 1060"),
          dict(name="Insert", mat="Aluminum 1060"), dict(name="Shaft", mat="Aluminum 1060")],
   asm=dict(key=None, note="All mates fixed, assume flush surfaces."),
   links=[("Submission document (provided mount plate + bolts)", od("3bbd5a42613092476f814634", "d56677c6f11e9ddf961f23a1", "ba770e01f68939e4f49c5d10"), "start"),
          ("Answer key (Onshape)", od("2bed7732504724073cd22eee", "da6eb99f2dd3a667f85b7a3a", "8ad72cd90b597fd2771c410b"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>. The mount plate and bolts are provided."],
   skills=["Flanges: revolve the body, then a square flange + 4× bolt circle", "Dense half-sections", "Bent flat-bar handle with an auxiliary view"],
   tips=["Inlet first, while you're fresh. It's the heaviest part and dominates the COM.",
         "'All unspecified fillets R7' on the outlet. Fillet last."]),
 "mvso": dict(
   name="M-V-S-O Letters", event="Monta Vista Invitational · Nov 14, 2025", units="YARDS (!)", limit=50, level=7.4, expert=40, kind="test",
   viewer=dict(mode="pdf", pages=[("mvso", i) for i in range(5)]),
   why="Four letter parts with ridges, angled struts, a conic 'S' groove (rho = 0.5) and a ring 'O'. The units trap is deliberate.",
   parts=[dict(name="M", mat="Aluminum 1100"), dict(name="V", mat="Aluminum 7050"), dict(name="S", mat="Aluminum 7075"), dict(name="O", mat="Aluminum 1060")],
   asm=dict(key=None, note="Arrange the letters as in the assembly views."),
   links=[], setup=["Create a new Onshape document and set its units to <b>yards</b> (Document menu → Workspace units)."],
   skills=["Yard units", "Conic sketch (rho)", "Angled struts", "Ring with an elliptical cross-section"],
   tips=["'DIMENSIONS ARE IN YARDS'. Modeling in inches makes every volume off by 46,656× (36³).",
         "Use Onshape's Conic sketch tool for the S groove, not a spline."]),
 "lasso": dict(
   name="Stapler", event="LASA (LASSO) Invitational", units="millimeters", limit=50, level=7.9, expert=45, kind="test",
   viewer=dict(mode="pdf", pages=[("lasso_frame", 0), ("lasso_rubber", 0), ("lasso_crimp", 0), ("lasso_cover", 0), ("lasso_holder", 0),
                                   ("lasso_staples", 0), ("lasso_asm", 0), ("lasso_asm", 1), ("lasso_asm", 2)]),
   why="Six user-created parts, standard-content screws and a pin, a 50-staple patterned strip, angled walls and many mates.",
   parts=[dict(name=n, mat=m) for n, m in [("Stapler Frame", "Aluminum"), ("Rubber Inset", "Silicone Rubber"), ("Crimp Area", "300 Series Stainless Steel"),
          ("Top Cover", "ABS"), ("Staple Holder", "300 Series Stainless Steel"), ("50 Staples", "300 Series Stainless Steel")]],
   asm=dict(key=None, note="Includes standard-content M2 screws and a 4×40 pin."),
   links=[("Submission document (Rubber Tread provided)", od("d85109a4cb6eefb5ccd08972", "93d8bf50f53d4f07f2372380", "c5003bb665047f1534a2c19e"), "start"),
          ("Answer key (Onshape)", od("e85938311a59fe9511e9f3cd", "83db23298d67d1347b805bd4", "14015d0c1e8747781fed93ac"), "key")],
   setup=["Open the submission document and <b>Make a copy</b>."],
   skills=["70° / 87° / 110° drafted walls", "Pattern 50 staples", "Standard content (M2×0.4×10 countersunk, 4×40 pin)"],
   tips=["Work out the staple pitch from the 75.00 overall length before you pattern.",
         "In the key, 'Stapler Base' is the Stapler Frame and 'Staple Carrier' is the Staple Holder."]),
 "mit": dict(
   name="Melting Clock", event="MIT Invitational · Jan 24, 2026", units="inches", limit=50, level=9.5, expert=45, kind="test",
   viewer=dict(mode="pdf", pages=[("mit", i) for i in range(12)]),
   why="The hardest test here: swept splines, a perforated Swiss hand, a free-form face with 12 rule-based Roman numerals, a curved body and a filleted bell. Median score at MIT was ~69%.",
   parts=[dict(name=n, mat="Platinum", key=(k, "lb")) for n, k in [("Part 1 · Squiggle Hand", 1.3258068), ("Part 2 · Swiss Hand", 0.3087918),
          ("Part 3 · Clock Face", 18.2318228), ("Part 4 · Bell", 0.3117783), ("Part 5 · Clock Body / Base", 24.593081), ("Part 6 · Connector", 2.0271724)]],
   asm=dict(key=dict(com=(4.07862, 0.748766, 4.597085), unit="in")),
   links=[("Answer key model with history (Onshape)", od("d9a4e8daf1d2c4a652036a6b", "d73ec4160ad41f212c03330b", "4e509373848f81aa298f84cd"), "key")],
   setup=["Create a new Onshape document (inches). All six parts are user-created."],
   skills=["Sweep along a spline", "Rule-driven numeral sketching", "Revolve + shell + fillet", "Origin rules: front-left leg, face toward −Y"],
   tips=["Every part is Platinum.", "Read the numeral RULES box on the face drawing before sketching.",
         "A wrong origin means a wrong COM even if every part is right."]),
}

# Full-packet page order differs for these PDFs only because of the rotation fix below
ROT = {}
for i in range(1, 6): ROT[("atx", i)] = 270
for i in range(2, 12): ROT[("mit", i)] = 270

# ---------------------------------------------------------------- Weekday Weekend Workshop
# (id, name, site difficulty, median of the top-20 leaderboard in seconds, leaderboard entries). Fetched Dec 2026.
WDWE = [
 ("001","Ice Scraper",2,119,20),("002","Weight",3,486,20),("003","Cable Organizer",3,325,20),("004","Flagpole Cap",3,393,20),
 ("005","Scoop Holder",1,61,20),("006","Folder Holder",3,224,20),("007","Dowel Bracket",4,462,20),("008","Simple Cube",1,97,20),
 ("009","Not-So-Simple Cube",4,600,18),("010","Soldering Iron",3,416,20),("011","Pipe Bracket 1",3,779,17),("012","Right-Angle Pipe",2,106,20),
 ("013","Turbine Blades",4,781,20),("014","Ball Socket",3,409,20),("015","Valve Cover",3,487,20),("016","Square Post Brace",4,1256,18),
 ("017","Offset Bracket 1",4,833,20),("018","Pipe Bracket 2",4,899,20),("019","Pneumatic Pipe Junction",5,1437,20),("020","Pivot Bracket",4,1312,18),
 ("021","Pipe Bracket 3",5,1348,20),("022","Rotor",3,731,20),("023","Joystick Base",3,983,17),("024","Pipe Bracket 4",4,1922,14),
 ("025","Offset Attachment Bracket",2,835,17),("026","Traditional Plant Pot",2,186,20),("027","Pneumatic Hose Junction",4,799,17),("028","Angled Bracket",2,760,13),
 ("029","Angled Pipe Connector",5,1235,18),("030","Shaft Joint",5,1640,15),("031","Saw Blade",2,412,20),("032","Hose Support",4,1075,17),
 ("033","Hose Cover",4,840,15),("034","Motor Bracket",4,1473,15),("035","Crank Arm",3,566,20),("036","Post Mount",5,1087,16),
 ("037","Adapter Plate",8,1431,20),("038","End Cap",5,1332,15),("039","Pivot Arm",4,1889,10),("040","Expensive Slab",2,439,14),
 ("041","Old Slab",5,1011,13),("042","Tube Bracket",3,550,11),("043","Extra Life 2025",6,594,20),("044","Alignment Guide",4,423,11),
 ("045","Rounded Cover",2,734,9),("046","Latch Mount",3,972,14),("047","Cable Cover",3,638,10),("048","Pivot Point",3,816,7),
 ("049","Clamp Bracket",3,789,10),("050","Exhaust Flange",2,487,10),("051","Hexagon Flange",4,1023,9),("052","Drawer Bracket",4,875,14),
 ("053","Triple Exhaust",4,951,5),("054","Hex Lever",4,797,12),("055","Pole Capper",3,665,7),("056","Square Circle Triangle",2,238,9),
 ("057","Keyed Alignment",4,1472,4),("058","Angled Lever",4,2640,2),("059","Cam Shaft",7,1491,2),("060","Pipe Junction",3,817,4),
 ("061","Sorting Base",5,1453,17),("062","Hobby Box",2,489,9),("063","Compressor Fan",6,1418,2),("064","Extra Life 2026",3,0,0),
]
# [mass, unit, tolerance] from each part page's own checker, so this site gives the same verdict (read 2026-12-12)
WD_CHECK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wdwe_checks.json"), encoding="utf8"))
WD = {w[0]: dict(id=w[0], name=w[1], diff=w[2], url=f"https://weekdayweekend.net/workshops/{w[0]}.html",
                 board=f"https://weekdayweekend.net/leaderboard/{w[0]}leaderboard.html",
                 expert=(w[3] / 60 if w[4] >= 5 else w[2] * 5.0)) for w in WDWE}   # minutes; thin leaderboards -> 5 min per level

TESTS.update(NEW_TESTS)
TESTS.update(NEW_TESTS2)

# ---------------------------------------------------------------- tests you can't finish on your own are left out
# Each of these needs a part that only existed in the tournament's own Onshape document, or has no drawing at all,
# so the assembly can't be completed exactly. Kept here so they can come back if the missing parts turn up.
EXCLUDED = {
    "phone": "The vertical rod in the assembly has no drawing.",
    "wichita": "Same clamp as the library's Glue Clamp test, which runs as a full test with its provided parts.",
    "bevel": "The baseplate, bearings, bevel gears and screws were provided only in the tournament's Onshape classroom.",
    "boyce": "Same clamp as the library's Horizontal Toggle Clamp test, which runs as a full test with its provided parts.",
    "purdue": "Same test as Nail Clipper (purdue26).",
    "hatch": "Deleted at the student's request (2026-12-27).",
    "purdue26": "Deleted at the student's request (2026-12-27).",
    "crank": "Deleted at the student's request (2026-12-27).",
    "boom": "The drawings are incomplete: no washer drawing, and the swivel adapter has no lengths.",
    "cu": "The drawings aren't published anywhere public (not on the Test Exchange or soinc.org), so the online site can't show them.",
    # Too easy (level under 2.5 after re-rating): two to four blocky parts with a handful of features. Not worth a day.
    "oakbox": "Too easy: a shelled box and a lid.",
    "hylas": "Too easy: three blocky parts.",
    "miniphone": "Too easy: four flat or revolved parts.",
    "pel_caution": "Too easy: library test with two simple parts.",
    "pel_signpost": "Too easy: library test with two simple parts.",
    "pel_testtube": "Too easy: library test with three simple parts.",
    "highlander": "The fixed base, nuts, washers and bolts were provided only in the tournament's Onshape classroom.",
}
EXCL_T = {_k: TESTS[_k] for _k in EXCLUDED if _k in TESTS}
for _k in EXCLUDED: TESTS.pop(_k, None)

# ---------------------------------------------------------------- official Practice Exam Library -> full tests (links mode)
for pid, P in PEL.items():
    PD = PEL_DATA[pid]
    names = [n for n, _, _ in PD["parts"]]
    listing = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
    why = (f"{len(names)} part{'s' if len(names) > 1 else ''} to model ({listing}), assembled with {PD['given']}"
           + (f", plus {PD['add']}" if PD.get("add") else "") + "."
           + (f" This is {PD['origin']}." if PD.get("origin") else "")
           + " The level is my estimate from the parts and drawings; it updates as you work.")
    TESTS["pel_" + pid] = dict(
        name=P["name"], event="Official ECAD Practice Exam Library (Onshape)", units="inches" if PD["lu"] == "in" else "millimeters",
        limit=50, level=P["level"], expert=P["expert"], kind="test", lib=True, conf=0.35, viewer=dict(mode="links"), why=why,
        parts=[dict(name=n, mat=m, key=(k, PD["mu"])) for n, m, k in PD["parts"]],
        asm=dict(key=dict(com=PD["asm"][1], unit=PD["lu"], mass=(PD["asm"][0], PD["mu"])),
                 note="X, Y, Z from Mass properties in the assembly. The provided parts are already placed; don't move them."),
        links=[("Submission document (drawings + empty part studios)", P["sub"], "test"), ("Answer-key document", P["key"], "key"),
               ("Practice Exam Library index (Google Doc)", PEL_GUIDE, "info")],
        setup=["<b>Sign in to Onshape</b> (these documents don't open signed out), open the submission document and <b>Make a copy</b>.",
               "The drawings are the PDF tabs; the part studios with the same names are empty, ready for you. Provided: " + PD["given"] + "."]
              + ([f"You also need {PD['add']}."] if PD.get("add") else []),
        skills=["Full test: every part plus the assembly"],
        tips=["Assign each material from the drawing: volumes don't need it, but the assembly's center of mass does."]
             + ([f"In the assembly, {PD['count']}."] if PD.get("count") else [])
             + ["The center of mass is in " + {"in": "inches", "mm": "millimeters"}[PD["lu"]] + ", the answer-key document's units. Enter volumes and the COM in any unit; the checker converts."])
for _k in EXCLUDED: TESTS.pop(_k, None)   # library tests are added above, so drop excluded ones again

# Tests drawn in tournament PDF packets: the hosted copy has no packets, so every one needs a public source.
# (label, url, note). Checked 2026-12-09 without signing in, except where the note says an account is needed.
_TX, _ACCT = "https://scioly.org/tests/", "Free scioly.org account needed to download."
ONLINE = {
    "boyce": [("Drawings folder (Google Drive, public)", "https://drive.google.com/drive/folders/1LycWKk09Kst_mnl6AUg8tb725d67WA8A", "One PDF per part, plus the assembly drawing.")],
    "purdue26": [("Science Olympiad Test Exchange", _TX + "7cxmATRCtsw", _ACCT)],
    "usc": [("Science Olympiad Test Exchange", _TX + "WuGOyzAJL88", _ACCT + " The .docx is the answer key: leave it closed.")],
    "highlander": [("Science Olympiad Test Exchange", _TX + "0mCYqDt0ebw", _ACCT)],
    "utreg": [("Science Olympiad Test Exchange", _TX + "HwPlmWY0Q4w", _ACCT)],
    "utinv27": [("Science Olympiad Test Exchange", _TX + "gubdTa5MP8E", _ACCT)],
    "nv26": [("Blank test document (Onshape, public)", "https://cad.onshape.com/documents/0b4ca13d322fdde4afcdc5ce/v/30291d907a36ed6af79c5abf/e/8d9fe30e50b160773357b4f7",
              "The drawings aren't posted anywhere public yet: use the copy your team got from the tournament.")],
    "newtrier": [("Starting document (Onshape, public)", "https://cad.onshape.com/documents/f04ea2223f9e0cd697278cd9/w/6636e66b27244a468b2eff33/e/afa3262c07c28edcf13a8514",
              "It has the provided outlet, not the drawings. Those are in your team Drive: New Trier Tryouts, Engineering CAD.")],
    "hh26": [("Official practice-test folder (soinc.org)", "https://drive.google.com/drive/folders/1DCvS_Oe2Dfotwx17n-HaEdW22Wvzx_ov", "ECAD_Drawings_HH26 is the packet.")],
    "nv": [("Official practice-test folder (soinc.org)", "https://drive.google.com/drive/folders/1igXUivZxOnfg_iX_nN0N2-HxKxk6Ev8t", "The test, three part drawings and the assembly drawing. Skip the KEY file until you finish.")],
    "lasso": [("Drawing tabs in the answer-key document", od("e85938311a59fe9511e9f3cd", "83db23298d67d1347b805bd4", "d472a9d372888f07ce2407c9"),
               "Open only the tabs whose names end in “Drawing”: the part studios are the answers.")],
    "rsoi": [("Science Olympiad Test Exchange", _TX + "D74oVyIQZpU", _ACCT + " The file has the key at the end: stop at the drawings."),
             ("Drawing tabs in the answer-key document", od("2bed7732504724073cd22eee", "da6eb99f2dd3a667f85b7a3a", "7587684ef4f5386f8c3c3fcc"),
              "Open only the drawing tabs (Handle, Insert, Shaft, Outlet, Inlet, Assembly 1): the part studios are the answers.")],
    "atx": [("Science Olympiad Test Exchange", _TX + "cSgDJkhH9sU", _ACCT)],
    "mvso": [("Science Olympiad Test Exchange", _TX + "eJQJpbPkQXE", _ACCT + " The drawings are the DRAWINGS file.")],
    "uc": [("Science Olympiad Test Exchange", _TX + "YU5GVTGdYj8", _ACCT + " The drawings are “Drawing Landscape Printing”.")],
    "mit": [("Science Olympiad Test Exchange", _TX + "hw1uK19xrwg", _ACCT + " The packet is a Word file: open it in Word or Google Docs next to this page.")],
}
for _k, _T in TESTS.items():
    if _T["viewer"]["mode"] == "pdf":
        assert _k in ONLINE, f"{_k}: drawn in a PDF packet but has no public source in ONLINE"
        _T["online"] = ONLINE[_k]

# Tests that live in Onshape get a drawing packet too: _build/src/pk_<test id>.pdf (assembly, then each part), kept out of
# the repository like the rest. Pages fall back to the Onshape links when the file isn't there.
def drawing_links(tid):
    if tid not in DRAWINGS: return []
    kind, d, w, els = DRAWINGS[tid]
    return [(n, f"https://cad.onshape.com/api/v6/blobelements/d/{d}/w/{w}/e/{e}" if kind == "file" else od(d, w, e)) for n, e in els]

for _k, _T in TESTS.items():
    if _T["viewer"]["mode"] == "links":
        _T["pack"] = True
        _r = {r: (l, u) for l, u, r in reversed(_T["links"])}
        _l, _u = next(_r[r] for r in ("drawings", "test", "start", "key") if r in _r)
        _T["online"] = [("the Onshape document", _u, _l + ".")]

# ---------------------------------------------------------------- single practice parts: Weekday Weekend, Model Mania, Onshape challenge
PARTS = {}
for k, w in WD.items():
    PARTS[k] = dict(id=k, src="wd", name=w["name"], diff=w["diff"], level=float(w["diff"]), expert=w["expert"], url=w["url"], board=w["board"],
                    frame=True, how="wdwe", label=f"Part {k} · {w['name']}", srcname="Weekday Weekend")
for k, m in MM.items():
    PARTS[k] = dict(id=k, src="mm", name=m["name"], level=m["level"], expert=m["expert"], url=m["url"], video=m["video"], frame=m["embed"], img=m["embed"],
                    how="video", label=f"Model Mania {m['year']} · {m['name']}", srcname="SOLIDWORKS Model Mania", mat=m["mat"], after=m.get("after"))
for X in EXTRA:
    PARTS[X["id"]] = dict(id=X["id"], src="ext", name=X["name"], level=X["level"], expert=X["expert"], url=X["url"], video=None, frame=False,
                          how="self", label=X["label"], srcname=X["srcname"], mat="per drawing", onshape=X.get("onshape"))
# Tests that can't run as full tests here (no starting Onshape document with the provided parts, or a part with no
# drawing) still have fully drawn parts: each becomes a single practice part that opens its page of the test's PDF.
TEST_PARTS = {   # test id: [(part name as in the test, page in the test's PDF counted from 1, level, expert minutes)]
    # Wichita (= library Glue Clamp), Boyceville (= library Toggle Clamp) and Purdue (= purdue26) already run as full tests.
    # Phone Stand and Bevel Gearbox were dropped: their drawings aren't posted anywhere you can open.
    "highlander": [("Attachment Leg", 3, 4.2, 8), ("Adjustable Middle", 4, 4.6, 10), ("Conveyor Flange", 5, 4.2, 7)],
}
for _tid, _ps in TEST_PARTS.items():
    _T = EXCL_T[_tid]; _short = _T["name"].split(" (")[0]
    _on = ONLINE.get(_tid)   # None: the drawings aren't posted anywhere public (checked the Test Exchange 2026-12-10)
    for _i, (_n, _pg, _lv, _ex) in enumerate(_ps):
        _mat = next(x["mat"] for x in _T["parts"] if x["name"] == _n)
        PARTS[f"tp_{_tid}_{_i + 1}"] = dict(id=f"tp_{_tid}_{_i + 1}", src="tp", tid=_tid, name=_n, level=_lv, expert=_ex,
                                            url=f"pdf/tests/{_tid}.pdf#page={_pg}&view=FitH&navpanes=0", rel=True, video=None, frame=True,
                                            how="self", label=f"{_short} · {_n}", srcname=_T["event"], mat=_mat, online=_on[0] if _on else None)

def purl(p, up):
    """A part's drawing link from a page `up` levels below the site root."""
    return (up + PARTS[p]["url"]) if PARTS[p].get("rel") else PARTS[p]["url"]

def online_attrs(p):
    o = PARTS[p].get("online")
    if PARTS[p].get("src") != "tp": return ""
    return f' data-online="{E(o[1])}" data-online-title="{E(o[0])}" data-online-note="{E(o[2])}"' if o else ' data-online="none"'

PARTS[SPEED["id"]] = dict(id=SPEED["id"], src="os", name=SPEED["name"], level=SPEED["level"], expert=SPEED["expert"], url=SPEED["url"], video=SPEED["video"],
                          frame=False, how="video", label="Onshape speed challenge · " + SPEED["name"], srcname="Onshape challenge 2021")

# ---------------------------------------------------------------- schedule
def mult(f):
    """Novice allowance at fraction f (0..1) of the way through the material."""
    return M_START * (M_END / M_START) ** f

def r5(x):
    return int(max(10, 5 * round(x / 5)))


DAY_ADD = {}   # e.g. {2: ["049"]}: hand-picked extra parts for particular days, used only when plan() packs the days itself

FZ = len(FROZEN)
def pace(k):
    """Time multiplier of the k-th day after the frozen ones (k < 0: a frozen day)."""
    return mult((k + FZ) / (NDAYS - 1))

def plan():
    """Full tests go in level order: every other day at first, then every day to the end (see slots below).
    The days in FROZEN come first and never move; everything below plans the days after them.
    Single practice parts, also in level order, are split into consecutive groups that top each day up to
    DAY_LO..DAY_HI modeling minutes. Finally the days are put in order of difficulty."""
    reserved = {p for t in TESTS.values() for p in t.get("fallback", [])}
    added = {pid for pids in DAY_ADD.values() for pid in pids} | set(UNRANKED)
    frozen_t, frozen_p = {t for t, _ in FROZEN}, {pid for _, pids in FROZEN for pid in pids}
    pool = [P for k, P in PARTS.items() if k not in reserved and k not in added and (P["level"] >= WD_MIN or P["src"] == "tp")]
    by_d = {}
    for P in sorted((P for P in pool if P["src"] == "wd"), key=lambda P: (P["diff"], P["expert"])):
        by_d.setdefault(P["diff"], []).append(P)
    for d, ws in by_d.items():
        for i, P in enumerate(ws): P["level"] = d + 0.9 * i / len(ws)
    if FIXED: return lay_out([])
    pool = [P for P in pool if P["id"] not in frozen_p]; added |= frozen_p
    N = NDAYS - FZ
    # A few benchmark retests: an earlier keyed test done again from a fresh copy as a tournament run, about two weeks
    # later at that day's faster clock, so progress shows on the score sheet. Kept rare on purpose: tournaments never
    # repeat a test, and reading new drawings is the skill that wins.
    assert all(t in TESTS for t in OFF_CALENDAR), "OFF_CALENDAR names a test that doesn't exist"
    base = sorted((t for t in TESTS if t not in OFF_CALENDAR and t not in frozen_t), key=lambda t: TESTS[t]["level"])
    pick = [t for t in RETESTS if t in TESTS]
    tests = sorted([(t, False) for t in base] + [(t, True) for t in pick],
                   key=lambda x: TESTS[x[0]]["level"] + (RETEST_BUMP if x[1] else 0))
    parts = sorted(pool, key=lambda P: (P["level"], P["expert"]))
    assert len(tests) <= N
    tday = {}
    gaps = N - len(tests)
    if 2 * gaps <= N:
        # Days without a full test are spread evenly over the weeks before the final stretch (which has a full test
        # every day), so each one keeps roughly the clock it was planned with.
        span = N - FINAL_DAYS
        free = {min(span - 1, int((i + 0.5) * span / gaps)) for i in range(gaps)} if gaps else set()
        assert len(free) == gaps
        slots = [d for d in range(N) if d not in free]
    else:
        slots = [round(i * (N - 1) / (len(tests) - 1)) for i in range(len(tests))]
    for (tid, rt), d in zip(tests, slots):
        tday.setdefault(d, []).append((tid, rt))
    tmin = [0] * N
    titems = [[] for _ in range(N)]
    for d, tids in tday.items():
        for tid, rt in tids:
            T = TESTS[tid]; m = pace(d); tg = r5(T["expert"] * m)
            titems[d].append(dict(kind="retest" if rt else T["kind"], test=tid, level=T["level"] + (RETEST_BUMP if rt else 0), expert=T["expert"],
                                  mult=min(m, tg / T["expert"]), target=tg)); tmin[d] += tg
    # The day packer fills days to DAY_HI modeling minutes. Sorting the days by difficulty afterwards moves some of them,
    # and every item is then timed at the pace of the day it lands on. So the packer times each slot at the pace of the
    # day that slot landed on last time and packs again, until the days stop moving (where[] = slot -> final day).
    # If a day still ends up over 3 hours, that slot's limit drops by the overflow. If the practice parts can't all fit
    # beside the full tests, the easiest Weekday Weekend part is left off the calendar.
    CAP = DAY_MAX_TOTAL - REVIEW
    tot = lambda ch: sum(x["target"] for x in ch)
    hi = [DAY_HI] * N
    lo = [DAY_LO] * N
    MINDAY = 105 - REVIEW   # shortest day the build accepts, in modeling minutes
    where = list(range(N))
    for _attempt in range(80):
        mday = [pace(where[d]) for d in range(N)]
        tmin = [sum(r5(x["expert"] * mday[d]) for x in titems[d]) for d in range(N)]
        pitems = []
        for j, P in enumerate(parts):
            m = pace((j + 0.5) / len(parts) * (N - 1))
            pitems.append(dict(kind="part", part=P["id"], level=P["level"], expert=P["expert"], mult=m, target=max(5, int(round(P["expert"] * m)))))
        n = len(pitems)
        pre, preE = [0], [0]
        for x in pitems: pre.append(pre[-1] + x["target"]); preE.append(preE[-1] + x["expert"])
        INF = float("inf")
        best = [[INF] * (n + 1) for _ in range(N + 1)]; prev = [[0] * (n + 1) for _ in range(N + 1)]
        best[0][0] = 0.0
        for d in range(1, N + 1):
            for j in range(n + 1):
                for i in range(j, -1, -1):
                    s = tmin[d - 1] + mday[d - 1] * (preE[j] - preE[i])
                    if s > max(hi[d - 1], tmin[d - 1]): break   # a long test day takes no extra parts
                    if s >= lo[d - 1] + (PRACTICE_PAD if not tmin[d - 1] else 0) and best[d - 1][i] + (s - DAY_MID) ** 2 < best[d][j]:
                        best[d][j] = best[d - 1][i] + (s - DAY_MID) ** 2; prev[d][j] = i
        if best[N][n] == INF:   # too much practice for the room left beside the full tests: drop the easiest Weekday Weekend part
            wd = [P for P in parts if P["src"] == "wd"]
            assert wd, f"could not fit {pre[-1] + sum(tmin)} min of material into {N} days of {DAY_LO}-{DAY_HI} min"
            parts.remove(min(wd, key=lambda P: (P["level"], P["expert"]))); continue
        cuts, j = [], n
        for d in range(N, 0, -1):
            i = prev[d][j]; cuts.append((i, j)); j = i
        chunks = [[dict(x, slot=d) for x in titems[d] + pitems[i:j]] for d, (i, j) in enumerate(reversed(cuts))]
        # A day's level is its full test's (weighted by work, not by allowance): a short practice part beside it doesn't
        # move the test later. A day of practice parts only is the work-weighted level of its parts.
        lvl = lambda ch: (lambda xs: sum(x["level"] * x["expert"] for x in xs) / sum(x["expert"] for x in xs))([x for x in ch if x["kind"] != "part"] or ch)
        # The packer hands practice parts out in one run in level order, and the early full tests already fill their
        # days, so the first weeks would be tests only. Each early day with no practice part gets a short one that fits
        # beside its test: first a Weekday Weekend part that was left off the calendar for lack of room, otherwise the
        # easiest one from a later day, as long as that day stays long enough.
        phase2 = {pid for pid, P in PARTS.items() if P.get("after")}   # moving a Phase 1 earlier is fine; its Phase 2 must stay put
        load = lambda k: tmin[k] + mday[k] * sum(x["expert"] for x in chunks[k] if x["kind"] == "part")
        for k in range(min(EARLY_FILL, N)):
            if any(x["kind"] == "part" for x in chunks[k]): continue
            room = min(hi[k], CAP) - load(k)
            used = {x["part"] for ch in chunks for x in ch if x["kind"] == "part"}
            spare = sorted((P for P in PARTS.values() if P["src"] == "wd" and P["level"] >= WD_MIN and P["id"] not in used
                            and P["id"] not in reserved and P["id"] not in added and mday[k] * P["expert"] <= room),
                           key=lambda P: (P["level"], P["expert"]))
            if spare:
                P = spare[0]
                chunks[k].append(dict(slot=k, kind="part", part=P["id"], level=P["level"], expert=P["expert"], mult=mday[k],
                                      target=max(5, int(round(P["expert"] * mday[k])))))
                continue
            cands = [(x["level"], x["expert"], k2, x) for k2 in range(k + 1, N) for x in chunks[k2]
                     if x["kind"] == "part" and x["part"] not in phase2 and mday[k] * x["expert"] <= room
                     and load(k2) - mday[k2] * x["expert"] >= MINDAY + (0 if tmin[k2] else PRACTICE_PAD)]
            if cands:
                _, _, k2, x = min(cands, key=lambda c: c[:2])
                chunks[k2].remove(x); chunks[k].append(dict(x, slot=k))
        # A Model Mania Phase 2 edits its Phase 1 part: if the level sort put it first, swap the two parts' places and sort again.
        for _ in range(10):
            chunks.sort(key=lvl)     # local swaps only: both streams are already in level order
            pos = {x["part"]: (k, i) for k, ch in enumerate(chunks) for i, x in enumerate(ch) if x["kind"] == "part"}
            bad = [(pid, P["after"]) for pid, P in PARTS.items() if P.get("after") in pos and pid in pos and pos[pid][0] < pos[P["after"]][0]]
            if not bad: break
            for pid, pre_id in bad:
                (k1, i1), (k2, i2) = pos[pid], pos[pre_id]
                chunks[k1][i1], chunks[k2][i2] = chunks[k2][i2], chunks[k1][i1]
        assert not bad, f"Phase 2 before Phase 1: {bad}"
        # Hand-picked extra parts for particular days (DAY_ADD), added after the days are ordered.
        for dn, pids in DAY_ADD.items():
            for pid in pids:
                assert all(x.get("part") != pid for ch in chunks for x in ch), f"{pid} is already on the calendar"
                P = PARTS[pid]
                chunks[dn - 1 - FZ].append(dict(slot=None, kind="part", part=pid, level=P["level"], expert=P["expert"], mult=0, target=0))
        # Every item's time allowance comes from the day it landed on, so the clock tightens every single day.
        for k, chunk in enumerate(chunks):
            m = pace(k)
            for x in chunk:
                T = TESTS.get(x.get("test")) if x["kind"] != "part" else None
                if T is None:
                    x["target"] = max(5, int(round(x["expert"] * m))); x["mult"] = m
                else:
                    tg = r5(x["expert"] * m)
                    x["target"] = tg; x["mult"] = min(m, tg / x["expert"])
        new = list(where)
        for k, ch in enumerate(chunks):
            sl = [x["slot"] for x in ch if x.get("slot") is not None]
            if sl: new[max(set(sl), key=sl.count)] = k
        over = [(k, tot(ch) - CAP) for k, ch in enumerate(chunks) if tot(ch) > CAP + DAY_SLACK]
        under = [(k, MINDAY - tot(ch)) for k, ch in enumerate(chunks) if tot(ch) < MINDAY]
        if not over and not under: break
        if new != where: where = new; continue
        for k, extra in over:   # the order is stable and a day is still long: give its slot less practice
            for v in {x["slot"] for x in chunks[k] if x["kind"] == "part" and x.get("slot") is not None}: hi[v] -= extra
        for k, short in under:  # ...or still short once retimed at its (faster) day: give its slot more
            for v in {x["slot"] for x in chunks[k] if x["kind"] == "part" and x.get("slot") is not None}: lo[v] += short
    # A hand-picked part takes the place of its day's own easy practice parts when the day would pass 3 hours.
    linked = {pid for pid, P in PARTS.items() if P.get("after")} | {P["after"] for P in PARTS.values() if P.get("after")}
    for dn in DAY_ADD:
        ch = chunks[dn - 1 - FZ]
        while tot(ch) > CAP:
            own = [x for x in ch if x["kind"] == "part" and x["slot"] is not None and x["part"] not in linked]
            assert own, f"day {dn} is over {DAY_MAX_TOTAL} min with only fixed items"
            ch.remove(min(own, key=lambda x: (x["level"], x["expert"])))
    # Re-timing after the difficulty sort can leave a day a minute or three over; more than DAY_SLACK is a planning error.
    assert all(tot(ch) <= CAP + DAY_SLACK for ch in chunks), [(k + 1, tot(ch)) for k, ch in enumerate(chunks) if tot(ch) > CAP + DAY_SLACK]
    return lay_out(chunks)

def lay_out(chunks):
    """Puts the frozen days (and FIXED, when it is filled) in front of the planned ones and turns them all into days and blocks."""
    lvl = lambda ch: (lambda xs: sum(x["level"] * x["expert"] for x in xs) / sum(x["expert"] for x in xs))([x for x in ch if x["kind"] != "part"] or ch)
    front = []
    for k, (tid, pids) in enumerate(FROZEN + FIXED):
        T = TESTS[tid] if tid else dict(kind="test", level=0, expert=1); m = pace(k - FZ); tg = r5(T["expert"] * m)
        front.append([dict(kind=T["kind"], test=tid, level=T["level"], expert=T["expert"], mult=min(m, tg / T["expert"]), target=tg)] * bool(tid)
                     + [dict(kind="part", part=pid, level=PARTS[pid]["level"], expert=PARTS[pid]["expert"], mult=m,
                             target=max(5, int(round(PARTS[pid]["expert"] * m)))) for pid in pids])
    chunks = front + chunks
    N = NDAYS
    days = []
    for k, chunk in enumerate(chunks):
        blocks = []
        for x in chunk:
            if x["kind"] == "part":
                prac = next((B for B in blocks if B["kind"] == "practice"), None)
                if prac:
                    prac["parts"].append(x["part"]); prac["ptargets"][x["part"]] = x["target"]
                else:
                    blocks.append(dict(kind="practice", parts=[x["part"]], ptargets={x["part"]: x["target"]}))
            else:
                blocks.append(dict(kind=x["kind"], test=x["test"], target=x["target"], mult=x["mult"]))
        blocks.sort(key=lambda B: B["kind"] == "practice")   # tests first while you're fresh, then the practice parts
        for tid in [EXTRA_BLOCK[B["test"]] for B in blocks if B["kind"] == "test" and B["test"] in EXTRA_BLOCK]:
            tg = r5(TESTS[tid]["expert"] * mult(k / (N - 1)))      # last, so the day's other blocks keep their ids
            blocks.append(dict(kind=TESTS[tid]["kind"], test=tid, target=tg, mult=tg / TESTS[tid]["expert"], extra=True))
        date = (ID_EPOCH + dt.timedelta(days=k)).isoformat()   # internal id only, never shown
        for b, B in enumerate(blocks):
            if B["kind"] == "practice": B["target"] = sum(B["ptargets"].values())
            B["k"] = b + 1; B["id"] = block_id(B); B["file"] = f"s{b + 1}.html"
        days.append(dict(n=k + 1, date=date, slug=f"day-{k + 1:02d}", blocks=blocks, items=chunk, level=lvl(chunk),
                         mult=mult(k / (N - 1)), target=sum(B["target"] for B in blocks)))
    first = {}
    for D in days:
        for B in D["blocks"]:
            if B["kind"] not in ("practice", "retest"): first.setdefault(B["test"], D)
    ids = [B["id"] for D in days for B in D["blocks"]]
    assert len(ids) == len(set(ids)), "two blocks share an id"
    for D in days:
        for B in D["blocks"]:
            if B["kind"] == "retest":
                assert first[B["test"]]["n"] < D["n"], "a retest must come after its test"
                B["orig"] = first[B["test"]]["n"]; B["orig_href"] = f"../{first[B['test']]['slug']}/index.html"
    return days


# ---------------------------------------------------------------- levels re-rated from the answer-key models (2026-12-09)
# Each key document's feature list was read from Onshape (read-only). Score = features + sketches/2 + 3 per advanced
# feature (sweep, loft, helix, shell, draft, rib, surfaces) + 1 per pattern/mirror/plane/boolean + 1.5 per part
# + 0.4 per assembly instance, mapped onto the library tests' 2.0-6.8 band. Library tests blend 60% measured with
# 40% the earlier judgement (which also weighed how tricky the assembly's motion is); tournament tests blend 40/60,
# because their key documents also hold the provided parts. Not measured (Onshape rate limit, or no Onshape model):
# miniphone, hh26, rsoi, mit, pel_toggle, cu, uc (imported, no feature history), atx, mvso.
MEASURED = {
 # test: (new level, features, sketches, notable features)
 "pel_caution":  (2.1, 11, 8, "revolves and holes"),
 "pel_signpost": (2.1, 10, 7, "revolves and holes"),
 "pel_testtube": (3.0, 18, 14, "mostly extrudes"),
 "pel_caster":   (3.5, 22, 10, "a circular pattern and a mirror"),
 "pel_jack":     (3.9, 21, 13, "a circular pattern and holes"),
 "pel_lamp":     (3.9, 19, 12, "six revolves and a circular pattern"),
 "pel_ujoint":   (4.4, 22, 13, "holes and a mirror; the joint's mates are the hard part"),
 "pel_mic":      (4.5, 32, 20, "many extrudes and chamfers"),
 "pel_bitset":   (4.5, 33, 21, "five small bits, a circular pattern and many chamfers"),
 "pel_vblock":   (4.6, 21, 14, "two sweeps, a thread, a linear pattern"),
 "pel_monitor":  (4.8, 32, 10, "five reference planes, a shell, a pattern and a boolean"),
 "pel_glue":     (4.8, 28, 17, "booleans and a circular pattern"),
 "pel_piston":   (5.1, 25, 13, "five mirrors; a moving crank to position"),
 "pel_valve":    (5.4, 30, 18, "a bolt-circle pattern and five holes"),
 "pel_arbor":    (5.9, 35, 21, "surface features (offset, extend, split)"),
 "pel_extruder": (6.8, 39, 26, "a helix, a sweep and planes"),
 "hylas":        (2.1, 40, 28, "extrudes, a thread; the count includes the provided tripod parts"),
 "nv":           (3.9, 26, 17, "two lofts and three planes; includes the provided base and hat"),
 "carmel":       (5.2, 44, 28, "draft, shell, two sweeps and a loft across eight parts"),
 "gull":         (6.2, 39, 12, "five mirrors and eight fillets on organic parts"),
 "lasso":        (8.5, 57, 12, "four drafts, two shells, a rib, face blends and linear patterns"),
}
for _t, (_lv, _f, _s, _what) in MEASURED.items():
    if _t not in TESTS: continue
    _T = TESTS[_t]
    _T["why"] = _T["why"].replace(" The level is my estimate from the parts and drawings; it updates as you work.", "")
    _T["why"] += (f" Level {_lv:.1f} (was {_T['level']:.1f}) comes from the answer-key model: {_f} features and {_s} sketches, with {_what}.")
    _T["level"] = _lv
    if _T.get("lib"): _T["conf"] = 0.6


# Re-rated 2026-12-09 from the answer-key models' geometry (faces and surface types of every modeled part, read with
# Onshape's bodydetails), blended with the level above (85% where it came from feature counts, 50% where it was an
# estimate). Library (Practice Exam Library) tests then drop LIB_DISCOUNT levels: they're written for learning, with
# clean, fully dimensioned drawings and one idea per part, so they're easier than an invitational of the same size.
LIB_DISCOUNT = 0.7
RERATE = {  # test: (new level, geometry-only level)
 "haslett": (2.8, 3.1), "westottawa": (2.6, 2.5), "plymouth": (2.9, 2.7), "colthornet": (3.4, 3.3), "swhs": (3.9, 3.8),
 "hatch": (2.9, 3.0), "boom": (4.4, 4.7), "ggso": (5.3, 6.2), "greatoak": (5.1, 5.5), "rickards": (6.5, 8.0), "crank": (3.0, 3.3),
 "purdue26": (3.3, 2.8), "nv": (3.7, 2.9), "carmel": (5.3, 6.2), "uc": (4.2, 3.6), "gull": (5.8, 3.6), "lasso": (8.0, 5.3),
 "pel_bitset": (3.8, 4.2), "pel_caster": (2.7, 2.8), "pel_monitor": (3.9, 3.7), "pel_mic": (3.5, 2.6), "pel_lamp": (3.1, 3.3),
 "pel_jack": (3.0, 2.9), "pel_vblock": (3.7, 3.0), "pel_glue": (3.9, 3.6), "pel_arbor": (4.8, 3.2), "pel_ujoint": (3.4, 2.7),
 "pel_piston": (4.2, 3.7), "pel_toggle": (4.4, 4.3), "pel_valve": (4.3, 2.9), "pel_extruder": (5.6, 3.4),
}
for _t, (_lv, _g) in RERATE.items():
    if _t not in TESTS: continue
    _T = TESTS[_t]
    _T["why"] += (f" Re-rated to {_lv:.1f} (from {_T['level']:.1f}): its parts' geometry alone rates {_g:.1f}"
                  + (f", and library tests sit {LIB_DISCOUNT} below an invitational of the same size." if _T.get("lib") else "."))
    _T["level"] = _lv

# Re-rated again 2026-12-10. The levels above leaned on feature counts, and a library test's key keeps every part
# (provided ones too) in one SOURCE studio, so library tests with helper geometry came out far too hard (the 3D Printer
# Extruder sat at 5.6 with geometry like Colt and Hornet's 3.3). The geometry level is measured the same way for every
# test and counts only the parts you model, so it now leads, shifted for the kind of test: tournament drawings are
# denser and harder to read (+1.0), library drawings are clean with one idea per part (-0.5).
INV_OFF, LIB_OFF = 1.0, -0.5
for _t, (_lv, _g) in RERATE.items():
    if _t not in TESTS: continue
    _T = TESTS[_t]; _old = _T["level"]
    _new = 0.75 * (_g + LIB_OFF) + 0.25 * _old if _T.get("lib") else 0.5 * (_g + INV_OFF) + 0.5 * _old
    _T["level"] = round(_new, 1)
    _T["why"] += (f" Level now {_T['level']:.1f}: geometry {_g:.1f}, " + ("minus 0.5 for a clean library drawing set" if _T.get("lib")
                  else "plus 1.0 for tournament drawings") + ", blended with the earlier rating.")

# ---------------------------------------------------------------- solo expert times (2026-12-09)
# Every test is modeled by ONE person here. A test's expert time is what a strong modeler needs alone: 3 min to read
# the packet, the parts, then the assembly (2 min + 1 per part). Modeling time is (10 + 1.5 x level) x parts^0.6:
# test writers keep the total work near the 50-min limit, so tests with many parts have small ones (washers, pegs).
# Where the answer key's feature count was measured, it is averaged in (0.9 min per feature, 0.45 per sketch).
# Check: a strong pair (SOLO x faster than one person) then needs ~16 min for the easiest invitational, ~42 for
# Lasso and ~48 for MIT, inside the 50-min limit as a hard state-level test should be.
SOLO = 1.7   # a pair splitting the parts is about 1.7x faster than one person: the 50-min team limit is ~85 min solo
def solo_expert(tid, T):
    n = len(T["parts"]); rule = (10 + 1.5 * T["level"]) * n ** 0.6
    m = MEASURED.get(tid)
    model = (rule + 0.9 * (m[1] + m[2] / 2)) / 2 if m else rule
    return int(round(3 + model + ((2 + 1.0 * n) if T.get("asm") else 0)))
for _t, _T in TESTS.items():
    _T["expert"] = solo_expert(_t, _T)
    _T["solo_limit"] = int(5 * round(_T["limit"] * SOLO / 5))

# ---------------------------------------------------------------- helpers
def b64(obj):
    return base64.b64encode(json.dumps(obj).encode()).decode()

_docs = {}
def src(name):
    if name not in _docs:
        _docs[name] = fitz.open(os.path.join(SRC, name + ".pdf"))
    return _docs[name]

def make_pdf(path, pages):
    out = fitz.open()
    for name, i in pages:
        out.insert_pdf(src(name), from_page=i, to_page=i, rotate=ROT.get((name, i), -1))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path, garbage=3, deflate=True)
    return out.page_count

def day_href(D, up=""):
    return f"{up}days/{D['slug']}/index.html"

def hm(m):
    return (f"{m // 60} h" + (f" {m % 60:02d} min" if m % 60 else "")) if m >= 60 else f"{m} min"

# ---------------------------------------------------------------- volume keys
# The 2027 rules score each part by its VOLUME. Keys above are masses (what the answer models and keys report), so the
# build turns each into a volume with the density Onshape's material library gives that material (kg/m^3).
DENS = json.load(open(os.path.join(ROOT, "_build", "densities.json"), encoding="utf8"))
G_PER = {"g": 1.0, "kg": 1000.0, "lb": 453.59237, "oz": 28.349523125}
MM3_PER = {"mm³": 1.0, "in³": 16387.064}
_missing = set()

def vol_unit(T):
    return "mm³" if T["units"].startswith("milli") else "in³"

def vol_key(tid, T, p):
    """Volume key in the test's units, or None when the part's density isn't known."""
    fix = DENS["parts"].get(f"{tid}:{p['name']}")
    if fix is not None:
        return fix / MM3_PER[vol_unit(T)]
    if p["key"][1] in MM3_PER:                  # the official key is already a volume
        return p["key"][0] * MM3_PER[p["key"][1]] / MM3_PER[vol_unit(T)]
    rho = DENS["materials"].get(p["mat"])
    if rho is None:
        raise SystemExit(f"{tid}: {p['name']} is made of {p['mat']!r}, which has no density in _build/densities.json")
    m, u = p["key"]
    mm3 = m * G_PER[u] / (rho / 1e6)           # g / (g per mm^3)
    return mm3 / MM3_PER[vol_unit(T)]

def has_key_link(T):
    return any(l[2] == "key" for l in T["links"])

def items_for_test(tid):
    T = TESTS[tid]; items = []; model = has_key_link(T)
    lu = "mm" if T["units"].startswith("milli") else "in"
    for i, p in enumerate(T["parts"]):
        it = dict(id=f"p{i}", qid=f"t:{tid}:p{i}", label=p["name"], sub="Material: " + p["mat"])
        if p.get("note"): it["note"] = p["note"]   # a size the packet leaves out: shown while modeling
        v = vol_key(tid, T, p) if (p.get("key") or f"{tid}:{p['name']}" in DENS["parts"]) else None
        if v is not None:
            it.update(kind="vol", unit=vol_unit(T), key=b64(float(f"{v:.6g}")))
            if p.get("tol"): it["tol"] = p["tol"]
        else:
            it.update(kind="manual", record="vol", unit=vol_unit(T), model=model)
        items.append(it)
    A = T.get("asm")
    if not A:
        return items
    k = A.get("key")
    if k and k.get("com"):
        items.append(dict(id="ac", qid=f"t:{tid}:ac", label="Assembly · center of mass", sub=A.get("note") or "X, Y, Z from Mass properties in the assembly",
                          kind="com", unit=k["unit"], key=b64(list(k["com"])), tol=A.get("tol")))
    else:
        items.append(dict(id="ac", qid=f"t:{tid}:ac", label="Assembly · center of mass",
                          sub=("No COM key for this test. Record yours. " if (k and k.get("mass")) else "") + (A.get("note") or ""),
                          kind="manual", record="com", unit=lu, model=model and not (k and k.get("mass"))))
    return items

def part_sub(P):
    if P["src"] == "wd":
        return f"site difficulty {P['diff']}/10"
    return (f"{P['srcname']} · level {P['level']:.1f}" + (f" · {P['mat']}" if P.get("mat") and P["mat"] != "per drawing" else "")
            + (f" · {P['onshape']}" if P.get("onshape") else ""))

def items_for_practice(B):
    out = []
    for p in B["parts"]:
        it = dict(id=p, qid="p:" + p, label=PARTS[p]["label"], sub=f"Target {B['ptargets'][p]} min · " + part_sub(PARTS[p]))
        if PARTS[p]["src"] == "wd":
            m, u, tol = WD_CHECK[p]
            it.update(kind="mass", unit=u, key=b64(m), atol=tol, wdwe=True)
        else:
            it.update(kind="manual", record="mass", unit="g", video=PARTS[p].get("video"))
        out.append(it)
    return out

# ---------------------------------------------------------------- html shell
VER = str(int(dt.datetime.now().timestamp()))
KIND_LABEL = {"test": "Full test", "drill": "Parts drill", "practice": "Practice parts", "retest": "Retest"}
MARK = {"test": "lav", "drill": "amb", "practice": "mint", "retest": "amb"}
DAYS = []      # filled by build(); used by the sidebar
PHASES = [("Phase 1", "Foundations"), ("Phase 2", "Regional level"), ("Phase 3", "Invitational level")]
NAV = [("index.html", "Dashboard", "home"), ("calendar.html", "Calendar", "calendar"), ("practice.html", "Practice", "practice"),
       ("review.html", "Review Lab", "review"), ("academy.html", "CAD Academy", "academy"), ("tutor.html", "Claude Tutor", "tutor"),
       ("analytics.html", "Analytics", "analytics"), ("notebook.html", "Error log", "notebook"),
       ("resources.html", "Resources", "resources"), ("settings.html", "Settings", "settings"),
       ("account.html", "Account", "account")]

def phase_of(i, n):
    return min(2, i * 3 // n)

def kind_label(B):
    if B["kind"] == "retest":
        return KIND_LABEL["retest"]
    if B["kind"] != "practice" and TESTS[B["test"]].get("lib"):
        return "Library test"
    return KIND_LABEL[B["kind"]]

def short_title(D):
    tests = [("Retest: " if B["kind"] == "retest" else "") + TESTS[B["test"]]["name"].replace(" (parts drill)", "") for B in D["blocks"] if B["kind"] != "practice"]
    nparts = sum(len(B["parts"]) for B in D["blocks"] if B["kind"] == "practice")
    if tests:
        return " + ".join(tests) + (f" + {nparts} part{'s' if nparts > 1 else ''}" if nparts else "")
    return f"{nparts} practice parts"

def day_title(D):
    tests = [("Retest: " if B["kind"] == "retest" else "") + TESTS[B["test"]]["name"] for B in D["blocks"] if B["kind"] != "practice"]
    parts = [PARTS[p]["name"] for B in D["blocks"] if B["kind"] == "practice" for p in B["parts"]]
    if tests:
        return " + ".join(tests) + (f" + {len(parts)} practice part{'s' if len(parts) > 1 else ''}" if parts else "")
    return "Practice: " + (", ".join(parts) if len(parts) <= 3 else ", ".join(parts[:2]) + f" + {len(parts) - 2} more")

def block_title(B):
    if B["kind"] == "practice":
        return f"{len(B['parts'])} practice part{'s' if len(B['parts']) > 1 else ''}"
    return ("Retest: " if B["kind"] == "retest" else "") + TESTS[B["test"]]["name"]

def sidebar(up, cur, page):
    links = "".join(f'<a class="sn-link{" cur" if p == page else ""}" href="{up}{h}">{E(t)}{"<span class=sn-badge id=nav-due></span>" if p == "review" else ""}</a>'
                    for h, t, p in NAV)
    out, last = "", -1
    for i, D in enumerate(DAYS):
        ph = phase_of(i, len(DAYS))
        if ph != last:
            out += f'<div class="sn-phase"><span class="hand">{PHASES[ph][0]}</span> {PHASES[ph][1]}</div>'; last = ph
        ids = " ".join(B["id"] for B in D["blocks"])
        out += (f'<a class="sn-day{" cur" if D["slug"] == cur else ""}" href="{day_href(D, up)}" data-day-ids="{ids}" data-day="{D["n"]}">'
                f'<span class="sn-n">{D["n"]}</span><span class="sn-t"><b>Day {D["n"]}</b><small>{E(short_title(D))}</small></span>'
                f'<span class="sn-dot"></span></a>')
    return f"""<nav class="sidenav" id="sidenav" aria-label="Site">
  <div class="sn-links">{links}</div>
  <div class="sn-days"><div class="sn-head hand">Your calendar</div>{out}</div>
</nav>"""

def shell(title, body, depth, extra_head="", page="", cur=None):
    up = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<link rel="icon" href="{up}assets/favicon.svg?v={VER}" type="image/svg+xml">
<link rel="icon" href="{up}assets/favicon-32.png?v={VER}" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png?v={VER}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@300..900&family=Permanent+Marker&family=Caveat:wght@500;700&display=swap">
<link rel="stylesheet" href="{up}assets/style.css?v={VER}">
<script>try{{var t=localStorage.getItem('ecad-theme');if(t)document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}</script>
{extra_head}</head>
<body data-page="{page}">
<header class="topbar">
  <button class="icon-btn nav-btn" aria-label="Show or hide the menu" data-act="nav">&#9776;</button>
  <a class="brand" href="{up}index.html" aria-label="Engineering CAD home"><span class="mk lav"><span class="brand-full">Engineering CAD</span><span class="brand-short">ECAD</span></span></a>
  <div class="topbar-right">
    <a class="acct-pill" id="top-acct" href="{up}account.html" title="Your account"><span class="acct-av">+</span><span class="acct-name">Sign in</span></a>
    <a class="pill pill-ghost elo-pill" id="top-elo" href="{up}analytics.html" title="Overall rating">ELO —</a>
    <a class="pill pill-lav" id="top-today" href="{up}index.html">Today &rarr;</a>
    <button class="icon-btn" aria-label="Toggle dark mode" data-act="theme">&#9681;</button>
  </div>
</header>
<div class="app">
{sidebar(up, cur, page)}
<div class="content">
{body}
</div>
</div>
<div class="scrim" data-act="nav"></div>
<script>window.ECAD_UP = {json.dumps(up)};</script>
<script src="{up}data/days.js?v={VER}"></script>
<script src="{up}data/catalog.js?v={VER}"></script>
<script src="{up}assets/cloud-config.js?v={VER}"></script>
<script src="{up}assets/cloud.js?v={VER}"></script>
<script src="{up}assets/core.js?v={VER}"></script>
<script src="{up}assets/app.js?v={VER}"></script>
<script src="{up}assets/pages.js?v={VER}"></script>
</body>
</html>
"""

def lvl_chip(level):
    return f'<span class="chip"><span class="seg" style="--v:{min(10, level):.1f}"></span> level {level:.1f}</span>'

def links_html(T, up):
    rows = "".join(f'<li><a href="{E(u)}" target="_blank" rel="noopener">{E(l)}</a></li>' for l, u, _ in T["links"])
    if T["viewer"]["mode"] == "pdf":
        rows += f'<li><a href="{up}pdf/tests/{T["id"]}.pdf" target="_blank" data-online="{E(T["online"][0][1])}" data-online-title="{E(T["online"][0][0])}">Drawings packet (PDF)</a></li>'
        rows += "".join(f'<li class="online-src"><a href="{E(u)}" target="_blank" rel="noopener">Drawings: {E(l)}</a> <span class="muted small">{E(n)}</span></li>' for l, u, n in T["online"])
    elif T.get("pack"):
        o = T["online"][0]
        rows = f'<li><a href="{up}pdf/tests/{T["id"]}.pdf" target="_blank" data-online="{E(o[1])}" data-online-title="{E(o[0])}">Drawings packet (PDF)</a></li>' + rows
    return f'<ul class="links">{rows}</ul>' if rows else '<p class="muted">Everything you need is in the drawings packet.</p>'


def res_cards(T, up, block_id):
    """The three things every test needs, as big featured cards: drawings, the document to start from, the answer key."""
    roles = {}
    for l, u, r in T["links"]:
        roles.setdefault(r, (l, u))
    V = T["viewer"]
    keyed = any(p.get("key") for p in T["parts"]) or bool(T.get("asm") and T["asm"].get("key"))
    def card(cls, icon, title, href, desc, extra=""):
        if href:
            return (f'<a class="res-card {cls}" href="{E(href)}" target="_blank" rel="noopener"{extra}>'
                    f'<span class="rc-ico" aria-hidden="true">{icon}</span><span class="rc-txt"><b>{title} ↗</b><span>{desc}</span></span></a>')
        return (f'<div class="res-card {cls} off"><span class="rc-ico" aria-hidden="true">{icon}</span>'
                f'<span class="rc-txt"><b>{title}</b><span>{desc}</span></span></div>')
    # Drawings
    if V["mode"] == "pdf":
        o = T["online"][0]
        d = card("rc-draw", "📐", "Drawings", f"{up}pdf/tests/{T['id']}.pdf", f"PDF packet · {len(V['pages'])} pages. Also shown on the timed session page.",
                 f' data-online="{E(o[1])}" data-online-title="{E(o[0])}" data-online-note="{E(o[2])}"')
    elif T.get("pack"):
        o = T["online"][0]
        d = card("rc-draw", "📐", "Drawings", f"{up}pdf/tests/{T['id']}.pdf", "PDF packet: the assembly and every part. Also shown on the timed session page.",
                 f' data-online="{E(o[1])}" data-online-title="{E(o[0])}" data-online-note="{E(o[2])}"')
    elif "drawings" in roles:
        d = card("rc-draw", "📐", "Drawings", roles["drawings"][1], E(roles["drawings"][0]))
    elif "test" in roles:
        d = card("rc-draw", "📐", "Drawings", roles["test"][1], "Drawing tabs inside the test document in Onshape.")
    else:
        d = card("rc-draw", "📐", "Drawings", None, "See the session page.")
    # Starting document
    if T.get("given_from_key"):
        s = card("rc-start", "🧩", "Given parts", roles["start"][1], "Model your own parts in a new document first. Then open this one and <b>Make a copy</b> for the assembly (setup steps 2–3). It also holds the answers, so only use the parts listed there.")
    elif "start" in roles:
        s = card("rc-start", "🧩", "Starting document", roles["start"][1], "Open it, <b>Make a copy</b>, and model in your copy. " + E(roles["start"][0]) + ".")
    elif "test" in roles:
        s = card("rc-start", "🧩", "Starting document", roles["test"][1], "The test document is also where you submit: <b>Make a copy</b> and model in it.")
    elif T.get("start_from_key") and "key" in roles:
        s = card("rc-start", "🧩", "Starting document", roles["key"][1], "The provided parts are only in the answer-key document: <b>Make a copy</b>, then delete the answer features first (setup steps 1–2).")
    else:
        s = card("rc-start", "🧩", "Starting document", None, ("None needed: create a new Onshape document in the units shown on the drawings." if T["units"] == "see drawings" else f"None needed: create a new Onshape document in <b>{E(T['units'])}</b>."))
    # Answer key (opening it before a ranked block is finished makes that attempt unrated: app.js)
    gate = f' data-key-block="{block_id}"' if block_id else ""
    if "key" in roles:
        k = card("rc-key", "🔑", "Answer key", roles["key"][1],
                 ("The checker on the session page has the numbers. " if keyed else "") + "Full answer model in Onshape: open it <b>after</b> you finish.", gate)
    elif keyed:
        k = card("rc-key", "🔑", "Answer key", None, "Built into the answer checker on the session page."
                 + (" No official key is public: these answers were calculated from the drawings." if T.get("calc") else ""))
    else:
        k = card("rc-key", "🔑", "Answer key", None, "None published. Self-check against the drawing.")
    return f'<div class="res-cards">{d}{s}{k}</div>'

# ---------------------------------------------------------------- pages
def block_html(D, B, up):
    head = (f'<div class="block-head"><span class="hand">Block {B["k"]}</span><span class="mk {MARK[B["kind"]]}">{kind_label(B)}</span>'
            f'<span class="muted small">target <span data-tmin="{B["target"]}">{hm(B["target"])}</span></span></div>')
    pill = f'<span class="status-pill" data-status="{B["id"]}"></span>'
    if B["kind"] == "practice":
        rows = "".join(f'<li class="part-row"><div><b>{E(PARTS[p]["label"])}</b><div class="muted small">{E(part_sub(PARTS[p]))} · target <span data-tmin="{B["ptargets"][p]}">{B["ptargets"][p]} min</span></div></div>'
                       f'<div class="part-btns"><a class="pill pill-lav sm" href="{E(purl(p, up))}"{online_attrs(p)} target="_blank" rel="noopener">📐 Drawing ↗</a>'
                       + (f'<a class="pill pill-ghost sm" href="{E(PARTS[p]["video"])}" target="_blank" rel="noopener" data-key-block="{B["id"]}">🔑 Solution video ↗</a>' if PARTS[p].get("video") else "")
                       + '</div></li>' for p in B["parts"])
        srcs = {PARTS[p]["src"] for p in B["parts"]}
        notes = []
        if "wd" in srcs:
            notes.append("<b>Weekday Weekend</b> parts are checked right here: press the page's <i>Start Timer</i> to reveal the drawing, model the part (material density <b>1020 kg/m³</b>; the session has a volume → mass converter), then type your mass here and press <i>Check</i>.")
        if "mm" in srcs or "os" in srcs:
            notes.append("<b>Model Mania</b> and the <b>Onshape challenge</b> have no checker. Model from the drawing, assign the material from the title block, then compare your mass with the solution video (it reads the answer near the end) and press <i>Matches the video</i>.")
        return f"""<section class="card block">{head}
  <h2>Single practice parts</h2>
  <ul class="parts part-list">{rows}</ul>
  <p class="muted small">{' '.join(notes)} When a part is marked, the next one opens.</p>
  <div class="row-btns"><a class="pill pill-lav" href="{B['file']}">Open timed session &rarr;</a> {pill}</div>
</section>"""
    T = TESTS[B["test"]]
    plist = "".join(f'<li><b>{E(p["name"])}</b> <span class="muted">· {E(p["mat"])}{" · keyed" if p.get("key") else ""}</span></li>' for p in T["parts"])
    if T.get("asm"):
        plist += f'<li><b>Assembly</b> <span class="muted">· {E(T["asm"].get("note") or "mate everything, then read the center of mass")}</span></li>'
    noasm = f'<p class="note"><b>No assembly in this one.</b> {E(T["noasm"])}</p>' if T.get("noasm") else ""
    setup = "".join(f"<li>{s}</li>" for s in T["setup"])
    if T.get("fallback"):
        setup += "<li>Backup if the document won't open: " + ", ".join(
            f'<a href="{PARTS[p]["url"]}" target="_blank" rel="noopener">Part {p} · {E(PARTS[p]["name"])}</a>' for p in T["fallback"]) + " on Weekday Weekend. Log them in the session with 'Done'.</li>"
    skills = "".join(f"<li>{E(s)}</li>" for s in T["skills"])
    tips = "".join(f"<li>{s}</li>" for s in T["tips"])
    rnote = ""
    if B["kind"] == "retest":
        rnote = (f'<p class="note"><b>Retest.</b> You first did this test on <a href="{B["orig_href"]}">Day {B["orig"]}</a>. Start from a <b>fresh copy</b> '
                 "(not your old one) and press <b>🏁 Tournament run</b> on the timer page: same drawings, a tighter clock. Compare the score sheet "
                 "with your first try. It doesn't change your ELO, since you've seen these drawings.</p>")
    return f"""<section class="card block">{head}
  <h2>{'Retest: ' if B['kind'] == 'retest' else ''}{E(T['name'])}</h2>
  <p class="muted">{E(T['event'])} · units <b>{E(T['units'])}</b> · tournament limit {T['limit']} min for two (≈ {T['solo_limit']} solo) · level {T['level']:.1f}{' (estimate)' if T.get('conf', 1) < 0.5 else ''}</p>
  {rnote}
  {res_cards(T, up, B['id'])}
  {noasm}
  <div class="two">
    <div><h3>Setup checklist <span class="muted small">(not timed)</span></h3><ol class="steps">{setup}</ol></div>
    <div><h3>What you'll model</h3><ul class="parts">{plist}</ul></div>
  </div>
  <div class="row-btns"><a class="pill pill-lav" href="{B['file']}">Open timed session &rarr;</a> {pill}</div>
  <details class="more"><summary>Skills, tips, why it's here, all links</summary>
    <div class="two"><div><h3>Skills</h3><ul class="tri">{skills}</ul></div><div><h3>Tips</h3><ul class="tri">{tips}</ul></div></div>
    <h3>Why it's at level {T['level']:.1f}</h3><p>{E(T['why'])}</p>
    <p class="muted small">{f"Target = {T['expert']} min (a strong modeler working alone: reading, {len(T['parts'])} part{'s' if len(T['parts']) > 1 else ''}{', the assembly' if T.get('asm') else ''}) × {B['mult']:.2f} (today's novice allowance), then adjusted to your own pace once you have enough finished blocks. The real event gives a team of two {T['limit']} min, about {T['solo_limit']} min for one person."}</p>
    <h3>Links</h3>{links_html(T, up)}
  </details>
</section>"""

def write_day(D, prev_d, next_d):
    up = "../../"
    nav = '<nav class="daynav">'
    nav += (f'<a href="../{prev_d["slug"]}/index.html">&larr; Day {prev_d["n"]}</a>' if prev_d else '<span></span>')
    nav += (f'<a href="../{next_d["slug"]}/index.html">Day {next_d["n"]} &rarr;</a>' if next_d else '<span></span>')
    nav += '</nav>'
    total = D["target"] + REVIEW
    steps = "".join(f'<li><b>Block {B["k"]} · {E(block_title(B))}</b> <span class="muted">· {kind_label(B).lower()} · <span data-tmin="{B["target"]}">{hm(B["target"])}</span></span></li>' for B in D["blocks"])
    steps += f'<li><b>Review</b> <span class="muted">· {REVIEW} min</span>: open the <a href="{up}review.html">Review Lab</a> and model one similar part for anything due, compare with the answer models, and write down the one habit that cost the most time.</li>'
    blocks = "".join(block_html(D, B, up) for B in D["blocks"])
    body = f"""<main class="page">
<header class="day-hero">
  <div class="hand kicker">Day {D['n']} of {NDAYS}</div>
  <h1>{E(day_title(D))}</h1>
  <div class="chips">{lvl_chip(D['level'])}<span class="chip">about <span data-tmin="{D['target']}" data-tplus="{REVIEW}">{hm(total)}</span></span><span class="chip" data-pace-chip hidden></span><span class="chip">{len(D['blocks'])} timed block{'s' if len(D['blocks']) > 1 else ''}</span><span class="chip">pace {D['mult']:.1f}× expert</span><span class="chip">ranked</span></div>
</header>
<section class="card plan">
  <h2>Today's plan</h2>
  <ol class="steps">{steps}</ol>
  <p class="muted small">Calendar blocks are <b>ranked</b>: your first finished attempt at each part changes your ELO. Going over a target only costs a little; finishing every part is what counts. Each block has its own clock, so take a break between them.</p>
</section>
{blocks}
{nav}
</main>"""
    path = os.path.join(ROOT, "days", D["slug"], "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf8").write(shell(f"Day {D['n']} · {day_title(D)}", body, 2, page="day", cur=D["slug"]))

def write_session(D, B):
    up = "../../"
    if B["kind"] == "practice":
        viewer = dict(mode="wdwe", parts=[dict(id=p, name=PARTS[p]["name"], url=purl(p, up), frame=PARTS[p]["frame"], video=PARTS[p].get("video"), online=PARTS[p].get("online"))
                                          for p in B["parts"]])
        items = items_for_practice(B)
        srcs = sorted({PARTS[p]["srcname"] for p in B["parts"]})
        heading, sub, units, limit = "Practice: " + ", ".join(PARTS[p]["name"] for p in B["parts"]), " + ".join(srcs), "per drawing", None
        links = [(PARTS[p]["label"], purl(p, up)) for p in B["parts"]] + [(f"Solution video · {PARTS[p]['name']}", PARTS[p]["video"]) for p in B["parts"] if PARTS[p].get("video")]
    else:
        T = TESTS[B["test"]]
        V = T["viewer"]
        if V["mode"] == "pdf":
            viewer = dict(mode="pdf", src=f"{up}pdf/tests/{T['id']}.pdf#view=FitH&navpanes=0")
        elif V["mode"] == "embed":
            viewer = dict(mode="embed", src=V["src"])
        else:
            viewer = dict(mode="links")
        items = items_for_test(B["test"])
        heading, sub, units, limit = ("Retest: " if B["kind"] == "retest" else "") + T["name"], T["event"], T["units"], T["solo_limit"]
        links = [(l, u) for l, u, _ in T["links"]]
        if V["mode"] == "pdf" or T.get("pack"):
            links.insert(0, ("Open the PDF in a new tab", f"{up}pdf/tests/{T['id']}.pdf"))
    cfg = dict(id=B["id"], title=heading, target=B["target"], limit=limit, team=(T["limit"] if B["kind"] != "practice" else None), items=items, viewer=viewer, kind=B["kind"], day=D["n"])
    def online(u):      # a hosted copy without the packet sends this link to the public source instead (core.js)
        if "pdf/tests/" not in u: return ""
        if B["kind"] == "practice": return online_attrs(next(p for p in B["parts"] if purl(p, up) == u))
        o = TESTS[B["test"]]["online"][0]
        return f' data-online="{E(o[1])}" data-online-title="{E(o[0])}"'
    link_html = "".join(f'<a href="{E(u)}" target="_blank" rel="noopener"{online(u)}>{E(l)}</a>' for l, u in links)
    if viewer["mode"] == "links":
        T = TESTS[B["test"]]
        big = "".join(f'<a class="pill {"pill-ghost" if role != "test" and role != "start" else "pill-lav"}" href="{E(u)}" target="_blank" rel="noopener">{E(l)} ↗</a>'
                      for l, u, role in T["links"])
        each = "".join(f'<a class="pill pill-ghost sm" href="{E(u)}" target="_blank" rel="noopener">{E(n)} ↗</a>' for n, u in drawing_links(B["test"]))
        each = f'<p class="muted small">Or open one drawing at a time:</p><div class="lp-row">{each}</div>' if each else ""
        # The packet shows here when this copy has it; app.js swaps in the links when it doesn't.
        frame = f"""<iframe id="pdf" class="pdf" title="Test drawings" data-src="{up}pdf/tests/{T['id']}.pdf#view=FitH&navpanes=0"></iframe>
<div class="linkpanel" id="missingpane" hidden><div class="lp-box"><div class="hand kicker">Onshape test</div>
<h2>{E(T['name'])} drawings</h2><p class="muted">The drawings are tabs inside the Onshape document. Open it in a new browser tab (copy it first, see the day's setup checklist) and keep this page open for the clock and the answer checker.</p>
<div class="lp-btns">{big}</div>{each}</div></div>"""
    elif viewer["mode"] == "wdwe":
        tabs = "".join(f'<button class="ptab" data-part="{p["id"]}" data-url="{E(p["url"])}" data-frame="{1 if p["frame"] else 0}" data-video="{E(p.get("video") or "")}"{online_attrs(p["id"])}>{E(PARTS[p["id"]]["label"].split(" · ")[0].replace("Model Mania ", "MM "))} · {E(p["name"])}</button>'
                       for p in viewer["parts"])
        frame = (f'<div class="ptabs" id="ptabs">{tabs}</div><iframe id="pdf" class="with-tabs" title="Practice part"></iframe>'
                 '<div class="linkpanel with-tabs" id="linkpane" hidden><div class="lp-box"><div class="hand kicker">Drawing</div><h2 id="lp-title"></h2>'
                 '<p class="muted">This drawing opens in its own tab (it downloads as a PDF or lives in Onshape). Keep this page open for the clock.</p><div class="lp-btns" id="lp-btns"></div></div></div>')
    else:
        frame = f'<iframe id="pdf" class="{viewer["mode"]}" title="Test drawings" data-src="{viewer["src"]}"></iframe>'
        if viewer["mode"] == "pdf":
            T = TESTS[B["test"]]
            need = sorted({n for n, _ in T["viewer"]["pages"]})
            # Only the starting document here: an answer-key link next to the drawings would make it too easy to open early.
            extra = "".join(f'<a class="pill pill-ghost" href="{E(u)}" target="_blank" rel="noopener">{E(l)} ↗</a>' for l, u, r in T["links"] if r == "start")
            srcs = "".join(f'<li><a class="pill pill-lav sm" href="{E(u)}" target="_blank" rel="noopener">{E(l)} ↗</a> <span class="muted small">{E(n)}</span></li>' for l, u, n in T["online"])
            frame += f"""<div class="linkpanel" id="missingpane" hidden><div class="lp-box"><div class="hand kicker">Drawings not included</div>
<h2>Get this test's drawings</h2><p class="muted">Tournament drawing packets belong to the tournaments that wrote them, so they aren't public here.
The <b>{E(T['event'])}</b> drawings are here:</p><ul class="plain src-list">{srcs}</ul>
<div class="lp-btns">{extra}</div>
<p class="muted small">Running your own copy of this project? Save it in <code>_build/src/</code> as {', '.join(f'<code>{n}.pdf</code>' for n in need)} and rebuild with <code>python _build/build.py</code> to have it built in.</p></div></div>"""
    conv = ""
    if B["kind"] == "practice" and any(PARTS[p]["src"] == "wd" for p in B["parts"]):
        conv = """<div class="card conv"><h2>Volume → mass <span class="muted small">1020 kg/m³</span></h2>
<p class="muted small">No custom material yet? Read the <b>volume</b> from Mass properties and convert it here.</p>
<div class="item-row"><input id="conv-v" inputmode="decimal" placeholder="volume"><select id="conv-u"><option>mm³</option><option>cm³</option><option>in³</option></select>
<span id="conv-out" class="conv-out">= — g · — lb</span></div></div>"""
    nxt = next((x for x in D["blocks"] if x["k"] == B["k"] + 1), None)
    nxt_html = f'<a class="pill pill-ghost" href="{nxt["file"]}">Next: Block {nxt["k"]} · {E(block_title(nxt))} &rarr;</a>' if nxt else '<a class="pill pill-ghost" href="index.html">Back to the day &rarr;</a>'
    body = f"""<main class="session">
<div class="session-head">
  <div><div class="crumbs"><a href="index.html">Day {D['n']}</a> / Block {B['k']} of {len(D['blocks'])} · <span class="mk lav sm">ranked</span></div>
  <h1>{E(heading)}</h1><div class="muted small">Day {D['n']} · {E(sub)} · units: <b>{E(units)}</b></div></div>
  <div class="head-btns"><button class="pill pill-ghost" data-act="tutor">Ask Claude</button>{nxt_html}</div>
</div>
<div class="session-grid">
  <section class="viewer">
    <div class="pdfwrap">
      {frame}
      <div class="veil" id="veil">
        <div class="veil-box">
          <div class="hand kicker">Ready?</div>
          <p>The drawings stay hidden until the clock starts, like at a tournament.</p>
          <button class="pill pill-lav pill-big" data-act="start">Start modeling</button>
          {f'<button class="pill pill-ghost pill-big tourn-btn" data-act="start-tourn">🏁 Tournament run · {limit} min solo</button><p class="tiny muted">A countdown you can\'t pause: the {T['limit'] if B['kind'] != 'practice' else ''}-min team limit, scaled for one person. Answers are scored when you turn in, not as you go.</p>' if limit and B['kind'] != 'practice' else ''}
          <button class="linkbtn" data-act="peek">Peek without starting the clock</button>
        </div>
      </div>
    </div>
    <div class="viewer-foot">{link_html}</div>
  </section>
  <aside class="panel">
    {res_cards(TESTS[B['test']], up, B['id']) if B['kind'] != 'practice' else ''}
    <div class="timer card">
      <div class="timer-label" id="timer-label">Modeling time</div>
      <div class="clock" id="clock">0:00:00</div>
      <div class="pace" id="pace">Target: {B['target']} min</div>
      <div class="bar"><span id="bar"></span></div>
      <div class="timer-btns">
        <button class="pill pill-lav" id="btn-start" data-act="start">Start modeling</button>
        <button class="pill pill-ghost" id="btn-pause" data-act="pause" hidden>Pause</button>
        <button class="pill pill-ghost" id="btn-submit" data-act="submit" hidden>Finish as is</button>
        <button class="pill pill-ghost" id="btn-reset" data-act="reset" hidden>Reset</button>
        {'<button class="pill pill-ghost" id="btn-tourn" data-act="start-tourn" hidden>🏁 Tournament run</button>' if limit and B['kind'] != 'practice' else ''}
      </div>
      <div class="timer-msg" id="timer-msg" role="status"></div>
    </div>
    <div class="card tsheet" id="tsheet" hidden></div>
    <div class="card guides" id="guides" hidden></div>
    <div class="card answers">
      <div class="answers-head"><h2>Check your answers</h2>
        <label class="tol">Tolerance <select id="tol">
          <option value="0.0025">±0.25% (tournament-tight)</option>
          <option value="0.005">±0.5%</option>
          <option value="0.01" selected>±1% (default)</option>
          <option value="0.02">±2% (learning)</option>
        </select></label></div>
      <p class="muted small" id="answers-help"></p>
      <div id="items"></div>
    </div>
    {conv}
    <div class="card history"><h2>Attempts</h2><div id="attempts" class="muted small">None yet.</div></div>
  </aside>
</div>
</main>
<script>window.SESSION = {json.dumps(cfg)};</script>"""
    open(os.path.join(ROOT, "days", D["slug"], B["file"]), "w", encoding="utf8").write(
        shell(f"Day {D['n']} · {heading} · timer", body, 2, page="session", cur=D["slug"]))

def write_calendar(days):
    n = len(days)
    descs = ["Gentle full tests, the first library tests and difficulty 3–4 practice parts with generous targets. Build the habits: read the title block, assign the material, check the volume after every part.",
             "Tryouts, scrimmages and smaller invitationals: two to five parts, with some parts given. Good practice for regionals. Targets fall toward about 2× a strong modeler's time.",
             "Bigger invitational tests with more parts and denser drawings, and the hardest Weekday Weekend and Model Mania parts. Targets end near tournament pace. The state-level tests are in Practice for when you want them."]
    phases, last = "", -1
    for i, D in enumerate(days):
        ph = phase_of(i, n)
        if ph != last:
            if last >= 0: phases += "</div></section>"
            phases += f'<section class="phase"><div class="hand kicker">{PHASES[ph][0]}</div><h3>{PHASES[ph][1]}</h3><p class="muted">{descs[ph]}</p><div class="dayrows">'
            last = ph
        tags = "".join(f'<span class="mk {MARK[B["kind"]]} sm">{E(block_title(B))}</span>' for B in D["blocks"])
        ids = " ".join(B["id"] for B in D["blocks"])
        phases += f"""<a class="dayrow" href="{day_href(D)}" data-day="{D['n']}">
  <div class="dr-date"><b>Day {D['n']}</b><span>of {n}</span></div>
  <div class="dr-main"><div class="dr-title">{E(day_title(D))}</div><div class="dr-sub">{tags}</div></div>
  <div class="dr-lvl"><span class="seg" style="--v:{min(10, D['level']):.1f}"></span><span>{D['level']:.1f}</span></div>
  <div class="dr-tgt" data-tmin="{D['target']}" data-tplus="{REVIEW}">{hm(D['target'] + REVIEW)}</div>
  <div class="dr-status"><span class="status-pill" data-day-ids="{ids}"></span></div>
</a>"""
    phases += "</div></section>"

    ranking = ""
    where = {B["test"]: (D, B) for D in reversed(days) for B in D["blocks"] if B["kind"] not in ("practice", "retest")}
    for tid, T in sorted(TESTS.items(), key=lambda kv: kv[1]["level"]):
        D, B = where.get(tid, (None, None))
        when = (f"""<a href="{day_href(D)}">Day {D['n']}</a><div class="muted small"><span data-tmin="{B['target']}">{B['target']} min</span></div>""" if D
                else '<a href="practice.html">Extra practice</a><div class="muted small">not on the calendar</div>')
        keyed = any(p.get("key") for p in T["parts"])
        check = ('<span class="mk mint sm">numeric key</span>' if keyed else '<span class="mk amb sm">answer model</span>' if has_key_link(T) else '<span class="muted">self-check</span>')
        ranking += f"""<tr><td><b>{E(T['name'])}</b><div class="muted small">{E(T['event'])}</div></td>
<td>{'Library test' if T.get('lib') else KIND_LABEL[T['kind']]}</td>
<td><span class="seg" style="--v:{T['level']:.1f}"></span> <span class="small">{T['level']:.1f}{'*' if T.get('conf', 1) < 0.5 else ''}</span></td>
<td>{when}</td>
<td>{check}</td><td class="small">{E(T['why'])}</td></tr>"""
    tmin = min(D["target"] for D in days) + REVIEW; tmax = max(D["target"] for D in days) + REVIEW
    n_full = sum(1 for D in days if any(B["kind"] != "practice" for B in D["blocks"]))
    tail = 0
    for D in reversed(days):
        if not any(B["kind"] != "practice" for B in D["blocks"]): break
        tail += 1
    body = f"""<main class="page">
<section class="page-hero">
  <div class="hand kicker">Your study calendar</div>
  <h1>{n} days to a strong <span class="mk mint">invitational</span></h1>
  <p class="lede">Day 1 to Day {n}: start whenever you like and go one day at a time. Every day is {hm(tmin)} to {hm(tmax)} and a little harder than the one before. {n_full} days have a full test, {f"including each of the last {tail} days, " if tail > 5 else ""}and the rest of the time is single parts from Weekday Weekend, Model Mania and Onshape's speed challenge.</p>
</section>
<section id="schedule">
  <div class="legend small muted"><span class="mk lav sm">Full test</span> tournament or library test incl. assembly{' <span class="mk amb sm">Parts drill</span> provided parts unavailable, so parts only' if any(B["kind"] == "drill" for D in days for B in D["blocks"]) else ''} <span class="mk mint sm">Practice parts</span> single parts</div>
  {phases}
</section>
<section class="card" id="ranking">
  <h2>Every test by difficulty</h2>
  <div class="table-wrap"><table class="rank">
    <thead><tr><th>Test</th><th>Type</th><th>Level</th><th>When</th><th>Answer check</th><th>Why</th></tr></thead>
    <tbody>{ranking}</tbody>
  </table></div>
  <p class="muted small"><b>numeric key:</b> the site checks your numbers. <b>answer model:</b> open the Onshape key, read Mass properties, and compare. <b>self-check:</b> no key exists. <b>*</b> an estimate: no answer model could be measured yet. Other levels come from the answer-key models (see each test's "why").</p>
</section>
</main>"""
    open(os.path.join(ROOT, "calendar.html"), "w", encoding="utf8").write(shell("Calendar · Engineering CAD", body, 0, page="calendar"))

def write_dashboard(days):
    body = f"""<main class="page dash">
<section class="dash-hero">
  <div>
    <div class="hand kicker">Science Olympiad · Engineering CAD · Division C</div>
    <h1>From <span class="mk lav">novice</span> to <span class="mk mint">state champion</span></h1>
    <div class="cta"><a class="pill pill-light pill-big" id="today-btn" href="{day_href(days[0])}">Go to day 1 &rarr;</a>
      <a class="pill pill-ghost pill-big" href="practice.html">Start practice</a></div>
  </div>
  <div class="elo-card card" id="elo-card"></div>
</section>
<div id="banner"></div>
<section class="cat-grid" id="cat-grid"></section>
<section class="stats wide" id="dash-stats"></section>
<div class="two">
  <section class="card"><h2>Today's priorities</h2><div id="priorities"></div></section>
  <section class="card"><h2>Quick actions</h2>
    <div class="qa">
      <a class="qa-btn" href="practice.html"><b>Start practice</b><span>Pick questions, any mode</span></a>
      <button class="qa-btn" data-act="quick-ranked"><b>Start ranked session</b><span>5 timed questions near your rating</span></button>
      <a class="qa-btn" href="tutor.html"><b>Open Claude tutor</b><span>Ask about any part or concept</span></a>
      <a class="qa-btn" id="qa-resume" href="practice.html"><b>Resume session</b><span id="qa-resume-sub">Nothing in progress</span></a>
      <a class="qa-btn" href="calendar.html"><b>View calendar</b><span>{len(days)} days, Day 1 → Day {len(days)}</span></a>
      <a class="qa-btn" href="practice.html#library"><b>Browse library</b><span id="qa-lib">all questions</span></a>
    </div>
    <h3>Recent rating changes</h3><div id="recent" class="muted small">No ranked work yet.</div>
  </section>
</div>
<p class="muted small center"><button class="linkbtn" data-act="export">Export progress</button> · <button class="linkbtn" data-act="import">Import progress</button> · Everything is saved in this browser only.</p>
</main>"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf8").write(shell("Engineering CAD", body, 0, page="home"))

def simple_page(fname, title, page, kicker, h1, lede, inner):
    body = f"""<main class="page">
<section class="page-hero"><div class="hand kicker">{kicker}</div><h1>{h1}</h1>{f'<p class="lede">{lede}</p>' if lede else ''}</section>
{inner}
</main>"""
    open(os.path.join(ROOT, fname), "w", encoding="utf8").write(shell(title, body, 0, page=page))

def write_pages():
    simple_page("practice.html", "Practice · Engineering CAD", "practice", "Practice system", 'Practice <span class="mk lav">anything</span>',
                "One part of a test, a whole test, a source, a topic, a difficulty range, your weak spots, or random picks. Ranked sessions change your ELO; practice sessions don't.",
                '<section class="card" id="builder"></section><section class="card" id="library"><h2>Question library</h2><div id="lib"></div></section>')
    run_body = """<main class="session run">
<div class="session-head"><div><div class="crumbs"><a href="practice.html">Practice</a> / <span id="run-mode"></span></div><h1 id="run-title">Session</h1>
<div class="muted small" id="run-sub"></div></div><div class="head-btns"><button class="pill pill-ghost" data-act="tutor">Ask Claude</button><button class="pill pill-ghost" data-run="save">Save &amp; exit</button></div></div>
<div class="session-grid">
  <section class="viewer"><div class="pdfwrap" id="run-view"></div><div class="viewer-foot" id="run-links"></div></section>
  <aside class="panel">
    <div class="timer card"><div class="timer-label" id="run-clock-label">Session time</div><div class="clock" id="clock">0:00:00</div>
      <div class="pace" id="pace"></div><div class="bar"><span id="bar"></span></div>
      <div class="timer-btns"><button class="pill pill-lav" data-run="start" id="run-start">Start</button><button class="pill pill-ghost" data-run="pause" id="run-pause" hidden>Pause</button>
      <button class="pill pill-ghost" data-run="finish" id="run-finish" hidden>Finish session</button></div>
      <div class="timer-msg" id="timer-msg"></div></div>
    <div class="card"><div class="qnav" id="qnav"></div><div id="run-q"></div>
      <div class="run-btns"><button class="pill pill-ghost" data-run="prev">&larr; Previous</button><button class="pill pill-ghost" data-run="flag" id="run-flag">⚑ Mark for review</button>
      <button class="pill pill-ghost" data-run="skip">Skip &rarr;</button></div></div>
    <div class="card" id="run-results" hidden></div>
    <div class="card guides" id="guides" hidden></div>
  </aside>
</div></main>"""
    open(os.path.join(ROOT, "run.html"), "w", encoding="utf8").write(shell("Session · Engineering CAD", run_body, 0, page="run"))
    simple_page("review.html", "Review Lab · Engineering CAD", "review", "Review Lab", 'Fix it, then <span class="mk mint">remember it</span>',
                "Anything you missed, skipped, needed help with, or finished slowly comes back here, as a different part built the same way. Two new parts right, about a week apart, and it counts as understood. Miss one and it starts again tomorrow.",
                '<div id="review"></div>')
    simple_page("notebook.html", "Error log · Engineering CAD", "notebook", "Error log", 'Your <span class="mk amb">error log</span>',
                "Every wrong answer is logged with what you entered, the right answer and why it was off. Look for the mistake type that keeps coming back.",
                '<div id="notebook"></div>')
    simple_page("analytics.html", "Analytics · Engineering CAD", "analytics", "Analytics", 'How you\'re <span class="mk lav">really</span> doing',
                "", '<div id="analytics"></div>')
    tday = {B["test"]: D for D in reversed(DAYS) for B in D["blocks"] if B["kind"] not in ("practice", "retest")}
    def used_in(lid):
        tids = [t for t in LESSON_TESTS.get(lid, []) if t in tday]
        if not tids: return ""
        tids.sort(key=lambda t: tday[t]["n"])
        links = ", ".join(f'<a href="{day_href(tday[t])}">{E(TESTS[t]["name"])}</a> <span class="muted">(Day {tday[t]["n"]})</span>' for t in tids)
        return f'<h3>Where it shows up</h3><p class="small">{links}</p>'
    acad = ""
    for C in ACADEMY:
        les = ""
        for L in C["lessons"]:
            steps = "".join(f"<li>{s}</li>" for s in L["steps"])
            les += f"""<details class="lesson card" id="{L['id']}" data-lesson="{L['id']}"><summary><span class="ls-state" data-ls="{L['id']}"></span><b>{E(L['title'])}</b></summary>
<div class="lesson-body">{L['text']}
{'<div class="calc" data-calc="com"></div>' if L['id'] == 'an2' else ''}{'<div class="calc" data-calc="mass"></div>' if L['id'] == 'an1' else ''}
<h3>Step by step in Onshape</h3><ol class="steps">{steps}</ol>{used_in(L['id'])}
<h3>Practice questions</h3><div class="ls-practice" data-skills="{E('|'.join(L['practice']))}"></div>
<h3>Knowledge check</h3><div class="quiz" data-quiz="{L['id']}"></div>
<div class="row-btns"><button class="pill pill-ghost" data-act="tutor" data-tutor-topic="{E(C['title'] + ': ' + L['title'])}">Ask Claude about this</button></div>
</div></details>"""
        acad += f'<section class="course" id="c-{C["id"]}"><div class="course-head"><h2>{E(C["title"])}</h2><span class="muted">{E(C["blurb"])}</span><span class="course-prog" data-course="{C["id"]}"></span></div>{les}</section>'
    quiz = {L["id"]: [dict(q=q, o=o, a=a, w=w) for q, o, a, w in L["quiz"]] for C in ACADEMY for L in C["lessons"]}
    simple_page("academy.html", "CAD Academy · Engineering CAD", "academy", "CAD Academy", 'Learn it <span class="mk mint">properly</span>',
                f"{sum(len(C['lessons']) for C in ACADEMY)} short lessons covering every technique in your calendar's tests, each with step-by-step Onshape instructions, practice questions from your library, the tests where it shows up and a knowledge check. Pass the check to complete the lesson.",
                acad + f"<script>window.ECAD_QUIZ = {json.dumps(quiz)};</script>")
    simple_page("tutor.html", "Claude Tutor · Engineering CAD", "tutor", "Claude tutor", 'Ask <span class="mk lav">Claude</span>',
                "Explanations of CAD operations, modeling strategy, drawings, mass properties and Onshape. Pick how much help you want: in ranked work, more help means a bigger ELO deduction on that question.",
                '<div id="tutor-page"></div>')
    res = ""
    for group, rows in RESOURCES:
        res += f'<section class="card"><h2>{E(group)}</h2><ul class="links">' + "".join(
            f'<li><a href="{E(u)}" target="_blank" rel="noopener"><b>{E(t)}</b></a><div class="muted small">{E(d)}</div></li>' for t, u, d in rows) + "</ul></section>"
    res += """<section class="card"><h2>Habits of <span class="mk amb">state-level</span> modelers</h2><ul class="tri">
    <li><b>Read the title block first:</b> units, material, scale. MVSO's yards and ATX's "no material = 0 points" are real traps.</li>
    <li><b>Check volume after every part,</b> not at the end.</li>
    <li><b>One sketch, many features.</b> Biggest feature first, then cut. Symmetric extrudes keep origins centered.</li>
    <li><b>Patterns, never copies</b> for teeth, tabs, bolt circles and staples.</li>
    <li><b>Mates in order:</b> fix the base where the test says, then fasten or revolute the rest.</li>
    <li><b>Shortcuts:</b> L line, C circle, R rectangle, D dimension, Shift+E extrude, Shift+W revolve, N normal-to.</li></ul>
    <p class="muted small"><a href="https://www.soinc.org/engineering-cad-c" target="_blank" rel="noopener">Official Engineering CAD event page</a> (rules, Event Supervisor Guide). Weekday Weekend drawings are © Adam J. Noble, Model Mania drawings © Dassault Systèmes, TooTallToby models © TooTallToby: this site only links to or embeds the original pages, for personal practice.</p></section>"""
    simple_page("resources.html", "Resources · Engineering CAD", "resources", "Resources", "Tests, challenges and guides", "Everything I found online that's worth your time, and what's already in your calendar.",
                f'<div class="res-grid">{res}</div>')
    simple_page("account.html", "Account · Engineering CAD", "account", "Your account", 'Your <span class="mk mint">account</span>',
                "Each account keeps its own calendar progress, ratings, notes, settings and Claude API key, so a teammate can train here too without mixing results.",
                '<div id="account"></div>')
    simple_page("settings.html", "Settings · Engineering CAD", "settings", "Settings", "Settings", "", '<div id="settings"></div>')

# ---------------------------------------------------------------- catalog (every question = one part or one assembly answer)
ADV_RE = re.compile(r"sweep|loft|conic|spline|pattern|shell|draft|helix|helical|text|numeral|knurl|teeth|thread|tapped|boolean|perforat|free-form|tabs|staples|×6|120", re.I)
SKT_RE = re.compile(r"sketch|conic|spline|profile|text|arc|angled|polygon|star|numeral|slot|oval|tangent|bent", re.I)
WD_SKILLS = [(r"bracket|mount|plate|slab|guide|cover", "Plates, holes and slots"), (r"pipe|tube|hose|junction|flange|exhaust|cap|valve", "Revolves and pipe features"),
             (r"blade|rotor|fan|turbine|saw|hex|gear", "Circular patterns"), (r"lever|arm|crank|pivot|joint|shaft|cam", "Arms, bosses and tangent arcs"),
             (r"cube|box|base|organizer|pot|holder|scoop", "Shells and pockets")]

DRW_RE = re.compile(r"section|detail|view|hidden|auxiliary|note|yard|units|inch|scale|read|missing dimension|implied", re.I)

def cats_for(text, ck, lv=0):
    if ck == "com":
        return ["Assemblies", "Mass Properties"]
    c = ["Part Modeling"]
    if SKT_RE.search(text): c.append("Sketching")
    if ADV_RE.search(text): c.append("Advanced Features")
    if DRW_RE.search(text) or lv >= 5: c.append("Technical Drawings")
    if ck in ("mass", "vol"): c.append("Mass Properties")
    return c

def build_catalog(days):
    where = {}
    for D in days:
        for B in D["blocks"]:
            href = f"days/{D['slug']}/{B['file']}"
            if B["kind"] == "practice":
                for p in B["parts"]: where["p:" + p] = [D["n"], href, D["n"]]
            elif B["kind"] == "retest":
                continue
            else:
                for it in items_for_test(B["test"]): where[it["qid"]] = [D["n"], href, D["n"]]
                for p in TESTS[B["test"]].get("fallback", []): where.setdefault("p:" + p, [D["n"], href, D["n"]])
    Q, tests = [], {}
    for tid, T in TESTS.items():
        V = T["viewer"]
        view = dict(m=V["mode"])
        if V["mode"] == "pdf": view["src"] = f"pdf/tests/{tid}.pdf"
        elif V["mode"] == "embed": view["src"] = V["src"]
        elif T.get("pack"): view["pdf"] = f"pdf/tests/{tid}.pdf"
        tests[tid] = dict(n=T["name"], ev=T["event"], u=T["units"], view=view, links=[[l, u] for l, u, _ in T["links"]], setup=T["setup"],
                          tips=T["tips"], lv=T["level"], lib=bool(T.get("lib")), kind=T["kind"])
        items = items_for_test(tid)
        pd = PDIFF.get(tid)
        plv = [(pd[i][0] if pd else T["level"]) for i in range(len(T["parts"]))]
        pnote = [(pd[i][1] if pd else "") for i in range(len(T["parts"]))]
        nasm = sum(1 for it in items if it["id"] in ("am", "ac"))
        wsum = sum(l ** 1.5 for l in plv)
        part_total = T["expert"] * (1 - 0.12 * nasm)
        conf0 = T.get("conf", 0.35) if T.get("lib") else (0.7 if (pd and V["mode"] in ("pdf", "embed")) else 0.55)
        for it in items:
            if it["id"].startswith("p"):
                i = int(it["id"][1:])
                lv, ex = plv[i], part_total * plv[i] ** 1.5 / wsum
                why = (pnote[i] + " " if pnote[i] else "") + f"Part of {T['name']} ({T['event']})."
                sk = T["skills"]
            else:
                lv, ex = min(10, max(plv) + 0.3), T["expert"] * 0.12
                why = "Needs every part right and every mate in the right place. " + (T["asm"].get("note") or "")
                sk = [s for s in T["skills"] if re.search(r"mate|assembl|origin|provided|y-up|instance", s, re.I)] or ["Mates and origin placement"]
            ck = it["kind"]
            q = dict(id=it["qid"], n=it["label"], src="lib" if T.get("lib") else "tourn", tid=tid, lv=round(lv, 2), cf=conf0 if it["id"].startswith("p") else round(conf0 - 0.05, 2),
                     why=why, sk=sk, cat=cats_for((it["label"] + " " + pnote[i]) if it["id"].startswith("p") and pnote[i] else " ".join(sk) + " " + why,
                                  ck if ck != "manual" else ("com" if it.get("record") == "com" else "part"), lv),
                     ex=round(ex, 1), ck=ck, rec=it.get("record"), u=it["unit"], key=it.get("key"), tol=it.get("tol"), mat=it["sub"].replace("Material: ", ""), nt=it.get("note"),
                     how="key" if ck != "manual" else ("model" if it.get("model") else "self"), at=where.get(it["qid"]))
            Q.append(q)
    for k, P in PARTS.items():
        if P["src"] == "wd":
            w = next(x for x in WDWE if x[0] == k)
            sk = [s for pat, s in WD_SKILLS if re.search(pat, P["name"], re.I)] or ["Single part from a drawing"]
            why = f"Weekday Weekend rates it {P['diff']}/10" + (f"; the top-{min(20, w[4])} median time is {w[3] / 60:.0f} min." if w[4] >= 5 else "; too few leaderboard times to judge speed.")
            cf = 0.8 if w[4] >= 15 else 0.6
            view = dict(m="frame", src=P["url"]); links = [["Part page", P["url"]], ["Leaderboard", P["board"]]]
        elif P["src"] == "mm":
            M = MM[k]; sk = M["skills"]; why = M["why"]; cf = M["conf"]
            view = dict(m="img", src=P["url"]) if P.get("img") else dict(m="links")
            links = [["Drawing", P["url"]], ["Solution video", P["video"]]]
        elif P["src"] == "ext":
            X = next(x for x in EXTRA if x["id"] == k); sk = X["skills"]; why = X["why"]; cf = X["conf"]; view = dict(m="links")
            links = [[X["linktext"], P["url"]]]
        elif P["src"] == "tp":
            T = EXCL_T[P["tid"]]; sk = T["skills"]; cf = 0.5; view = dict(m="links", pdf=P["url"])
            why = f"One part from {T['event']}, practiced on its own: {EXCLUDED[P['tid']]}"
            links = [["Drawing (this part's page of the test PDF)", P["url"]]] + ([[P["online"][0], P["online"][1]]] if P.get("online") else [])
        else:
            sk = SPEED["skills"]; why = SPEED["why"]; cf = SPEED["conf"]; view = dict(m="links")
            links = [["Onshape document", P["url"]], ["Solution video", P["video"]]]
        ck = WD_CHECK[k] if P["src"] == "wd" else None
        Q.append(dict(id="p:" + k, n=P["label"], src=P["src"], tid=None, lv=round(P["level"], 2), cf=cf, why=why, sk=sk, cat=cats_for(" ".join(sk) + " " + why, "part", P["level"]),
                      ex=round(P["expert"], 1), ck="mass" if ck else "manual", rec="mass", u=ck[1] if ck else "g", key=b64(ck[0]) if ck else None, tol=None, **(dict(atol=ck[2]) if ck else {}), mat=P.get("mat") or ("1020 kg/m³" if P["src"] == "wd" else "per drawing"),
                      how="key" if ck else P["how"], view=view, links=links, at=where.get("p:" + k)))
    for q in Q:
        if not q["tol"]: del q["tol"]
        if not q["key"]: del q["key"]
        if not q.get("nt"): q.pop("nt", None)
    mt = part_methods()
    for q in Q:
        if q["id"] in mt: q["mt"] = mt.pop(q["id"])
        elif q["id"].startswith("p:") or ":p" in q["id"][2:]: print("no build method yet (add it to _build/methods.py):", q["id"], q["n"])
    if mt: print("build methods for parts that don't exist:", *mt)
    return dict(q=Q, methods=METHODS, tests=tests, nLessons=sum(len(C["lessons"]) for C in ACADEMY))

def build():
    began = time.time()      # pages are overwritten in place; nothing is deleted (leftovers are listed at the end)
    missing, nopack = [], []
    for tid, T in TESTS.items():
        T["id"] = tid
        if T["viewer"]["mode"] == "pdf":
            need = sorted({n for n, _ in T["viewer"]["pages"]})
            if all(os.path.exists(os.path.join(SRC, n + ".pdf")) for n in need):
                make_pdf(os.path.join(ROOT, "pdf", "tests", tid + ".pdf"), T["viewer"]["pages"])
            else:
                missing.append(tid)      # the session page explains where to get it
        elif T.get("pack"):
            if os.path.exists(os.path.join(SRC, f"pk_{tid}.pdf")):
                make_pdf(os.path.join(ROOT, "pdf", "tests", tid + ".pdf"), [(f"pk_{tid}", i) for i in range(src(f"pk_{tid}").page_count)])
            else:
                nopack.append(tid)
    for tid in TEST_PARTS:
        need = sorted({n for n, _ in EXCL_T[tid]["viewer"]["pages"]})
        if all(os.path.exists(os.path.join(SRC, n + ".pdf")) for n in need):
            make_pdf(os.path.join(ROOT, "pdf", "tests", tid + ".pdf"), EXCL_T[tid]["viewer"]["pages"])
        else:
            missing.append(tid)
    os.makedirs(os.path.join(ROOT, "pdf", "extra"), exist_ok=True)
    if os.path.exists(os.path.join(SRC, "x_supervisor_guide.pdf")):
        shutil.copy(os.path.join(SRC, "x_supervisor_guide.pdf"), os.path.join(ROOT, "pdf", "extra", "event-supervisor-guide.pdf"))
    if missing:
        print("No drawing packet in _build/src for:", ", ".join(sorted(missing)), "(their session pages say how to add one)")
    if nopack:
        print("No pk_<test>.pdf in _build/src for:", ", ".join(sorted(nopack)), "(their pages link to Onshape instead)")
    days = plan()
    DAYS[:] = days
    data = dict(n=len(days),
                days=[dict(n=D["n"], slug=D["slug"], title=day_title(D), level=round(D["level"], 2),
                           blocks=[dict(id=B["id"], target=B["target"], kind=B["kind"], title=block_title(B), file=B["file"]) for B in D["blocks"]]) for D in days])
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    open(os.path.join(ROOT, "data", "days.js"), "w", encoding="utf8").write("window.ECAD_DAYS = " + json.dumps(data) + ";\n")
    cat = build_catalog(days)
    open(os.path.join(ROOT, "data", "catalog.js"), "w", encoding="utf8").write("window.ECAD_CAT = " + json.dumps(cat, separators=(",", ":")) + ";\n")
    # Kept out of catalog.js so a page only loads the guides once a block is finished.
    guides, ids = part_guides(), {q["id"] for q in cat["q"]}
    assert not set(guides) - ids, f"guides for parts that don't exist: {sorted(set(guides) - ids)}"
    if ids - set(guides): print("no build guide yet (add it to _build/guides.txt):", ", ".join(sorted(ids - set(guides))))
    open(os.path.join(ROOT, "data", "guides.js"), "w", encoding="utf8").write("window.ECAD_GUIDES = " + json.dumps(guides, ensure_ascii=False, separators=(",", ":")) + ";\n")
    for i, D in enumerate(days):
        write_day(D, days[i - 1] if i else None, days[i + 1] if i + 1 < len(days) else None)
        for B in D["blocks"]:
            write_session(D, B)
    write_dashboard(days)
    write_calendar(days)
    write_pages()
    for D in days:
        what = " | ".join((",".join(B["parts"]) if B["kind"] == "practice" else B["test"]) + f" {B['target']}" for B in D["blocks"])
        print(f"{D['n']:2d} {D['slug']} lvl {D['level']:.2f} x{D['mult']:.2f} total {D['target'] + REVIEW:3d}  {what}")
    print(len(cat["q"]), "questions in the catalog")
    old = [os.path.relpath(os.path.join(r, f), ROOT) for d in ("days", "pdf") for r, _, fs in os.walk(os.path.join(ROOT, d)) for f in fs
           if os.path.getmtime(os.path.join(r, f)) < began - 2]
    if old: print("Left over from an earlier build (safe to remove by hand):", ", ".join(sorted(old)))
    lv = [D["level"] for D in days]
    assert all(a <= b for a, b in zip(lv, lv[1:])), "levels must not decrease"
    pace = [D["mult"] for D in days]
    assert all(a >= b - 1e-9 for a, b in zip(pace, pace[1:])), "time allowance must not loosen from one day to the next"
    assert all(105 <= sum(B["target"] for B in D["blocks"] if not B.get("extra")) + REVIEW <= DAY_MAX_TOTAL + DAY_SLACK for D in days)
    assert len(days) == NDAYS

if __name__ == "__main__":
    build()
