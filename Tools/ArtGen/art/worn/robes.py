"""The ten robe sets, side view. 1 2 3 4 the cloth light to dark, D d the tier's trim and its shade."""

HEAD, BODY, LEGS, BOOTS = {}, {}, {}, {}

HEAD["linen"] = (12, """
......1222
....112222233
...11223222233
..1122322223333
..1223222233333
..mMmMmMmBBmMmM
.23.hsssBGGBs
122.hsssssEs
.123hsssssEs
..23hhsssssss
..3..hsssss
......SSSS""")
HEAD["cotton"] = (9, """
......1112
....11222233
...1122222233
...1222222233
...1222222333
..W1222222333
.WwWDDDDDDDDD
WWWWwDDDDDDDD
wWwWk122222233
11kkk2222222222223
1222222222222222233
.44444444444444444
.....hhsssEs
.....hhssssss
......hsssss
.......SSSS""")
HEAD["wool"] = (9, """
......WW.WW
....WWWWWWWWW
...WWwWWWwWWWW
..WWWWWwWWWwWWw
..WwWWwWWWWWwWw
.WWWWWWWwWWwWWww
.WwWWwWWWWWWWwWw
..wWwwWwWwwWwwww
..WWwhssssss
..WwWwhsssEs
.sWWWwhsssEs
..WwWwhhsssssx
...wWw.hssss
...22...SSSS
...2""")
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
HEAD["mothsilk"] = (3, """
.DD..........DD
.DdD........DdD
..DdDD.....DdD
...DDdD...DdDD
....DDdD.DDdD
.....DDdDDdD
.......DdDd
....WWWWdWd
...WWWWWwWWWW
..WWwWWWWWwWWW
..WWWWWwWWWVVVW
.WWwWWWWWWVVzVVW
.WWWWWwWWWVzVVVw
.WwWWWWWwWWVVVww
.WWWWwWWWWwwwww
.WWwWWWWhssssss
.WWWWWwWhsssEs
..WwWWWWhsssEs
..WWWWWwWhhsssss
.WWwWWWWWWWsssx
.wWWWWwWWWWwWW
..wwWwwwWwwWww""")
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
HEAD["astral"] = (2, """
...z
..zZz...ww
...z..wwW
......wW
.....WW2
.....WW22...z
.....WW222
......WW22W
.....122WW
.....1Z2222
....1122223
....1222Z233
....12222233
...112Z222233
...1222222Z33
...DDDDDDDDDDD
.1222Z22222222233
122222222Z22222Z2 33
.DDDDDDDDDDDDDDDDD
.....hsssEs
.....hsssEs
.....hhssssss
.......ssss""")

BODY["linen"] = (25, """
....2222222kk
...122222222k3
..11223222222k 3
..12223222222233
..12223222222233
..12223222222 3
..12223222222
..11111322222333
....mMmMmMmMmMm
....12222232mM
....12222232M33
...122222322333
...122222322333
...BDBBDBBDBBDBB""")
BODY["cotton"] = (25, """
....WWWWWWWWW
...1wWWWWWWWw3
..11223222W2233
..12223222w223 33
..12223222W223 33
..12223222w223 3
..12223222W223
..WWWWW322w2333
....wWwWwWwWwWw
....1222222W333
....122W22W2333
...122222223333
...1222222W2233
...WWWWWWWWWWWWW""")
BODY["wool"] = (25, """
..WWwWWWwWWWw
.WWWWwWWWWwWWww
.wWwWWWwWWwWWw3
.12wwWwwWwwWw33
.12232232322k 33
.12322322322Y 33
.12232232323k 3
.WwWWwW2232Y333
.wWwWww232232333
....KKKKKKKKKKK
....12322322Y333
...1223223223333
...1232232232333
...1223223223333
..WwWWwWWwWWwWWw""")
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
....1222322D333
...12223222D2333
...12232222D2333
..1222322222D333
..1223222222D2333""")
BODY["mothsilk"] = (25, """
...WWwWWWwWWW
..WWWwWWWwWWWW
.11wwWwwWwwww33
.1222222322222 3
.12DDD2232222233
.1DBBBD3222222 3
.1DBZBD322222 33
.12DBD2322D2233
.122D22322D2333
..11112222D22333
....DDDDDDDYDDD
...1222222D22333
...12DDD22D22333
..12DBBBD2D222333
..12DBZBD2D222333""")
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
BODY["astral"] = (24, """
...WWWWWWWWW
..WWDDDDDDDWW3
.112222Z22DW2333
.1222222232DW3 33
.12Z22222322D2 33
.122222Z2322D2 3Z
.1222222232ZD2 33
.DDDDDDDD.22D333
....DWDWDWDWZWD
....12Z2222D2333
...122222Z2D22Z3
...1Z222222D23333
..1222222Z2D233Z3
..12222Z222D2Z3333
..DDDDDDDDDDDDDDD""")


def skirt(rows, hem):
    return (37, "\n".join(rows + [hem, "....KKKK.KKKKK"]))


LEGS["linen"] = (37, "\n".join(["...122222233 3", "...1223222333", "...1223222333", "...1223222333", "...BDBBDBBDBB", "....mmkK.mkKK", "....kkmK.kmKK", "....kkkkKkkkkK"]))
LEGS["cotton"] = (37, "\n".join(["...1222222333", "...1223222333", "..12223222333", "..1222W222W33", "..122232222333", "..WWWWWWWWWWWW", "....kkKK.kkKK", "....kkkkKkkkkK"]))
LEGS["wool"] = skirt(["..1223223223333", "..1232232232333", "..1223223223333", ".12232232232333", ".12322322323333", ".WwWWwWWwWWwWWw"], ".wWwwWwwWwwWwww")
LEGS["thistledown"] = skirt(["..12222W222333", "..1222WwW23333W", ".12232.W22W2333", ".1223222WwW2333", ".W2232222W2W333", "WwW2W22W2WwW2W3"], ".WwWwWwWwWwWwWwW")
LEGS["lotus"] = (37, "\n".join(["..PppqqPppqqPppqP", "..2PpqP2PpqP2PpqP", ".122PqP22PqP22PqP", ".PpqPPPpqPPPpqPPP", ".PpqP2PpqP2PpqP2P", ".2PqP22PqP22PqP2P", "...P....P....P..", "....kkkK.kkkKK"]))
LEGS["seasilk"] = (37, "\n".join(["..1223222222D333", "..1232222WW2D333", ".1222WW2WwwW2333", ".12WWwwWw22wW3W3", ".WWww22ww222wWwW", "Www2wWW2wWWw2wwW", ".WWWWwWWWWwWWWWw", "....kkkK.kkkKK"]))
LEGS["mothsilk"] = skirt(["..122DBD22D22333", "..1222D222D22333", "..12222222D22333", ".1222DDD22D2DD333", ".122DBBBD2DBBBD3", ".1222DBD222DBD333"], ".WwWWwWWwWWwWWwW")
LEGS["nightbloom"] = (37, "\n".join(["..1222222D222333", "..12222z2D222333", ".12222zZz2D2z333", ".12222.z22DzZz33", ".1D2D22D2D2zD333", ".DDdDDdDDdDDdDD3", "..D..D..D..D..D", "....kkKK.kkKKK"]))
LEGS["emberweave"] = skirt(["..1222322zo23333", "..12223222oz3333", ".122232222o23333", ".122o2222oo2333o", ".2oozo22ozzoo3oz", ".ozzZzoozZZzozzZ"], ".zZ.zZ.zZ.zZz.Zz")
LEGS["astral"] = skirt(["..12222222D333", "..12Z23222D3333", "..12223222D3Z33", ".112223Z22D3333", ".12Z222222D33Z33", ".1222Z2222DZ3333"], ".DDDDDDDDDDDDDDD")

# ---- boots: shoes, since the hem hides the rest (to y 44; drawn with no line over them, so they tuck in under it)
BOOTS["linen"] = (42, """
....2233.2233
....BBBB.BBBB
....2223322233""")
BOOTS["cotton"] = (43, """
....1223.1223
....222WW222WW""")
BOOTS["wool"] = (44, "....123W.1233W")
BOOTS["thistledown"] = (44, "....22DD.222DDd")
BOOTS["lotus"] = (43, """
....DllD.DllDD
....PqppPPqppP""")
BOOTS["seasilk"] = (44, "....DcCD.DDcCD")
BOOTS["mothsilk"] = (44, "....WBBW.WWBBW")
BOOTS["nightbloom"] = (44, "....DDzD.DDDzD")
BOOTS["emberweave"] = (44, "....ozZo.oozZo")
BOOTS["astral"] = (44, "....DWWDDDWWDD")

OWN = {
    "linen": {"m": "#a8874e", "M": "#77592f", "B": "#6f93dc"},
    "cotton": {"W": "#fbf8f0", "w": "#cfcbd0"},
    "wool": {"W": "#f1e7cf", "w": "#c9ba98"},
    "thistledown": {"p": "#e39af0", "P": "#b45cd0", "W": "#fbf6ff", "w": "#d3c6e2"},
    "lotus": {"P": "#e0668f", "p": "#fbe4ea", "q": "#f2a0b8", "l": "#8fd49a"},
    "seasilk": {"c": "#f8c8ac", "C": "#d98c78", "W": "#f4fbf6", "w": "#a9dbe0"},
    "mothsilk": {"W": "#f3e6d8", "w": "#cdb6b4", "B": "#3f74e0", "z": "#8fd0ff"},
    "nightbloom": {"W": "#eef2ff", "w": "#b9c4ee", "z": "#d6e4ff", "Z": "#ffffff", "y": "#ffe27a"},
    "emberweave": {"o": "#d8481e", "z": "#ffae34", "Z": "#fff2b4"},
    "astral": {"z": "#fff0c4", "Z": "#ffffff", "W": "#fff0c4", "w": "#d8c890"},
}
HAIR = {"linen": "#7a4a26", "cotton": "#5a3a22", "wool": "#8a5a2e", "thistledown": "#5a3a22", "lotus": "#2a1c1a", "seasilk": "#a8743a", "mothsilk": "#6a3a5a",
        "nightbloom": "#1c2030", "emberweave": "#2a1a16", "astral": "#c8d0e8"}
# The gloves: the letters of (hand, rim).
GLOVES = {"linen": ("1", "B"), "cotton": ("2", "W"), "wool": ("2", "W"), "thistledown": ("2", "D"), "lotus": ("q", "D"), "seasilk": ("2", "D"),
          "mothsilk": ("2", "D"), "nightbloom": ("2", "D"), "emberweave": ("2", "o"), "astral": ("2", "D")}
