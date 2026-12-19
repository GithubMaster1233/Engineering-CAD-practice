"""Extra content for the Engineering CAD site: outside practice sources, per-part difficulty, CAD Academy.

Levels use the site's 1-10 scale (Weekday Weekend difficulty ~ level). Confidence is how sure the
classification is: high when I read the drawing and have a key or leaderboard times, low when the
document needs a sign-in and I could only go by its name.
"""

def od(did, wid, eid=None):
    return f"https://cad.onshape.com/documents/{did}/w/{wid}" + (f"/e/{eid}" if eid else "")

# ---------------------------------------------------------------- Model Mania (SOLIDWORKS), Phase 1 parts
# (year, title, drawing url, solution video, level, confidence, material, what's in it)
_MMB = "https://blog-assets.solidworks.com/uploads/sites/4/"
MM_SRC = [
 (2001, "Angled Bracket", _MMB + "Model-Mania-2001-Phase-1.jpg", "https://www.youtube.com/watch?v=vbI9UImoXME", 5.4, .7, "per drawing",
  "A footed base with two counterbored M6 holes and a round boss on an arm bent at 45°. Section A–A gives the bore depths.", ["Angled feature at 45°", "Counterbore holes", "Section view"]),
 (2002, "Ring Clamp", _MMB + "Model-Mania-2002-Phase-1.jpg", "https://www.youtube.com/watch?v=p4aZb8AkZT8", 6.0, .65, "per drawing",
  "A ring with a tapered tail, a 15° drafted pocket (Section B–B) and 3 mm fillets on the outside and inside edges.", ["Draft", "Pocket from a section view", "Fillet order"]),
 (2003, "Mounting Bracket", _MMB + "Model-Mania-2003-Phase-1.jpg", "https://www.youtube.com/watch?v=ynUMiKGIJ_4", 6.2, .65, "per drawing",
  "Two bosses joined by a curved arm, a 4-hole counterbored bolt circle and 'all fillets R3' that the views leave out.", ["Bolt circle", "Counterbores", "Fillets removed for clarity"]),
 (2004, "Drafted Cover", _MMB + "Model-Mania-2004-Phase-1.jpg", "https://www.youtube.com/watch?v=gS_SIhvUdnw", 6.8, .6, "per drawing",
  "A shelled cover with 15° draft on every wall, large R160/R170 arcs and a raised window. Draft before shell, fillets last.", ["Draft", "Shell", "Large-radius arcs", "Feature order"]),
 (2005, "Handle", _MMB + "Model-Mania-2005-Phase-1.jpg", "https://www.youtube.com/watch?v=OKgWcBTxD5I", 4.4, .7, "per drawing",
  "An oval grip (2× R10 / R90) on a tapered neck with an R250 crown. Few features, but you have to see how the views combine.", ["Oval sketch from tangent arcs", "Tapered extrude", "Dome cut"]),
 (2006, "Knob", _MMB + "Model-Mania-2006-Phase-12.jpg", "https://www.youtube.com/watch?v=xJGzpIb4jBM", 6.6, .6, "per drawing",
  "A domed knob shelled to 4 mm walls with three ribs at 120° inside and 1 mm fillets on every edge.", ["Shell", "Ribs in a circular pattern", "Fillets everywhere"]),
 (2007, "Offset Link", _MMB + "Model-Mania-2007-Phase-1.jpg", "https://www.youtube.com/watch?v=DGHHejPmjIs", 5.8, .65, "per drawing",
  "A thick link whose arm curves on an R300 arc between a keyed Ø80 bore and a Ø30 eye, R4 fillets on the red edges.", ["Arc arm between two bosses", "Keyway cut", "Selective fillets"]),
 (2008, "Triangle Link", _MMB + "Model-Mania-2008-Phase-1.jpg", "https://www.youtube.com/watch?v=bpREvDAYc3w", 6.0, .65, "AISI 1020",
  "Two bosses joined by a triangular open frame with a thin web, R2 (blue) and R4 (red) fillets. Tangent edges are hidden.", ["Open frame with a web", "Two fillet sizes", "Tangent arcs"]),
 (2009, "Drafted Lever Arm", _MMB + "Model-Mania-2009-Phase-1.jpg", "https://www.youtube.com/watch?v=0vsrjDTnaAM", 6.6, .6, "Aluminum 6061-T6",
  "A lever with 4° draft on every face, a stepped arm, R5 fillets and 2 mm fillets left off the views.", ["Draft on all faces", "Stepped arm", "Hidden fillets"]),
 (2010, "Swing Arm", _MMB + "Model-Mania-2010-Phase-1.jpg", "https://www.youtube.com/watch?v=MA6YRUXGnb4", 6.5, .6, "AISI 1020",
  "A Y-shaped arm with angled legs, open pockets, R2 fillets everywhere and a split clamp boss.", ["Angled legs", "Pockets", "Split clamp"]),
 (2011, "Pipe Connector", _MMB + "Model-Mania-2011-Phase-1.jpg", "https://www.youtube.com/watch?v=nq2P4OBXN3s", 4.8, .7, "AISI 1020",
  "Two joined rings with a cross-hole, read from Sections A–A and B–B. Good practice for reading sections.", ["Section views", "Cross-hole", "Symmetry"]),
 (2012, "Lever", _MMB + "Model-Mania-2012-Phase-1.jpg", "https://www.youtube.com/watch?v=gcTEHxb4CAQ", 4.6, .7, "Plain Carbon Steel",
  "A forked lever: a curved plate profile, a slot down the middle for the fork, two holes, R2 fillets.", ["Curved plate profile", "Fork slot", "Fillets"]),
 (2013, "Three-Boss Link", _MMB + "Model-Mania-2013-Phase-1-Drawing.jpg", "https://www.youtube.com/watch?v=FWJk5K75888", 5.8, .65, "Plain Carbon Steel",
  "Three bosses of different heights joined by pocketed arms. Section A–A shows the pocket depths.", ["Pockets", "Bosses at different heights", "Fillets R1.5"]),
 (2014, "Triple-Bore Flange", _MMB + "Model-Mania-2014-Phase-1-Drawing.jpg", "https://www.youtube.com/watch?v=7_foeo0496s", 5.2, .7, "Plain Carbon Steel",
  "A round flange with three bores inside a triangular pocket, patterned at 120°. Section A–A gives the steps.", ["Circular pattern", "Revolve vs extrude", "Section view"]),
 (2015, "Three-Lobe Flange", _MMB + "Model-Mania-2015-Phase-1.jpg", "https://www.youtube.com/watch?v=aaG6NbsAni8", 5.6, .65, "AISI 1020",
  "Three lobes with holes, six windows around the wall and full rounds. (The drawing's title block says 2014.)", ["Circular patterns", "Full round", "Windows in a wall"]),
 (2017, "Cam Disc", _MMB + "Model-Mania%C2%AB-2017-Phase1.jpg", "https://www.youtube.com/watch?v=k2l0YXUR6Gs", 5.0, .7, "Plain Carbon Steel",
  "A disc with two wavy chordal cuts, a 4× Ø7 hole pattern and R2 fillets on the orange edges.", ["Arc-based cut profile", "Hole pattern", "Selective fillets"]),
 (2021, "Four-Lobe Mount", _MMB + "Model-Mania-2021.jpg", "https://www.youtube.com/watch?v=qWKEk5rGo-4", 7.1, .6, "Plain Carbon Steel",
  "A square flange with four lobes, a shelled 5 mm wall, an M8 tapped boss, a saw cut (Detail B) and R3 fillets. (Phase 2 asks for a simulation; skip it.)", ["Shell", "Tapped hole", "Saw-cut detail", "Fillets"]),
 (2022, "Elbow Block", _MMB + "Model-Mania%C2%AE-2022-FINAL.jpg", "https://www.youtube.com/watch?v=2nJeZwyj4b0", 6.8, .6, "Plain Carbon Steel",
  "A block with an R40 swept elbow, M6 counterbored holes in Section A–A and R2 fillets. The drawing asks for the mass in grams.", ["Sweep or revolve along R40", "Counterbore from a section", "Mass in grams"]),
 (2023, "Hex-Pocket Bracket", "https://blog-assets.solidworks.com/uploads/2025/02/model-mania_-in-person-2023.pdf", "https://www.youtube.com/live/1-0WZAooSt8?t=16862", 6.2, .55, "Plain Carbon Steel",
  "A bracket with counterbored holes for M6 cap screws, a hex cutout shown in View B, Section A–A and R2 fillets on the red edges. The PDF's second page is that year's Phase 2 (a 45° counterbored slot): try it afterwards.", ["Counterbores from a note", "Hex cutout from a detail view", "Section view"]),
 (2024, "Drafted Rib Bracket", "https://blog-assets.solidworks.com/uploads/2025/02/model-mania-2024.pdf", "https://www.youtube.com/watch?v=g-Ug-AsdfAI&t=2600s", 6.4, .55, "Plain Carbon Steel",
  "An 80 × 60 base with 4× R8 slotted ends, a rib read from Section B–B and Detail A (2:1), R2 fillets. The PDF's second page is Phase 2 (5° draft and a rib shown normal to its face).", ["Section and detail views", "Rib", "Slotted ends"]),
 (2025, "Hanger Plate", "https://blog-assets.solidworks.com/uploads/2025/12/mm25-p1-1.pdf", "https://youtu.be/kMMrqlKi_zk", 6.0, .55, "Plain Carbon Steel",
  "A 150 mm plate with an R30 end, a Ø35 hole and pockets read from Sections A–A and B–B, R2 fillets. Drawn at 1:2, so trust the numbers, not the picture.", ["Two section views", "Pockets", "Reading a 1:2 drawing"]),
]
# Model Mania names SOLIDWORKS materials, which aren't in Onshape's library: make a custom material with SOLIDWORKS'
# density (Onshape's "Carbon Steel" is 7850 kg/m³, which moves the mass by up to 1%).
SW_DENS = {"AISI 1020": 7900, "Plain Carbon Steel": 7800, "Aluminum 6061-T6": 2700}
def sw_mat(m):
    return f"{m} (a SOLIDWORKS material: in Onshape make a custom material, {SW_DENS[m]} kg/m³)" if m in SW_DENS else m
MM = {}
for y, title, url, vid, lvl, conf, mat, why, skills in MM_SRC:
    MM[f"mm{y}"] = dict(id=f"mm{y}", year=y, name=title, url=url, video=vid, level=lvl, conf=conf, mat=sw_mat(mat), why=why + " Drawn for SOLIDWORKS, but nothing in it needs SOLIDWORKS: model it in Onshape.", skills=skills,
                        embed=url.endswith(".jpg"), expert=round(4 + 3 * lvl))

# Phase 2 drawings: each changes that year's Phase 1 part (new dimensions or features). Practice for editing a finished
# model fast without breaking it. Placed half a level above Phase 1 so it comes after it in the calendar.
MM_P2 = [(2001, _MMB + "Model-Mania-2001-Phase-2.jpg"), (2011, _MMB + "Model-Mania-2011-Phase-2.jpg"),
         (2012, _MMB + "Model-Mania-2012-Phase-2.pdf"), (2014, _MMB + "Model-Mania-2014-Phase-2.pdf"),
         (2015, _MMB + "Model-Mania-2015-Phase-2.jpg"), (2025, _MMB + "MM25-P2.pdf")]
for y, url in MM_P2:
    P1 = MM[f"mm{y}"]; lvl = P1["level"] + 0.5
    MM[f"mm{y}p2"] = dict(id=f"mm{y}p2", year=f"{y} Phase 2", name=P1["name"], url=url, video=P1["video"], level=lvl, conf=.4, mat=P1["mat"],
                          why=f"Phase 2 of Model Mania {y}: open your Phase 1 model and change it to match this drawing. The skill is editing a finished part fast "
                              "without breaking later features (sketch references, fillets, patterns). If you don't have Phase 1 saved, model it again first.",
                          skills=["Editing an existing model (design changes)", "Robust references that survive edits"] + P1["skills"][:1],
                          embed=url.endswith(".jpg"), expert=round(0.6 * (4 + 3 * lvl)), after=f"mm{y}")

# ---------------------------------------------------------------- hard single parts from other speed-modeling sources
# TooTallToby's practice library rates parts Tier 1-10 for competitive speed modelers; only a few are free (a free
# account is needed to see them, and the site checks your mass). The CSWP practice exam is a multi-stage part with
# design changes (link only: it downloads as a PDF). Levels are estimates.
_TTT = "https://www.tootalltoby.com/practice/"
EXTRA = [
 dict(id="ttt2502", name="Model 25-02-02 (Tier 5, 3D print)", level=6.3, conf=.35, expert=20, url=_TTT, srcname="TooTallToby (free)",
      label="TooTallToby 25-02-02 · Tier 5", linktext="Practice library (find 25-02-02)",
      why="A Tier 5 TooTallToby practice model (3D-printed part). Free with a free account; the site checks your mass and shows the leaderboard.",
      skills=["Speed modeling from a dense drawing", "3D-print style features"]),
 dict(id="ttt2511a", name="Model 25-11-01 (Tier 6, swoopy/lofty)", level=7.4, conf=.35, expert=25, url=_TTT, srcname="TooTallToby (free)",
      label="TooTallToby 25-11-01 · Tier 6", linktext="Practice library (find 25-11-01)",
      why="A Tier 6 'swoopy lofty' part: lofts and curved surfaces, the kind of shape invitationals use to separate top teams.",
      skills=["Lofts and guide curves", "Curved surfaces from section views"]),
 dict(id="ttt2511e", name="Model 25-11-05 (Tier 6, machined)", level=7.2, conf=.35, expert=25, url=_TTT, srcname="TooTallToby (free)",
      label="TooTallToby 25-11-05 · Tier 6", linktext="Practice library (find 25-11-05)",
      why="A Tier 6 machined part: many exact features, pockets and holes, where one misread dimension costs the mass.",
      skills=["Many exact features under time", "Pockets, holes and fillets in the right order"]),
 dict(id="cswp2", name="CSWP practice exam, Segment 1", level=7.8, conf=.3, expert=35,
      url="https://sites.ualberta.ca/~dnobes/CSWA/CSWP_Material/CSWP_SampleExam_2.pdf", srcname="CSWP practice exam",
      label="CSWP practice · Segment 1", linktext="Exam PDF (downloads)",
      why="A practice Certified SOLIDWORKS Professional Segment 1 (pages 18–26): build a part from a drawing with variables, then change it in stages and report the mass after each change. Answer key included in the PDF. Hard: one weak reference breaks every later stage.",
      onshape="It says SOLIDWORKS, but it works in Onshape: make A–E Onshape variables (#A …), use the Hole feature with the counterbore sizes it lists (Ø15 through, Ø30 × 10 deep) and a custom material of 7700 kg/m³.",
      skills=["Variables and equations", "Design changes in stages", "Robust references"]),
]

# ---------------------------------------------------------------- Onshape speed challenge
SPEED = dict(id="os2021", name="Flexible Shaft Coupling", level=7.2, conf=.5, expert=25,
             url=od("09f6223d8ed153cd01f3323d", "3aad15c58c38ca8fcb730ba0", "7fcdeb163472720c2d8984eb"),
             video="https://www.youtube.com/watch?v=zYxNnrUaqtE",
             why="Onshape's 2021 speed-modeling challenge: a shaft coupling made of two metal hubs with jaws and a cross-shaped flexible piece between them. Hard because it is two parts with many small curves, plus an assembly.",
             skills=["Jaws from an end view", "Circular pattern", "Tapped holes and assembly"])

# ---------------------------------------------------------------- Official Engineering CAD Practice Exam Library (Onshape)
# The documents need an Onshape sign-in. Their parts and keys were checked on 2026-12-08 (see PEL_DATA); the levels are my
# estimates, so confidence is low and the site adjusts them as you work.
PEL_SRC = [
 ("caution", "Caution Sign", 2.0, 20, ("d2680e6844f675b02d012e5f", "55ca230d002dd547e56bf78e", "0fef996e06050f29d63e6baf"), ("7a7f36b2ca1ce95c726ca755", "2629e87d5507ba4d969fc3ca", "ee10bb6282d46ffbbb0db391"), "A sign panel and a post: flat extrusions and embossed text."),
 ("signpost", "Small Sign Post", 2.3, 20, ("e921062bc3e990cddc834c22", "b65a23a2f203b394d32746e1", "1684c46b203db40b99838142"), ("2ef40f61b4762c4b7a484272", "b2a3d380fbf8c61d11ac0b77", "5102c962d95759fb89c111c1"), "Post, base and sign: extrudes and simple mates."),
 ("testtube", "Test Tube Stand", 2.8, 25, ("cdd306ff14cc72041dd55825", "6339a122dd73b8145877e41f", "48885f3100e68b712eef6a40"), ("d9590f6706a872879c3d32df", "4cc4a8d2d447b8f2b48ce71a", "1ff6da6416b3490f912ce71c"), "Plates with a hole pattern and revolved tubes: linear patterns and many instances."),
 ("bitset", "Bit Set", 3.2, 25, ("86d9012eb714627cd6acfb40", "521abaff910325d4dccde152", "cfaeed4489924635681d8181"), ("ea930e8ac34072328c8a1bea", "deaa6e2597733e89d76b94d9", "d09bf3d9e43adf0099b69ec1"), "Hex bits and a holder: polygons, chamfers and patterned pockets."),
 ("caster", "Caster Wheel", 3.4, 30, ("7078a899c73bb28480474afb", "596701f48db8a73b6523aa4d", "3c222c5b3f239a56f7bfbdc8"), ("b5a3f35ec22b068541521baf", "17842e122d92ab5d09662678", "6dc4a06f2c925bd8aef1a367"), "Wheel, fork, axle and plate: revolves, a bent fork and revolute mates."),
 ("monitor", "Monitor Stand", 3.6, 30, ("158ce36143ff8466f55f978a", "1a1dfa30c7e7a8a6afbf41d2", "5c6dee553f65cbe420babd8e"), ("abcb59cfd79e780d44283ddb", "ccf03b8cc99f83aff617cfbc", "0c315d0eb55295ce4972642a"), "Base, column and bracket: extrudes, slots and fillets."),
 ("mic", "Microphone Stand", 3.8, 30, ("ce2e36f3c13327c21c53ecb0", "a393eacf880d457a2062c17a", "065dab82ea19241fe50c50cc"), ("ed8e3510e1131c0b604ed751", "5d8f9f1754d79576717b409e", "5632bac1803acc5679905579"), "Tripod legs, a pole and a clip: angled parts and circular patterns."),
 ("lamp", "Lamp!", 4.2, 35, ("cdeaa75b0597cf146e794cf2", "07679faa1668183085bdda77", "728f8117c911afa0c89bca06"), ("0298a84e784288276b90d7e5", "aa8c477b60127ace82c879b3", "611f1edc8312334f006695d7"), "Desk lamp arms, joints and a shade: revolves, a shell and angled mates."),
 ("jack", "Jack Stand", 4.4, 35, ("bb2e3340f24b546b2287a661", "7bcf266f31ed3528d7d30b6e", "c7fce261e1e12181ec60bb8b"), ("14af37f6909da83ad94647d7", "2679f12a6ba5e78e1c0d495b", "8902ecc081851d6a13b2f841"), "A tapered frame, a ratchet column and a pin: drafts, a tooth pattern and slider mates."),
 ("vblock", "V-Block and Clamp", 4.6, 35, ("b6792a4178d0e830da1ec6ce", "7365bf745792737de99c40c4", "cc49d3078e2399d124e05e11"), ("911cb0ee6ed0b8837139508e", "09ff6e73f57b2412df2eecda", "00978fd8663a6a5fa295b59d"), "A precision V-block, a clamp and a screw: V cuts, slots and tapped holes."),
 ("glue", "Glue Clamp", 4.8, 35, ("3a29ec0884a0d86e52390b0b", "6dbef7502a4019a9dc0694b4", "a956095ceabe470193e101e5"), ("5df1241c1b055eb255432686", "8b01ecc1a8e002907f40638a", "2828dfe19786530c1e4408b1"), "Bar clamp jaws, a bar and a handle: several parts and slider mates."),
 ("arbor", "Arbor Press", 5.2, 40, ("ef84dffd408cee17f03391da", "5ac883ceeb4c06987efc1748", "9bb134ecd9a7ced710880c69"), ("2756c8bacf490b549732eaea", "1f46067373812c8ceed0b81e", "28f67cacd11fee53139c5a43"), "A frame, a ram with a rack, a pinion and a handle: a gear-tooth pattern and a heavy frame that dominates the COM."),
 ("ujoint", "U-Joint", 5.5, 40, ("e2ecc848a144e2e1f38c9449", "7f11febfc415943120de4b85", "24327d8b4f9b9e37d95ccccb"), ("35ae3062bb1d883207e7d406", "62d216633419a0f319ae2d4b", "74a7ebdf79263b48378127f0"), "Two yokes and a cross: revolve-and-cut yokes, a symmetric cross and pin mates at 90°."),
 ("piston", "Piston and Crank", 5.8, 40, ("93bf39650d8a341b0be3cf16", "462cbf02f46379102f4483e5", "28fe4ca04be5e671d3306ffa"), ("6d36481212fa2029f7945fcb", "04e800ebd2e96d69aed774e3", "587c69f43ae52b78b4356010"), "A piston, connecting rod, crank and cylinder: a mechanism, so the mate positions decide the COM."),
 ("toggle", "Horizontal Toggle Clamp", 6.0, 40, ("80b7d72d7bd1d4beaa9dbfa9", "b83501ea31689410b77b3ca8", "1a6abdca25e9a7fa49ed3958"), ("69fa6be48caaf689ec9f61d6", "f9a79355b8bc5aee95d71343", "1b5cc9c39c2b8946b7c9287a"), "Linkage arms, a base and a spindle: many small linkage parts and pin mates at specific angles."),
 ("valve", "Diverting Valve", 6.4, 45, ("7b8d4645a48455a8657800b1", "f60d043dc2a948033c61d37f", "96ec88460392f85fd9a1415c"), ("366a506cee3dd303044bdd9f", "3bb1e6a4ddb5c2a816c6d2bd", "56d3051a16b9eb97434f49c2"), "A valve body with internal passages, a spool and flanges: dense sections and revolves inside revolves."),
 ("extruder", "3D Printer Extruder", 6.8, 45, ("40442581f1c45f5184696e57", "e62459ce2e515d89e9252915", "f03137617636b02f63270806"), ("1f219054dda3588261cc93e8", "af2fc26b9e72acd064dd7afe", "0619b9053d0fdb3581bc037f"), "A heat sink with fins, a gear, an idler arm and a hot end: fin patterns, small details and many parts."),
]
PEL = {}
for pid, name, lvl, expert, key, sub, why in PEL_SRC:
    PEL[pid] = dict(id=pid, name=name, level=lvl, expert=expert, key=od(*key), sub=od(*sub), why=why)

PEL_GUIDE = "https://docs.google.com/document/d/1DddxBfQeDsZ8cxDuizz2MyxexYa1FJwVZ7n7qhSytu8"

# ---------------------------------------------------------------- per-part difficulty for the tournament tests
# (test id) -> list matching TESTS[tid]["parts"]: (level, note). Parts not listed use the test level.
PDIFF = {
 "hylas": [(1.8, "U-channel with a cross-hole."), (1.4, "One revolve."), (2.2, "Disc with one window patterned ×6.")],
 "phone": [(2.2, "A revolved half-profile with a 75° edge."), (2.0, "One thin bent profile extruded to width.")],
 "miniphone": [(2.0, "A plate."), (2.4, "Angled walls from the front view."), (2.7, "Embossed text changes the mass. Match the font."), (2.4, "Small grabber with angled faces.")],
 "hh26": [(2.8, "Stepped revolve plus a drink slot."), (2.6, "Revolved strap trimmed to width, plus two snap legs.")],
 "wichita": [(3.0, "Prismatic jaw with a slot."), (3.4, "Serrations by a linear pattern of a profile cut."), (2.8, "Simple jaw with a square hole."), (3.3, "Revolve plus 6 notches at 40°/20°.")],
 "cu": [(3.8, "Shelled body with window cuts."), (2.4, "Revolved wheel and rod."), (2.4, "Same drawing as the front wheel."), (1.5, "A tiny prism at 8:1 scale."), (1.4, "A tinier prism at 10:1 scale.")],
 "nv": [(3.2, "Stacked cones with rounds."), (3.5, "Star polygon with a chamfer."), (3.0, "Spheres from revolved arcs.")],
 "newtrier": [(3.4, "A block with a seat and many rounds."), (4.6, "Spline revolve, shelled, with a ring and four bars."), (3.4, "Plates and tapered legs."), (4.2, "Tangent outline, two fillets and a ball cut.")],
 "carmel": [(4.6, "Extrude, draft, then shell the basin."), (4.3, "Bent spout."), (2.0, "A plate."), (2.6, "Revolved screw."), (3.6, "Frame with a pocket."), (3.0, "A panel."), (3.2, "Revolved knob."), (3.0, "Small revolved lock.")],
 "purdue": [(5.1, "Bent, tapered strip. Hard to read."), (2.6, "Pin with an angled notch."), (4.7, "Thin profile with a 35° bend and a U slot.")],
 "uc": [(3.6, "Square tube with holes."), (5.3, "Many finger-joint tabs. Patterns and counting.")],
 "bevel": [(5.6, "Hollow cube with holes on every face, mixed inch and mm."), (4.6, "Thin adapter with slots and chamfers."), (4.9, "Block with counterbores and tapped holes.")],
 "boyce": [(5.8, "Clevis ends and angled arm."), (5.8, "Clevis ends and angled arm."), (5.2, "Link with two eyes."), (5.0, "Revolved plunger."), (4.4, "Revolved rubber cap."), (3.5, "Pin with chamfers.")],
 "atx": [(6.2, "Shell after everything else, tiny features."), (6.6, "120-tooth knurl by circular pattern."), (4.2, "Hexagon with a double chamfer."), (4.6, "Revolved toggle.")],
 "gull": [(7.0, "Curved ribbed arm, fillet strategy."), (5.1, "Small mount."), (7.1, "Organic knuckle.")],
 "rsoi": [(7.2, "Flange, bolt circle, internal fillets."), (7.4, "Flange plus 'all fillets R7'."), (5.5, "Bent flat bar with an auxiliary view."), (5.0, "Revolved insert."), (4.0, "Shaft.")],
 "mvso": [(7.0, "Ridges and angled struts, in yards."), (6.8, "Angled struts."), (8.3, "Conic groove (rho 0.5)."), (7.2, "Ring with an elliptical cross-section.")],
 "lasso": [(8.0, "Frame with 70°/87°/110° walls."), (6.0, "Inset."), (7.0, "Crimp area."), (8.2, "Drafted cover."), (7.0, "Staple holder."), (6.6, "50 patterned staples, pitch from 75.00.")],
 "mit": [(8.6, "Sweep along a spline."), (8.2, "Perforated hand."), (9.9, "Free-form face with 12 rule-based numerals."), (7.6, "Revolve, shell, fillet."), (9.2, "Curved body."), (7.2, "Connector.")],
}

# ---------------------------------------------------------------- CAD Academy
# Each lesson: id, title, text (HTML), steps, practice (skill words to pick practice questions), quiz [(q, options, answer index, why)]
ACADEMY = [
 dict(id="sketch", title="Sketching", blurb="Constraints, dimensions, fully defined sketches and complex geometry.", lessons=[
  dict(id="sk1", title="Fully defined sketches",
       text="<p>A sketch is <b>fully defined</b> when every line is black: nothing can move. Under-defined sketches change shape when you edit something else, and that's how a mass ends up 2% off with no obvious mistake.</p><p>Constrain shape first (horizontal, vertical, coincident, tangent, equal), then add dimensions. Put a dimension on every number on the drawing and nothing else.</p>",
       steps=["Draw the rough shape with <b>L</b> (line) and <b>C</b> (circle). Don't type sizes yet.", "Add geometric constraints: horizontal/vertical, coincident ends, tangent arcs, equal lengths.", "Press <b>D</b> and dimension each value from the drawing, largest first.", "Anchor the sketch to the origin (coincident or a dimension). Everything turns black."],
       practice=["sketch", "profile", "Section"],
       quiz=[("A blue line in an Onshape sketch means…", ["It's construction geometry", "It is not fully defined yet", "It's selected", "It's an error"], 1, "Blue = under-defined; black = fully defined."),
             ("Which comes first for a stable sketch?", ["All dimensions, then constraints", "Constraints for shape, then dimensions for size", "Fillets", "Extrude, then fix the sketch"], 1, "Constraints fix the shape so the dimensions only set the sizes.")]),
  dict(id="sk2", title="Arcs, tangency and slots",
       text="<p>Rounded outlines (links, levers, swing arms) are mostly <b>tangent arcs</b>. Draw the circles at the bosses first, then connect them with tangent lines or arcs. Onshape's <b>tangent arc</b> tool continues from a line's end.</p><p>A slot is two semicircles and two tangent lines. Use the slot tool and dimension its width and center distance.</p>",
       steps=["Place the boss circles and dimension their centers from the origin.", "Connect them with lines, then add <b>tangent</b> constraints line-to-circle.", "Trim the inside arcs with the trim tool (drag across them).", "Add the arc radii from the drawing (R values)."],
       practice=["arc", "Arc", "link", "Lever"],
       quiz=[("Two bosses joined by an arm. What do you sketch first?", ["The fillets", "The boss circles at their centers", "The arm outline", "The text"], 1, "The circles give you anchors for every tangent line."),
             ("A drawing shows 'R5 TYP'. It means…", ["One R5 fillet", "Every similar corner is R5", "Radius 5 inches only", "A typo"], 1, "TYP = typical: the same value applies to every corner like it.")]),
  dict(id="sk3", title="Polygons, text and conics",
       text="<p>Stars and nuts start from the <b>polygon</b> tool (set the number of sides; inscribed or circumscribed). Embossed text uses <b>Sketch → Text</b>; the font and size change the mass, so match them.</p><p>A <b>conic</b> is a curve set by three points and <i>rho</i>: 0.5 makes a parabola, below 0.5 an ellipse, above it a hyperbola. MVSO's S groove is a conic, not a spline.</p>",
       steps=["Polygon: pick the center, drag, then set the side count and dimension the inscribed circle.", "Text: choose the font named on the drawing (or Inter), set the height, and position it with a dimension.", "Conic: pick the start, end and control point, then type rho."],
       practice=["polygon", "Star", "text", "Conic", "conic"],
       quiz=[("Conic with rho = 0.5 is a…", ["Circle", "Parabola", "Hyperbola", "Straight line"], 1, "Rho 0.5 is exactly a parabola."),
             ("Why does embossed text matter for the mass check?", ["It doesn't", "Font and size change the volume", "Text has no density", "Onshape ignores text"], 1, "Text is real geometry, so it adds or removes volume.")]),
 ]),
 dict(id="part", title="Part Modeling", blurb="Extrude, revolve, sweep, loft, fillet, chamfer and shell.", lessons=[
  dict(id="pm1", title="Extrude and revolve: pick the right one",
       text="<p>If the part looks the same all the way around an axis (wheels, caps, bells, knobs), <b>revolve</b> a half-profile. If it has a constant cross-section, <b>extrude</b> it. Most test parts are one big extrude or revolve, then cuts.</p><p>Use <b>symmetric</b> extrudes when the drawing is centered on a plane. It keeps the origin centered, which matters for the COM.</p>",
       steps=["Find the view with the most information (often a section).", "Sketch that profile; for a revolve, add a centerline on the axis.", "Extrude (Shift+E) or revolve (Shift+W). Pick symmetric if the drawing is centered.", "Add cuts and holes from the other views."],
       practice=["Revolve", "revolve", "Extrude", "extrude"],
       quiz=[("A cup lid with steps all the way around is best made by…", ["Loft", "Revolve", "Sweep", "Many extrudes"], 1, "Rotational symmetry → revolve."),
             ("Why extrude symmetrically about the front plane?", ["It's faster to render", "It keeps the part centered on the origin", "It's required for metal", "It changes the mass"], 1, "A centered part keeps the assembly COM right.")]),
  dict(id="pm2", title="Fillets, chamfers and feature order",
       text="<p>Fillets go <b>last</b>. They make edges harder to pick, and later cuts can break them. Watch for notes like <i>'all unspecified fillets R7'</i> or <i>'fillets removed for clarity'</i>: those fillets are real but aren't drawn.</p><p>Chamfers are given as distance × distance or distance × angle. A 45° chamfer of 1 mm takes off very little mass, but a missing one still fails a tight tolerance.</p>",
       steps=["Build all solid features and cuts first.", "Fillet the biggest radii first, then the small ones.", "Read the notes box for 'all fillets' or 'typical' instructions.", "Check the volume. A fillet only changes it a little, so a big miss means a missing feature."],
       practice=["fillet", "Fillet", "chamfer", "Chamfer"],
       quiz=[("When should most fillets be added?", ["First", "Last", "Never", "Before sketching"], 1, "Fillets last keep edges selectable and stable."),
             ("Your volume is 0.3% high and everything looks right. A likely cause?", ["Wrong material", "A missing small fillet or chamfer", "Wrong units", "Wrong origin"], 1, "Small misses are small features; big misses are missing features or units. Material doesn't change volume.")]),
  dict(id="pm3", title="Shell, draft, sweep and loft",
       text="<p><b>Shell</b> hollows a solid to a wall thickness. Do it after the outer shape but before small inside details. <b>Draft</b> tilts faces by an angle (molded parts); it goes before the shell.</p><p><b>Sweep</b> moves a profile along a path (a hand along a spline, a bent rod). <b>Loft</b> blends between two or more profiles (a tapered handle).</p>",
       steps=["Outer shape → draft → shell → inside details → fillets.", "Sweep: sketch the path first, then the profile on a plane normal to the path's start.", "Loft: put each profile on its own plane and loft them in order."],
       practice=["Shell", "shell", "draft", "Draft", "Sweep", "sweep", "loft"],
       quiz=[("Correct order for a drafted, shelled cover?", ["Shell, draft", "Draft, shell", "Fillet, shell, draft", "Order doesn't matter"], 1, "Draft the walls, then shell, so the walls stay an even thickness."),
             ("A hand that follows a curvy centerline is a…", ["Revolve", "Sweep", "Extrude", "Shell"], 1, "A profile moved along a path is a sweep.")]),
 ]),
 dict(id="adv", title="Advanced Modeling", blurb="Booleans, patterns, configurations, variables and multi-body parts.", lessons=[
  dict(id="ad1", title="Patterns beat copies",
       text="<p>Teeth, tabs, bolt circles and staples are <b>patterns</b>. A linear pattern needs a direction, a count and a spacing. A circular pattern needs an axis, a count and an angle (360° with 'equal spacing').</p><p>Work out the pitch from the drawing: 50 staples over 75.00 mm overall means 49 gaps.</p>",
       steps=["Model one instance (one tooth, one tab, one hole).", "Pattern the <b>feature</b> (faster and more robust than patterning the part).", "Check the count against the drawing: '6×', '120 teeth', '4× Ø7'."],
       practice=["pattern", "Pattern", "teeth", "tabs", "staples"],
       quiz=[("50 staples evenly over 75 mm, edge to edge of the first and last centers. Spacing?", ["1.5 mm", "75/49 ≈ 1.53 mm", "75/51 mm", "2 mm"], 1, "n items have n−1 gaps."),
             ("Best way to make 120 knurl teeth?", ["Copy-paste 120 times", "One tooth + circular pattern ×120", "Loft", "Text tool"], 1, "One instance, one pattern.")]),
  dict(id="ad2", title="Booleans and multi-body parts",
       text="<p>Sometimes it's easier to model two bodies and combine them. <b>Boolean</b> union joins them, subtract cuts one from the other, intersect keeps the overlap. A part studio can hold several parts. Name each one to match the drawing.</p><p>Variables (<b>#width = 20 mm</b>) help when one number drives several features.</p>",
       steps=["Extrude the second body as 'New' instead of 'Add'.", "Use Boolean → Union / Subtract / Intersect.", "Rename every part to the test's names."],
       practice=["Hollow", "box minus box", "Boolean"],
       quiz=[("To make a hollow cube from two boxes, you…", ["Union them", "Subtract the inner box from the outer", "Intersect them", "Loft them"], 1, "Outer minus inner = hollow.")]),
 ]),
 dict(id="asm", title="Assemblies", blurb="Mates, mechanical relationships and positioning parts.", lessons=[
  dict(id="as1", title="Fix the base, then mate",
       text="<p>The assembly COM is measured from the assembly origin, so the <b>first part's position</b> decides everything. Read the note: 'origin at the bottom center of the base', 'front-left leg at the origin', 'y-axis up'. Fix (or fasten to origin) that part exactly as stated.</p><p>Then use <b>fastened</b> mates for rigid joints, <b>revolute</b> for pins, <b>slider</b> for rails, and set any angle the drawing gives.</p>",
       steps=["Insert the base part and fix it, or fasten its mate connector to the origin.", "Insert the next part and mate it with fastened/revolute/slider as the drawing shows.", "Set angles and offsets ('25°', 'flush').", "Open Mass properties for the assembly and read the COM."],
       practice=["Mating", "mates", "Assembly", "assembly"],
       quiz=[("All three COM axes are off by a lot. Check first…", ["Fillets", "The base part's position at the origin", "Text font", "Chamfers"], 1, "If every axis is wrong, the origin or base placement is wrong."),
             ("Only Z is off. Likely cause?", ["Wrong material on one part", "A mate that positions parts along Z", "Wrong units", "Nothing"], 1, "One axis off → a mate along that axis.")]),
  dict(id="as2", title="Provided parts and instances",
       text="<p>Many tests give 'provided' parts (a base, a cup, bolts). Copy the test document first, then insert your parts into its assembly. Several identical parts (4 feet, 50 staples) are <b>instances</b>: count them, because each one adds to the assembly mass.</p>",
       steps=["Make a copy of the provided document.", "Insert your parts (Insert → Part studio → part).", "Add the correct number of instances.", "Check every part's volume and material before you check the COM."],
       practice=["Provided", "provided", "instances"],
       quiz=[("The drawing says 4× Tripod Feet. Your assembly has 1. The COM will be…", ["Correct", "Wrong, because mass distribution changes", "Only the mass changes", "Onshape fixes it"], 1, "Missing instances shift the COM too.")]),
 ]),
 dict(id="ana", title="Engineering Analysis", blurb="Mass, volume, center of mass, density and the math behind them.", lessons=[
  dict(id="an1", title="Volume, mass and density",
       text="<p>Under the 2027 rules each part is scored on its <b>volume</b>: Mass properties shows it for the selected part, in the document's units. Volume depends only on geometry, so a wrong volume means a missing or extra feature, a wrong dimension or wrong units: 1 in³ = 16.387 cm³ = 16,387 mm³, and 1 yd³ = 46,656 in³.</p><p>Materials still matter: the assembly's center of mass is mass-weighted, and Onshape computes mass as volume × the material's density. Wrong material → the part's volume is still right but the COM moves.</p><p>Weekday Weekend's checkers still ask for mass at 1020 kg/m³ = 1.02 g/cm³: mass (g) = volume (cm³) × 1.02.</p>",
       steps=["Assign the material named in the title block (it decides the COM).", "Select the part and read Volume in Mass properties.", "Off by ~16,387× → mm³ vs in³. Off by 1,000× → cm³ vs mm³. Off by ~46,656 → yards vs inches."],
       practice=["Volume", "volume", "Mass", "mass", "Units", "units", "yards"],
       quiz=[("A part is 12.0 cm³ in a 1020 kg/m³ material. Mass?", ["12.24 g", "1.224 g", "12,240 g", "122.4 g"], 0, "12.0 × 1.02 = 12.24 g."),
             ("Your volume is 16,387× the key. Most likely…", ["Wrong material", "You read in³ but the key is in mm³ (or the reverse)", "Missing fillet", "Wrong COM"], 1, "1 in³ = 16,387 mm³. Type the unit with your answer and the checker converts it.")]),
  dict(id="an2", title="Center of mass of an assembly",
       text="<p>The assembly COM is the mass-weighted average of each part's COM: <b>x̄ = Σ mᵢxᵢ / Σ mᵢ</b>. That's why the heaviest part matters most: if your steel inlet is wrong, the COM is wrong even when the light parts are perfect.</p><p>Use the calculator below to see how one part's mass moves the COM.</p>",
       steps=["Check each part's volume and material first.", "Then position check: is the heavy part where the drawing puts it?", "Then the COM."],
       practice=["center of mass", "COM"],
       quiz=[("Two parts: 2 kg at x=0, 1 kg at x=3. COM x?", ["1.5", "1", "2", "3"], 1, "(2·0 + 1·3)/3 = 1."),
             ("Which part affects the COM most?", ["The smallest", "The heaviest", "The last one inserted", "The one with most fillets"], 1, "COM is mass-weighted.")]),
 ]),
 dict(id="draw", title="Technical Drawings", blurb="Orthographic projection, isometric views, sections, dimensions and standards.", lessons=[
  dict(id="dr1", title="Reading the views",
       text="<p>Engineering drawings use <b>third-angle projection</b> in the US: the top view is above the front view and the right view is to its right. Hidden lines (dashed) show edges you can't see. The isometric view isn't for measuring. It shows you the shape.</p><p>Always read the <b>title block</b> first: units, material, scale and notes.</p>",
       steps=["Title block: units, material, scale, notes.", "Isometric: understand the shape.", "Front/top/right: find every dimension.", "Sections and details: inside features and small features."],
       practice=["drawing", "Read", "views"],
       quiz=[("In third-angle projection the top view is…", ["Below the front view", "Above the front view", "Left of the front view", "Not shown"], 1, "Third angle: top above, right to the right."),
             ("What should you read first?", ["The isometric", "The title block", "The biggest dimension", "The assembly"], 1, "Units and material traps live in the title block.")]),
  dict(id="dr2", title="Section and detail views",
       text="<p>A <b>section view</b> (A–A) shows the part cut along the line marked A on another view; hatching marks the cut solid. It's the best place to find wall thicknesses, bores and pocket depths. A <b>detail view</b> (B) is an enlarged circle of a small area. Check its scale (2:1, 8:1).</p><p>Notes like <i>'fillets removed for clarity'</i> mean the fillets exist but aren't drawn.</p>",
       steps=["Find the cutting line on the parent view and note the arrow direction.", "Hatched areas are solid; blank areas inside are holes or pockets.", "Detail views: read the scale and take dimensions only from their labels."],
       practice=["Section", "section", "Detail"],
       quiz=[("Hatching in a section view means…", ["Hidden lines", "Cut solid material", "A fillet", "A thread"], 1, "Hatch = solid that the cutting plane passed through."),
             ("A detail at 8:1 shows a 2 mm feature. Its true size is…", ["16 mm", "2 mm", "0.25 mm", "8 mm"], 1, "Dimensions are true sizes; the scale is only for the picture.")]),
 ]),
 dict(id="comp", title="Competition Strategy", blurb="How Engineering CAD is run and scored, and how to use your 50 minutes.", lessons=[
  dict(id="cs1", title="How the event is scored",
       text="<p>Each part and the assembly are scored on accuracy (each part's volume under the 2027 rules, then the assembly's COM), with points lost for wrong names. Ties are broken by time. Read the official Student Guide and Event Supervisor Guide in Resources so you know exactly what earns points.</p><p>The plan that wins: <b>bank easy parts first</b>, check each one's volume right away, then spend what's left on the hard part and the assembly.</p>",
       steps=["Read the whole packet (2 min).", "Order the parts easiest → hardest, leaving the heaviest/most-COM-critical one late but not last.", "Check each part's volume the moment it's done.", "Leave 8–10 minutes for the assembly."],
       practice=["test"],
       quiz=[("You have 6 minutes left and the assembly isn't started. Best move?", ["Keep perfecting the last part's fillets", "Insert parts and mate them; a rough assembly scores more than none", "Re-check units", "Stop"], 1, "Assembly points are worth taking even when rough.")]),
 ]),
]

# ---------------------------------------------------------------- Resources found online
RESOURCES = [
 ("Official event material", [
   ("Science Olympiad · Engineering CAD C", "https://www.soinc.org/engineering-cad-c", "Event page with rules, guides and the practice library."),
   ("Engineering CAD Student Guide", "https://docs.google.com/document/d/1U2XgVUjmnkY52nBmyOppyfbgicmpZh1Qk6EnK_JTIqg", "How the event runs and how you submit."),
   ("Event Supervisor Guide", "https://docs.google.com/document/d/17zjDbfZBNBaCVKD2eEp0qvFWEn8UNCQU5BtDM3UTTAA", "How tests are written and scored."),
   ("Coaches Guide", "https://docs.google.com/document/d/1RX2P9zDOrl9qSLELthps4yP3V33ErP7UVduvliyI9II", "Practice plans and setup."),
   ("Practice Exam Library (17 Onshape models)", PEL_GUIDE, "Submission and answer-key documents for every model. Sign in to Onshape to open them. All 17 are in this site's calendar and library."),
   ("Onshape Grading App", "https://cad.onshape.com/appstore/apps/Utilities/6842eb43b70de1118a074cd8", "The app supervisors use to grade submissions."),
   ("Onshape × Science Olympiad", "https://www.onshape.com/en/education/science-olympiad", "Onshape's event page."),
 ]),
 ("Videos", [
   ("Engineering CAD webinar", "https://www.youtube.com/watch?v=oU_WN7ukc00", "Official overview."),
   ("Engineering CAD webinar 2", "https://youtu.be/cRewspCH_qE", "Second official session."),
   ("Onshape for beginners", "https://www.youtube.com/watch?v=N9nfTjN2o84", "Start here if Onshape is new."),
 ]),
 ("Practice and challenge sites", [
   ("Weekday Weekend Workshop", "https://weekdayweekend.net/workshop.html", "64 single parts with built-in mass checkers and leaderboards. In your calendar."),
   ("SOLIDWORKS Model Mania archive", "https://blogs.solidworks.com/products/solidworks/26-years-of-model-mania/", "25 years of speed-modeling drawings with solution videos. Phase 1 parts are in your calendar. Skip Phase 2 (simulation)."),
   ("Onshape 2021 speed-modeling challenge", "https://cad.onshape.com/documents/09f6223d8ed153cd01f3323d/w/3aad15c58c38ca8fcb730ba0/e/7fcdeb163472720c2d8984eb", "A flexible shaft coupling: two hubs with jaws, a cross-shaped middle piece and two set screws."),
   ("TooTallToby practice models", "https://tootalltoby.com/practice/", "15 tiers of speed-modeling practice with mass answers. Personal use only (link, not copied here). Try the free sample first: tootalltoby.com/practice/sample/."),
 ]),
 ("Learning", [
   ("Onshape Learning Center", "https://learn.onshape.com", "Free self-paced courses with exercises."),
   ("scio.ly Engineering CAD guide", "https://www.scio.ly/guides/engineering-cad", "Study guide with a 13-question self-check."),
   ("SciOly Wiki · Engineering CAD", "https://scioly.org/wiki/index.php/Engineering_CAD", "Community notes and past-test discussion."),
   ("NASA: Engineering Working Drawing Basics (PDF)", "https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Engineering+Working+Drawing+Basics.pdf", "Projection, sections and dimensioning."),
 ]),
]


# ---------------------------------------------------------------- Practice Exam Library: checked in Onshape (signed in) on 2026-12-08
# User-created parts in submission-tab order: (name, material, answer-key mass). Masses come from each answer-key document's
# Mass properties, in that document's units; the assembly mass and COM include the provided parts.
# "given" = parts already placed in the submission document's assembly; "add" = Standard Content you insert yourself.
PEL_DATA = {
 "caution": dict(mu="lb", lu="in", parts=[("Sign Post Bottom", "Carbon Steel", 1.830919), ("Triangular Sign", "Aluminum - 5052", 0.1257659)],
                 asm=(2.024762, (-1.0, -1.0397, 0.9515)), given="the sign post and two 1/4-20 × 0.75 socket button head cap screws"),
 "signpost": dict(mu="lb", lu="in", parts=[("Sign Post Bottom", "Carbon Steel", 3.425467), ("Octagonal Sign", "Aluminum - 5052", 0.3024883)],
                  asm=(3.989999, (1.0, -1.0488, 1.5937)), given="the sign post",
                  add="two 1/4-20 × 0.75 socket button head cap screws (Insert → Standard Content)"),
 "testtube": dict(mu="lb", lu="in", parts=[("Stand Top", "Nylon", 0.0286496), ("Test Tube", "Glass", 0.01683542), ("Side Clip", "Nylon", 0.009789385)],
                  asm=(0.0890378, (2.3612, -1.3877, 2.0269)), given="the beaker stand and the large test tube", origin="Division B Nationals 2025"),
 "bitset": dict(mu="lb", lu="in", parts=[("5mm Hex Security Bit", "Carbon Steel", 0.01371378), ("FH2 Bit", "Carbon Steel", 0.01276295),
                ("4mm Square Ball End Bit", "Carbon Steel", 0.01390493), ("Bit Extender", "Carbon Steel", 0.03757777), ("PH1 Bit", "Carbon Steel", 0.01051703)],
                asm=(0.1016784, (1.1168, 0.2945, 0.725)), given="the bit holder"),
 "caster": dict(mu="lb", lu="in", parts=[("Caster Side Plate", "Aluminum - 6061", 0.1603829), ("Caster Wheel", "Carbon Steel", 0.8688501)],
                asm=(2.148262, (-2.0, -0.75, 1.2095)), given="the caster axle and base plate", count="the side plate is used twice"),
 "monitor": dict(mu="lb", lu="in", parts=[("Swivel", "Steel", 0.3328221), ("Stand", "Aluminum", 0.6107783), ("Monitor Holder", "Steel", 0.2477393),
                 ("Swivel Holder", "Aluminum", 0.1586162)], asm=(2.047212, (2.0, -2.9071, 7.1919)), given="the base and the stand holder"),
 "mic": dict(mu="lb", lu="in", parts=[("Mic Arm", "Aluminum", 0.1057808), ("Mic Base", "Carbon Steel", 0.9441347)],
             asm=(1.342565, (-1.022, -1.6322, 1.611)), given="the microphone, play and pause buttons and two thumbscrews"),
 "lamp": dict(mu="lb", lu="in", parts=[("Lamp Shade Mount", "Steel", 0.009232582), ("Metal Frame", "Steel", 0.03626543), ("Lightbulb Holder", "ABS", 0.1106752),
              ("Light Bulb", "Glass", 0.07850216)], asm=(0.3913109, (1.0111, 1.0111, 11.5777)), given="the lamp base, lamp shade, thumb screw and a #8-36 hex lock nut"),
 "jack": dict(mu="lb", lu="in", parts=[("Jack Stand Tube", "Carbon Steel", 1.060017), ("Jack Stand Saddle", "Carbon Steel", 0.7504426), ("Jack Stand Pin", "Carbon Steel", 0.389212)],
              asm=(2.699671, (2.4999, -2.6164, 6.2752)), given="the jack stand base"),
 "vblock": dict(mu="lb", lu="mm", parts=[("Pin", "Lead", 0.0616005), ("Clamp", "Hardened Carbon Steel", 0.1302253), ("V-Block", "Hardened Carbon Steel", 0.9413703)],
                asm=(1.679785, (43.3677, 35.3134, 27.2025)), given="the table and four 1/4-20 bolts"),
 "glue": dict(mu="g", lu="mm", parts=[("Screw Knob", "Nylon", 3.787229), ("Fixed Jaw", "Nylon", 17.96154), ("Fixed Jaw Tip", "Nitrile", 1.124186), ("Moving Jaw", "ABS", 8.42275)],
              asm=(52.23554, (28.6337, 7.6724, 100.4099)), given="the main clamp beam, adjustable screw and steel pin",
              origin="the full version of the Wichita Heights 2026 small clamp"),
 "arbor": dict(mu="lb", lu="in", parts=[("Anvil", "Carbon Steel", 2.287307), ("Handwheel", "Brass", 3.433155), ("Handwheel Handle", "Stainless Steel", 0.3275802)],
               asm=(14.36683, (-1.7665, -3.4472, 6.4234)), given="the press base, front and ram",
               add="four 1/4-20 × 1 socket head cap screws (Insert → Standard Content)"),
 "ujoint": dict(mu="lb", lu="in", parts=[("U-Joint Arm", "Carbon Steel", 0.4453633), ("U-Joint Hub", "Cast iron", 0.2320447)],
                asm=(1.274398, (-0.5, -3.8964, 0.5)), given="the fixed mount and four axle pins", count="the arm is used twice"),
 "piston": dict(mu="lb", lu="in", parts=[("Crank Arm", "Carbon Steel", 1.428563), ("Rod Arm", "Hardened Carbon Steel", 0.6504234), ("Piston", "Stainless Steel", 3.245536),
                ("Crank Pin", "Hardened Alloy Steel", 0.07193358)], asm=(9.100587, (2.0, -2.0, 6.0162)), given="the fixed base and piston pin",
                count="the crank arm is used twice"),
 "toggle": dict(mu="g", lu="in", parts=[("Plunger", "Stainless Steel", 21.26602), ("Rubber Cap", "Nitrile", 1.153398), ("Short Linkage Pin", "Carbon Steel", 1.218406),
                ("Bottom Handle Arm", "Carbon Steel", 17.02096), ("Top Handle Arm", "Carbon Steel", 17.02096), ("Linkage Piece", "Carbon Steel", 15.13159)],
                asm=(91.91846, (0.9655, -1.1507, 0.6772)), given="the base, handle, stopper pin, long linkage pin and a #8-32 screw",
                count="the short linkage pin is used twice", origin="the full version of the Boyceville 2025 toggle clamp"),
 "valve": dict(mu="lb", lu="in", parts=[("Flange", "Aluminum - 6061", 0.3932653), ("Handle Spacer", "Carbon Steel", 0.1767747), ("Handle", "Carbon Steel", 0.146656)],
               asm=(2.176673, (0.4163, -0.9424, 2.0178)), given="the valve body and its top", count="the flange is used three times"),
 "extruder": dict(mu="lb", lu="in", parts=[("Extruder Body", "Aluminum", 0.0589771), ("Tension Arm", "Aluminum", 0.03199406), ("Press-Fit Connector", "Carbon Steel", 0.01156418),
                  ("Drive Wheel", "Bronze (8-14% Sn)", 0.01076532)], asm=(0.1458197, (0.5282, -1.7026, 0.8533)),
                  given="the stepper motor, bearing, spring and four screws", origin="the Division C Nationals 2025 test"),
}


# ---------------------------------------------------------------- CAD Academy: lessons added 2026-12-08 so every technique in the
# calendar's tests has a lesson. Appended to the course with the same id, in this order.
ACADEMY_MORE = {
 "sketch": [
  dict(id="sk4", title="Construction lines, mirror and offset",
       text="<p><b>Construction geometry</b> (press <b>Q</b> to toggle a line to construction) helps you place things without becoming part of the profile: a centerline to mirror about, a circle that bolt holes sit on, a box that a numeral must fit inside.</p><p><b>Mirror</b> in a sketch copies half a symmetric profile across a construction line and keeps both halves linked. <b>Offset</b> copies a chain of edges at a set distance. That's how you get an even wall from one outline (a bent body, a spout, a flat-bar handle).</p>",
       steps=["Draw a construction centerline through the origin on the symmetry axis.", "Sketch one half of the profile and fully define it.", "Select that half and use <b>Mirror</b>, picking the centerline.", "For a thin wall: draw one edge of the shape, then <b>Offset</b> it by the thickness and close the ends with short lines."],
       practice=["symmetric", "Thin", "thin", "bent", "@miniphone", "@carmel"],
       quiz=[("You need a 3 mm wall that follows a curvy outline. Fastest sketch tool?", ["Spline twice", "Offset the outline by 3 mm", "Draw it freehand", "Use text"], 1, "Offset keeps the wall exactly 3 mm everywhere."),
             ("A construction line in the sketch…", ["Becomes a solid edge", "Guides placement but isn't part of the profile", "Deletes the sketch", "Sets the material"], 1, "Construction geometry is a helper; extrude ignores it.")]),
  dict(id="sk5", title="Splines and rule-based sketches",
       text="<p>A <b>spline</b> is a smooth curve through points. Use it only when the drawing gives points or a free-form shape (MIT's squiggle hand and curvy clock face). If the drawing gives a radius or rho, use an arc or a conic instead, because a spline can't hit an exact radius.</p><p>Some tests give a <b>rules box</b> instead of dimensions, like MIT's Roman numerals: 'fit in a 0.700 square', 'minimum gap 0.100', 'X and I are symmetric'. Turn each rule into a constraint: a construction square, <b>equal</b> and <b>symmetric</b> constraints, and gap dimensions.</p>",
       steps=["Spline: place the points at their dimensioned coordinates, then dimension each point to the origin.", "Rules box: read every rule before you draw anything.", "Draw a construction square at the given size and position for each numeral.", "Build the strokes inside it with equal, parallel and symmetric constraints, then the gap dimensions."],
       practice=["spline", "numeral", "Swiss", "@mit"],
       quiz=[("The drawing says R1.700. Spline or arc?", ["Spline", "Arc: a spline can't hold an exact radius", "Either", "Conic"], 1, "Exact radius → arc."),
             ("A rule says 'X and I are symmetric both ways'. Which constraint enforces it?", ["Fix", "Symmetric about construction centerlines", "Tangent", "Coincident to origin only"], 1, "Symmetric constraints keep both halves equal as you size them.")]),
 ],
 "part": [
  dict(id="pm4", title="Revolve deep dive: steps, spheres, cones and rings",
       text="<p>Most round parts are one revolve of the right profile. A <b>stepped</b> part (a cup lid, a valve insert) is a staircase profile from the section view. A <b>sphere</b> is a half circle closed by the axis (the snowman is three of them, overlapping). A <b>cone</b> is a slanted line. A <b>ring</b> with an elliptical cross-section (MVSO's O) is an ellipse sketched away from the axis.</p><p>A <b>revolve cut</b> makes grooves and chamfered edges. A hex nut's chamfered corners come from revolve-cutting a 30° triangle around the nut's axis.</p>",
       steps=["Sketch the half-profile from the section view on a plane that contains the axis.", "Draw a construction line on the axis and pick it as the revolve axis.", "Spheres and rings: the profile must not cross the axis (touching is fine for a sphere).", "Grooves and chamfers: sketch the cut shape and <b>Revolve → Remove</b>."],
       practice=["revolve", "Revolved", "sphere", "cone", "ring", "@hh26", "@nv", "@mvso", "@atx"],
       quiz=[("A snowman of three balls is fastest as…", ["Three extrudes", "One revolve of three overlapping arcs closed by the axis", "A loft", "A sweep"], 1, "One sketch, one revolve, all three spheres."),
             ("A ring's elliptical profile sits…", ["On the axis", "Away from the axis, not crossing it", "In the top plane only", "Anywhere; it doesn't matter"], 1, "A profile crossing the axis makes an invalid revolve.")]),
  dict(id="pm5", title="Extrude end conditions and two-view modeling",
       text="<p>An extrude can end <b>blind</b> (a set depth), <b>symmetric</b>, <b>up to next</b>, <b>up to face</b> or <b>through all</b>, and it can go in a <b>second direction</b>. Picking 'up to face' or 'through all' means you don't have to work out a depth, and the feature stays right if you change something.</p><p><b>Two-view modeling</b> is the fastest way to do blocky parts (clamp jaws, stands, brackets). Extrude the outline from the view with the most detail, then cut away what the other view doesn't show (its outline as a 'through all' remove).</p>",
       steps=["Find the view with the most detail and extrude its outline through the part's full depth.", "Sketch the second view's outline on the perpendicular plane.", "Extrude it as <b>Remove → Through all</b>, flipping the side if needed, to trim the block.", "Add holes and fillets last."],
       practice=["Extrude", "extrude", "prism", "jaw", "Jaw", "@miniphone", "@pel_glue", "@pel_jack"],
       quiz=[("A hole must go all the way through, whatever the part's thickness. End condition?", ["Blind 10 mm", "Through all", "Up to next twice", "Symmetric"], 1, "Through all can't come up short."),
             ("Two-view modeling means…", ["Modeling two parts", "Extruding one view, then cutting the other view's outline", "Two sketches on one plane", "A loft between views"], 1, "Two silhouettes intersect to give the part.")]),
  dict(id="pm6", title="Holes, bolt circles and hole callouts",
       text="<p>Use the <b>Hole</b> feature for anything drilled: it does simple, <b>counterbore</b> and <b>countersink</b> holes, places one at every sketch point you give it, and can be <b>tapped</b> to a standard size. A tapped hole is cut at the <i>tap-drill</i> diameter, not the screw size, so match what the drawing and key expect.</p><p>A <b>bolt circle</b> (4X Ø19 on a Ø152 flange) is one hole plus a circular pattern, or sketch points on a construction circle. A square pattern labeled '41.70 TYP' means the same spacing in both directions. 'Ø23 ⌴ to center' means the bore goes to the part's centerline.</p>",
       steps=["Sketch points where the holes go (center them with dimensions or a construction circle).", "Hole feature: pick the style, diameter and depth (or Through), then the points.", "For 4X, 6X…: make one, then a circular pattern with equal spacing, or put all the points in one sketch.", "Counterbore/countersink: enter the second diameter and depth (⌴) or angle (⌵) from the callout."],
       practice=["hole", "Hole", "bolt", "counterbore", "tapped", "@rsoi", "@lasso", "@uc"],
       quiz=[("'4X Ø11.00 THRU' means…", ["One Ø11 hole 4 mm deep", "Four Ø11 holes through the part", "A Ø4 hole", "Eleven holes"], 1, "4X = four places; THRU = all the way through."),
             ("⌴ in a hole callout is a…", ["Countersink", "Counterbore", "Thread", "Chamfer"], 1, "⌴ counterbore (flat-bottomed); ⌵ countersink (cone).")]),
  dict(id="pm7", title="Bent and tapered parts",
       text="<p>Bent strips (nail-clipper blades, a phone-stand body, a flat-bar valve handle) are a <b>thin profile</b> drawn in the side view and extruded to width. Sketch one edge of the bend path, <b>offset</b> it by the thickness, close the ends, then extrude. Inside and outside bend radii differ by exactly the thickness.</p><p>If the strip <b>tapers</b> in the top view, extrude it at full width first, then cut the taper from the top view as a 'through all' remove. When a bend isn't parallel to any main view, the drawing shows it in an <b>auxiliary view</b>.</p>",
       steps=["In the side view, trace the strip's centerline or one edge with lines and tangent arcs.", "Offset by the thickness and close both ends.", "Extrude to the width shown in the top or front view.", "Cut tapers, slots and holes from the other views."],
       practice=["Bent", "bent", "taper", "Handle", "Spout", "Faucet", "@rsoi", "@carmel"],
       quiz=[("A 2 mm strip bends with an inside radius of R3. Outside radius?", ["R3", "R5", "R1", "R6"], 1, "Outside = inside + thickness."),
             ("The strip narrows from 20 to 12 mm along its length. Best approach?", ["Loft", "Extrude at 20 mm, then cut the taper from the top view", "Sweep", "Shell"], 1, "Full-width extrude, then a two-view cut.")]),
  dict(id="pm8", title="Ribs, pockets and organic shapes",
       text="<p>Curvy, ribbed parts (a suspension wishbone, a knuckle, a clock body) look hard but are usually: <b>outline → extrude → pocket → fillet</b>. Extrude the outer outline, then cut pockets from the face (often an offset of the outline) to leave walls and ribs. Onshape's <b>Rib</b> feature turns sketch lines into ribs of a set thickness.</p><p>Fillet strategy decides whether organic parts work. Do the large fillets first, select whole edge chains (tangent propagation), and if a fillet fails, try a smaller radius or move it earlier or later in the list. Notes like 'all unspecified fillets R7' apply to every sharp edge left.</p>",
       steps=["Extrude the outer outline to its thickness.", "Sketch the pockets on the face: offset the outline inward by the wall thickness, leave the rib widths.", "Cut the pockets to the depth from the section view.", "Fillet: big radii, then small ones, then the 'all unspecified' radius."],
       practice=["rib", "pocket", "organic", "Wishbone", "Knuckle", "Body", "@gull", "@mit", "@rsoi"],
       quiz=[("A fillet keeps failing on a ribbed part. First thing to try?", ["Delete the part", "Smaller radius or a different position in the feature list", "Change the material", "Change units"], 1, "Fillet failures are usually radius-too-big or order problems."),
             ("'All unspecified fillets R7' means…", ["Only the labeled ones", "Every sharp edge without its own radius gets R7", "Nothing", "Chamfers only"], 1, "It's an instruction for all remaining edges.")]),
  dict(id="pm9", title="Angled walls: draft or sketched angles",
       text="<p>Walls that lean have two possible sources. If the drawing dimensions the angle on a <b>profile</b> (87°, 110° on a stapler frame), just draw it in the sketch and extrude. If a whole set of walls leans by a few degrees from a pull direction (a sink basin, a molded cover), use the <b>Draft</b> feature, or the draft option inside Extrude.</p><p>Order matters: outer shape → <b>draft</b> → <b>shell</b> → details → fillets. Shelling a drafted body keeps the walls an even thickness.</p>",
       steps=["Angle given in a section/profile: sketch it with an angle dimension.", "Angle given as 'draft 5°': model straight walls, then Draft with the neutral plane and pull direction from the drawing.", "Shell after drafting.", "Check one wall angle with the Measure tool."],
       practice=["draft", "Draft", "angled", "Angled", "walls", "@lasso", "@carmel", "@miniphone"],
       quiz=[("Drawing shows 87° between the floor and a wall in Section A–A. Easiest method?", ["Draft feature", "Sketch the 87° in the profile and extrude", "Loft", "Fillet"], 1, "The angle is in the profile, so sketch it."),
             ("Draft before or after shell?", ["After", "Before", "Doesn't matter", "Instead of shell"], 1, "Draft first, then shell for even walls.")]),
 ],
 "adv": [
  dict(id="ad3", title="Mirror and symmetry",
       text="<p>If half a part is a mirror image of the other half, model half and <b>Mirror</b> it (part or features) across a plane. Better still, sketch symmetric profiles centered on the origin and extrude <b>symmetric</b>, so the part is centered and the COM lands on the origin where the drawing expects it.</p><p>Left and right parts that are mirror images are <i>different parts</i> with the same mass. Two identical parts (top and bottom handle arms) can be the same model inserted twice.</p>",
       steps=["Look for a centerline (long dash-dot line) on the drawing. That's your symmetry plane.", "Put the symmetry plane on Front, Top or Right so you can mirror across it.", "Model one side, then Mirror the features or the part.", "Check: the part's COM should sit on the symmetry plane."],
       practice=["symmetric", "Mirror", "mirror", "@pel_toggle", "@lasso", "@mvso"],
       quiz=[("A symmetric part's COM should lie…", ["Anywhere", "On its symmetry plane", "At a corner", "At the top"], 1, "Symmetry puts the COM on the mirror plane."),
             ("The dash-dot line through a view is a…", ["Hidden line", "Centerline (symmetry or axis)", "Cutting plane", "Break line"], 1, "Dash-dot = centerline.")]),
  dict(id="ad4", title="Reference planes and angled features",
       text="<p>Not every feature starts on Front, Top or Right. Create a <b>Plane</b>: <i>offset</i> from a face, at an <i>angle</i> to a line (line-angle), through <i>three points</i>, or <i>normal to a curve</i> (for sweep profiles). Angled struts, a lever arm at 35° and a notch at 40° all start on a plane like that.</p><p>You can also sketch straight on any flat face of the part. Press <b>N</b> to look straight at the sketch plane.</p>",
       steps=["Plane feature → pick the type (offset, line angle, three point, point normal).", "Line angle: pick an edge or sketch line as the hinge and type the angle from the drawing.", "Sketch on the new plane and extrude (often 'up to next' or 'through all').", "Hide the plane once the feature is done."],
       practice=["angled", "Angled", "strut", "35°", "25°", "40°", "@mvso", "@gull", "@pel_mic"],
       quiz=[("A strut leaves the base at 30°. Where do you sketch its cross-section?", ["Top plane", "A plane at 30° (line-angle) normal to the strut", "Front plane only", "Nowhere; use fillet"], 1, "Sketch the profile on a plane perpendicular to the strut's axis."),
             ("Sweep profiles are sketched on a plane that is…", ["Parallel to the path", "Normal to the path at its start", "The top plane", "Random"], 1, "Point-normal or curve-point plane at the path's start.")]),
  dict(id="ad5", title="Pattern recipes: teeth, tabs, spokes and staples",
       text="<p>Most counting features in these tests fit four recipes:</p><ul><li><b>Circular, full circle</b>: spokes ×6, bolt circles, a 120-tooth knurl. Model one, pattern with equal spacing.</li><li><b>Circular, partial</b>: notches at 40°/20° spacing. Set the angle, not 360.</li><li><b>Linear</b>: finger-joint tabs, serrations, 50 staples, heat-sink fins. Count instances and work out the pitch (n items have n−1 gaps).</li><li><b>Mirror + pattern</b>: tabs on opposite edges.</li></ul><p>Pattern the <b>feature</b> (the cut or the boss), not the part, so later edits carry through.</p>",
       steps=["Model one tooth, tab or hole and nothing else.", "Find the count on the drawing (6X, 120 teeth, 'pattern 5×').", "Circular: axis, count, 360° equal spacing (or the given angle). Linear: direction, count, spacing.", "Zoom in and count a section of the result against the drawing."],
       practice=["pattern", "Pattern", "teeth", "tabs", "staples", "spoke", "serration", "@atx", "@uc", "@lasso", "@hylas", "@pel_glue"],
       quiz=[("Tabs every 1.5 in along a 12 in edge, the first and last 0.75 in from the ends. How many?", ["7", "8", "9", "12"], 1, "(12 − 2×0.75)/1.5 + 1 = 8."),
             ("Notches 'at 40° spacing, 6×' cover…", ["360°", "200° (5 gaps × 40°)", "240°", "40°"], 1, "6 items, 5 gaps: 5 × 40° = 200° from first to last.")]),
  dict(id="ad6", title="Reuse: copy features, derive and tiny parts",
       text="<p>When two parts share a drawing (a truck's front and back wheels), build one, then reuse it. Select its features in the feature list, <b>copy</b>, click into the other part studio's list and <b>paste</b>; re-pick any reference that breaks. <b>Derived</b> brings a finished part into another part studio as a starting point.</p><p>Tiny parts drawn at 8:1 or 10:1 are modeled at <b>true size</b>. The scale only enlarges the picture. Read the dimensions, ignore how big it looks.</p>",
       steps=["Finish and check the first part completely.", "Copy its features and paste them into the second studio, or use Derived.", "Rename the new part to the test's name and assign its material.", "Tiny parts: type the dimensions as given. Zoom in to select edges."],
       practice=["Same drawing", "Reuse", "identical", "tiny", "Tiny", "@cu", "@pel_toggle"],
       quiz=[("A part drawn at 10:1 shows a 2.00 dimension. You model it as…", ["20.00", "2.00", "0.20", "200"], 1, "Dimensions are true size."),
             ("Front and back wheels use the same drawing. Fastest?", ["Model both from scratch", "Model one, copy its features into the other studio", "Skip the second", "Scale the first by 2"], 1, "Reuse saves minutes and guarantees the same mass.")]),
 ],
 "asm": [
  dict(id="as3", title="Mate types and mechanisms",
       text="<p>Pick the mate that matches the joint: <b>fastened</b> (rigid), <b>revolute</b> (a pin: rotates about one axis), <b>slider</b> (slides along one axis), <b>cylindrical</b> (slides and spins), <b>planar</b>, <b>ball</b>, plus <b>tangent</b> and <b>parallel</b> relations. Mates snap to <b>mate connectors</b>: the centers of holes, edges and faces.</p><p>Mechanisms (piston and crank, toggle clamp, U-joint, caster wheel) can move, so the COM depends on <b>where they stop</b>. Set the angle or distance the drawing shows (a mate's limits or offset), or use fastened mates in the shown position, so the assembly is locked where the key has it.</p>",
       steps=["Fix the base. Mate each moving part with the joint type from the drawing.", "Drag the mechanism to check it moves the way the real thing does.", "Lock the position the assembly drawing shows: set the mate's angle or offset, or fasten it there.", "Read the COM only after everything is locked."],
       practice=["mate", "Mate", "piston", "linkage", "toggle", "joint", "@pel_piston", "@pel_toggle", "@pel_ujoint", "@pel_caster", "@hh26"],
       quiz=[("A wheel spinning on an axle needs a…", ["Fastened mate", "Revolute mate", "Slider mate", "No mate"], 1, "One rotational freedom = revolute."),
             ("Your crank assembly's COM changes when you drag it. Before reading the COM you must…", ["Delete the crank", "Lock it at the position the drawing shows", "Change materials", "Nothing"], 1, "A moving mechanism has many COMs; the key is at one position.")]),
  dict(id="as4", title="Origins, orientation and given coordinates",
       text="<p>Tests pin the assembly down in words: 'origin at the bottom center of the base', 'y-axis is up', 'the clock faces −Y', 'centroid of the bottom rod fixed at −80, 0, −100'. Each one decides the COM numbers, so place the first part exactly.</p><p>Use a <b>fastened mate</b> between a mate connector on the part (at the stated point) and the assembly <b>Origin</b>, with translation offsets for given coordinates and rotation to fix 'y-up' or 'faces −Y'. Check with the view cube: the axes in the corner must match the drawing's.</p>",
       steps=["Read every placement note in the assembly drawing and test sheet.", "Put a mate connector on the part at the stated point (a face center, a hole center, a corner).", "Fasten it to the Origin; add offsets (X, Y, Z) and rotations as given.", "Look at the view cube and the COM signs: do they make sense?"],
       practice=["origin", "Origin", "y-up", "Y-up", "orientation", "@gull", "@mit", "@uc", "@nv"],
       quiz=[("'Y-axis up', but you built the assembly Z-up. The COM will…", ["Be correct", "Have Y and Z swapped (and maybe a sign flipped)", "Be zero", "Double"], 1, "Orientation swaps axes in the COM."),
             ("The COM's X sign is flipped compared with the key. Likely cause?", ["Wrong material", "The part faces the opposite way", "Missing fillet", "Wrong units"], 1, "A sign flip means a mirrored orientation.")]),
  dict(id="as5", title="Standard content: screws, nuts and pins",
       text="<p>Fasteners are rarely drawn. You insert them from <b>Insert → Standard content</b> in the assembly. Pick the standard (ANSI or ISO), type (socket head cap screw, button head, countersunk, hex lock nut, dowel pin), size (1/4-20, #8-32, M2×0.4) and length. They come with a material and mass, so a missing screw shows up in the assembly mass and COM.</p><p>They snap into holes by their mate connectors. Use one fastened mate per screw, and count the instances: '4X' means four.</p>",
       steps=["Read the BOM or the callout: type, size, length, quantity.", "Insert → Standard content → choose the standard, type and size.", "Drop it on the hole's mate connector (it snaps), set fastened.", "Repeat or copy for each instance, then check the assembly mass."],
       practice=["screw", "Screw", "bolt", "Standard", "nut", "@lasso", "@pel_signpost", "@pel_arbor", "@pel_caution", "@pel_lamp", "@pel_extruder"],
       quiz=[("The assembly COM is a little off and every part checks out. A likely cause?", ["Wrong font", "A missing standard-content screw or nut", "Fillets", "Nothing"], 1, "Fasteners add real mass, which moves the COM."),
             ("'M2×0.4×10' means…", ["2 in long", "Metric 2 mm thread, 0.4 mm pitch, 10 mm long", "10 screws", "A nut"], 1, "Size × pitch × length.")]),
 ],
 "ana": [
  dict(id="an3", title="Materials: finding, assigning and custom ones",
       text="<p>Every part needs the material from its title block: the 2027 rules score part volume, but the assembly's center of mass is mass-weighted, so a wrong material moves it. Onshape's names don't always match the drawing exactly ('Aluminum - 6061', '300 Series Stainless Steel'), so search part of the name. Select several parts in the parts list to assign one material to all of them.</p><p>If a material isn't in the library (Nitrile, Foamcore, Douglas Fir), you can make a <b>custom material</b> with the density from the drawing or key. No density given? Pick the closest and expect a small COM miss. The part's <b>volume</b> doesn't depend on the material at all.</p>",
       steps=["Right-click the part → Assign material → search part of the name.", "Shift-select parts that share a material and assign once.", "Not listed: create a custom material with the given density, or pick the closest.", "Check: mass ÷ volume should equal the density you expect."],
       practice=["material", "Material", "Nitrile", "Douglas Fir", "Glass", "@atx", "@pel_glue", "@nv"],
       quiz=[("Your part's mass is exactly 7.85/2.72 ≈ 2.9× the answer model's. Likely cause?", ["Units", "Steel assigned instead of aluminum", "Missing fillet", "Wrong COM"], 1, "A constant ratio equal to a density ratio means the wrong material. The volume is fine, but the assembly COM won't be."),
             ("The material isn't in Onshape's library. Best move?", ["Leave it blank", "Custom material with the given density (or the closest one)", "Use water", "Skip the part"], 1, "A blank material can score zero.")]),
  dict(id="an4", title="Units and document setup",
       text="<p>Set the <b>workspace units</b> before you sketch (Document menu → Workspace units): mm, inches, even <b>yards</b> (MVSO). You can still type any unit into a dimension, like '22 mm' in an inch document, and Onshape converts it.</p><p>Read where the key's units live: grams in a title-block WEIGHT box (ATX), ounce-mass in an answer sheet (UChicago), kg mass with an mm COM (GullSO). Convert once, at the end, with care.</p>",
       steps=["Title block: 'DIMENSIONS ARE IN…' and the material.", "Set workspace units to match before the first sketch.", "Mixed units on one drawing? Type the unit with the number.", "Mass properties: switch the display units to match the answer sheet."],
       practice=["Units", "units", "yards", "@mvso", "@atx", "@uc", "@gull"],
       quiz=[("A drawing in yards modeled in inches comes out…", ["Correct", "46,656× too light", "36× too heavy", "The same volume"], 1, "Each length is 36× too small, so volume is 36³ = 46,656× too small."),
             ("You need a 22 mm hole in an inch document. You type…", ["0.866", "22 mm", "22", "Change the whole document"], 1, "Onshape converts typed units.")]),
 ],
 "draw": [
  dict(id="dr3", title="Callouts and dimension notation",
       text="<p>The small symbols carry most of the information:</p><ul><li><b>Ø</b> diameter · <b>R</b> radius · <b>4X</b> four places · <b>TYP</b> the same everywhere similar · <b>THRU</b> all the way through.</li><li><b>⌴</b> counterbore · <b>⌵</b> countersink · <b>↧</b> depth · <b>EQ SP</b> equally spaced.</li><li>Parentheses = <b>reference</b> dimension (for information, already defined elsewhere).</li><li>A column of numbers measured from one line marked <b>.00</b> is <b>ordinate</b> (baseline) dimensioning. Every value is a distance from that datum, not from the previous feature.</li></ul><p>Tolerances (±0.05) don't change what you model: use the nominal value.</p>",
       steps=["Find the datum (.00) for ordinate dimensions and measure every value from it.", "Expand every '4X', '2X' and 'TYP' to all the places it applies.", "Hole callouts: diameter, then ⌴/⌵ second diameter, then ↧ depth or THRU.", "Ignore tolerances; model nominal sizes."],
       practice=["drawing", "callout", "@rsoi", "@lasso", "@atx", "@hh26"],
       quiz=[("Ordinate values 12.00, 27.50, 55.50 from a .00 line. Distance between the last two features?", ["55.50", "28.00", "27.50", "43.50"], 1, "55.50 − 27.50 = 28.00: each value is from the datum."),
             ("A dimension in parentheses (35.00) is…", ["Mandatory twice", "A reference dimension, already defined by others", "A tolerance", "In inches"], 1, "Reference dimensions are for information only.")]),
  dict(id="dr4", title="Auxiliary, detail and assembly drawings",
       text="<p>An <b>auxiliary view</b> looks straight at a slanted face so its true shape and size show (a bent valve handle). A <b>detail view</b> is a circled area enlarged (6:1 on a 120-tooth knurl). Dimensions are always true size.</p><p><b>Assembly drawings</b> show how parts go together: balloons point to parts, the <b>BOM</b> (bill of materials) lists each part, its quantity and often 'user-created' or 'provided'. <b>Exploded views</b> pull parts apart along their assembly direction. Notes and rules boxes (placement, origin, 'assume flush') are part of the spec.</p>",
       steps=["Auxiliary: find the slanted edge it's projected from; its dimensions are the true lengths and angles.", "Detail: match the letter (DETAIL A) to the circle on the parent view.", "Assembly: read the BOM quantities and which parts are provided.", "Read every note on the assembly sheet before mating anything."],
       practice=["Detail", "detail", "auxiliary", "Assembly", "@rsoi", "@atx", "@carmel", "@cu"],
       quiz=[("BOM says 'Flange, QTY 3'. Your assembly needs…", ["One flange", "Three flange instances", "Three different parts", "No flanges"], 1, "Quantity = instances."),
             ("Why does a drawing use an auxiliary view?", ["To look pretty", "To show a slanted face at true size", "To show hidden lines", "For the BOM"], 1, "Slanted faces are foreshortened in the main views.")]),
 ],
 "comp": [
  dict(id="cs2", title="Speed habits",
       text="<p>Speed comes from not redoing work. Read the whole drawing before the first sketch. Pick the view with the most information. Fully define every sketch so it can't move. Name each part as soon as you make it.</p><p>Learn the shortcuts you use every minute: <b>Shift+S</b> new sketch, <b>L</b> line, <b>C</b> circle, <b>R</b> rectangle, <b>D</b> dimension, <b>Q</b> construction, <b>N</b> look normal to the sketch, <b>Shift+E</b> extrude, <b>Shift+W</b> revolve. Press <b>?</b> in Onshape for the full list.</p>",
       steps=["Two minutes reading before you click anything.", "One sketch per main shape: big features first, small details last.", "Use the keyboard for sketch tools and dimensions.", "Name and assign the material the moment a part is done, then check its mass."],
       practice=["test"],
       quiz=[("Which saves the most time overall?", ["Faster mouse", "Reading the full drawing first so nothing gets redone", "Skipping materials", "Fewer dimensions"], 1, "Rework is the biggest time sink."),
             ("In Onshape, which key toggles construction geometry?", ["C", "Q", "N", "D"], 1, "Q toggles construction.")]),
  dict(id="cs3", title="Checking your work without a key",
       text="<p>At a tournament you usually can't see the key. Check against the drawing instead. Use the <b>Measure</b> tool on a few critical dimensions, a <b>section view</b> in Onshape to compare with the drawing's section, and Mass properties for a sanity check.</p><p>Quick estimate: treat the part as boxes and cylinders, get a rough volume, multiply by density. If Onshape's mass is 3× your estimate, something is very wrong (units or material). If it's 5% off, look for missing cuts.</p>",
       steps=["Measure the overall length, width and height against the drawing.", "Section view through holes and pockets; compare depths with the section on the drawing.", "Does the volume look right? A rough box estimate catches big misses.", "Count patterned features against the callouts."],
       practice=["Model Mania", "test"],
       quiz=[("A 50×20×10 mm aluminum block (2.7 g/cm³) is roughly…", ["2.7 g", "27 g", "270 g", "2.7 kg"], 1, "10 cm³ × 2.7 = 27 g."),
             ("Onshape says 300 g; your estimate is 30 g. Check first…", ["Fillets", "Units and material", "Text", "Colors"], 1, "A 10× miss is units or material.")]),
  dict(id="cs4", title="Submission checklist",
       text="<p>Points are lost to small things at the end. In the last few minutes, go through the list: every part <b>named</b> as the test names it, in the right tab; every <b>material</b> assigned; <b>units</b> right; the assembly has every part and every <b>instance</b>; provided parts not moved; volumes and COM <b>recorded</b> on the answer sheet if one is used; the document <b>shared</b> the way the supervisor asked.</p>",
       steps=["Names and tabs match the test.", "Materials on every part (look for 'no material').", "Assembly: count instances, nothing provided was moved.", "Write the numbers on the answer sheet and share the document as instructed."],
       practice=["test"],
       quiz=[("Two minutes left and your parts have no materials. Do what?", ["Start a new feature", "Assign materials: unassigned parts may score nothing", "Rename tabs", "Nothing"], 1, "Material is the cheapest points in the event."),
             ("Which can make a correct model score zero?", ["Extra fillets", "Wrong part name or missing share with the supervisor", "Using shortcuts", "Dark mode"], 1, "Submission rules decide whether your work is graded.")]),
 ],
}
for _C in ACADEMY:
    _C["lessons"].extend(ACADEMY_MORE.get(_C["id"], []))

# Which tests in the calendar use each lesson's technique (shown as links on the lesson).
LESSON_TESTS = {
 "sk1": ["hylas", "pel_caution", "uc"], "sk2": ["gull", "pel_toggle", "mit"], "sk3": ["nv", "miniphone", "mvso", "pel_caution", "pel_signpost", "pel_bitset", "atx"],
 "pm1": ["hylas", "hh26", "cu", "nv"], "pm2": ["rsoi", "atx", "gull", "mit"], "pm3": ["carmel", "cu", "atx", "mit", "lasso"],
 "ad1": ["hylas", "atx", "uc", "lasso", "pel_glue"], "ad2": ["cu", "mit"],
 "as1": ["nv", "uc", "gull", "mit"], "as2": ["hylas", "hh26", "cu", "nv", "carmel", "uc", "gull", "rsoi", "lasso"],
 "an1": ["mvso", "atx", "uc"], "an2": ["rsoi", "nv", "mit"], "dr1": ["hylas", "atx", "rsoi"], "dr2": ["hh26", "rsoi", "cu", "atx"], "cs1": [],
 "sk4": ["miniphone", "carmel", "rsoi"], "sk5": ["mit"], "pm4": ["hh26", "nv", "mvso", "atx", "cu", "pel_testtube", "pel_lamp"],
 "pm5": ["miniphone", "pel_glue", "pel_jack", "uc"], "pm6": ["rsoi", "lasso", "uc"], "pm7": ["rsoi", "carmel"],
 "pm8": ["gull", "mit", "rsoi"], "pm9": ["lasso", "carmel", "miniphone"], "ad3": ["pel_toggle", "lasso", "mvso"], "ad4": ["mvso", "gull"],
 "ad5": ["atx", "uc", "lasso", "hylas", "pel_glue"], "ad6": ["cu", "pel_toggle"],
 "as3": ["pel_piston", "pel_toggle", "pel_ujoint", "pel_caster", "hh26"], "as4": ["gull", "mit", "uc", "nv"],
 "as5": ["lasso", "pel_signpost", "pel_arbor", "pel_caution", "pel_lamp", "pel_extruder", "pel_toggle"],
 "an3": ["atx", "pel_glue", "nv", "pel_caution"], "an4": ["mvso", "atx", "uc", "gull"], "dr3": ["rsoi", "lasso", "atx", "hh26"],
 "dr4": ["rsoi", "atx", "carmel", "cu"], "cs2": [], "cs3": [], "cs4": [],
}

# ---------------------------------------------------------------- drawings of the tests that live in Onshape
# test id -> (kind, document, workspace, [(drawing, tab id)]), assembly first. "file" tabs are PDFs or images that open
# without an account; "tab" ones are Onshape drawings. Checked signed out on 2026-12-12.
DRAWINGS = {
 "haslett": ("file", "a295b97e93ed65a9df882476", "b2e443da244e3923d55f6d58", [("Assembly", "38431c70a99eb461aa91c6f0"), ("Plunger", "f4976440afe80aa808f8b2b5"), ("Barrel", "9f1db92079107d4fc8d58232")]),
 "westottawa": ("file", "23884e6055aa3c17413c86e8", "b95fd8a2dabe32c96f377b11", [("Assembly", "872aeadc0badb59d84e9c354"), ("Drawer", "673c7fc016a91880aee3cba8"), ("Handle", "f03e3374b8dbbe747f4493f6")]),
 "plymouth": ("file", "fcf9a5b6e15ac4cbd0915e0e", "2abc239fa97b47bbc998687f", [("Assembly", "69ed7b19dd0b6444760aa0fc"), ("Mirror Stand", "d6130b51fd3ba23c99f2aeaa"), ("Front Face", "925f83d3c462125b85e65ab4"), ("Back Face", "2d0d4eaa16b6a05765130c0f")]),
 "colthornet": ("file", "93826f9b64256415d32125cd", "9cdd81de57367826775b35f7", [("Assembly", "70bf331f7e1f489e808d0fd4"), ("Body", "0532b5e495a0db70fe7b2d03"), ("Outer Tape Holder", "b4b33ec28d6ad3e66432c23b"), ("Inner Tape Holder", "bd016ec07f40ad83c7659a81"), ("Tape", "a2ac33000145d35e2b65770d")]),
 "hatch": ("file", "a974a2b48bbeb61e5c873b61", "0a50e63c737cabf29001eda1", [("Assembly", "a7bbf53dfb045d088f05df2f"), ("Flipper Bracket", "142473efad6f30b096eb6012"), ("Flipper", "c1ee498f589acced7d511d3b"), ("Mount Plate", "9635af608e07ca814ed9d878")]),
 "greatoak": ("file", "5ee97614b767648248f69f91", "245a7887a89e9f2aa38d42d2", [("Assembly", "e898f1707e5dc16a486e1432"), ("TFA", "070cfa3d55073cb398f80377"), ("Stabilizer", "a961739db1e948ae41eb4f30"), ("PH", "889d70a065d7d3dd12ecc099"), ("CI", "f983472d24e732d74999e35c"), ("CFA", "57fcd545994d728af3ac63e6"), ("Base", "3512c276120e90b832907398")]),
 "mason": ("file", "5f8ba9ce2ca52940a31c36b3", "b2c78ce232399c0f5c7d4ccd", [("Assembly", "6bbce28baff773f15b73e8a6"), ("Body", "5ef9ec07a33177959392eb34"), ("Upper Arm", "a927ad2c2b2bb541abc752f0"), ("Lower Arm Left", "e4dab7e1f2e74c2978751600"), ("Lower Arm Right", "e0493d7a49d4b5cb58475922"), ("Legs", "6395f872889d5b937448b586"), ("Handle", "566d7ad0d3ef066a54576ff7"), ("Seat", "ada4502b36108bd444ea2b5e"), ("Arm Mount", "154e012168146f0ad71345a4")]),
 "iolani": ("file", "a739b125039c85203601e6e6", "77e3bacad8c46fd35abb89c8", [("Assembly", "4e75e5bf3eb75f5c53e82642"), ("Bottle Cap", "d1736ee17b9fac5de1a1f519"), ("Bottle Lip", "3b51c5292f20f8093dfebac5"), ("Bottle Inside Rubber", "40a8c5f5f1d4a185ac6b8a09"), ("Bottle Lip Rubber", "a237cd747ccbd014f446b23a")]),
 "cornell": ("file", "63f9825571389d103a691192", "5bbb51e79c4816449982d2b1", [("Assembly Exploded", "4c20ae89aa7eb57eb9d25f46"), ("Body", "9db158fad6f3b6fde8f9c13a"), ("Top", "53a4d03106cf1008b700be57"), ("Clock Face", "4e522a840b3726016dde8449"), ("Minute Hand", "5b7066d0890db9252ed0b216"), ("Hour Hand", "d3a591e86f9014d8a86a0935"), ("Pumpkin", "793839e538c7479431e22555")]),
 "carmel": ("file", "25e6d24cdc6233a8908bbbda", "2516a7ca94489d44da58bc06", [("Assembly", "1bcdd5946ab1b4cad90d79f9"), ("Assembly Exploded", "2bdb286e0ad221f31e109fe7"), ("Body", "a3f49471bab93e09b9244636"), ("Faucet", "043e8c946566ce7321a1c3d0"), ("Mirror", "64b1c67f80e4ac8396a6b8e7"), ("Screw", "cb9784edf6cae909ffd0f191"), ("Door Frame", "0d09b05ebdc4c6bc9598d244"), ("Door", "78c84ffd96ec0af35cf4be08"), ("Door Knob", "0ff04953ea739a8e606e07a3"), ("Door Knob Lock", "323a9418bcdee076147641b7")]),
 "gull": ("file", "4a46f3a2e41ebf095e5702a4", "08a765538bebc78139095a61", [("Assembly", "4bff3a4fccc4bfecb526a1f2"), ("Wishbone", "c5fdf13b926ad67ad6c049f9"), ("Shock Mount", "6a4365f1f5a015efa4b59119"), ("Knuckle", "78e7b9156adb5dc69deeca47")]),
 # These documents need an Onshape sign-in, so they link to the tab rather than the file.
 "pel_bitset": ("tab", "ea930e8ac34072328c8a1bea", "deaa6e2597733e89d76b94d9", [("Assembly", "dd50d67f03e4a86f31578cb2"), ("5mm Hex Security Bit", "f153500bebba03c1a7d2ee50"), ("FH2 Bit", "f33939d8e837bbba27fbe3f3"), ("4mm Square Ball End Bit", "4af0fa86fbe07a7e55690744"), ("Bit Extender", "c706f4865860dfdd1883fc8b"), ("PH1 Bit", "57c99075cc570820a2bb548a")]),
 "pel_caster": ("tab", "b5a3f35ec22b068541521baf", "17842e122d92ab5d09662678", [("Assembly", "1c8728363fd8764a55eeb388"), ("Caster Side Plate", "469618c7a3c47d0a0c46ac69"), ("Caster Wheel", "f2486ecfd943da4b0c65bb16")]),
 "pel_monitor": ("tab", "abcb59cfd79e780d44283ddb", "ccf03b8cc99f83aff617cfbc", [("Assembly", "1184691fbbf14b6341958b76"), ("Swivel", "5c8de9d646b412d8a8bd6ba1"), ("Stand", "881dd035253a59e0afe73d0a"), ("Monitor Holder", "8ebcaba5fe7059a9674613c6"), ("Swivel Holder", "f4c704ade93b15222934ae57")]),
 "pel_mic": ("tab", "ed8e3510e1131c0b604ed751", "5d8f9f1754d79576717b409e", [("Assembly", "5632bac1803acc5679905579"), ("Mic Arm", "6f8a34b7a7aade816357643c"), ("Mic Base", "12c55abc9573d3800686ff09")]),
 "pel_lamp": ("tab", "0298a84e784288276b90d7e5", "aa8c477b60127ace82c879b3", [("Assembly", "c2db9e7842ae9573a0118d55"), ("Lamp Shade Mount", "481863dd7d668fc0c6e30d83"), ("Metal Frame", "2b951050f7c76a7e17251b5a"), ("Lightbulb Holder", "2bb7e907a11ed6564dc468e6"), ("Light Bulb", "249c614d204d5b407c92511a")]),
 "pel_jack": ("tab", "14af37f6909da83ad94647d7", "2679f12a6ba5e78e1c0d495b", [("Assembly", "3f46e620b2b69eb835c93c11"), ("Jack Stand Tube", "5ac749428b4d71a87380c0a1"), ("Jack Stand Saddle", "b77c8cdbe9d5a5c93d72afcb"), ("Jack Stand Pin", "b9df70eef082bbe678641008")]),
 "pel_vblock": ("tab", "911cb0ee6ed0b8837139508e", "09ff6e73f57b2412df2eecda", [("Assembly", "875c8fe8ebab6fed4156bac7"), ("Pin", "8376a3cb72accbead859c2a6"), ("Clamp", "e77972f59818d7bbb97bb4a3"), ("V-Block", "804f93262fe2a0215793df8c")]),
 "pel_glue": ("tab", "5df1241c1b055eb255432686", "8b01ecc1a8e002907f40638a", [("Assembly", "4d69aeb54810fb222f3cfca4"), ("Screw Knob", "0e787967381fd1faad3160ee"), ("Fixed Jaw", "0c5ed8c6fa5447e61c5cc0c3"), ("Fixed Jaw Tip", "79e3fdd692163bfc516bae97"), ("Moving Jaw", "36bffddc5ae66e791754946d")]),
 "pel_arbor": ("tab", "2756c8bacf490b549732eaea", "1f46067373812c8ceed0b81e", [("Assembly", "793f3185c1ee21320a73b140"), ("Anvil", "d47cccec2bdbdbbb7bfd9514"), ("Handwheel", "dc8544e9f1b513ffaa3b1c4e"), ("Handwheel Handle", "8369e956792b052392096fda")]),
 "pel_ujoint": ("tab", "35ae3062bb1d883207e7d406", "62d216633419a0f319ae2d4b", [("Assembly", "587c4e02408bedfc6b75cc5e"), ("Hub", "16d7d915fc55b130be8ae6ed"), ("Arm", "2eef3d7fcafd68eb3c72719d")]),
 "pel_piston": ("tab", "6d36481212fa2029f7945fcb", "04e800ebd2e96d69aed774e3", [("Assembly", "3f82dab165ed9f2e48137cd1"), ("Crank Pin", "88f18af2893e3b80d5084fc0"), ("Rod Arm", "07f285f01f80df7e0e00e992"), ("Piston", "d7a9e45949ff46218118ae21"), ("Crank Arm", "3ac6a5b120fd640fdd6cd50b")]),
 "pel_toggle": ("tab", "69fa6be48caaf689ec9f61d6", "f9a79355b8bc5aee95d71343", [("Assembly", "a93e085cc298c52477e8e998"), ("Plunger", "85e53470e201861207c5fb82"), ("Rubber Cap", "c5b7d6efcedabfdc697357ec"), ("Short Linkage Pin", "76bf7aeb314df5dfcd81d6a0"), ("Bottom Handle Arm", "c360db95884f0366485ca539"), ("Top Handle Arm", "7f013c7d463caf979732598a"), ("Linkage Piece", "dbf4330831a36c4280ed0069")]),
 "pel_valve": ("tab", "366a506cee3dd303044bdd9f", "3bb1e6a4ddb5c2a816c6d2bd", [("Assembly", "95331d2ada90aea67037fda7"), ("Flange", "d5dbf74a8e0f19184b9c295a"), ("Handle Spacer", "c450d42f2b1fc17d19860607"), ("Handle", "9491788b328fd3170011472b")]),
 "pel_extruder": ("tab", "1f219054dda3588261cc93e8", "af2fc26b9e72acd064dd7afe", [("Assembly", "7e380ca003c3b1743be3de24"), ("Extruder Body", "0619b9053d0fdb3581bc037f"), ("Tension Arm", "956e841573cee3008eaa4424"), ("Press-Fit Connector", "7aaf1048bbeec7010ea2df1e"), ("Drive Wheel", "b0d463ae550e2b3f4f88654a")]),
 "jordan": ("tab", "30206b3113945ae3f9ee1d6e", "f2826fe981019007d0f444a5", [("Assembly", "137028e09a86eb1d30572a5a"), ("Robot Base", "632ea6fa8061623acedd5a23"), ("Torch", "45b9e974b0e75ab0536060d5"), ("Coat Rack", "6f3ac128a8edebbf21d6da99"), ("Motor", "20462ad0971ed0e526fc76ac"), ("Filament", "5a0ff247196bd80a41e4e958"), ("Notes", "c26075fac5ed17518f9eed86")]),
 "swhs": ("tab", "60f1f8a74d77f78292d3cbae", "d348a3e5272354f08bf51af3", [("Neck Assembly", "a7eed907a359cb95b16e15e1"), ("Crank", "7611a1c75a731b5506c46337"), ("Base", "dc041f940d2980fbfc42b248")]),
 "boom": ("tab", "2dba469007a1226bb4ad553b", "c3b218471d11dd19b42a2015", [("Drawing 1", "0aeab14c3e4122f08968f00d"), ("Drawing 3", "d2ef5d6684feeeb145d3a7d9"), ("Drawing 4", "2893c24b43f785f90ba38ee4")]),
 "ggso": ("tab", "7376b66eee102af11f427a87", "71b156d0556d58a14fbda84e", [("Assembly", "a01799c30bedd1831d9de1c0"), ("Roadway", "abbbc829cda181a98bbe1766"), ("Towers", "8fe8294453457cc56ed31080"), ("Cable East", "c5997c2183302c87f7bafcb9"), ("Cable Splines", "cef0fc663173f89eea169c45")]),
 "rickards": ("tab", "63dcae20ecad7f4bdfdfc2e4", "262cd0c946489c72c8ed3d63", [("Car Assembly", "26e0487e23cbdd3cb3dba3bd"), ("Technic Piece (7)", "2e122f1917e7031c5aa80ea8"), ("Technic Piece (H)", "b4ae692e5d0ef0879674b8b8"), ("Technic Piece (5 x 3)", "a81b997a84561d038cb84060"), ("Wheel Frame", "0821736dca1ed9e8f5b989c5"), ("Wheel Treads", "84bd355f623cd94ba9327685"), ("Motor", "d99c00ff29f1ef3191f4c7d2"), ("Axle", "3e170393f1a18cececb648f9"), ("Technic Peg", "594105336e4748a3129f4544")]),
 "crank": ("tab", "ac0ea7dc749efba911145992", "f32ce114f9412cec3ec18dbe", [("Full Assembly", "99740c25f94f1de2ef525c23"), ("Wheel", "692916c0968a5701ad6b8233"), ("Pin", "669ba64acb3b611b4ed7d7e3"), ("Linkage", "c05841e45aff311cb8fa8ee9"), ("Shaft", "52b31cc888ee75032692fcf3")]),
}
