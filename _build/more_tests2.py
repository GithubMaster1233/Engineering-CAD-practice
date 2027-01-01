"""Twenty more tests near regional difficulty (levels 3.4 to 5.5), added 2026-12-26. Eleven are on the calendar; the other nine are in OFF_CALENDAR (build.py), because they
are easier than the calendar now is or have few answer keys.

Every document is public, and copyable once you're signed in to Onshape (permissions read 2026-12-26).
A part has a key only if (a) the number is in the test author's own model, or (b) there is no author key and the volume was
worked out from the drawing and agrees with other teams' models. Parts without either have no key, and their note says so.
Levels are estimates from reading the drawings, not measured geometry.
"""
from more_tests import od, P, L, COPY, _f

def IN(x, y, z): return (round(x / 25.4, 6), round(y / 25.4, 6), round(z / 25.4, 6))   # key centers of mass were read in mm

def T(name, event, units, level, why, parts, asm, links, setup, skills, tips, **more):
    return dict(name=name, event=event, units=units, limit=50, level=level, expert=30, kind="test", conf=0.4, viewer=dict(mode="links"),
                why=f"{why} Level {level:.1f} is an estimate from the drawings.", parts=parts, asm=asm, links=links, setup=setup, skills=skills, tips=tips, **more)

def N(name, mat, note="There's no answer key for this part. Record your volume and check it against the drawing."):
    return dict(name=name, mat=mat, note=note)

def SAME(did, wid, tab, given=None):
    """Links for a test whose drawings (and given parts) are only in the document that also holds the answers."""
    out = [("Drawings (tabs in the answer-key document)", od(did, wid, tab), "drawings")]
    if given: out.append(("Given parts (in the answer-key document)", od(did, wid, given), "start"))
    return out + [("Answer key (Onshape)", od(did, wid), "key")]

NEWDOC = "There's no public blank document. The drawings show on the session page, so model your parts in a <b>new document</b> of your own. Don't open the key's part studios yet."
GIVEN = "When your parts are done, open the <b>Given parts</b> link and <b>Make a copy</b>. Opening it from that link keeps your attempt ranked."
MADE = "Worked out from the drawing, and it matches another team's model. There's no official key."

_yuso = "cff8c83919f666b61fcf0010", "4ea6e7d72b6bfe443ab6487a"
_ucsb = "11408f32f51a648da85a530b", "8e9879929e812517231c26d3"
_mult = "40b4366da0c266096bc47004", "9cdcaebfe2177d42d7f36090"
_latch = "4345089fb76831eb331a6f56", "34a4157757cbb4a55795f469"
_meas = "bcbe80d903f959d0d45cb539", "8b7400c0922bf989d39b9ae5"
_milp = "957a0ef11d27e3b1022643fa", "e11ce46f3757913fff98cdfa"
_veh = "0f7ae5f6a45f9f31a499f76e", "5aa5ae7af52cd08801a4c7d3"
_rio = "6a56489b65b1bc65928290df", "a7fa50610e5fdbb9abe87a72"
_hoop = "ece44aa87c02345a9aee1b8f", "210999c065cd5add5d490358"
_lock = "a7cef619d45b992b363bab38", "e8fa35d1a633d1bf5e1107d2"
_whale = "ce469ad4ce0775bac8bc21f7", "dd0f562c61cd5b09544bb1f7"
_gyro = "e79472a363b9971181ddeb29", "aa551b17e4bccdf8bf2f9a8c"
_table = "dd3d87139e8f422f10133197", "1b70708e5114fc7a2611ffcb"
_valve = "30a889eed2f44054d0fc526b", "6e0fab4f954563768383e22d"
_spin = "11bb0d6dcd9de700ae36f089", "12d8c14cf44fae5df580d8bb"
_trophy = "8be23dbbb3f7390a1dfff547", "824bb598113f2ac320ec8d71"
_sharp = "c61b00717db9763035f389c7", "0d648ecd757d764a00a7c2b9"
_vise = "26a9bae06e4908afd06e4af2", "91ffef88393f31c8a68f85b8"
_slhs = "f905263a8b6e1ddb6a6cbeed", "24a7cb3580249e773d2fb60d"

def ONLY(doc): return [("Test + drawings (Onshape document)", od(*doc), "test")]

NEW_TESTS2 = {
 "milpitas": T("Test Tube Holder", "Milpitas Mock Comps", "inches", 3.4,
   "Four short parts: a stand with slanted sides, a plate, a clip and a glass tube. A good warm-up at tournament speed.",
   [P("Stand", "not given", 54510.103), P("Clip", "not given", 8520.476), P("Plate", "not given", 5887.232), P("Tube", "not given", 4557.781)],
   dict(key=None, note="The drawings give no materials and no origin, so there's no center of mass to check. Match the picture."),
   SAME(*_milp, "a5c302a1609376b923c4ab81"),
   [NEWDOC, "Build the assembly in your document: the plate sits on the four pegs, the tube hangs in a hole, and the clip's two tabs go in the side slots."],
   ["Slanted sides with even walls", "Pegs that locate another part", "A thin tube with a rim"],
   ["The four parts are all quick, so aim for zero mistakes.", "The stand has the most sizes. Do it while you're fresh."]),

 "gyro": T("Gyroscope", "AGG Invitational", "inches", 3.5,
   "A disc, a square rotor with a cross slot, and two tiny bearings, all stainless steel. The spindle is given.",
   [P("Disc", "300 Series Stainless Steel", 39988.307, MADE), P("Rotor", "300 Series Stainless Steel", 23999.988, MADE),
    P("Top Bearing", "300 Series Stainless Steel", 293.610, MADE), P("Bottom Bearing", "300 Series Stainless Steel", 250.131, MADE)],
   dict(key=None, note="There's no official key, and teams got different centers of mass. Check your mates against the constraints picture instead."),
   ONLY(_gyro),
   [COPY + "The drawings are the picture tabs.", "Model into the empty Disc, Rotor, Top Bearing and Bottom Bearing part studios.", "Build Main Assembly. The spindle is already in it."],
   ["Revolves from a section view", "Crossed slots", "Holes drilled through corners"],
   ["Both bearings are very small, so check every decimal.", "The rotor's two corner holes run along the diagonal and stop at the slot."]),

 "whaleso": T("Multi-Bit Screwdriver", "WhaleSO 2025", "inches", 3.7,
   "A handle, a shaft and two bits. Small parts with hexagons and edge fillets. The bit storage and end cap are given.",
   [P("Flat Head Bit", "Carbon Steel", 540.968, "There's no official key. Two teams' models agree on this volume."),
    P("Star Hex Bit", "Carbon Steel", 434.411, "There's no official key. Two teams' models agree on this volume."),
    P("Screwdriver Shaft", "Stainless Steel", 5518.613, "There's no official key. Five teams' models agree on this volume."), P("Screwdriver Handle", "ABS", 35517.618, "There's no official key. Two teams' models agree on this volume.")],
   dict(key=None, note="There's no official key for the center of mass. Record yours."),
   ONLY(_whale),
   [COPY + "The drawings are in the drawing tabs.", "Model into the four empty part studios.", "Build Multi-Bit Screwdriver. Two given parts are already in it."],
   ["Hexagons measured across the corners", "Small fillets on every edge", "Stacking parts on one axis"],
   ["The hexagon size goes across the corners, not across the flats.", "The small fillets count, so don't skip them."]),

 "table": T("Coffee Table", "GAWHS Tryouts 2025", "inches", 3.7,
   "A thin rubber lining, a slanted hollow leg and a small cap. The table top is given. Three parts, but the leg takes some thought.",
   [N("Table Lining", "EPDM", "There's no key for this part: teams got different volumes. Record yours."),
    N("Table Leg", "Hardened Carbon Steel"), P("Table Leg Cap", "Aluminum - 356", 6330.844, MADE)],
   dict(key=None, note="There's no official key for the center of mass. You need four legs and four caps."),
   ONLY(_table),
   [COPY + "The drawings are the PDF tabs.", "Model into the empty Table Lining, Table Leg and Table Leg Cap part studios.", "Build Table. The table top is already in it. Pattern the leg and cap four times."],
   ["Sweeping a half circle around an outline", "A slanted, tapered, hollow leg", "Circular pattern in the assembly"],
   ["Do the cap first. It takes two minutes.", "The lining follows the edge of the given table top."]),

 "valve": T("Butterfly Valve", "SHSSO January Scrimmage", "millimeters", 3.8,
   "Six parts of a big steel valve: body, bolt, arm, shaft and two plates. The nuts and screws are given. The body is most of the work.",
   [N("Body", "Steel 1010", "The assembly already has a finished body in it. When yours is done, compare its volume with that one."),
    N("Bolt", "Steel 1010", "The drawing leaves out the bolt's length, so use the assembly view to pick one. There's no key."),
    N("Arm", "Steel 1010"), N("Shaft", "Steel 1010"), N("Plate 1", "Steel 1010"), N("Plate 2", "Stainless Steel")],
   dict(key=None, note="There's no official key. You need three bolts. The nuts and screws are already in the assembly, so mate your parts to the body."),
   ONLY(_valve),
   [COPY + "The drawings are the PDF tabs.", "Model into the six empty part studios. Don't look at the body in the assembly until yours is finished.", "Build Butterfly Valve Assembly."],
   ["Flanges on a round body", "A shaft with a flat", "Reading a section view with crossing holes"],
   ["Both plates take a minute each, so do them first.", "Plate 2 isn't a circle: its height and width are different."]),

 "ucsb": T("Single Piston Engine", "UCSB 2026", "millimeters", 3.9,
   "A piston, a crankshaft and a connecting rod. Three medium parts with a clean assembly. The cylinder cover is given.",
   [P("Piston", "300 Series Stainless Steel", 97914.725, "The drawing leaves out the ring grooves. All three are 2.5 tall and 2.5 deep, and the first one starts 5 below the top. The inside is 64 deep."),
    P("Crankshaft", "300 Series Stainless Steel", 156735.545), P("Connecting Rod", "300 Series Stainless Steel", 33345.587)],
   dict(key=dict(com=(0.0878, 55.0, 71.4103), unit="mm"),
        note="Origin: the center of the crankshaft's outer end, with the shaft running toward +Y and the piston straight up in +Z. The rod sits in the middle of the pin. The cover has no material, so it adds no mass. The key's own assembly leans by a hair, so X can be off by about 0.1."),
   SAME(*_ucsb, "a725455b5a1a5e9971c3e6cb", "a73950ccdda58098e3df2001"),
   [NEWDOC + " The title blocks don't name a material: use 300 Series Stainless Steel.", GIVEN,
    "In your copy, delete the finished piston, crankshaft and rod from Piston Assembly and insert your own. Keep the Piston Cover."],
   ["A cup with a cross tube", "A crank from two plates and three rods", "An I-shaped arm between two rings"],
   ["The two crank plates are the same, so mirror them.", "Hollow the piston and cut its bottom notches before you add the cross tube."], given_from_key=True),

 "spinner": T("Fidget Spinner", "CarrotSO 1", "millimeters", 3.9,
   "Seven parts, but five of them are tiny bearing parts. The spinner body and the top cap take the time, and the assembly has 59 pieces.",
   [P("Fidget Body", "ABS", 9023.055), P("Bearing Outer Race", "Stainless Steel", 831.527), P("Bearing Inner Race", "Stainless Steel", 416.648),
    P("Bearing Cage", "Stainless Steel", 31.321), P("Bearing Ball", "Stainless Steel", 32.731), P("Top Finger Cap", "ABS", 1208.991), P("Bottom Finger Cap", "ABS", 1043.471)],
   dict(key=dict(com=(25.9807, 15.0001, 3.9994), unit="mm"), note="The first assembly sheet says where the origin goes. Make one bearing (2 races, 1 cage, 11 balls), then use it four times."),
   L(_spin, ("a7ea616845f966a297b4db91", "510eedc8a56456138e6b945e")),
   [COPY + "The drawings are the PDF tabs.", "Model into the seven empty part studios.", "Build one bearing as its own assembly first. Then build Assembly 1. It starts empty."],
   ["Three-way symmetry", "Tiny revolves", "A subassembly used four times"],
   ["The ball's size is in inches. Type it with the unit.", "The carrot on the top cap is tiny. Leave it for last."]),

 "latch": T("Toggle Clamp", "School tryout", "inches", 3.9,
   "Five parts of a small clamp: a bent arm, a bracket, a rod, a pin and a sleeve. The arm has most of the arcs.",
   [P("Mounting Bracket", "Gold", 3712.867), P("Arm", "Iridium", 5341.179), P("Hinge Sleeve", "Molybdenum", 103.673), P("Bracket Pin", "Platinum", 2897.849), P("Latch Rod", "Balsa", 4852.395)],
   dict(key=None, note="The drawings don't give an origin or how far the clamp is open, so there's no center of mass to check. The right arm and right bracket are mirror copies of the left ones."),
   SAME(*_latch, "f98be55f825f75d5e6a3de70", "a49a7e8e72d5d1af5051ee3d"),
   [NEWDOC, "The odd materials (gold, iridium, balsa) are really on the drawings.", GIVEN + " The only part you need from it is the <b>Latch</b>. It has no drawing."],
   ["Arms made of tangent arcs", "Mirroring a part", "A bent sheet bracket"],
   ["The sleeve, pin and rod are quick. Do them first.", "Make the left arm and bracket, then mirror each one."], given_from_key=True),

 "desk": T("Desk Tape Dispenser", "School practice test", "inches", 4.0,
   "Five parts: tape, core, rubber base, a toothed blade and the steel body. Different from the Colt and Hornet dispenser.",
   [P("Tape", "Polypropylene", 52347.392), P("Core", "Polystyrene, High-Impact", 8446.180), P("Base", "Silicone Rubber", 47631.733),
    P("Blade", "Stainless Steel", 543.912), P("Body", "Stainless Steel 304", 161145.245)],
   dict(key=dict(com=IN(78.1511, 15.24, 25.2808), unit="in"), note="The assembly sheet marks the corner that goes on the origin. The blade's teeth point to +X and the base is below the origin."),
   L(("057249f7bbb66dcdb6c00e95", "aa2c948fb0d77919d3eb1d67"), ("59f80033ebff58a1651477ec", "cf0a3ac553dcfab8049d8b78")),
   [COPY + "The drawings are the drawing tabs.", "Model into the five empty part studios.", "Build Assembly 1. It starts empty."],
   ["A block with a V-shaped seat", "A row of small teeth", "A tapered base"],
   ["The base slopes in on all four sides.", "The body is most of the mass, so check it twice."]),

 "measure": T("Tape Measure", "GAWHS practice test", "millimeters", 4.0,
   "Four parts of a tape measure: the wheel, lever, clip and clamp. The shell, tape and screws are given. The bent clip is the tricky one.",
   [P("Tape Wheel", "Mahogany, Honduran", 9659.178, "The drawing and the key disagree. The drawing shows the shallow step in each face 1 deep, but the key's part has it 0.5 deep. Use 0.5."), P("Lever", "ABS", 2346.885), dict(P("Clip", "Aluminum", 391.577, "This volume is worked out from the drawing, with the sheet 0.5 thick everywhere. The author's own part has a pad where the drawing shows a slot (461.058). Two sizes are missing on the drawing: each slanted side of the flap goes in 2 at the bottom, and the hole's center is 10 below the top fold line."), tol=0.012), P("Clamp", "ABS", 150.549, "This volume is worked out from the drawing, which makes the plate 16 wide. The author's own part is only 13 wide (118.874).")],
   dict(key=dict(com=(-0.7972, -11.9166, 26.7888), unit="mm"), note="Leave the given parts where they are: they're already in the key's position. Use the Parallel, Centered and Coincident notes on the assembly sheets. The key uses the author's own clip and clamp, which differ a little from the drawings, so your center of mass can be slightly off."),
   SAME(*_meas, "6220167ab94790ee9a1fe6e1", "571d7b78d7b20fb662fbf7e2"),
   [NEWDOC, GIVEN, "In your copy's Assembly 1, delete the four items named <i>Part 1</i> (they're the answers) and insert your own four parts."],
   ["Spokes with a circular pattern", "A thin bent clip", "Placing parts inside a given shell"],
   ["The wheel is one revolve and one pattern. Start there.", "The clip isn't quite straight: look for the 0.1° note."], given_from_key=True),

 "hoop": T("Basketball Hoop", "Carmel HS practice test · Dec 2026", "inches", 4.1,
   "A backboard, a hanger, a hollow steel rim and a net made of helixes. Two parts are easy and two are hard.",
   [P("Backboard", "Acrylic", 652227.580, "Worked out from the drawing. There's no official key."), N("Rim", "Carbon Steel"),
    N("Net", "Nylon"), dict(P("Hanger", "Aluminum - 6061", 89726.653, "Worked out from the drawing. It doesn't say if the two holes go through one wall or both, so either answer counts. There's no official key."), tol=0.005)],
   dict(key=None, note="There's no official key for the center of mass. The stand is fixed, and the top of the net touches the bottom of the rim."),
   ONLY(_hoop),
   [COPY + "The drawings are the PDF tabs.", "Model into the empty Backboard, Rim, Net and Hanger part studios.", "Build Basketball Hoop. The stand and six bolts are already in it."],
   ["A hollow bracket joined to a ring", "Tapered helix sweeps, patterned both ways", "Bolting parts to a fixed stand"],
   ["Take the backboard and hanger points first.", "Make one net strand, pattern it, then mirror it for the other direction."]),

 "riohondo": T("Piston Assembly", "Rio Hondo Regional 2026", "millimeters", 4.3,
   "A real regional test: a connecting rod, its cap and a piston head, placed in a given engine block. Few parts, but each has pockets, drafts and edge breaks.",
   [N("Connecting Rod", "Steel 4340"), P("Connecting Rod Cap", "Steel 4340", 10955.895, MADE), N("Piston Head", "Carbon Steel")],
   dict(key=None, note="There's no official key for the center of mass. The last two assembly sheets list every mate."),
   ONLY(_rio),
   [COPY + "All the drawings are in one PDF tab.",
    "<b>Clear it first.</b> The public copy has another student's work in it. In your copy, delete every feature in Piston Head, Connecting Rod and Connecting Rod Cap, and delete the three <i>Part 1</i> items from the assembly.",
    "Model the three parts, then finish Piston Assembly. The engine block, crankshaft and wrist pin are already in it."],
   ["Tangent arcs between two rings", "Drafted pockets", "Reading a list of mates"],
   ["Start with the cap: it's half of the rod's big end.", "The draft on the piston removes material. Read note 2."]),

 "padlock": T("Combination Lock", "MCHS practice test", "millimeters", 4.4,
   "Six small parts of a padlock: spacer, shackle, case, wheel, lever and dial. The other eight parts are given. The assembly is the big job.",
   [P("Wheel Spacer", "Brass", 47.109, MADE), N("Shackle", "Steel"), N("Case", "Aluminum 6061", "The drawing doesn't name the font of the raised text. There's no key."),
    N("Combination Wheel", "Brass"), N("Locking Lever", "Steel"), N("Dial", "Aluminum 6061")],
   dict(key=None, note="There's no official key for the center of mass. The given parts are already in place around the back plate."),
   ONLY(_lock),
   [COPY + "The drawings are the PDF tabs.",
    "<b>Clear it first.</b> The public copy has another student's work in it, and some of it is the wrong size. In your copy, delete every feature in the six studios you model, and delete all items named <i>Part 1</i> from the assembly.",
    "Keep Part Studios 7 to 14: they're the given parts."],
   ["Many small sizes on small parts", "A knurled edge with a circular pattern", "An assembly with many given parts"],
   ["Spacer, wheel and shackle first. The dial is the longest.", "The case has inside walls on its second sheet."]),

 "slhs": T("Desk Stand", "School practice test · Dec 2026", "millimeters", 4.6,
   "Five parts: a stand with a curved brace, a long rod with a ball, a flat bar, two arm joints and a connector. The stand has most of the sizes.",
   [P("Stand", "Foamcore", 192194.507), P("Bottom Ball", "ABS", 8852.926), P("Ball Pythag", "Acrylic", 3868.437, "The drawing leaves out the thickness. It's 2.00."),
    P("Rod Holders", "Mahogany, Honduran", 10612.672), P("Holder Connectors", "Zirconia", 1451.239, "The drawing leaves out the width of the two strips. It's 7.00.")],
   dict(key=dict(com=(34.6399, 15.0, 67.553), unit="mm"), note="Keep the given plate where it is and set the stand on it. You need two rod holders. The notes say what is concentric, tangent and parallel."),
   L(_slhs, ("ce593cf15f9101a6f4c386c9", "f5ded37b12be9fb883656b92")),
   [COPY + "The drawings are the PDF tabs.", "Model into the five empty part studios.", "Build Assembly 1. One given plate is already in it."],
   ["Ordinate dimensions", "A long row of patterned cuts", "Mates from written notes"],
   ["The stand is a third of the time. Do one of the small parts first to warm up.", "The rod holder's oval is an ellipse."]),

 "yuso": T("Handheld Gearbox", "YUSO 2025", "inches", 4.7,
   "A gear with slanted teeth, a big open box, a tapered arm and a curved horn. Four parts, and the horn is a sweep that needs care.",
   [P("Gear", "400 Series Stainless Steel", 164084.080), P("Gearbox", "400 Series Stainless Steel", 2647499.838, "This is the box without the axle. The drawing doesn't size the axle: it's Ø.500 and 14.000 long."),
    P("Arm", "400 Series Stainless Steel", 86164.514), P("Attachment", "Aluminum - 356", 149520.003)],
   dict(key=dict(com=IN(-0.0012, 13.8595, 55.1893), unit="in"),
        note="The assembly sheet has no sizes. Put the origin on the box's back face, straight behind the middle of the axle, with X along the axle, Y up and Z toward the open side. Use two gears and two attachments."),
   SAME(*_yuso, "656a4faa83a0784168d0b7be"),
   [NEWDOC, "Model the four parts and the axle, then build the assembly in your document. Nothing is given."],
   ["Teeth with a circular pattern", "Rounded edges on a thin-walled box", "A curved, tapering horn"],
   ["The arm is the quickest part.", "Title blocks print each part's weight, so you can check yourself after you finish."]),

 "trophy": T("Carrot Trophy", "CarrotSO 2", "millimeters", 4.9,
   "Four gold parts: a hollow trophy body, a curved handle, a carrot and its leafy stem. Mostly curves, so sketches need care.",
   [P("Trophy Body", "Gold", 24725.547), P("Trophy Handle", "Gold", 851.722), P("Carrot Body", "Gold", 9656.438), P("Carrot Stem", "Gold", 2207.135)],
   dict(key=dict(com=(-2.2287, 0.0, 58.4117), unit="mm"), note="The origin is the center of the trophy's bottom, with the handles on the left and right. You need two handles."),
   L(_trophy, ("69aea4a3d8a60b77ed2c0fa6", "5517e6ed5e75fe0612e0440e")),
   [COPY + "The drawings are the PDF tabs.", "Model into the four empty part studios.", "Build Assembly 1. It starts empty."],
   ["A long revolve profile", "Loft along a spline", "Shell, then intersect"],
   ["The trophy body is worth the most time. Its profile is one closed sketch.", "Do the carrot body early: one revolve, one shell and one boss."]),

 "sharpener": T("Pencil Sharpener", "Manual HS Tryouts 2026", "millimeters", 5.0,
   "Six parts of a wall sharpener: dial, handle, helical blade, mount, body and stand. The shaft and knob are given.",
   [P("Dial", "ABS", 8165.189), P("Handle", "Aluminum", 1705.939), P("Blade", "Hardened Alloy Steel", 7281.033), P("Body", "400 Series Stainless Steel", 69692.896),
    P("Blade Mount", "Carbon Steel", 1000.956), P("Body Stand", "400 Series Stainless Steel", 78030.877)],
   dict(key=None, note="The answer document never finished its assembly, so there's no center of mass to check. You need two blades. Use the section view to place them."),
   L(_sharp, ("add1995caef4eea0b32423e4", "130d9b869e7ed858924882ff")),
   [COPY + "The drawings are the PDF tabs.", "Model into the six empty part studios.", "Build Pencil Sharpener Assembly. The knob and shaft are already in it."],
   ["Helix sweeps with a circular pattern", "An egg-shaped shell", "A stand made of several revolves"],
   ["Body, handle and mount are the quick points.", "The blade is the hardest part. The note gives its helix."]),

 "vise": T("Bench Vise", "ECAD practice test 2026", "millimeters", 5.0,
   "Six parts of a full vise: main body, front clamp, slider plate, grip, screw and handle. The main body is long.",
   [P("Vice Grip Piece", "Hardened Alloy Steel", 8427.154, "The author's document has two versions, 1.4% apart. This is the one in the assembly."),
    P("Top Slider Plate", "Hardened Alloy Steel", 55061.228), P("Rotation Handle", "Hardened Alloy Steel", 2940.351), P("Main Body", "Hardened Alloy Steel", 703205.015),
    P("Front Clamp Piece", "Hardened Alloy Steel", 256336.886), P("Clamping Screw", "Hardened Alloy Steel", 49640.353)],
   dict(key=None, note="The author's model gives most parts no material, so there's no center of mass to check. The assembly sheet says where the origin goes. You need two grips."),
   L(_vise, ("2c8c87bafc826d83de5479d9", "cbd0c9d1d0234d20ce291415")),
   [COPY + "The drawings are the PDF tabs. They don't name a material, so use Hardened Alloy Steel, like the author did.", "Model into the six empty part studios.", "Build Main Assembly. It starts empty."],
   ["A big body from many views", "Crossed grooves with a linear pattern", "A thread cut along a helix"],
   ["Slider plate and handle first: two minutes each.", "The front clamp slides inside the main body, so their sizes help each other."]),

 "vehicle": T("Electric Vehicle", "WhaleSO · Dec 2026", "millimeters", 5.2,
   "Eight parts of a small car: chassis, motor stand, motor, axle, bearing, pulley, belt and wheel. Every part is short, but there are a lot of them, and 15 pieces to assemble.",
   [P("Chassis", "ABS", 604652.711, MADE), P("Bearing", "Carbon Steel", 1182.113, "There's no official key. This is a team's volume, and a rebuild from the drawing came within 0.05% of it."),
    N("Axle", "Stainless Steel"), N("Motor", "Aluminum - 6061"),
    P("Motor Stand", "ABS", 44468.597, MADE), P("Pulley", "Stainless Steel", 530.188, MADE), P("Belt", "Neoprene", 741.372, MADE), N("Wheel", "ABS")],
   dict(key=None, note="There's no official key, and the sheets don't give an origin. You need 4 wheels, 4 bearings and 2 axles."),
   ONLY(_veh),
   [COPY + "The drawings are the PDF tabs.",
    "<b>Clear it first.</b> This is a team's copy with their work in it. In your copy, delete every feature in the part studios before you start. The assembly is already empty.",
    "Model the eight parts, then build Vehicle Assembly."],
   ["Splitting eight parts by points per minute", "A bent sheet chassis", "Treads with a circular pattern"],
   ["Belt, pulley and bearing are the quick points.", "The axle has flats, and the wheels and pulley lock onto them."]),

 "multimeter": T("Multimeter", "LASSO Invitational", "millimeters", 5.5,
   "Five parts: a detailed body, a dial with 16 grooves, a stand, a battery cover and a terminal plate with a spring. This is the hardest of the twenty.",
   [P("Body", "ABS", 138161.399), P("Dial", "Polycarbonate", 2502.023), P("Stand", "ABS", 3293.912), P("Battery Cover", "ABS", 2365.464), P("Terminal Plate", "Carbon Steel", 319.713)],
   dict(key=dict(com=(20.1507, -15.7416, -11.0561), unit="mm"),
        note="The sheets don't give an origin. In the key, X goes across the meter, Y toward the battery end and Z up through the dial. The battery cover's screw is centered at X 20.157 and Y 0.736, and the cover's outside face is at Z -26. You need two terminal plates, the given button and one M3x0.50 x 8 screw."),
   SAME(*_mult, "be8e1bc5ddfc220b125625e7", "f5a774ecff6d3afd960bfa5c"),
   [NEWDOC, GIVEN + " The only part you need from it is the <b>Button</b>.", "The M3x0.50 x 8 socket head screw is in Insert → Standard content."],
   ["Drafted walls with fillets", "Grooves cut to a curved edge", "A tapering spring sweep"],
   ["Stand and battery cover first. The body is about half of the time.", "The spring on the terminal plate has almost no volume. Skip it if you're short on time."], given_from_key=True),
}

NEW_PDIFF2 = {
 "milpitas": [(3.6, "A floor with slanted sides, pegs, slots and small ribs."), (2.4, "An L with two tabs."), (1.6, "A plate with holes."), (2.2, "A thin revolve with a rim.")],
 "gyro": [(2.2, "One revolve."), (3.2, "A plate with crossed slots and holes along its diagonal."), (3.2, "A tiny revolve with a crossed slot in its head."), (1.8, "A tiny pin with a pointed end.")],
 "whaleso": [(4.0, "A hexagon that turns into a flat blade."), (3.4, "Two hexagons joined by a cone."), (2.8, "A stepped rod with a hexagon hole."), (3.0, "One revolve with several fillets.")],
 "table": [(4.0, "A half circle swept around a curved outline."), (5.0, "A slanted, tapered, hollow leg on a triangle plate."), (1.6, "A small cup.")],
 "valve": [(5.0, "A round body with flanges on three sides."), (3.2, "A slotted round head on a threaded rod."), (3.4, "An arm between two bosses, with a key slot."), (3.6, "A stepped shaft with a long flat."), (1.6, "A plate with a bolt circle."), (1.6, "An ellipse with two holes.")],
 "ucsb": [(3.8, "A cup with grooves, a cross tube and two notches."), (3.6, "Two shaped plates and three rods."), (3.2, "An I-shaped arm between two rings.")],
 "spinner": [(4.4, "Three-way symmetric, with a rim in each hole."), (2.4, "A small revolve with a groove."), (2.4, "A small revolve with a groove."), (2.2, "A thin ring with 11 holes."), (1.0, "A ball."), (4.8, "A revolve with a tiny carrot cut into it."), (2.6, "One revolve.")],
 "latch": [(4.4, "A bent sheet with many arcs."), (4.8, "A bent arm made of tangent arcs."), (1.0, "A tube."), (2.4, "A rod with two holes and thin grooves."), (1.8, "One sweep.")],
 "desk": [(3.2, "A roll with a loose end."), (2.4, "A drum with two shaped tabs."), (2.4, "A block that slopes in on four sides."), (3.8, "A thin wedge with small teeth."), (4.4, "A block with a V-shaped seat and slots.")],
 "measure": [(3.2, "A spool with four windows."), (3.6, "A side profile with rounded edges."), (4.6, "A thin sheet folded back on itself."), (3.0, "A thin plate with an exact outline.")],
 "hoop": [(1.8, "A plate with six holes."), (5.2, "A ring, a hollow bracket and eight small loops."), (5.4, "32 tapered helix strands."), (1.6, "A U-shaped channel.")],
 "riohondo": [(5.4, "Tangent arcs, pockets on both faces and edge breaks."), (3.0, "One half revolve."), (5.4, "Ring grooves, a bowl and drafted pockets.")],
 "padlock": [(1.4, "A washer."), (3.2, "A bent rod with a flat and a notch."), (5.2, "A shelled box with posts and raised text."), (2.8, "A disc with holes, a slot and a pin."), (3.4, "A V-shaped arm with two posts."), (5.0, "A knurled knob with a slotted shaft.")],
 "slhs": [(5.4, "A post, a curved brace, a base and a ball on a rod."), (4.2, "A rod with a long row of cuts and a ball."), (2.4, "A thin bar with a round seat at each end."), (4.8, "A half ball with cut sides and an oval arm."), (1.4, "Two strips and two posts.")],
 "yuso": [(4.4, "A thin gear with 24 slanted teeth and spokes."), (4.6, "An open box with a shaped back and rounded edges."), (3.2, "A tapered arm with open sides."), (5.2, "A curved, tapering horn.")],
 "trophy": [(5.6, "A long revolve profile, shelled, with shaped holes."), (5.4, "A loft along a spline."), (4.2, "A shelled revolve with a side boss."), (5.6, "Curved leaves made by intersecting two shapes.")],
 "sharpener": [(5.0, "A shaped revolve with eight holes and 16 notches."), (2.8, "An arm between two rings with a hexagon hole."), (6.2, "Helix sweeps with undercut teeth."), (3.2, "An egg-shaped shell with a lip."), (3.2, "A diamond plate with a tilted underside."), (5.0, "A base, a tapered post, an egg-shaped tray and a stepped tube.")],
 "vise": [(4.0, "A bar with crossed grooves."), (1.4, "A block with one slanted end."), (1.8, "One revolve."), (6.4, "A long part with many views."), (5.2, "A channel with a curved jaw."), (4.4, "A rod with a square thread.")],
 "vehicle": [(3.0, "A bent sheet with holes and slots."), (2.6, "One revolve from a detail view."), (3.0, "A long rod with collars and flats."), (4.4, "Stacked rounds with small terminals."), (3.8, "A cradle with a hole plate."), (2.4, "One revolve with a D-shaped hole."), (1.2, "A loop."), (4.8, "A hollow wheel with spokes and 24 treads.")],
 "multimeter": [(7.0, "Drafted walls, a screen window, jacks and a battery pocket."), (6.0, "A shaped knob with 16 curved grooves."), (4.0, "A frame with two hinge arms."), (4.0, "A curved tray with a screw tab."), (4.8, "A plate with a cone and a small spring.")],
}

NEW_DRAWINGS2 = {
 "milpitas": _f("tab", *_milp, ("Assembly", "a5c302a1609376b923c4ab81"), ("Stand", "93aec2a0fd28462344b8f3c1"), ("Clip", "b6463683ed2029862708432d"), ("Plate", "fc245b8c1ac9d003911cc03e"), ("Tube", "5b41fbe8cb26d0436318d3ca")),
 "gyro": _f("file", *_gyro, ("Views", "38fe4ca3c3ad0b2edd5469f7"), ("Parts list", "d2b6b1520b7eb457e593af9a"), ("Constraints", "8cd578ca18b9cee7750322d3"), ("Disc", "c6634a9ecdb310e2f36fad33"), ("Rotor", "faf9b7ee4e50cf57aabc2a35"),
            ("Top Bearing", "6a193a52cd92aa6dea791d8b"), ("Bottom Bearing", "5ccfce2ac655d4f39ced5c2c")),
 "whaleso": _f("file", *_whale, ("Assembly", "2b16576c6e5778bc214b6e19"), ("Flat Head Bit", "db4f3496379eaed329034022"), ("Star Hex Bit", "25986d32394d80162ed88d74"), ("Screwdriver Shaft", "267aaa8e8dfebdbdfb2c00ab"),
               ("Screwdriver Handle", "cf8b564dde03e77f27a9dbb9")),
 "table": _f("file", *_table, ("Assembly", "a89442b22856917f8ab6ffe7"), ("Table Lining", "72ddb50a2fdcb4372beeb836"), ("Table Leg", "42503e55f0b34fcdbe69c32b"), ("Table Leg Cap", "97ed50bd3b49ddeb7b9673a9")),
 "valve": _f("file", *_valve, ("Assembly 1", "21be39477808c8bbf1566b45"), ("Assembly 2", "f26d44ee84ec60e0af11af26"), ("Body", "919795dd97ca3ab40ba6054c"), ("Bolt", "cf7c729a68b3223f39f6897c"), ("Arm", "ce33f24d836b82c390314eb0"),
             ("Shaft", "1e0dea528b0115128e8608c8"), ("Plate 1", "7c7a21ec164577fd4082a2f1"), ("Plate 2", "9e983a36fa569825a774f90d")),
 "ucsb": _f("tab", *_ucsb, ("Assembly", "a725455b5a1a5e9971c3e6cb"), ("Piston", "97d2e0fbfa931367a17ad179"), ("Crankshaft", "0e8d81aadba52fcce9d6f729"), ("Connecting Rod", "e37ffa188529a856dcd4a947")),
 "spinner": _f("file", *_spin, ("Assembly", "87cfbea4e82f469b6a3da039"), ("Fidget Body", "a1b0d0aa6a610b68afa7b1a9"), ("Outer Race", "44b07fe7e3ffc9f8ea0ef3eb"), ("Inner Race", "376b7b996a29d58490c69363"), ("Cage", "64f49964b8fed98a6ec3f2e9"),
               ("Ball", "f69eac6a978b89e674a4986b"), ("Top Cap", "429e9025ee65324fb0e15219"), ("Bottom Cap", "b3b70dfc951f660275a2ea81")),
 "latch": _f("tab", *_latch, ("Assembly", "f98be55f825f75d5e6a3de70"), ("Mounting Bracket", "7d0f22da8a190e36ef3ccb79"), ("Arm", "75374441c5d55a2ee1bbecb1"), ("Hinge Sleeve", "7c407bd845169fde9431d759"), ("Bracket Pin", "d99958afe32db5f24ee91c45"),
             ("Latch Rod", "9a7ec81ae3b089c332fa91f8")),
 "desk": _f("tab", "057249f7bbb66dcdb6c00e95", "aa2c948fb0d77919d3eb1d67", ("Assembly", "6654032ab3b49e3c77873522"), ("Tape", "f06b69d969a56a91d3472899"), ("Core", "adf0dc71fa7b0123041fcbe5"), ("Base", "fe32a26ec124f42d8e7e2746"),
            ("Blade", "d37adb849e06c587a25ed64d"), ("Body", "b81413d690800e6a90deaa06")),
 "measure": _f("file", *_meas, ("Assembly", "6220167ab94790ee9a1fe6e1"), ("Tape Wheel", "48d1e46438595a39b4d5d95a"), ("Lever", "a60da4062c30b5f460651d95"), ("Clip", "19ee2b3cf6184bb6f2ddd516"), ("Clamp", "46f041b6cdfb03f438fd4d41")),
 "hoop": _f("file", *_hoop, ("Assembly", "3369c2978f1a520795e3ff6b"), ("Backboard", "72e08016af3a91fb8f660a59"), ("Rim", "d873d33f6593bb6210086494"), ("Net", "38af317a9b2c18ff088ccdff"), ("Hanger", "0dbc8f03d50a081aa63790d9")),
 "riohondo": _f("file", *_rio, ("All drawings", "083e32f08e2579b11588c494")),
 "padlock": _f("file", *_lock, ("Assembly", "ed3bf6ad3e310c03d8550266"), ("Wheel Spacer", "b4ef3912e3f30447abdf04ae"), ("Shackle", "e02f3ab7c972ca75092cf375"), ("Case", "1733223cb3c682e549617226"), ("Combination Wheel", "1c834c503b9e58f82900d153"),
               ("Locking Lever", "c5d9cc20feb6900dafe7cb80"), ("Dial", "1d78f90ffd4e87180a1d5685")),
 "slhs": _f("file", *_slhs, ("Assembly", "4716531b151ae020c096ab71"), ("Stand", "eb64880dd4d12f13cf1293c0"), ("Bottom Ball", "e066d1e57f0eace311fc48e4"), ("Ball Pythag", "4d90bac0b2f37ab0be078ae9"), ("Rod Holders", "7d983c693d6f8696c9dfdbdd"),
            ("Holder Connectors", "50aae1fe3081be76fae36c3d")),
 "yuso": _f("tab", *_yuso, ("Assembly", "656a4faa83a0784168d0b7be"), ("Gear", "ee80e07190ba3f819065d4d4"), ("Gearbox", "d83e076231621c8fc852f5e5"), ("Arm", "6722a1aa10db0dfe478af641"), ("Attachment", "734bd7dec3be9425643e9fda")),
 "trophy": _f("file", *_trophy, ("Assembly", "cec9d8880e311e429c7129f0"), ("Trophy Body", "aec8d4e05ab7a1afa33bb2fb"), ("Trophy Handle", "41a2aa1116103c0054874cec"), ("Carrot Body", "3ea9a97bb91c31098f839243"), ("Carrot Stem", "0d2726a50f31203d4f47f542")),
 "sharpener": _f("file", *_sharp, ("Assembly", "23d9da8fd4a0c5006dce8773"), ("Dial", "0f1601e67fedb5235da2e16c"), ("Handle", "193d6da1897fd8830fb5e479"), ("Blade", "db0d046c892c9505229e945f"), ("Body", "b742cc5da32f1ecfddfc6bcd"),
                 ("Blade Mount", "59b3f70337bd545230d291b7"), ("Body Stand", "acaf44341f54762ebcb3de03")),
 "vise": _f("file", *_vise, ("Assembly", "ec87e05ee222d63bbc1d9278"), ("Vice Grip Piece", "4f0ae87a21110d12776a6cf2"), ("Top Slider Plate", "86044aef84c8b8251ae4d77f"), ("Rotation Handle", "e730cea9becc43727521720a"), ("Main Body", "51924339827f998cdf1b5f2b"),
            ("Front Clamp Piece", "80755593e4b2ca8517fca5d1"), ("Clamping Screw", "92b35088b2b7326680817cb3")),
 "vehicle": _f("file", *_veh, ("Assembly", "478d48ecb21f46458f03665d"), ("Chassis", "4371d07744e772a5e67378e3"), ("Bearing", "0ab42e259af625516f3a7f2a"), ("Axle", "6b9aa59209507741fc1709ea"), ("Motor", "b43455c15e1026799dfe17da"),
               ("Motor Stand", "fdab5841a5eb0d394b0edc81"), ("Pulley", "7c422ef0d65bb99088a294bc"), ("Belt", "a3ecc84934c75ab08383b9bf"), ("Wheel", "4b69e10697e1503fa6dedd32")),
 "multimeter": _f("tab", *_mult, ("Assembly 1", "be8e1bc5ddfc220b125625e7"), ("Assembly 2", "02cdde60c91089aedc780368"), ("Body 1", "da3f346abddcc37daf110da6"), ("Body 2", "75f812744fd403024278fc75"), ("Body 3", "7c5d6602aeaf377e91d9e7e5"),
                  ("Dial 1", "8d77f9dcb623794c552c2720"), ("Dial 2", "e966992b6a2b8ed6444e890f"), ("Stand", "e03240560c6519daf24061d7"), ("Battery Cover", "35dfdb66bd76b35ece17f179"), ("Terminal Plate", "25e0b7b08856df8d678c25cc")),
}
