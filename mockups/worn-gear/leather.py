"""Mockup: the ten leather sets, side view. 1 2 3 4 the hide light to dark, D d the trim colour and its shade."""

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
HEAD["studded"] = (12, """
......1222
....112D2233
...1122222D33
...12D2222233
...1222D222D33
...KKKKKKGKKKK
....22D23sssss
....122233ssEs
....2D2233ssEs
....222233sssss
...22D223.sss
...1222233.SS
..DDDDDDD""")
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
HEAD["bogleather"] = (10, """
...m
...Mm..m
....M.mM
....m2222M
...mM122222
..mMm12222333
..M122222m2333
...1222222mm333
..m222223333
..M12223ssssss
...12223sssEs
..m22222sssEss
..M22223ssssss
...m222233ssss
...M3m2333SSS
....mMm33m
.....M.M.M""")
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
HEAD["scaleleather"] = (9, """
......DD
....DDdDD
...DdDddDDd
..DdDd1222Dd
..Dd112322233
.Dd12322223233
.D.22232223223
.Dd1222322232D
.d.223222322DDD
...12223sssss
...2322ssssEs
..D2223ssssEs
.DdD322sssssss
.d.d2223ssss
....23232SSS
.....3233""")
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
BODY["studded"] = (25, """
....2222222333
...112D2222D333
..112222322222 33
..12D22D322D22 3D
..122222322222 33
..KKKKKK3D22D2 33
....222232222333
....KKKKKKKGGKK
....2D22D22D33D
....1222222333
...12D22D22D33D
...122222222333
...22.22.22.33.3""")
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
BODY["bogleather"] = (25, """
...mMmM222233
..mM2mMmM22233
..M222mM2m2233
..1222232m2223 3
..m222232mM223 3
..Mm3223222m23 3
....33322222233
....kKkKkKkKkKk
....2222m222333
...m2222M22m333
...M222m222M333
...2m22M2m22.33
...mM.m.mM.m.3m
....M...M..M""")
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
BODY["scaleleather"] = (25, """
....2323232333
...1223232323 33
..11232232323 233
..12322323232 333
..D3D3D3D3D32 233
..dDdDdDdDd32 333
....33.3232323 3
....KKKKKKKDDKK
....2323232333
...12323232333 3
...23232323.333
..D3D3D3D3D.D3D
..dDdDdDdDd.dDd""")
BODY["wyvernhide"] = (24, """
..D
..DDd1222222
.DdD12222D223 33
.D.112222D222 233
.DdD12222D222 233
.D.D22223DD22 333
.d.dD3333.D22 333
....d.332222D333
....KKKKKKDDKKK
...1222222D2333
..12222223D2333
.D1222223.D23333
.D222223..DD3333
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
LEGS["studded"] = _legs("....1D23.2D33", "....1223.2233", "....1D23.2D33", "....2223.2333", "....KKKK.KKKK", "....kGkK.kGKK", "....kkkK.kkKK", "....kkkkKkkkkK")
LEGS["hardleather"] = _legs("....1223.2233", "....1223.2233", "...DDDDD.DDDDD", "...12223.12233", "....1223.2233", "....1223.2233", "....DDDD.DDDD", "....44444444444")
LEGS["bogleather"] = _legs("....1m23.2233", "....1M23.2m33", "....2223.2M33", "....kKkK.kKkK", "....m223.2233", "....KkKk.KkKk", "....2m23.m233", "....KKKKKKKKKKK")
LEGS["trollhide"] = _legs("....1223.2233", "....1223.2233", "....2223.2333", "...hhHhH.hhHhH", "...hHhHh.hHhHh", "...hhHhH.hhHhH", "....hHhH.hHhH", "....4444W4444WW")
LEGS["scaleleather"] = _legs("....2323.2333", "....3232.3233", "....2323.2333", "...DDdDd.DDdDd", "....2323.2333", "....3232.3233", "....2323.2333", "...D22233D22233")
LEGS["wyvernhide"] = _legs("....1223.2233", "....1223.2233", "..D.12D3.22D3", "..DD1D23.2D33", "...D1223.2233", "....1223.2233", "....1223.2233", "...2222W32222W3")
LEGS["frostfur"] = _legs("....DDdd.DDdd", "....DDdd.DDdd", "....DDdd.DDdd", "...WWWWW.WWWWW", "...wWwWw.wWwWw", "....1223.2233", "....1223.2233", "...12223312223 3")
LEGS["drakehide"] = _legs("....1D23.2D33", "....1223.2233", "....2D23.2D33", "...DDDDD.DDDDD", "....1223.2233", "....1D23.2D33", "....1223.2233", "...2222D32222D3")
LEGS["rifthide"] = _legs("....1z23.2z33", "....12z3.22z3", "....1z23.2z33", "....z223.z233", "....VVVV.VVVV", "....VzVV.VzVV", "....VVzV.VVzV", "....VVVVVVVVVVV")

OWN = {
    "leather": {}, "studded": {"G": "#f4cf6a"}, "hardleather": {},
    "bogleather": {"m": "#8fa84a", "M": "#5f7a34"},
    "trollhide": {"h": "#5a4632", "H": "#3c2e22"},
    "scaleleather": {}, "wyvernhide": {"W": "#c9b26a", "w": "#a08a4a", "v": "#7a6836"},
    "frostfur": {}, "drakehide": {"z": "#ffe45a"}, "rifthide": {"z": "#7ff0e0", "Z": "#eafffb", "V": "#0d0818"},
}
