"""The eight new basic sets as worn: pixel rows for Tools/ArtGen/art/worn (same letters), drawn here first for the owner."""

SKIRT_FEET = "....KKKK.KKKKK"


def legs(*rows):
    return (37, "\n".join(rows))


# id: (style, name, cloth or hide colour, trim, own letters, hair)
SETS = {
    "crocskin": ("leather", "Crocskin", "#4f7f44", "#d2cf96", {"e": "#ffc23a"}, "#5a4632"),
    "stonehide": ("leather", "Stonehide", "#8a93a0", "#7f9c46", {"e": "#ffb02e"}, "#5a4632"),
    "mammoth": ("leather", "Mammoth", "#955c34", "#4a2c1c", {"i": "#fbf3da", "j": "#d8c49a"}, "#5a4632"),
    "thistledown": ("robe", "Thistledown", "#8d62b0", "#5f8f4c", {"p": "#e39af0", "P": "#b45cd0", "W": "#fbf6ff", "w": "#d3c6e2"}, "#5a3a22"),
    "lotus": ("robe", "Lotus", "#f0c9cf", "#3f9466", {"P": "#e0668f", "p": "#fbe4ea", "q": "#f2a0b8", "l": "#8fd49a"}, "#2a1c1a"),
    "seasilk": ("robe", "Sea Silk", "#2f93a4", "#e9bf58", {"c": "#f8c8ac", "C": "#d98c78", "W": "#f4fbf6", "w": "#a9dbe0"}, "#a8743a"),
    "nightbloom": ("robe", "Nightbloom", "#24504f", "#64a05a", {"W": "#eef2ff", "w": "#b9c4ee", "z": "#d6e4ff", "Z": "#ffffff", "y": "#ffe27a"}, "#1c2030"),
    "emberweave": ("robe", "Emberweave", "#4a3a3e", "#f0762a", {"o": "#d8481e", "z": "#ffae34", "Z": "#fff2b4"}, "#2a1a16"),
}

HEAD, BODY, LEGS = {}, {}, {}

# ---- Crocskin: a crocodile's head for a hood, ridges down the back, a pale plated belly
HEAD["crocskin"] = (9, """
.......122
...44.1eE22
..4212222222
.41222222222222.22
.422242242222222E22
4122222222222222222
.42242243333333333333
41222222W3W3W3W3W3W
.4224223sssss.W.W
4122223ssssss
.422423sssEs
412223ssssEs
.42423ssssssss
.412223ssssss
..44233SSSS
....333""")
BODY["crocskin"] = (25, """
...4122222D333
.44122422DDd33
4412242242DDd33
.412422422DDd333
4412242242DDd333
.41242242.DDd333
44.2222222DDd33
....KKKKKKKGGKK
.4.12242242DDd3
44122422422DDd33
.41242242242DDd33
44224224222.DDd33
.42422422.2.DDd333
....3.33.3...3.3.3""")
LEGS["crocskin"] = legs("....1242.2243", "....1422.2433", "....1242.2243", "...DDDDD.DDDDD", "....1242.2243", "....1422.2433", "....1242.2243", "...2222WW2222WW")

# ---- Stonehide: a lizard that looks like a dry-stone wall, moss in the joints
HEAD["stonehide"] = (9, """
......44.44
...4412241224
..412241224122444
.4122341223412222eE4
.4444444444442222222
41222411224122222222E
412233122341222222222
.44444D44444333333333
4122241224333333
4122341234sssss
.44DD44443ssssss
41222412243sssEs
.412341234ssssEs
..44D444433sssss
..41223433.ssss
...4444..SSSS""")
BODY["stonehide"] = (25, """
...4444444444
..412224122D33
.41222341222433
.41223341223433
.4444444D4444433
.4122412224D2233
.4123412234DD233
..44444444444433
....KKKKKKKKYYK
...4122412224333
...4123412234333
..44DD44444444333
..41222412224D333
..41223412234DD33
...4444.4444.444""")
LEGS["stonehide"] = legs("....1223.1223", "....2D33.2233", "....1223.1D23", "...412224.12223", "...4D2234.22333", "....1223.1223", "....2233.2233", "...1222D31222D3")

# ---- Mammoth: a shaggy dome with two great tusks, the coat hangs in long hair
HEAD["mammoth"] = (5, """
.....11222...........22
...112222222........223
..11222232222........23
..122322223222......223
.12232232223222222222233
.122322322E22222222223
122322322222222222333
132322222222223333
132232dddd2222233....i
12322dddddd2333.....ii
1323ddd4ddd3iiiii...ii
1322ddd4dd3iiiiiiiiiij
.323dddddd3sjjiiiiiij
1322dddd33sssEsjjjjj
132.3dd3hsssEs
.323323hsssssss
132.32.3hsssss
.3..3..3.sssss
.........SSSS""")
BODY["mammoth"] = (24, """
...1221222212
..122122212223
.12212232123223
.12232123212223
122321232212322
132333213223223
133122133213223
.1221232123323
..dddddddidddd
..122122212232
.1221232122322
.12232123212323
122321232212323
132331213323223
133122123212333
.1221232123223
..3.33.3.33.3""")
LEGS["mammoth"] = legs("....1223.2123", "...12212.21223", "...12232.22123", "...13213.21323", "..122123.212233", "..122322.221233", "..123232.232333", "..2i2i2322i2i23")

# ---- Thistledown: the flower on your head, its prickly cup for a collar, its down blowing off the hem
HEAD["thistledown"] = (6, """
...p..p..p..p
..pPp.pPp.pPp
...pPpPpPpPp
..PpPpPpPpPpP
...PPpPPpPPp
...PPPPPPPPP
.D..DdDdDdD..D
..DDDdDDdDDdD
.D.DdDDdDDdDD.D
..DDDDdDDdDDDD
D.DdDDDDDDDDdD.D
..DDdDDdDDdDDD
...hhssssssd
...hhssssEs
...hhssssEs
...hhsssssss
....hhsssss
......SSSS""")
BODY["thistledown"] = (24, """
.D..D..D..D..D
..DdDdDdDdDdD
...DdDdDdDdDD3
..12D2D2D2D2D33
.1122232222W2233
.122223222WwW233
.1222232222W2233
.122222322222233
.WwWwWW3222.2233
...wWw.222222333
....DDDDDDDDDDD
....12W2222W333
...12WwW22WwW33
...122W2222W2333
..12222322223333
..12222322223333""")
LEGS["thistledown"] = legs("..12222W222333", "..1222WwW23333W", ".12232.W22W2333", ".1223222WwW2333", ".W2232222W2W333", "WwW2W22W2WwW2W3", ".WwWwWwWwWwWwWwW", SKIRT_FEET)

# ---- Lotus: a leaf for a hat with a bud on it, the robe in petals
HEAD["lotus"] = (7, """
........P
.......PqP
......PqpqP
.....PqppqP
.....PqppqPP
......PqqPP
....DDDDDDDDD
..DDlDDDlDDDlDD
.DDDDlDDlDDlDDDDD
DDlDDDlDlDlDDDlDDDD
DDDDDDDDDDDDDDDDDDD
dd.ddDddddddDdd.ddd
.d..hhssssEs..d
....hhssssEs
....hhsssssss
.....hhssss
.......SSSS""")
BODY["lotus"] = (25, """
....DDDDDDDDD
...PpqPpqPpqP3
..PppqPppqPpqP3
..PpqqPpqqPpqP33
.12PqP2PqP2PP2233
.122P222P22222233
.122222222222223
.PpqPpqP22222233
..PPPPP222222233
....DDDDDDDlDDD
....1222P222P3
...122PpP2PpP23
...12PppqPppqP3
..1PppqqPppqqPp3
..PppqqPppqqPppqP""")
LEGS["lotus"] = legs("..PppqqPppqqPppqP", "..2PpqP2PpqP2PpqP", ".122PqP22PqP22PqP", ".PpqPPPpqPPPpqPPP", ".PpqP2PpqP2PpqP2P", ".2PqP22PqP22PqP2P", "...P....P....P..", "....DDDd.DDDdd")

# ---- Sea Silk: a scallop shell, gold cord, and a skirt that breaks like a wave
HEAD["seasilk"] = (7, """
..........W
.......WCWWCWW
....WWWcCWcCWcCWW
....WcCWcWcCcCWcW
..WWWccWcWcCcCcCCWW
..WcCWcCcCcWcWcCWcW
...WcCWcWCcWCcCWcC
....WcCcCccccCWcC
......cCccccccC
.......cCCcccC
.........Ccc
...DDDDDDWWDDDDD
..DDhhsssWWss
..D.hhssssEs
.DD.hhssssEs
.D..hhsssssss
.....hhssss
.......SSSS""")
BODY["seasilk"] = (25, """
....DDDDDDDDD
...12222D2233
..112222D22233
..122322D22233
.1222322D222233
.12223222D22233
.122232222D2233
.WWDWWD222.D233
..wWwWw222.2D33
....DDDDDDDYDDD
....122232 2D333
...1222322 2D2333
...1223222 2D2333
..12223222 22D333
..12232222 22D2333""".replace(" ", ""))
LEGS["seasilk"] = legs("..1223222222D333", "..1232222WW2D333", ".1222WW2WwwW2333", ".12WWwwWw22wW3W3", ".WWww22ww222wWwW", "Www2wWW2wWWw2wwW", ".WWWWwWWWWwWWWWw", "....DDDd.DDDdd")

# ---- Nightbloom: a white flower that opens after dark, on a robe of night leaves
HEAD["nightbloom"] = (5, """
........DDD
......DDD.dD
.....DD....D
.....DD
....DdDdD
...DDWDWDDW
....WWwWWwWW
...WWwWWWwWWW
...WWwWWWwWWWw
..WWWwWWWwWWWww
..WWwWWWWWwWWWw
.WWWwWWWWWwWWWWw
.WWwWWwwwwwWwWWw
zWWwwyVyVyVywwWWz
.zWw.Vsssssss.wWz
z.zw.VssssEs..wz
...z.VssssEs..z.z
.....Vssssss.z
.....hhssss
.......SSSS""")
BODY["nightbloom"] = (25, """
....1222222D3
...11222222D33
..112z2222D2233
..12zZz222D2223
.1222z22222D2233
.12222222222D233
.1222222222D2233
.DDDDDD222D2z233
...dDd2222DzZz33
....DDDDDDDDzDDD
....1222D2222333
...12z22D22z2333
...1zZz22DzZz333
..122z222D2z2333
..1222222D222333""")
LEGS["nightbloom"] = legs("..1222222D222333", "..12222z2D222333", ".12222zZz2D2z333", ".12222.z22DzZz33", ".1D2D22D2D2zD333", ".DDdDDdDDdDDdDD3", "..D..D..D..D..D", "....kkKK.kkKKK")

# ---- Emberweave: charcoal cloth that never quite went out, burning along its edges
HEAD["emberweave"] = (4, """
.z
....z
..o
.zo.o.z
..ozo
..oo12
...o1222
...112222
....1122222
...112222222
...1122222222
..112222222ozo
..12222222ozVVV
..1222222ozVVVVV
..122222ozVsssss
..12222ozVsssEs
..12222oVVsssEs
..12222ozVssssss
..z2222ooVssss
..oo22ozooSSS
.z..oz..z""")
BODY["emberweave"] = (25, """
...1222222233
..11222222oz33
..1222222oz2333
.11222322o22333
.12222322zo2333
.122223222z2333
.o2222322oz2333
.zoozo2222o2333
..ZzZz2222zo33
....DDDzDDDDZDD
....122222oz333
...1222222o2333
...1222322zo333
..12223222oz3333
..12223222o23333""")
LEGS["emberweave"] = legs("..1222322zo23333", "..12223222oz3333", ".122232222o23333", ".122o2222oo2333o", ".2oozo22ozzoo3oz", ".ozzZzoozZZzozzZ", ".zZ.zZ.zZ.zZz.Zz", "....KKKK.KKKKK")
