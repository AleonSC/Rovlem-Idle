"""Hunter's three armour sets (ContentDb.Hunter HunterSets), side view as in plate.py: a bear's
head and shaggy coat with a string of claws, a wolf's mask, mantle and tail over dark leather, and a dappled deerskin robe
under an antlered hat. Each entry: base colour, rows, its own letters."""
BEAR = ("#7c5232", {"D": "#b98c5c", "d": "#54301f", "W": "#f0e4c4"})
WOLF = ("#8c929e", {"D": "#5c463c", "d": "#3a2c2a", "5": "#80675a", "6": "#4a3832"})
STAG = ("#a8683a", {"D": "#5f7c40", "d": "#425a30", "W": "#f2dcae", "A": "#ead9ae", "a": "#b89c6c", "h": "#5a4632"})


def _of(base, art):
    return base[0], art, base[1]


HEAD = {
    "bearhide_helmet": _of(BEAR, (9, """
..122...122
.12D22.12D22
.12D222222223
..122222222222
.122222223E222DD
.122322222222DDDKK
.12222222222DDDDKK
.1223222222DDDDDD
.122222222dWdWddW
.12222223ssWsWssW
.12232223ssEs
.12222223ssEs
.12222323sssss
.3223222.ssss
..3232323.SS
...3.3.3""")),
    "wolfpelt_coif": _of(WOLF, (8, """
.....1.....1
....12....12
....1D2..1D2
...12D2222D22
...12222222222
..12222223E22211
..122222222221111K
..1222223222WWWWWK
.12222222224W4W4W
.1222232234sss
.12222223ssssss
.1W222W23ssEs
.1WW2W223ssEs
.W1WWW123sssss
..WW1WW12ssss
...W.WW1W.SS
......W.W""")),
    "staghorn_hat": _of(STAG, (3, """
.A...........A
.A..A.....A..A
.Aa.A.A.A.A.aA
..AaA.A.A.AaA
...AAaA.AaAA
.....AA.AA
.....1a2a3
....12W2223
....1222233
...122222W23
...12W2222233
..DDDDDDDDDDD
.dDDdDDdDDdDDd
122222222222222233
.4444444444444444
....hhsssssEs
....hhsssssEs
....hhhssssss
......ssssss
.......SSS""")),
}
BODY = {
    "bearhide_coat": _of(BEAR, (24, """
..12122222122233
.1222222222222233
122322222232222333
12222W222W222W2333
122322W22W22W22333
1222222W2W2W222333
132232222222232333
.323.332323 2222333
...12222222.22333
...DDDDDDDDDDGYd
...12222322223333
..122232222223233
..122222222322333
.1223222322222 3333
.12222222222232333
.3323323323323333
..3..3..3..3..3""")),
    "wolfpelt_body": _of(WOLF, (24, """
...W1WW1WW1WW
..1W2W12W21W22
..12212221222123
..122322232223233
..32322322322333
...35D3DD3DD3dd
...5DDDDDDDDDdd
...5DWDWDWDWddd
...5DDDDDDDDDdd
...KKKKKKKKKGYK
.1.5DDDDDDDDDddd
125DDDDDDDDDDddd
1225DDDDdDDDDddd
1225DDDDdDDDDddd
W22.dDddDddDddDd
WW2
.W""")),
    "staghorn_robe_top": _of(STAG, (24, """
..DDDDD22DDDDD
.DDdDDDD2DDdDDD3
.dDDdDDA22ADDdDd
.12W222AaAa2W233
.12222222A222233
.122W22232222W33
.12222W2322W2233
.12W22223222223 3
.DDDDDDD322W2233
....GGGGGGGGGYGG
....12222W22333
...12W222222W333
...1222222W22333
..1222W2222222333
..12222222W22W333
..DDDDDDDDDDDDDDD""")),
}
LEGS = {
    "bearhide_leggings": _of(BEAR, (37, """
....1223.2233
....1223.2233
...122231222333
...132231322333
...122231232233
...323231323233
....1223.2233
...22W2W222W2W3""")),
    "wolfpelt_chaps": _of(WOLF, (37, """
....5DDd.DDdd
....5DDd.DDdd
...W1WW1.W1WW1
...122231222233
...323231323233
....1223.2233
....1223.2233
...KKKKKkKKKKK""")),
    "staghorn_robe_bottom": _of(STAG, (37, """
..1222W2223333
..12W2222W2233
.122222222223333
.1222W2222W22333
.12W222222222W33
.DDDDDDDDDDDDDDD
DDdDDdDDdDDdDDdDD
....KKKK.KKKKK""")),
}
# The hand and its rim, as looks.GLOVES: the staghorn's own hand (None: skin).
CUFFS = {"bearhide_coat": ("#6a4428", "#f0e4c4"), "wolfpelt_body": ("#5c463c", "#c8ccd4"), "staghorn_robe_top": (None, "#5f7c40")}
