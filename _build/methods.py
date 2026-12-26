"""How each part is built, read off its drawing. The main method comes first, then others it also needs.
The Review Lab uses this to review a miss with a different part made the same way."""

METHODS = {
    "revolve": ["Turned part (revolve)", "Sketch half the profile once on a centerline and revolve it, instead of stacking extrudes. Add cuts and holes after."],
    "flange":  ["Flange with a bolt pattern", "Sketch the outline, center hole and one bolt hole together, then pattern the hole about the center."],
    "circ":    ["Circular pattern", "Build the plain body, model one tooth, rib or hole completely, then pattern that feature."],
    "linear":  ["Linear pattern", "Model one hole, slot or tooth completely, check its size and spacing, then pattern it."],
    "plate":   ["Flat plate with holes and slots", "Put the whole outline and its holes in one sketch, use symmetry, and extrude once."],
    "bent":    ["Bent plate or bracket", "Draw the side profile as one line, then use a thin extrude with the sheet thickness. Cut holes from each face."],
    "mount":   ["Base plate with uprights or ribs", "Extrude the base, then the upright from a side plane using the midplane. Ribs and fillets come last."],
    "link":    ["Arm between bosses", "Sketch the boss circles first, then join them with tangent lines or arcs. Give each boss its own height."],
    "pipe":    ["Pipe, clamp or cross tube", "Make every outside tube solid and join them, then cut the bores last so they stay open."],
    "sweep":   ["Sweep along a path", "Draw the centerline path first, then the profile at its end. Hollow it with an inner profile or a shell."],
    "shell":   ["Shelled body", "Finish the outside first, fillets and draft included, then shell. Add inside bosses and cutouts after."],
    "block":   ["Block with cuts", "Extrude the most detailed outline first, then cut from the other views. Fillets and chamfers go last."],
    "loft":    ["Loft or taper", "Set up the end profiles on offset planes, or use draft on an extrude when every wall has the same angle."],
}

# Weekday Weekend parts
WD = """
001 revolve | 002 block | 003 block | 004 revolve shell | 005 block | 006 block bent | 007 pipe plate | 008 block
009 block | 010 revolve | 011 pipe mount | 012 sweep shell | 013 circ revolve | 014 block plate | 015 flange revolve | 016 mount shell
017 bent mount | 018 pipe mount | 019 pipe link | 020 link | 021 pipe link | 022 flange revolve | 023 plate circ | 024 pipe mount
025 bent block | 026 shell revolve | 027 revolve pipe | 028 bent | 029 sweep flange | 030 link flange | 031 circ plate | 032 pipe mount
033 pipe bent | 034 mount shell | 035 link | 036 mount | 037 flange circ revolve | 038 shell flange | 039 link | 040 block
041 block | 042 plate pipe | 043 shell block | 044 pipe revolve | 045 plate flange | 046 block | 047 plate block | 048 shell link
049 pipe link | 050 flange plate | 051 loft shell flange | 052 mount | 053 shell flange circ | 054 link bent | 055 revolve shell circ | 056 block loft
057 pipe circ | 058 bent link | 059 revolve linear | 060 pipe mount | 061 flange revolve | 062 shell | 063 circ revolve | 064 bent mount
"""

# Model Mania, Onshape and other single parts. Not listed on purpose: TooTallToby 25-02-02 (no drawing seen).
SINGLE = """
mm2001 mount bent | mm2002 pipe loft | mm2003 link flange | mm2004 shell loft | mm2005 loft | mm2006 shell revolve circ | mm2007 link | mm2008 link
mm2009 link loft | mm2010 link pipe | mm2011 pipe | mm2012 link | mm2013 link | mm2014 flange circ revolve | mm2015 flange circ shell | mm2017 plate circ
mm2021 shell flange | mm2022 sweep block | mm2023 block bent | mm2024 mount | mm2025 plate link
mm2001p2 mount bent | mm2011p2 pipe | mm2012p2 link | mm2014p2 flange circ revolve | mm2015p2 flange circ shell | mm2025p2 plate link
ttt2511a loft | ttt2511e block | cswp2 block | os2021 circ block
tp_highlander_1 linear bent | tp_highlander_2 linear bent | tp_highlander_3 bent plate
"""

# Test parts, in the order the test lists them
TEST = """
haslett: revolve block, revolve shell
westottawa: sweep, shell
plymouth: revolve shell, revolve, revolve pipe
colthornet: block shell, shell revolve, shell revolve, block
swhs: revolve sweep, revolve link, block
hatch: plate circ, plate, plate mount
ggso: block, linear block, block, block, sweep linear, sweep linear
greatoak: plate block, plate, link plate, link, linear shell, circ revolve
rickards: linear link, linear link, linear link, revolve circ, circ revolve, block, revolve, revolve
crank: revolve plate, revolve, link, link revolve
purdue26: bent, revolve, bent
mason: shell block, link shell, shell link, shell link, loft revolve, link shell, sweep, loft block
iolani: revolve block, revolve, revolve, revolve
cornell: shell block, loft circ, circ plate, plate, plate, revolve circ
hh26: revolve shell, revolve
nv: revolve, loft revolve, revolve
jordan: circ sweep, plate block, revolve circ, revolve, revolve circ
usc: shell block, revolve circ, revolve, sweep revolve, block loft, block
newtrier: block, revolve shell, loft plate, block
nv26: bent sweep, revolve block, block, revolve
carmel: loft shell, sweep revolve, plate, revolve sweep, block, plate block, revolve, loft revolve
uc: linear shell, plate
utreg: revolve, revolve, circ linear revolve, revolve circ
utinv27: plate bent, shell, shell block, shell, shell revolve, bent plate
atx: block shell, revolve circ, block, revolve
gull: link, block, link pipe
rsoi: flange revolve, flange revolve, bent, revolve, revolve
mvso: block, block, block loft, revolve
lasso: block, linear shell, shell loft, shell block, bent, linear bent
mit: sweep, revolve circ, plate, revolve, shell, sweep
mso1: mount, block revolve, revolve, revolve
ntso: block pipe, revolve circ
ssss: revolve block sweep, revolve
bots: sweep, bent
gripper: plate pipe, plate, link, block, link
mso2: revolve shell, revolve shell, link shell, revolve
chen: sweep shell, plate linear
fomo: revolve, revolve circ, plate circ, linear block
swhs26: block, plate revolve, revolve, link revolve
pcinv: revolve, plate, block linear, revolve, revolve
stuy: block, bent linear, sweep revolve, loft shell, block, revolve circ, revolve, pipe block
chs: linear revolve, plate, block, mount block, loft block, plate bent, sweep loft, block linear
milpitas: block mount, block, plate, revolve shell
gyro: revolve, plate, revolve, revolve
whaleso: block revolve, revolve block, revolve, revolve
table: sweep, loft shell mount, revolve shell
valve: flange pipe, revolve, link, revolve, flange, plate
ucsb: shell revolve pipe, mount link, link
spinner: circ link, revolve, revolve, circ revolve, revolve, revolve, revolve
latch: bent mount, bent link, revolve, revolve, sweep
desk: revolve, revolve block, loft block, linear block, block
measure: revolve circ, block, bent, plate
hoop: plate, sweep shell circ, sweep circ, bent
riohondo: link, revolve, revolve shell loft
padlock: revolve, sweep, shell block, plate circ, link, circ revolve
slhs: mount block, linear revolve, plate, revolve block, plate
yuso: circ plate, block shell, link, sweep loft
trophy: revolve shell, loft sweep, revolve shell, loft circ revolve
sharpener: revolve circ, link, sweep circ, shell, plate flange, mount revolve shell
vise: linear block, block, revolve, block mount, block bent, sweep revolve
vehicle: bent, revolve, revolve, revolve, mount block, revolve, plate, circ shell revolve
multimeter: shell block, revolve linear, plate, shell, sweep revolve
pel_bitset: revolve, revolve, revolve, revolve, revolve
pel_caster: mount bent, revolve circ
pel_monitor: block, revolve linear, plate, pipe link
pel_mic: bent, plate revolve
pel_lamp: plate circ, bent sweep, revolve, revolve
pel_jack: linear shell, block, revolve
pel_vblock: revolve, bent link, block
pel_glue: revolve circ, block loft, linear block, link
pel_arbor: revolve circ, revolve circ, revolve
pel_ujoint: bent link, pipe circ
pel_piston: link plate, link, revolve shell, revolve
pel_toggle: revolve, revolve, revolve, bent plate, bent plate, link plate
pel_valve: flange revolve, flange circ, bent link
pel_extruder: mount plate, link bent, revolve, revolve
"""


def part_methods():
    """{catalog id: [main method, other methods]}"""
    out = {}
    for chunk in (WD + SINGLE).replace("\n", "|").split("|"):
        w = chunk.split()
        if w:
            out["p:" + w[0]] = w[1:]
    for line in TEST.strip().splitlines():
        tid, parts = line.split(":")
        for i, p in enumerate(parts.split(",")):
            out[f"t:{tid}:p{i}"] = p.split()
    for k, v in out.items():
        assert v and all(m in METHODS for m in v), (k, v)
    return out
