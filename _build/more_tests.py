"""Twelve tests added 2026-12-26: public Onshape tryouts, scrimmages and small invitationals, nearer regional difficulty.

All document ids are public and copyable (checked signed in, 2026-12-26). Part keys are exact volumes in mm³ and every
assembly center of mass was read from the answer-key document's Mass properties. Thirteen part keys were also worked out
by hand from the drawings and match within 0.002%.
levels: geometry level (same formula as RERATE in build.py) + 1.0, averaged with an estimate from reading the drawings.
"""

def od(did, wid, eid=None):
    return f"https://cad.onshape.com/documents/{did}/w/{wid}" + (f"/e/{eid}" if eid else "")

def P(name, mat, v, note=None):
    return dict(name=name, mat=mat, key=(v, "mm³"), **({"note": note} if note else {}))

def T(name, event, units, level, geo, why, parts, asm, links, setup, skills, tips):
    return dict(name=name, event=event, units=units, limit=50, level=level, expert=30, kind="test", conf=0.4, viewer=dict(mode="links"),
                why=why + f" Level {level:.1f}: its parts' geometry rates {geo:.1f}, plus 1.0 for tournament drawings, averaged with an estimate from the drawings.",
                parts=parts, asm=asm, links=links, setup=setup, skills=skills, tips=tips)

def L(blank, key):
    return [("Test + drawings (submission document)", od(*blank), "test"), ("Answer key (Onshape)", od(*key), "key")]

COPY = "Open the submission document and <b>Make a copy</b>. "

NEW_TESTS = {
 "mso1": T("Swivel Base", "MSO Tryout #1", "millimeters", 3.6, 3.2,
   "A steel base with two uprights, a steel joint, and a brass screw and nail. The washer and pin are given. Simple shapes and one clean assembly.",
   [P("Base", "Carbon Steel", 196255.815), P("Joint", "Carbon Steel", 63964.635, "The drawing doesn't label how deep the joint is front to back. Use 30."),
    P("Screw", "Brass", 13438.038), P("Nail", "Brass", 6564.913)],
   dict(key=dict(com=(0.0, -0.1711, 37.0820), unit="mm"), note="Put the bottom center of the base on the origin, as the assembly drawing shows. The washer and screw pin are given and count too."),
   L(("90aa0834d8f5172fa821a0a8", "74a1f74e6e16465698f9e9d2"), ("eaf513a553a6528ed7e08267", "edd613e44a91ccd839c5689e")),
   [COPY + "The drawings are the PDF tabs.", "Model into the empty Base, Joint, Screw and Nail part studios. Washer and Screw Pin are already made.",
    "Build Assembly. It starts empty."],
   ["Uprights drawn once and mirrored", "Hexagon and octagon heads", "Stacking parts on one axis"],
   ["The screw head is a hexagon and the nail head is an octagon.", "Start with the screw and the nail: they're quick."]),

 "ntso": T("Minikit", "NTSO Tryout 2025", "inches", 3.6, 2.7,
   "Two LEGO-style parts: a round 2x2 brick with a hollow underside, and a small plate with studs on its side. The other ten parts are given. The brick is most of the work.",
   [P("1x1 Plate with Side Studs", "ABS", 10142.253), P("2x2 Round Brick", "ABS", 35364.998)],
   dict(key=dict(com=(0.131283, -0.020642, 1.355366), unit="in"),
        note="This uses ABS for every part, like the test document. Four small parts in the key document have no material, so the key's own number is different. Two of the side stud plates and one brick go in. Don't move the parts that are already fixed."),
   [("Test (submission document)", od("0ef0ffa36e0afda4a7309c3c", "467db09c6009be5c3e2bbc94"), "test"),
    ("Drawings (tabs in the answer-key document)", od("7fd6379a1b76968c1a8b25bd", "cbf59c627a60842e88a41191", "dfe32602e89d7a06b000ac48"), "drawings"),
    ("Answer key (Onshape)", od("7fd6379a1b76968c1a8b25bd", "cbf59c627a60842e88a41191"), "key")],
   [COPY + "It has no drawings in it.", "The drawings show on the session page. They're also tabs in the answer-key document: there, open <b>only the drawing tabs</b> (the part studios are the answer).",
    "Model into the two studios marked EDIT THIS, then finish the Minikit assembly."],
   ["Four-way symmetry: model a quarter, then pattern", "Reading two section views", "An assembly of many small stacked parts"],
   ["Do the side stud plate first. It's quick and safe points.", "Read the three keyed notes next to the brick before you sketch it."]),

 "ssss": T("Pneumatic Cylinder", "SSSS 2025", "millimeters", 3.7, 2.9,
   "Two parts: a steel cylinder with square end plates and small air ports, and an aluminum piston. The base plate and tie rods are given.",
   [P("Cylinder", "Carbon Steel", 73142.579), P("Piston", "Aluminum - 6061", 24423.864)],
   dict(key=dict(com=(1.0, -0.9449, 52.1179), unit="mm"), note="Keep the given base plate where it is: it's already in the key's position. The piston sits at the bottom of its travel."),
   L(("590917304e2af8cf4137aee2", "2a325c2bb5ec0c06b61053eb"), ("7da135ba05e4ea9a6eb6f030", "564dc2427cc1e792c2062a91")),
   [COPY + "The drawings are the PDF tabs.",
    "<b>Clear it first.</b> The public copy has another student's work in it, and that cylinder is wrong. In your copy, delete every feature in Cylinder and Piston, and delete both <i>Part 1</i> items from the assembly.",
    "Model both parts, then add them to Pneumatic Cylinder Assembly. The base plate and four tie rods are already there."],
   ["Revolve from a section view", "Small ports that turn a corner", "Countersinks on both sides"],
   ["The two air ports are tiny but they're on the drawing, so cut them.", "Do the piston first: one revolve and one cross tube."]),

 "bots": T("Tupperware", "BOTS Invitational 2026", "inches", 3.9, 3.0,
   "Two parts: a glass container with curved walls and a rim, and a snap clasp used twice. The lid and seal are given.",
   [P("Container", "Glass", 165382.045), P("Clasp", "Polypropylene", 3870.931)],
   dict(key=dict(com=(0.0, 0.0, -0.649165), unit="in"), note="Keep the given lid where it is: it's fixed in the key's position. The seal overlaps the container on purpose."),
   L(("ed69f02b7266e9c29351c484", "c62f959bb57242bdb912db14"), ("8d55b9fb37c706309df8cf84", "0b6aba727d53238d0e866398")),
   [COPY + "The drawings are the PDF tabs.", "Model Container and Clasp in their part studios, then build Tupperware Assembly. The lid and seal are already in it. You need two clasps."],
   ["Sweeping a wall section around a rounded rectangle", "A thin profile from detail views", "Placing parts around a fixed given part"],
   ["The clasp is light but it has the most small sizes. Zoom in on Detail B.", "The clasp's hook has thin end walls, so it isn't one straight extrude."]),

 "gripper": T("Robot Gripper", "SHSSO", "millimeters", 3.9, 3.6,
   "Five flat aluminum parts (base plate, gripper, swing arm, actuator, control arm). Every part is quick. The work is placing fifteen parts and pins that line up.",
   [P("Base Plate", "Aluminum", 538632.487), P("Gripper", "Aluminum", 217201.328), P("Swing Arm", "Aluminum", 17220.132),
    P("Actuator", "Aluminum", 108922.562), P("Control Arm", "Aluminum", 10950.354)],
   dict(key=None, note="The assembly drawing has no sizes, so it doesn't say how far open the gripper is or where the origin goes. The connector pins have no drawing and the key leaves them out. Compare the look with the answer model."),
   L(("635340427fb7b09f5d64a777", "3747c821cb6920d8eb30d44e"), ("60ddba489f3ca897e7a9a323", "b9c165c79157b1f8653e301c")),
   [COPY + "The drawings are the picture tabs, one per part plus the assembly.", "Model into the five empty part studios.",
    "Build Robot Gripper Assembly: 1 base plate, 1 actuator, 2 grippers, 8 swing arms and 4 control arms. Skip the pins."],
   ["Flat plates with holes", "Arms with thicker round ends", "Concentric mates in a moving linkage"],
   ["The swing arm and control arm are almost the same part, so copy one to make the other.", "All five parts are Aluminum."]),

 "mso2": T("Water Bottle", "MSO Tryout #2", "inches", 3.9, 3.3,
   "Four parts that stack: a thin steel bottle, a screw-on top, a hinged cap and a rubber boot. The hinge pin is given.",
   [P("Bottle", "Stainless Steel 303", 151851.869), P("Top", "ABS", 47637.572), P("Cap", "ABS", 22731.754), P("Bottom", "Silicone Rubber", 32616.146)],
   dict(key=dict(com=(-0.0047323, -0.0047323, 4.817783), unit="in"), note="The origin is at the bottom center, on the underside of the rubber boot. The top view shows which way the hinge points."),
   L(("ef56891e50e2ab36a4ac8e2a", "f96c43e560221e848fd11d24"), ("689176634b11d5f91aad63f3", "6f51315a7a5b179b5274c031")),
   [COPY + "The drawings are the PDF tabs.", "Model into the empty BOTTLE, TOP, CAP and BOTTOM part studios. PIN is already made.", "Build THERMOFLASK. It starts empty."],
   ["Thin walls from a section view", "Shell with one open face", "Four materials' worth of parts on one axis"],
   ["The bottle's dished floor is easy to miss. It's in Section A-A.", "The bottle is the heaviest part, so its wall matters most for the center of mass."]),

 "chen": T("Exhaust Manifold", "Ian Chen tryout 2025", "inches", 4.2, 2.8,
   "Two cast iron parts: four bent pipes that join into one outlet, and the flat plate they sit in. The pipes are the hard part.",
   [P("Runners", "Cast iron", 3871243.738, "The drawing leaves out two sizes. The pipes are 5.000 apart, center to center, and the outlet face is 14.000 from the line of pipe centers."),
    P("Collectors", "Cast iron", 171272.856, "The drawing doesn't label the straight bars. They are 1.000 wide.")],
   dict(key=dict(com=(0.299051, 4.367291, 3.365906), unit="in"), note="The origin is the middle of the plate's bottom face. The pipe ends are flush with that face, and the pipes run toward +Y."),
   L(("30382202929a4a20c590bd19", "940b2fb462ace0aa447b4033"), ("f0dc9b418b7ed289b7bf9319", "2d0a66e18166d41ed3d392cb")),
   [COPY + "The drawings are the drawing tabs and one picture tab.", "Model into the empty Runners and Collectors part studios.", "There's no assembly in the document, so make a new one."],
   ["Sweeps along bent paths", "Joining bodies, then one shell", "A plate made of repeated circles and bars"],
   ["Do the plate first. It takes a few minutes.", "Build all four pipes solid and shell them together at the end."]),

 "fomo": T("Sign Post", "FOMO 2026", "inches", 4.2, 3.9,
   "A sign post, its steel foot, a radiation sign and a road, in four materials. The screws are given. Each part is short, so this one is about speed.",
   [P("Sign Post", "Aluminum - 6061", 71225.417), P("Sign Post Bottom", "Carbon Steel", 197931.921), P("Radiation Sign", "Aluminum - 5052", 55460.813),
    P("Road", "Concrete", 14914276.623, "The drawing leaves out some sizes. The slab is .750 thick, the painted lines are .250 tall and the dashes are 1.500 wide. Counting from the bottom, the gap after the fourth dash is 1.705 instead of 2.200.")],
   dict(key=dict(com=(0.395339, 1.027551, 0.582252), unit="in"), note="Center the road's underside on the origin, as the second assembly sheet says. The two screws are given."),
   L(("11bd10fb7308dfca2592aa03", "5a1423f4b75b3a8fdd8976ed"), ("41b3f364940ca7d227cd4208", "61b3c7c5d6d7ff3475f73374")),
   [COPY + "The drawings are the PDF tabs.", "Model into the four empty part studios.", "Build Sign Post Assembly. Its two screws are already there. Leave the assembly named DON'T TOUCH alone."],
   ["Revolve plus a bolt circle", "Raised shapes with a circular pattern", "Rows of repeated blocks"],
   ["The road is almost all of the mass, so its position sets the center of mass.", "Four materials: read every title block."]),

 "swhs26": T("Air Cylinder with Clevis", "SWHS Invitational 2026-27", "millimeters", 4.2, 3.5,
   "Four parts (barrel, front cap, rod and clevis) in an assembly with many given parts. The parts are friendly. The assembly is the big job.",
   [P("Barrel", "Aluminum - 6061", 170589.288), P("Front Cap", "Aluminum - 6061", 42618.903), P("Rod", "Stainless Steel 303", 25122.360), P("Clevis", "Steel 1020", 22225.598)],
   dict(key=dict(com=(72.9296, 0.0232, 28.0784), unit="mm"),
        note="The drawings don't give the origin or how far the rod sticks out. Origin: the center of the rear mounting foot's bottom face, with X pointing along the cylinder to the clevis and Z up. Leave 15 between the front cap and the clevis."),
   [("Drawings (tabs in the answer-key document)", od("b753d4a810082eae6cb76d0f", "c57ace71338b8b6467f785ee", "23f6f13df513cb5fac3e406d"), "drawings"),
    ("Given parts (in the answer-key document)", od("b753d4a810082eae6cb76d0f", "c57ace71338b8b6467f785ee", "20a9facdf5879d3c567333e1"), "start"),
    ("Answer key (Onshape)", od("b753d4a810082eae6cb76d0f", "c57ace71338b8b6467f785ee"), "key")],
   ["There's no public blank document. The drawings show on the session page, so start by modeling your four parts in a <b>new document</b> of your own. Don't open the key's part studios yet.",
    "When your four parts are done, open the <b>Given parts</b> link and <b>Make a copy</b>. Opening it from that link keeps your attempt ranked.",
    "In your copy, make a new assembly. Insert your four parts from your own document (make a version of it first), then insert these from <i>SOURCE Cylinder Parts</i>: Rear Cap, Piston, Clevis Pin, 2 Mounting Feet and 4 M5 screws. Add the <i>Tie Rod Subassembly</i> four times."],
   ["Square caps with corner holes", "Revolve, then cut flats", "A long assembly with many given parts"],
   ["The four corner holes are the same on the barrel and the cap.", "The front cap has a hidden round pocket. Look for the dashed lines and Detail B."]) | dict(given_from_key=True),

 "pcinv": T("Holiday Figure", "PC Invitational · Dec 19, 2026", "millimeters", 5.2, 5.1,
   "Five parts of a wooden figure: body, belt buckle, boot, hat and dowel pin. The belt, head and arms are given. Rounded shapes and many small fillets.",
   [P("Body", "Lignum Vitae (Ironwood)", 378691.150), P("Buckle", "Brass", 1160.375), P("Boot", "Lignum Vitae (Ironwood)", 32417.901),
    P("Hat", "ABS", 425904.697), P("Dowel Pin", "Stainless Steel 304", 1183.333)],
   dict(key=dict(com=(100.0050, -0.7834, 259.0363), unit="mm"), note="Keep the given belt where it is: it's in the key's position, and everything else is placed from it. You need 2 boots and 4 dowel pins. One arm is raised 45°."),
   L(("8d7f20ef5d96e6ba79b900ba", "0d3fb296c33bf80f086a9f12"), ("440e46e0a3ffbc0f98678d85", "99f54f4033e49cf639b2f3ba")),
   [COPY + "The drawings are the PDF tabs.", "Model into the empty Body, Buckle, Boot, Hat and Dowel Pin part studios.",
    "Build Full Assembly. The belt, head and two arms are already in it. Move the head and arms into place, but not the belt."],
   ["Tapered revolves", "Adding fillets in a good order", "Placing copies with dowel pins"],
   ["The dowel pin and the hat are one revolve each, so do them first.", "Lignum Vitae is in Onshape's wood list."]),

 "stuy": T("Subway Turnstile", "StuySO 2026-27", "inches", 6.1, 6.7,
   "Eight parts and four full turnstiles in the assembly. The small parts are friendly, but the body and the card readers are long. This is one of the bigger tests here.",
   [P("Body", "300 Series Stainless Steel", 361107379.194), P("Spiked Divider", "300 Series Stainless Steel", 3466586.850), P("Overhead Arch", "300 Series Stainless Steel", 1651177.311),
    P("OMNY Reader", "300 Series Stainless Steel", 2668653.041), P("Metrocard Reader", "300 Series Stainless Steel", 955556.129), P("Turnstile Hub", "Carbon Steel", 951084.009),
    P("Turnstile Arm", "300 Series Stainless Steel", 557447.899), P("Paddle", "Polycarbonate", 327456.468)],
   dict(key=dict(com=(69.748075, 1.992602, 27.412925), unit="in"), note="Don't move the Provided Body or give it a material: the key leaves it without one, so it adds no mass. Build one turnstile, then copy it three times."),
   L(("691ebcd1a0792f4b9c40b716", "729f1fa2265818f4d1b76123"), ("2639675595dd06ee34b0dd84", "a1876f18d9bca3867d635162")),
   [COPY + "The drawings are the PDF tabs.", "Model into the eight empty part studios.", "Build Turnstile Assembly. The Provided Body is already in it."],
   ["Choosing which parts to do first", "Text and hole grids", "One finished group, then a pattern in the assembly"],
   ["The arm, hub, arch and divider are the quick points. Do them first and leave the body for last.", "The body's text uses the Allerta font."]),

 "chs": T("3D Printer Room", "Carmel Scrimmage 2026-27", "inches", 6.2, 7.3,
   "Eight parts that stack up in a given room: a table, plates, a printer and its cable. Most parts are blocks, but there are many of them. This is one of the bigger tests here.",
   [P("Table", "Oak, White", 97495995.382), P("Wood Plate", "A2 Stainless Steel", 15855284.558), P("Printer Base", "400 Series Stainless Steel", 85319341.914),
    P("Support", "400 Series Stainless Steel", 8621849.439), P("Printing Apparatus", "400 Series Stainless Steel", 2001678.077), P("Print Plate", "A2 Stainless Steel", 802593.400),
    P("Cable", "Polyurethane", 166800.969), P("Prints", "ABS", 2184131.752)],
   dict(key=dict(com=(35.314429, -34.613429, 25.163614), unit="in"), note="Don't move the given room or give it a material. The wood plate really is steel in the key."),
   L(("cc5fdda3a0f88cf492cf428e", "ed9f307185b33424a65cb6be"), ("688c137167619c3e03263612", "2b8e76893909ca1ea37f58be")),
   [COPY + "The drawings are the drawing tabs.", "Model into the eight empty part studios.", "Build Printing Room Assembly. The room is already in it."],
   ["Choosing which parts to do first", "Legs and grooves with patterns", "Lofts with no start or end conditions"],
   ["The wood plate, print plate and printer base are quick points. Leave the cable for last.", "The table drawing says Oak: the key uses Oak, White."]),
}

NEW_PDIFF = {
 "mso1": [(3.0, "A plate with two rounded uprights."), (3.0, "A tapered block with a cone-tipped hole."), (2.0, "A pin with a hexagon head."), (2.0, "A pin with an octagon head and a cone tip.")],
 "ntso": [(2.8, "A small plate with a round tube on its side."), (4.4, "Four-way pattern with a hollow, sloped underside.")],
 "ssss": [(4.2, "End plates, a thin tube and two tiny corner ports."), (2.8, "One revolve plus a cross tube.")],
 "bots": [(4.4, "A curved wall section swept around a rounded rectangle."), (4.2, "A thin hook profile from detail views.")],
 "gripper": [(3.2, "A plate with 120° corners and a tube through it."), (2.0, "A plate."), (2.4, "A thin arm with three round ends."), (2.0, "A block and a rod."), (2.0, "A thin arm with two round ends.")],
 "mso2": [(4.0, "A thin revolve with a dished floor."), (3.2, "A shelled revolve with a spout and a hinge block."), (3.4, "A tapered arm joined to a hollow cap."), (2.2, "One revolve.")],
 "chen": [(5.0, "Four bent pipes joined and shelled."), (2.6, "A flat plate of circles and bars.")],
 "fomo": [(3.0, "A long rod with two small screw bosses."), (3.0, "One revolve with a bolt circle."), (3.6, "Raised shapes on a disc."), (2.8, "A slab with rows of blocks.")],
 "swhs26": [(3.0, "One extrude."), (4.2, "A plate with a round step, a groove and several holes."), (2.4, "One revolve with two flats."), (3.4, "A round body with a fork.")],
 "pcinv": [(5.0, "Tapered revolves and two legs."), (4.2, "A flat shape with fillets everywhere."), (5.2, "A rounded toe with a ribbed sole."), (3.6, "One revolve with many arcs."), (1.6, "One revolve.")],
 "stuy": [(6.8, "Large, with panels, text and angled pockets."), (3.2, "A bent sheet with teeth."), (3.0, "A sweep with two end rings."), (6.0, "A tapered shell with a screen and a hole grid."), (5.0, "Angled faces and a curved slot."),
          (4.0, "A revolve with three angled holes."), (1.4, "A rod with a round end."), (5.4, "Two tubes with a ribbed fin.")],
 "chs": [(5.6, "Four turned legs, slats and rails."), (1.8, "A plate with rounded edges."), (3.4, "A block with slots and an angled screen."), (4.0, "A frame with grooves and small braces."), (4.4, "A bar with a tapered head and nozzle."),
         (2.8, "A thin plate with two tabs."), (5.6, "Sweeps and lofts for the plug."), (4.4, "Four wedges with small shapes on them.")],
}

def _f(kind, d, w, *els): return (kind, d, w, list(els))
NEW_DRAWINGS = {
 "gripper": _f("file", "635340427fb7b09f5d64a777", "3747c821cb6920d8eb30d44e", ("Assembly", "d209cd03aaaa3e550520ef0d"), ("Base Plate", "5c4349fecb311de1af97804d"), ("Gripper", "d9f12d91596bea67f9159f77"),
               ("Swing Arm", "323d30b6a3aed2eba176e693"), ("Actuator", "50eded47f877de32668349c8"), ("Control Arm", "33fe158e807612340b78343d")),
 "mso1": _f("file", "90aa0834d8f5172fa821a0a8", "74a1f74e6e16465698f9e9d2", ("Assembly", "d68fe5bedca63423c5580147"), ("Base", "f198c93727d229bcd843dbb8"), ("Screw and Nail", "abdf33bdb981dfb866d2365a"),
            ("Joint, Washer, Screw Pin", "3527b8bd81b22072b381621f")),
 "mso2": _f("file", "ef56891e50e2ab36a4ac8e2a", "f96c43e560221e848fd11d24", ("Assembly", "c789bd04f513ac12b5045257"), ("Bottle", "c7fa2dce3ead54ee97c57077"), ("Top", "a923a7917e41eb1a6f075c8e"),
            ("Cap", "2418f8ea5a29d7dba2004b31"), ("Bottom", "7aec65c5aa674ebafb6ab1dc")),
 "ssss": _f("file", "590917304e2af8cf4137aee2", "2a325c2bb5ec0c06b61053eb", ("Assembly", "661c459b6c35495f25711521"), ("Cylinder", "43f73695533f73c2697a6feb"), ("Piston", "9a7af68cbff26f2404dceb10")),
 "bots": _f("file", "ed69f02b7266e9c29351c484", "c62f959bb57242bdb912db14", ("Assembly", "1a3bc67fddf4964747c38261"), ("Container", "2e0ad4b12121586d55c1d3c8"), ("Clasp", "cebe1d5731557a1193a3a734")),
 "pcinv": _f("file", "8d7f20ef5d96e6ba79b900ba", "0d3fb296c33bf80f086a9f12", ("Assembly", "e1e20cecc761081f233e80e8"), ("Body", "f49ccbc8d6bfc0e16405abed"), ("Buckle", "6239d78c5e6ca76453b84e09"),
             ("Boot", "997f46a86a9f349075bbc573"), ("Hat", "3ca2689835069b06da80ca6d"), ("Dowel Pin", "9164297b56117f6f5a1f44c9")),
 "fomo": _f("file", "11bd10fb7308dfca2592aa03", "5a1423f4b75b3a8fdd8976ed", ("Assembly 1", "bab0f7fd137a4969ba333a5e"), ("Assembly 2", "7044c23118ccf8cdf8916b58"), ("Sign Post", "82b83ace87ecb9e586fafd55"),
            ("Sign Post Bottom", "113788086cbf600f4b8751f1"), ("Radiation Sign", "d6c6b96e0349f1c1e634e31d"), ("Road", "117b6b33300b5e587bb67c22")),
 "stuy": _f("file", "691ebcd1a0792f4b9c40b716", "729f1fa2265818f4d1b76123", ("Assembly", "7d3f0e0028eac2fdf698b012"), ("Body", "70704681d61c0143ee56d03d"), ("Spiked Divider", "eb8825dbaaecb812a83ad0fe"),
            ("Overhead Arch", "63b07fa0aae47fbf9f0b3755"), ("OMNY Reader", "ba0c83cb0bbea4c13f370262"), ("Metrocard Reader", "ce1b830e90e5a7aebdc28337"), ("Turnstile Hub", "2f0dbffa162b4879288a88e7"),
            ("Turnstile Arm", "1fe0a0f3d93272828135a27e"), ("Paddle", "9ae3ed48af84418b98ec5023")),
 "chs": _f("tab", "cc5fdda3a0f88cf492cf428e", "ed9f307185b33424a65cb6be", ("Assembly", "03bb92e78c41868d1cceb152"), ("Table", "b24ee654b135730f47fac0c6"), ("Wood Plate", "a43e5e00b83cb4cdeb49b3cb"),
           ("Printer Base", "178ab866cac849ae64fe06e7"), ("Support", "8358fa1a452bdf2a557cd168"), ("Printing Apparatus", "490d8d3eb737335c7bc04f30"), ("Print Plate", "70998647d14de739a2067d43"),
           ("Cable", "70a3a7369bb5673904d94367"), ("Prints", "bc2f7b5cd47764d565f72321")),
 "chen": _f("tab", "30382202929a4a20c590bd19", "940b2fb462ace0aa447b4033", ("Assembly", "e007fef3a19436ec48522195"), ("Runners", "7dd0613783ca980bf3d93778"), ("Collectors", "a10f9083ee084c70497aaca0")),
 # These two have their drawings only in the answer-key document: the links go straight to the drawing tabs.
 "ntso": _f("tab", "7fd6379a1b76968c1a8b25bd", "cbf59c627a60842e88a41191", ("Assembly", "dfe32602e89d7a06b000ac48"), ("Round Brick", "eda008ead03bd9f56dbdc8fa"), ("Side Studs Plate", "48a3657b8c0a6e10692da117")),
 "swhs26": _f("tab", "b753d4a810082eae6cb76d0f", "c57ace71338b8b6467f785ee", ("Assembly", "23f6f13df513cb5fac3e406d"), ("Barrel", "f7b738c1578469555f56b379"), ("Front Cap", "36555733bfc1b7df1834783f"),
              ("Rod", "ac37e53aed5e8be102b9f3b2"), ("Clevis", "f9ae608b73bc4cbe52106300")),
}
