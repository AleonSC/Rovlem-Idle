"""The rare drops, Thieving's stealth gear, the tier 0 weapons, the spyglass and the skilling outfits. Each entry:
base colour, rows (as in plate.py; a held thing's as in held.py, with its grip) and its own letters."""
from ..core import hexc
from .held import r

HEAD = {
    "bone_helmet": ("#e6dcc4", (9, """
.12
..122
...122
...41222
....4222222
...1122222223
..112222222223
..122222222223 3
..1222222IIII33
..1222222IIII33
..2222222IIII33
..32222222II.I3
...3222222222 3
....332W3W3W33
.....33W3W3W.
.....4333333
......4W4W4"""), {}),
    "golem_helm": ("#7d776e", (10, """
....1122222
...112222223 3
...12222222333
..1122M2222333
..12222MM22233 3
..122222M4444444
..1222224zzZz44
..22222224zz444
..2222M222222333
..222MM22222233
..3222222444433
..3222222222333
..3332232223333
...43333333334
...44.4444.44"""), {"M": "#5f7a34", "z": "#ffb03a", "Z": "#fff0b0"}),
    "burlap_hood": ("#a8834f", (11, """
.....1.2
.....K222
....112222
...11222222
...122322223
..1122223222
..1223222IIs3
..1222322sEs3
..2232222IIs3
..222322322223
..3222232322 3
...KkKkKkKkK
...2232233 3
..223.223.3"""), {}),
    "masquerade_mask": ("#5a3a7a", (13, """
......RR
.....RRr
....hhRrh
...hhhhhhhh
...hhhhhhhh
..hhhhhsssss
..GGGG122222G
..hhhh12WEW23G
..hhhhG222233G
...hhhsGGGsss
...hhsssssss
.....ssssss
......SSSS"""), {"h": "#3a2a20", "R": "#ff7a8a", "r": "#c9405a"}),
}
BODY = {
    "frostplate": ("#a9d8f0", (23, """
.W
.1W..W
.12W.1W
..122122222333
.1122222312223 3
.1W22222312W23 3
.12222222312223 33
.2222222231W22 33
..3322233312223
...33333.2222333
....WWWWWWWWWWW
....1222232233
...12W2223223W3
...1222223222333
...W2.2W.32.W33"""), {"W": "#f4fcff"}),
    "shadowweave_vest": ("#2c2834", (25, """
....11222223
...1122222233
..11222232223 3
..12222232D23 3
..12222232223 3
..22222232D23
...333322222 3
....KKKKKKKDKK
....1222232D33
....1222232233
...12222232.333
...2222222.3333
...33333.33.33"""), {"D": "#8a7aa8"}),
}
LEGS = {
    "padded_breeches": ("#5a5668", (37, """
....1223.2233
....2332.2333
....1223.2233
....2332.2333
....1223.2233
....3333.3333
....1223.2233
....4444.4444"""), {}),
}
CAPE = {"midnight_cloak": ("#1f2a4a", (24, """
...1222222
..112222222
.1122222222
.1222322222
11222322222
12223222232
12223222232
12232222232
122322222322
12232222232 2
122322222322 2
1223222223222
2233222223222
2233222232222
2233222232222
.22322223222
.33.3333.333"""), {}),
    "foxtail_cape": ("#c8602a", (23, """
....WWWWW
..WWWwWWWW
.WwWWWWwWW
.1122222wW
.1222322222
11222322222
12223222232
12223222232
12232222232
122322222322
12232222232 2
122322222322 2
1223222223222
2233222223222
WW3322WW22WWW
WWWW3WWWW3WWW
wWWWwWWWWwWWW
.wWw.wWWw.wWw"""), {}),
    "golden_mantle": ("#8c6040", (23, """
....YYGYY
..YYGYYGYY
.YGYYGYYGY
.YYG22222G
.1122322222
11222322222
12223222232
12223222232
12232222232
122322222322
12232222232 2
122322222322 2
1223222223222
2233222223222
YY3322YY22YYY
GYYY3YYGY3YYG
gGYGgGYYGgGYG
.gGg.gGGg.gGg"""), {"Y": "#ecc256", "G": "#c98f30", "g": "#8a5a20"}),
    "whitestag_cloak": ("#ccd4e4", (21, """
.....M
.M..MM
.MM.MWWWW
..MMMWWWWW
.WWMWWwWWW
.1122222wW
.1222322222
11222322222
12223222232
12223222232
12232222232
122322222322
12232222232 2
122322222322 2
1223222223222
2233222223222
2233222232222
MM2332MM23MMM
mMMm3MMmM3MMm
.mMm.mMMm.mMm"""), {"M": "#ecd890", "m": "#c09c50"})}
BOOTS = {"felt_slippers": ("#7a6a78", (43, """
....1223.1223
...11223311223
..W222233222 33"""), {"W": "#c2483f"}),
    "harefoot_boots": ("#b08a5a", (40, """
...WWWw.WWWw
...wWWw.wWWw
....1223.1223
....1223.1223
....2223W2223W
....222WW222WW"""), {}),
    "crocskin_boots": ("#4a7440", (39, """
...kkkk.kkkk
....1D23.1D23
....12D3.12D3
....1D23.1D23
....22D3.22D3
....2D223 2D223
....2222W2222W"""), {"D": "#b0cc80"}),
    "frostpaw_boots": ("#8cb4d0", (39, """
...WWWw.WWWw
...wWWWwwWWW
....1223.1223
....1223.1223
....1223.1223
....22223 22223
....2222D2222D"""), {"D": "#2e2824"})}

SHIELD = {
    "wyvern_shield": ("#4f8a6a", r("""
D...1222...D
DD.122233.DD
.D12G2G333D.
.1G22G22G33.
.12G2G2G233.
1G22GDDG22G3
122GDWWDG233
1G22DWWD2G33
.22GGDDGG33.
.2G22G22G33.
..22G2G233..
...2G2G33...
...322333...
....3333....
.....33....."""), {"D": "#c9b26a", "G": "#356150"}),
    "starward_aegis": ("#3a3a78", r("""
....MMMM....
..MM1222MM..
.M112W2223M.
.M122222 23M.
M12W2zz222 3M
M122zZZz2W3M
M12zZZZZz23M
M12zZZZZz33M
M122zZZz233M
M1W22zz2233M
.M12222W33M.
.M22W22233M.
..MM2333MM..
....MMMM...."""), {"M": "#8ff0b0", "z": "#f0a040", "Z": "#fff0c4"}),
    "lamplighter_lantern": ("#4a4f5a", r("""
....11....
...1..3...
...1..3...
...1223...
.11222233.
..1zzzz3..
..1zZZz3..
..zZZZZz..
..1zZZz3..
..1zzzz3..
.11222233.
..222233.."""), {"z": "#9fe870", "Z": "#f0ffd8"}),
    "shuttered_lantern": ("#5a5660", r("""
....11....
...1..3...
...1223...
.11222233.
..122zZ3..
..122zZ3..
..122zZ3..
..122zZ3..
.11222233.
..222233.."""), {"z": "#f2b84a", "Z": "#ffe9a8"}),
}
WEAPON = {
    "troll_club": ("#7a5130", r("""
...122....
W.12223.W.
.W12223W..
..122233..
.112223 3..
W122223 3W.
.122233 3..
.W122233..
W.12223.W.
..12233...
...123....
...KkK....
....13....
....13....
....13....
....Kk....
....kK....
....Kk....
....13....
...444...."""), (4, 16), {"W": "#dfe4ea"}),
    "wraith_blade": ("#8fd6c2", r("""
....z......
.....1.....
z...1z.....
....1z3....
...11z3....
...1zz.....
....1z3..z.
....1z23...
...11z23...
...1zz3....
....1z3....
.z..1z23...
...11z23...
...1zz3....
....1z3....
....1z3....
.K..1z3..K.
.KK.kzk.KK.
..KKkzkKK..
...KKKKK...
....KvK....
....vKv....
....KvK....
.....z....."""), (5, 21), {"z": "#c8fff0", "Z": "#ffffff", "K": "#3a3046", "k": "#54466a", "v": "#241c30"}),
    "drakefang": ("#efe6d2", r("""
.......1...
......12...
.....112...
.....123...
....112R...
....12R3...
...112R3...
...12RR3...
...12R33...
...12R33...
...12R33...
...12R33...
...12R33...
...112R3...
...112R3...
....12R3...
....12R3...
G...123...G
GG.GGGGG.GG
.GGGYRYGGG.
....nRn....
....RnR....
....nRn....
....GYG...."""), (5, 21), {}),
    "reapers_scythe": ("#4a3424", r("""
....z......
...sssssss.....
..sSSSSSSSSs...
.sS..13..SSSs..
.....13....SSs.
.....zZ.....SSs
.....13......Ss
.....13.......s
.....13........
.....13........
.....13........
.....Kk........
.....kK........
.....13........
.....13........
.....13........
.....13........
.....13........
.....Kk........
.....kK........
.....13........
.....13........
.....13........
.....13........
.....44........"""), (5, 18), {"s": "#f2f6fa", "S": "#a8b2bc", "z": "#7ff0e0", "Z": "#eafffb"}),
    "cutpurse_knife": ("#aab2be", r("""
....1....
....13...
...123...
...123...
...123...
...123...
...123...
...123...
..GGGGG..
...kKk...
...KkK...
...ggg..."""), (4, 10), {}),
}

# What your hands show with these bodies on (glove, rim).
CUFFS = {i: (hexc(a), hexc(b)) for i, (a, b) in {
    "frostplate": ("#a9d8f0", "#f4fcff"), "shadowweave_vest": ("#3a3444", "#8a7aa8"),
    "training_platebody": ("#8a5a32", "#5e3a20"), "training_body": ("#8f7a52", "#5a6a34"), "training_robe_top": ("#a596b4", "#c9a46a")}.items()}

# Tier 0 and training weapons.
WOODEN_SWORD = ("#c2a070", r("""
....1....
...123...
...123...
...1v3...
...1v3...
...123...
...123...
...1v3...
...1v3...
...123...
...123...
...1v3...
...123...
.KKKKKKK.
.k.KkK.k.
...kKk...
...KkK...
....K...."""), (4, 15), {"v": "#a58350"})
TRAINING_SWORD = ("#9aa0a4", r("""
...122...
..11223..
..12243..
..12243..
..12243..
..12243..
..12243..
..12243..
..12243..
..12243..
..12243..
..12243..
..12243..
.kkkkkkk.
.K.bBb.K.
...BbB...
...bBb...
...KKK..."""), (4, 15), {"b": "#a08a62", "B": "#7c6a48"})
# The slingshot's fork (its bands go to the drawing hand) and the simple wand.
SLINGSHOT = ("#8a6038", r("""
b.....b
12...23
12...23
.12.23.
.12.23.
..1223.
...12..
...KK..
...kK..
...KK..
...12.."""), (4, 8), {"b": "#a03f35"})
SIMPLE_WAND = ("#8a6a3e", r("""
....12.....
....12.....
.....12....
...m.12....
..mMm12....
...mm12....
.....13....
....12.....
....12.....
....12.....
....12.....
.....12....
.....KK....
.....kK....
.....KK....
.....13....
.....13...."""), (5, 13), {"m": "#7fae4a", "M": "#5f8a34"})


def spyglass(metal):
    """Cartography's held spyglass: a leather tube, three draws, rings in the tier's metal."""
    return (metal, r("""
..122..
..1zz3.
.11223.
.kKKKn.
.kKKKn.
.kKKKn.
.kKKKn.
.11223.
1122233
kkKKKKn
kkKKKKn
kkKKKKn
kkKKKKn
kkKKKKn
1122233
.12223."""), (3, 11), {"z": "#bfe6f2"})


# Skilling outfits: one tunic, five hats (Tools/ArtGen/art/outfits.py), in each trade's own colours (D d its trim).
TUNIC = (25, """
....1DDDDDD33
...112222D2233
..112222322D3 33
..12222232223 33
..12222232223 33
..22222232223 3
..DDDDDD22223 3
....dddddddDDd
....1222222233
....1222222233
...122222222333
...122222222333
...DDDDDDDDDDDD""")
APRON = (25, """
....1D2kk2D33
...1122kk2233
..112223kkkk3 33
..122223kkkk3 33
..122223kkkk3 33
..222223kkkk3 3
..DDDDDDkkkk3 3
....KKKKKKKKKK
....122kkkkk33
....122kKKKk33
...1222kGwKk333
...1222kkkkk333
...DDDDkkkkkDDD""")
TROUSERS = (37, """
....DDdd.dDdd
....DDdd.dDdd
....DDdd.dDdd
....DDdd.dDdd
....kkkK.kkKK
....kkkK.kkKK
....kkkK.kkKK
....kkkkKkkkkK""")
FACE = """
....hhhssssss
....hhhsssEs
....hhhsssEs
.....hhssssss
......hsssss
.......SSSS"""
HATS = {
    "cap": (13, """
......DDDD
....DDDDDDd
...DDDDDDDDd
...DDDDDDDDdd
...ddddddddddd""" + FACE),
    "apron": (13, """
......DDDD
....DDDDDDd
...DDDDDDDDdd
...DDDDDDDDdd
...dddddddddddd""" + FACE),
    "toque": (8, """
.....WWWWW
...WWWWWWWWw
..WWWWwWWWwWw
..WWWwWWWwWWw
...wWWWWWWWw
....WWWWWWww
....WWWWWWww
....WwWwWwWw
....DDDDDDDD
....DDDDDDdd""" + FACE),
    "hood": (12, """
......122
....1122222
...112222222
..11222222233
..1222222DDDD
..122222Dssss
..122222DssEs
..122222DssEs
..2222222Dssss
..3222222Dsss
...322233DDS
..DDDDDDDDDD"""),
    "fur": (12, """
.........RR
....22222Rr
...122222233
..DdDDdDDdDDd
..dDDdDDdDDdD
..DdDdDDdDdDd""" + FACE),
    "stars": (12, """
......122
....11D2222
...11222D222
..1D222222333
..122222DDDDD
..12D222Dssss
..122222DssEs
..1222D2DssEs
..2222222Dssss
..3D22222Dsss
...322D33DDS
..DDDDDDDDDD"""),
    "tricorn": (12, """
......dddd
.D..ddddddd
.dD.dddddddd..D
.ddDdddddddddDd
..dddDDDDDDDDdd
...dddddddddd""" + FACE),
}
HAIRS = ["#5a3a22", "#3a2a20", "#8a5a2e", "#2a2430", "#a07a4a", "#6a2e1a"]
