"""The ten leather sets, side view. 1 2 3 4 the hide light to dark, D d the trim colour and its shade."""

HEAD, BODY, LEGS = {}, {}, {}

# ---- hoods and caps: the face shows, each hide has its own animal
HEAD["leather"] = (13, """
......1222
....11222233
...1122222333
...12222222333
...DdDdDdDdDdDd
....2223sssss
....12223ssEs
....12223ssEs
....22223sssss
....322223sss
.....33333SS
......4333""")
HEAD["hardleather"] = (11, """
.......DD
.....11DD23
....112DD2233
...1122DD22233
...1222DD222333
...1222DD222333
...DDDDDDDDDDDDD
...12223sssDs
...122223ssDEs
...2222223sDEs
...322222233sss
....32222223ss
....d3222223SS
.....dddddd""")
HEAD["snakeskin"] = (9, """
......112222
....112D22222
...122DDD222e22
..1222D2222222222
..1D22222D222222D3
.12DD222DDD2bbbbbb
.122D2222D23W..W
.1222222223sW..W
.12D22223ssssss
.1DDD222sssss
..2D2223ssssss
..222223sssEs
..2D222ssssEs
..DDD223ssssss
...D22223ssss
....22233SSS
.....bb33""")
HEAD["pigskin"] = (9, """
...22......22
...1322...1322
...13322.11332
....1322222223
...12222222222pp
..1222222E22pppDp
..1222222222ppppp
..12222222222pDp
.1222222233333
.12222223ssss
.1222223ssssss
..222223sssEs
..222223sssEs
..2222233sssss
...222223ssss
....33233SSS
.....DdD""")
HEAD["trollhide"] = (9, """
......h..h
...h.hhhhh.h
...hhHHhHHhh
..hhH2222HHhh
..hH112222233h
..h1122222223
...1222222223W
...22222222233W
..H12223444443W
..h1222sssssWw
..H2222sssEs
...2222sssEsW
..H22223sssWw
..hH22233sss
...hHH233SSS
....h.hHh""")
HEAD["wyvernhide"] = (9, """
D
.D
.DD
..DDd
...DDd1222
....Ddd22223
...1222dd2223
..112222222233
..122222222D33
.W12222223DDDD
.Ww2223ssssss
WWwv223ssssEs
.Wwv222ssssEs
..Ww2223ssssss
...w3223sssss
....33222SSS
.....333D""")
HEAD["frostfur"] = (9, """
.....2
....22......2
....2D2....22
....2DD2112D2
...1222222222
..122222222222
..1222222222WW3
..122222222WWWW
..12222222WWsss
.122222222WsssEs
.12222222WWsssEs
.22222222WWssssss
.32222222WWWsss
.33222222WWWWSS
..W3W22WWWWWW
...WWWWWWWWW
....w.ww.ww""")
HEAD["shadowhide"] = (9, """
........1222
......11222233
.....1222222223
....122222222233
...12222222222233
..122222233333333
..122223VVVVVVVV
.122223VVVVVVVV
.122223VVVVVVV
.12223VVVsssss
.12223VVssssss
.12223VVsssEs
..2223VVsssEs
..22223VVsssss
3.222233VVsss
.3.2222333SSS
z.33.22233
..z...3.z""")
HEAD["drakehide"] = (8, """
.D
.DD
..DD
..dDD...D
...dDD..dD
....dDd1222
....1122222222
...112222222zE2
..D122222222222222
..d12222D2222222I2
...122222DW3W3W3W
..D12223ssssW.W
..d2222ssssEs
...1222ssssEs
..D22223ssssss
..d322223ssss
....332233SSS
.....DD33""")
HEAD["rifthide"] = (10, """
.......1
.....1122
....1122222
...112222222
..11222222223
..12222222zz33
..1222222zVVVV
.1222222zVVVVV
.122222zVVVZVZ
.122222zVVVVVV
.222222zVVVVV
..2222223zVVV
..32222223zzV
...3z22222233
....33z22233
......zz33""")

# ---- jerkins and coats
BODY["leather"] = (25, """
....222222233
...12222222333
..1122322D2333
..1222322D2333
..2222322D2333
..3222D22D2333
...DDDD22D2333
....KKKKKKKYYK
....12222D2333
....12222D2333
...122222D23333
...2222222.3333
...DDDDDDD.DDDd""")
BODY["hardleather"] = (25, """
...DDDDDD22333
..1222222D2223 3
.112222222D223 3
.122222222D223 33
.DDDDDDDDDD223 33
.3222222233D22 33
...444444.2D22333
....KKKKKKKDDKK
...1223.1223.33
...1223.1223.333
..12223.12223.333
..DDDDD.DDDDD.DDD""")
BODY["snakeskin"] = (25, """
....1222D22233
...122D222D2333
..122DDD2DDD23 33
..1222D222D223 D3
..12D222D22223 33
..2DDD2DDD2D23 33
....2D222D22333
....KKKKKKKbbKK
....122D222D333
...122DDD2DDD33
...1222D222D2333
...2D222222.2D33
..2DDD2D22..DDD3
...bbbbbb..bbbbb""")
BODY["pigskin"] = (25, """
...1222222233
..112222D22233
..1222222D2223 3
.11222D22D2223 33
.122222222D223 33
.1222222D2D223 33
..222222232223 33
....KKKKKKKGGKK
....1222D222333
...12222D2222333
...12D22D22D2333
...12222D222.333
..122222D222.3333
..ddDdDdD.DdDdD""")
BODY["trollhide"] = (24, """
...hhHhh.hh
..hhHhHhhHhh33
.hhHhHhHhh2W233
.hHhHhHhHh22W33
.hhHhHhHhH2W233
..hHhHhHhh22W33
...hHhHh22W2333
....2222222W333
....kKkKkKkWwkK
....1222322W333
...122232222333
...2222322223333
...h2h2h.h2h.3h
...h.h...h.h..h""")
BODY["wyvernhide"] = (24, """
..D
..DDd1aAaAa2
.DdDaAaAaD223 33
.D.1AaAaAaD222 233
.DdDaAaAaAD222 233
.D.DAaAa3DD22 333
.d.dD3333.D22 333
....d.332222D333
....KKKKKKDDKKK
...1aAaAaAD2333
..1aAaAaA3D2333
.D1AaAaAa.D23333
.DaAaAaA..DD3333
.dD.33d...dD.33D
..d...d....d...d""")
BODY["frostfur"] = (24, """
...WWWWWWWWWW
..WWWWWWWWWWWWW
..wWWwWWWwWWWw3
..1wwDwwDwwDw2 33
..12222232222D 33
..12222232222D 33
...WWWWW22222D333
...wWwWw22222D333
....DDDDDDDDDYYD
....222222222D33
...1222222222D333
...1222222222D333
..WWWWWWWWWWWWWWW
..wWwWwWwWwWwWwWw""")
BODY["shadowhide"] = (24, """
....1222222233
..112222z22233
..12222z22222333
.122222z2222223 3
.12222233222223 3
.2222233z322223 33
.32223.2z222233 33
..333..22z2222333
....VVVVVVVzVVV
...12222z222333
..122222z2222333
..122222222223333
.1222322223.23.333
.22.32.223..2.33.3
.2...3..2...3..3
..z.....3.z....z""")
BODY["drakehide"] = (24, """
...D
..DdD222222
.D1122D22DDD33
.d1222D2DDddD33
.D12222DDDddd33
.d2222232DDDD33
..DD2D23.Dddd33
...dDdD22DDDD333
....KKKKKKKYYKK
....1222232DD333
...122D22322D3333
...12222232.d3333
..D22D2D32..D3D33
..d.d.d.d..d.d.d""")
BODY["rifthide"] = (24, """
...1222222222
..112222z22233
..12222z2222z33
.112222z2222z23 3
.12222zz2222z23 3
.12222z32222zZ3 3
.2zzzzz.222z233
...3333222z2333
....VVVVVVzVVVV
....12222z22333
...122222z223333
...12222z2223333
..122222z22.33333
..22z222z22.33z33
..2.z.2z.2..3.z.3""")

# ---- chaps and boots
def _legs(a, b, c, d, e, f, g, h):
    return (37, "\n".join((a, b, c, d, e, f, g, h)))


LEGS["leather"] = _legs("....122D.223d", "....122D.223d", "....122D.223d", "....222D.233d", "....kkkK.kkKK", "....kkkK.kkKK", "....kkkK.kkKK", "....kkkkKkkkkK")
LEGS["hardleather"] = _legs("....1223.2233", "....1223.2233", "...DDDDD.DDDDD", "...12223.12233", "....1223.2233", "....1223.2233", "....DDDD.DDDD", "....44444444444")
LEGS["snakeskin"] = _legs("....1D23.2D33", "....DDD3.DDD3", "....1D23.2D33", "....2223.2333", "....1D23.2D33", "....DDD3.DDD3", "....bbbb.bbbb", "....2223322233b")
LEGS["pigskin"] = _legs("....1223.2233", "....12D3.22D3", "....1223.2233", "....DdDd.DdDd", "....1223.2233", "....12D3.22D3", "....kkkK.kkKK", "....kkkkKkkkkK")
LEGS["trollhide"] = _legs("....1223.2233", "....1223.2233", "....2223.2333", "...hhHhH.hhHhH", "...hHhHh.hHhHh", "...hhHhH.hhHhH", "....hHhH.hHhH", "....4444W4444WW")
LEGS["wyvernhide"] = _legs("....aAa3.aAa3", "....AaA3.AaA3", "..D.12D3.22D3", "..DD1D23.2D33", "...D1223.2233", "....1223.2233", "....1223.2233", "...2222W32222W3")
LEGS["frostfur"] = _legs("....DDdd.DDdd", "....DDdd.DDdd", "....DDdd.DDdd", "...WWWWW.WWWWW", "...wWwWw.wWwWw", "....1223.2233", "....1223.2233", "...12223312223 3")
LEGS["shadowhide"] = _legs("....1223.2233", "....12z3.22z3", "....1223.2233", "....2223.2333", "....VVVV.VVVV", "....VzVV.VzVV", "....2233.2333", "....VVVVzVVVVVz")
LEGS["drakehide"] = _legs("....1D23.2D33", "....1223.2233", "....2D23.2D33", "...DDDDD.DDDDD", "....1223.2233", "....1D23.2D33", "....1223.2233", "...2222D32222D3")
LEGS["rifthide"] = _legs("....1z23.2z33", "....12z3.22z3", "....1z23.2z33", "....z223.z233", "....VVVV.VVVV", "....VzVV.VzVV", "....VVzV.VVzV", "....VVVVVVVVVVV")

OWN = {
    "leather": {}, "hardleather": {}, "snakeskin": {"b": "#e0cf9a", "e": "#ffc23a"}, "pigskin": {"p": "#f2b8ac"},
    "trollhide": {"h": "#5a4632", "H": "#3c2e22"}, "frostfur": {},
    "wyvernhide": {"W": "#c9b26a", "w": "#a08a4a", "v": "#7a6836", "a": "#7ba2b2", "A": "#4a6e80"}, "shadowhide": {"z": "#8fd8c8"},
    "drakehide": {"z": "#ffe45a"}, "rifthide": {"z": "#7ff0e0", "Z": "#eafffb", "V": "#0d0818"},
}
