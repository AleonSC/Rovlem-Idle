"""Mockup: a level 99 outfit per skill, front view, in the game's portrait format (Tools/ArtGen/art/outfit_art.py FRONT:
first row's y, left halves mirrored about the middle, the right side a shade darker, then extra pixels x, y, letter).

Fixed colours per outfit (PAL): capitals are the light side, the same letter in lower case the dark side.
Shared: a b skin, E eye, G g gold, Y bright gold, K k leather, W w white, V void, S s steel, . nothing.
Each: name, palette, hands (hand, rim), rows, extras, held tool (gen.py TOOLS) or None.
"""
SHARED = {"a": "#e0b48e", "b": "#b99070", "E": "#1c130d", "G": "#e0b040", "g": "#94702a", "Y": "#fff0a0", "K": "#6b452a", "k": "#472c1a",
          "W": "#f4efe2", "w": "#c9c0aa", "V": "#0c090e", "S": "#b9c2cf", "s": "#7d8794"}

LEGS = [".....KKK.", ".....KKK.", ".....KKK.", ".....KKK.", "....GKKK."]


def L(col):
    """Trousers in letter col, dark boots with a gold cuff (the 99 mark every outfit shares)."""
    return [".....%s." % (col * 3)] * 2 + [".....GGG.", ".....KKK.", "....KKKK."]


O = {}

O["woodcutting"] = ("Elderwood Warden", {"L": "#5f9a45", "l": "#3f6e33", "B": "#8a5c36", "c": "#5e3c22", "M": "#a83a32", "m": "#74251f", "N": "#c98a4a", "n": "#94602f"},
    ("#8a5c36", "#e0b040"), (4, """
.....LLLL
...LLLLLL
...LlLLLL
....GGGGG
....BaaaA
....BaEaa
....BaEaa
....BBaaa
....BBBBB
....BBBBB
..LL.BBBB
.LLLLMBBB
.LlLMMMBB
..LLMmMMM
...LMmMmM
....MMMMM
....MmMmM
....KKKKY
....MmMmM
....MMMMM""".replace("A", "a").split() + L("c"),
     # antlers of living wood, leaves on the tips
     [(x, y, "N") for x, y in ((10, 4), (9, 3), (8, 3), (8, 2), (7, 2), (7, 1), (9, 2), (10, 1), (10, 2), (6, 3))]
     + [(31 - x, y, "n") for x, y in ((10, 4), (9, 3), (8, 3), (8, 2), (7, 2), (7, 1), (9, 2), (10, 1), (10, 2), (6, 3))]
     + [(x, y, "L") for x, y in ((6, 1), (7, 0), (10, 0), (11, 1), (5, 3))] + [(31 - x, y, "l") for x, y in ((6, 1), (7, 0), (10, 0), (11, 1), (5, 3))]), "axe")

O["mining"] = ("Deepvein Delver", {"H": "#e0b040", "h": "#a87a26", "C": "#6e7786", "d": "#4a5260", "A": "#58e0e8", "q": "#2f98a8", "B": "#a8662f", "c": "#74431d"},
    ("#6e7786", "#e0b040"), (3, """
......HHH
.....HHHH
....HHHHH
....HHHHH
...GGGGGG
....BaaaA
....BaEaa
....BaEaa
....BBaaa
....BBBBB
..CCCBBBB
.CCCCCBBB
.CACCKBBB
.CCCKKKBB
..CCKCCCK
....CCCCC
....CCACC
....KKKKY
....CCCCC
....CCdCC""".replace("A\n", "a\n").replace("BaaaA", "Baaaa").split() + L("c"),
     [(15, 3, "Y"), (16, 3, "Y"), (14, 4, "Y"), (15, 4, "W"), (16, 4, "W"), (17, 4, "Y"), (14, 5, "Y"), (15, 5, "W"), (16, 5, "W"), (17, 5, "Y"), (15, 6, "Y"), (16, 6, "Y"),
      (8, 12, "A"), (8, 13, "A"), (9, 11, "A"), (23, 12, "q"), (23, 13, "q"), (22, 11, "A")]), "pick")

O["fishing"] = ("Leviathan Angler", {"O": "#e8b93a", "o": "#b0842a", "T": "#2f7f94", "t": "#1f5668", "F": "#5fd0c8", "f": "#38958f", "R": "#e06a50", "r": "#a8432f"},
    ("#5fd0c8", "#e0b040"), (2, """
......OOO
.....OOOO
....OOOOO
....OOOOO
....TTTTT
..OOOOOOO
.OOoooooo
....aaaaa
....aaEaa
....aaEaa
....WWaaa
....WWWWW
.....WWWW
..FFTWWWW
.FTFTTWWT
.TFTTOTTT
..FTTOTTT
....TOFTF
....TOTFT
....GGGGY
....TOTFT
....TOFTF
....OOOOO""".split() + L("t"),
     [(12, 6, "R"), (11, 5, "R"), (11, 4, "W"), (21, 6, "F"), (22, 5, "f")]), "rod")

O["foraging"] = ("Starbloom Druid", {"L": "#7fae4a", "l": "#567c33", "P": "#e58ab4", "p": "#b05c86", "D": "#557a3a", "d": "#3a5629", "N": "#8f5a78", "n": "#653c54", "H": "#b0602f", "h": "#7d4120"},
    ("#7fae4a", "#e58ab4"), (4, """
.....HHHH
....HHHHH
...LPLLPL
...HLLPLL
...HHaaaa
...HaaEaa
...HaaEaa
...HHaaaa
...HH.aaa
...HH..bb
...HDDPDD
..LLDDDPD
.LLLLDDDL
..LPLLDLL
...LDLLLN
....DDLNN
....KKKKP
....DDDNN
...LDDDNN
...DLDDNN
..LDDLDNN
..DLDDDNN
..L.DL.DN
....kk...""".split(),
     [(13, 3, "P"), (15, 2, "P"), (14, 3, "P"), (15, 3, "Y"), (16, 3, "Y"), (17, 3, "P"), (16, 2, "P"), (18, 3, "p"), (15, 4, "P"), (16, 4, "P")]), "basket")

O["thieving"] = ("Midnight Phantom", {"C": "#4b3f6b", "c": "#322a4a", "M": "#9a72c4", "m": "#6d4e90", "D": "#2b2740", "d": "#1e1b2e", "z": "#c9a4ff"},
    ("#3b3450", "#9a72c4"), (1, """
........C
.......CC
.....CCCC
....CCCCC
....CCddd
...CCdVVV
...CCVVVV
...CGWWWW
...CGWVWW
...CCWWWW
...CCVWWW
....CCVVV
...MCCCVV
..MMMCCCG
.CMMMMMMG
.CCMDDDDD
.CCDGDDDG
.CCDDGDGD
.CC.DDGDD
.CC.KKKKY
.CC.DDDDD
.CC.DmDDD
.CC.DD.dd""".split() + L("D"),
     [(15, 8, "W"), (16, 8, "w"), (15, 10, "w")]), "key")

O["farming"] = ("Harvest King", {"H": "#ecc85a", "h": "#b8923a", "B": "#4a78b0", "c": "#325680", "R": "#c8503c", "r": "#8e3326", "L": "#79b048", "l": "#517c30", "O": "#ea8a34", "o": "#b0601f"},
    ("#c98a4a", "#e0b040"), (2, """
......HHH
.....HHHH
....HHHHH
....HHHHH
....RRRRR
.HHHHHHHH
HHhhhhhhh
....aaaaa
....aaEaa
....aaEaa
....aaaaa
.....aaaa
.....HHbb
...RHHRRR
..RRRBRRR
..RrRBrRr
..RRRBBBB
....RBBGB
....RBBBB
....KKKKY
....BBBBB
....BBcBB""".split() + L("B"),
     [(11, 3, "H"), (10, 2, "H"), (10, 1, "Y"), (9, 0, "Y"), (12, 2, "H"), (12, 1, "Y"), (20, 3, "O"), (21, 3, "O"), (21, 2, "O"), (20, 2, "O"), (22, 2, "o"), (21, 1, "L"), (22, 3, "o")]), "fork")

O["husbandry"] = ("Golden Shepherd", {"F": "#f0d88a", "f": "#c4a452", "H": "#a8703c", "h": "#744a24", "T": "#8a5232", "t": "#5f3620", "C": "#efe6d0", "c": "#c4b89c"},
    ("#c98a4a", "#f0d88a"), (4, """
.....FFFF
....FFfFF
....FfFFf
....FFFFF
....HaaaA
....HaEaa
....HaEaa
....HHaaa
.....HHaa
.....HHHH
..FFFFHHH
.FFfFFFFF
.FfFFfFFf
.FFFfFFFF
..FFTFFfF
...FTTFFF
....TTGTT
....KKKKY
....TTTTT
....CTTTT
....CCTTC""".replace("A", "a").split() + L("t"),
     # ram horns
     [(10, 6, "W"), (9, 5, "W"), (8, 5, "W"), (7, 6, "W"), (7, 7, "w"), (7, 8, "W"), (8, 9, "w"), (9, 9, "W"), (9, 8, "w"), (10, 5, "W"),
      (21, 6, "w"), (22, 5, "W"), (23, 5, "W"), (24, 6, "w"), (24, 7, "W"), (24, 8, "w"), (23, 9, "W"), (22, 9, "w"), (22, 8, "W"), (21, 5, "W")]), "crook")

O["sailing"] = ("Grand Admiral", {"N": "#2f5a8a", "n": "#1f3d62", "C": "#f0ece0", "c": "#c4bda8", "B": "#7a4a2a", "R": "#c4392f", "r": "#84231f"},
    ("#f0ece0", "#e0b040"), (2, """
.......NN
.....NNNN
..N.NNNNN
.GNNNNNNG
.GGNNNNGG
...GGGGGG
....Baaaa
....BaEaa
....BaEaa
....BBBaa
....BBBBB
.....BBBB
.YGYNNBBC
.GYGNNGCC
..Y.NNGCC
...NNNNGC
...NNNNRC
...NNGNRC
...NNNNNR
...KKKKKY
...NNGNCC
...NN.CCC
...NN.CCC
...GG.CCC""".split() + [".....KKK.", ".....KKK.", "....KKKK."],
     [(15, 1, "W"), (16, 1, "w"), (14, 0, "W"), (15, 0, "W"), (17, 0, "w"), (16, 0, "W"), (15, 5, "Y"), (16, 5, "Y")]), "spyglass")

O["cartography"] = ("World Surveyor", {"P": "#e9d8ac", "p": "#c0a870", "C": "#5a7494", "c": "#3d5069", "H": "#7a5a38", "h": "#523a22", "R": "#c8402e", "r": "#8a2a1e", "B": "#5a3a22"},
    ("#7a5a38", "#e0b040"), (3, """
......HHH
.....HHHH
....HHHHH
....GGGGG
.HHHHHHHH
..hhhhhhh
....BaaaA
....BaEaa
....BaEaa
....Baaaa
.....aaaa
......bbb
...CCRRRR
..CCCPRRP
.CCCPPPPP
.CCCPRPPP
.CC.PPRPp
.CC.PPPRP
.CC.PpPPR
.CC.KKKKY
.CC.PPPPP
.CC.PPpPP
.CC.CCCCC""".replace("A", "a").split() + L("h"),
     [(20, 19, "R"), (18, 20, "R"), (19, 6, "W"), (20, 5, "W"), (21, 4, "W"), (22, 3, "w"),
      (12, 7, "S"), (13, 7, "A"), (14, 7, "S")]), "map")

O["smithing"] = ("Forgeheart Master", {"I": "#5b616e", "i": "#3c414c", "F": "#ff9a2e", "f": "#e0571e", "L": "#8a4a2a", "l": "#5e2f1a", "B": "#c4532a", "c": "#8a3418"},
    ("#5b616e", "#ff9a2e"), (3, """
......III
.....IIII
....IIIII
....IIFFF
....IGGGG
....aaaaa
....aaEaa
....aaEaa
....BBaaa
....BBBBB
.FI.BBBBB
.IIIIBBBB
FIIIILBBB
.IIILLLBL
..IFLLLLL
....LLFFL
....LFFYF
....KKFFY
....LLLFF
...LLLLLL
...LLlLLL
...LLLLLL
...GGGGGG
.....iii.
.....GGG.
.....KKK.
....KKKK.""".split(),
     [(x, 2, "F") for x in range(12, 20)] + [(x, 1, "F") for x in (12, 14, 15, 16, 17, 19)] + [(15, 0, "F"), (16, 0, "f"), (14, 0, "F")]
     + [(x, 2, "Y") for x in (14, 15, 16)] + [(15, 1, "Y"), (18, 2, "f"), (19, 2, "f"), (19, 1, "f")]), "hammer")

O["cooking"] = ("Grand Chef", {"C": "#f6f1e4", "c": "#cfc6b0", "R": "#c4392f", "r": "#8a2720", "O": "#e89a3a", "o": "#b46e20", "B": "#5a3420"},
    ("#f6f1e4", "#c4392f"), (0, """
.....CCCC
...CCCCCC
..CCCcCCC
..CCCCCCc
..CCcCCCC
...CCCCcC
....CCCCC
....CcCcC
....GGGGG
....aaaaa
....aaEaa
....aaEaa
....aBBBa
....BBaBB
.....aaaa
....RRRRR
..CCCRRRC
.CCCCCRCC
.CCCGCCCC
..CCCCCCC
....GCCCC
....RRRRR
....OOOOO
...CCCCCC
...CCcCCC
.....KKK.
.....GGG.
....KKKK.""".split(), [(15, 24, "O"), (16, 24, "O"), (15, 23, "Y")]), "ladle")

O["crafting"] = ("Jewelwright", {"T": "#3fa090", "t": "#2a6e63", "P": "#7a4a8a", "p": "#54325f", "A": "#ff5a7a", "q": "#c0344f", "D": "#8fe8ff", "H": "#3a2a22"},
    ("#7a4a8a", "#e0b040"), (3, """
......HHH
.....HHHH
....HHHHH
....GGGGG
....HGSDS
....aGDVD
....aaSDS
....aaaaa
....baaaa
.....HHaa
......HHH
...GGTTTG
..TTGGTGG
.TTTTGGGA
.TPTTTTGG
..TPTTTTT
....TKKKT
....TKDKA
....KKKKY
....TKGKO
...TTKKKK
...PTTTTT
...PPPPPP""".replace("O", "G").split() + L("p"),
     [(17, 7, "a"), (18, 7, "a"), (18, 8, "E"), (19, 8, "a"), (17, 8, "a"), (17, 9, "a"), (18, 9, "E"), (19, 9, "a"), (20, 7, "h"), (16, 7, "a"), (16, 9, "a"), (16, 8, "a"), (18, 7, "a"),
      (15, 1, "G"), (16, 1, "G"), (15, 2, "A"), (16, 2, "q"), (12, 4, "D"), (19, 4, "A")]), "gem")

O["fletching"] = ("Eagle Fletcher", {"L": "#5f8a4a", "l": "#416034", "F": "#f0ead8", "f": "#bdb294", "N": "#8f6236", "n": "#62411f", "R": "#d0653a", "r": "#974222"},
    ("#8f6236", "#f0ead8"), (3, """
.......LL
......LLL
.....LLLL
....LLLLl
....LLlll
...LLlnnn
...LLaaaa
...LLaEaa
...LLaEaa
...LLaaaa
..FLLLaaa
.FFFLLLLL
FFfFFLLLG
FfFFfFNNN
.FFfFNNNN
.FfFNNGNN
.Ff.NNNGN
.F..NNNNG
....KKKKY
....LLLLL
....LLlLL
....FFFFF
....f.f.f""".split() + L("n")[:-1] + ["....KKKK."],
     [(9, 9, "F"), (8, 8, "F"), (7, 7, "F"), (9, 8, "R"), (8, 7, "R"), (22, 9, "f"), (23, 8, "f"), (24, 7, "f"), (22, 8, "r"), (23, 7, "r"),
      (15, 3, "R"), (16, 3, "r"), (15, 2, "F"), (16, 2, "f"), (14, 3, "F"), (17, 3, "f")]), "arrow")

O["inscription"] = ("Runelord Scribe", {"B": "#4a63c4", "c": "#31448c", "P": "#f0e6cc", "p": "#c8b88e", "Z": "#8fd8ff", "D": "#2c3a78", "d": "#1f2a58"},
    ("#e0b48e", "#8fd8ff"), (2, """
.......BB
.....BBBB
....BBBBB
....BBGGG
...BBGbbb
...BBaaaa
...BBaEaa
...BBaEaa
...BBWaaa
...BBWWWW
...BBWWWW
..BBBBWWW
.PPBBBBWW
.PZPBBPPW
.PPZPBPZP
.PZPBBPPZ
..PPBBPZP
....KKKKY
....BBPPZ
...BBBPZP
...BZBPPZ
...BBBPZP
..BBZBPPP
..BBBBPPP
..GGGGGGG
....kkk..""".split(), [(15, 4, "Z"), (16, 4, "Z"), (15, 3, "Z"), (16, 3, "Z")]), "quill")

O["herblore"] = ("Master Apothecary", {"H": "#4e8a4a", "h": "#355f33", "R": "#3f6b58", "r": "#2b4b3e", "P": "#c06ae0", "q": "#8a44a8", "Z": "#9cf06a", "B": "#6a4a30", "C": "#e6dcc0", "c": "#b8ac88"},
    ("#6a4a30", "#9cf06a"), (3, """
.......HH
......HHH
.....HHHH
....HHHHH
....GGGGG
HHHHHHHHH
.hhhhhhhh
....BaaaA
....BaEaa
....BaEaa
....Baaaa
....BBaaa
....BBBbb
...RRCCCC
..RRRRCCC
..RRRRCCC
..RKRRCCH
..RRKRCHC
..RRRKCCC
...KKKKKY
...PKZKCC
...RRRRCC
..RRRRRCC
..RRRRRCC
..GGGGGGG
....kkk..""".replace("A", "a").split(),
     [(17, 2, "h"), (18, 1, "h"), (19, 1, "h"), (18, 2, "h"), (19, 2, "h"), (20, 2, "h"), (12, 6, "Z"), (11, 5, "Z"), (13, 5, "Z"), (12, 5, "P"), (12, 4, "Z"),
      (20, 23, "P"), (18, 23, "Z"), (20, 22, "W"), (18, 22, "W"), (11, 22, "W"), (13, 22, "W")]), "potion")

O["devotion"] = ("High Hierophant", {"R": "#b03a52", "r": "#7a2538", "C": "#f4ecd8", "c": "#c8bc9c", "F": "#ffb347", "f": "#f0742a"},
    ("#f4ecd8", "#e0b040"), (0, """
........C
......CCC
.....CCCG
....CCGGG
....CCCCG
....CCCCG
....CCCCC
....GGGGG
....RaaaA
....RaEaa
....RaEaa
....Raaaa
....RRaaa
...RRRRbb
..RRRGGRR
.RRRRRGGR
.RRRCRRGG
..RRCCRRG
....CCCGG
....CCCGG
....CCCCG
....GGGGY
....CCRCG
...CCCRCG
...CCCCRG
..CCCCCCG
..CCCCCCG
..GGGGGGG
....kkk..""".replace("A", "a").split(),
     [(15, 0, "F"), (16, 0, "f"), (12, 7, "R"), (15, 7, "R"), (16, 7, "R"), (19, 7, "R")]), "censer")

O["construction"] = ("Royal Architect", {"H": "#f0b429", "h": "#b8821a", "B": "#3f74b8", "c": "#2b5388", "L": "#9a6236", "l": "#6a4122", "C": "#efe6d0", "d": "#c0b498", "N": "#5a3a22"},
    ("#9a6236", "#e0b040"), (3, """
......HHH
....HHHHH
...HHHHHH
...HHHHHH
...HHHHHH
..YHHHHHH
....NaaaA
....NaEaa
....NaEaa
....aaaaa
....aNNNN
.....aaaa
...CCCCbb
..CCCLCCC
..CCCLCCC
..CC.LLLL
....CLBBB
....CLBCB
....CLBBB
...KKKKKY
...KLLLLL
....LLlLL
....LLLLL
....BLLLB""".replace("A", "a").split() + L("c")[2:],
     [(14, 3, "Y"), (14, 4, "Y"), (14, 5, "Y"), (17, 3, "h"), (17, 4, "h"), (17, 5, "h"), (20, 8, "R"), (21, 8, "R"), (21, 7, "R"),
      (17, 20, "C"), (18, 20, "B"), (18, 19, "C"), (18, 21, "C"), (15, 21, "C"), (14, 21, "C")]), "mallet")

O["arcana"] = ("Astral Archmage", {"D": "#3a2a72", "d": "#281c52", "Z": "#c8b0ff", "z": "#9a7ae8", "P": "#7a4fc0", "p": "#553690", "B": "#e8e4f4", "c": "#b8b0d0"},
    ("#7a4fc0", "#c8b0ff"), (2, """
.......ZZ
.....DDZZ
....DDDDD
...DDDDZD
...DDDVVV
..DDDVVVV
..DDDVVVV
..DDDVZZV
..DDDVZWV
..DDDVVVV
...DDDVVV
.PPDDDDVV
PPPPDDDDD
PPZPPDDDG
.PPPDDDGZ
..PDDDDDG
...DZDDDD
....GGGGY
....DDDPP
...DDZDPZ
...DDDDPP
..DZDDDPP
..DDDZDPZ
..DDDDDPP
.DDDZDDPP
.ZZZZZZZZ
.........""".split(), [(15, 1, "Z"), (16, 1, "Z")]), "orb")

O["melee"] = ("Warlord", {"P": "#c0c8d4", "p": "#828c9c", "R": "#b8322a", "r": "#7c1f1b", "D": "#4a505c", "d": "#343944", "X": "#ff5040"},
    ("#8f98a8", "#e0b040"), (1, """
........R
......RRR
.....PPRR
....PPPPR
....PPPPG
....PPPPG
...GGGGGG
....PVVVG
....PVXVG
....PPVVG
....PPPVG
....PPPPV
..GPPDDDD
.GPPPPDPP
RPPDPPPPG
RGPPPPPGG
RRGGPPPGY
RR.DPPPPG
RR.DDPPPP
RR.KKKKKY
RR.PPRRRR
RR.PPRRGR
R..PP.RRR""".split() + [".....PPP.", ".....GGG.", ".....PPP.", ".....DDD.", "....PPPP."],
     # horns
     [(10, 5, "W"), (9, 4, "W"), (8, 3, "W"), (8, 2, "W"), (9, 5, "w"), (21, 5, "w"), (22, 4, "w"), (23, 3, "w"), (23, 2, "w"), (22, 5, "w")]), "sword")

O["ranged"] = ("Dragonscale Hunter", {"D": "#3f8f5a", "d": "#2a633d", "H": "#2f5a40", "h": "#20402d", "L": "#7a5232", "l": "#523520", "Z": "#ffb03a"},
    ("#7a5232", "#3f8f5a"), (2, """
.......HH
......HHH
.....HHHH
....HHHHh
...HHHhhh
...HHhVVV
...HHaaaa
...HHaEaa
...HHaEaa
...HHLLLL
...HHLLLL
....HHLLL
..DDHHHLH
.DdDdHHHH
.DDDDDHHG
.HDdDLDdD
.HH.LDDDD
.HH.LdDdD
.HH.LDDDD
.HH.KKKKY
.HH.DdDdD
.HH.LDDDL
.HH.LL.LL""".split() + L("l"),
     # dragon crest and the quiver's arrows
     [(15, 2, "D"), (15, 1, "D"), (16, 1, "D"), (16, 2, "d"), (15, 3, "D"), (14, 3, "D"), (17, 3, "d"),
      (22, 10, "L"), (23, 9, "L"), (23, 7, "W"), (24, 7, "R"), (22, 8, "R"), (22, 7, "W"), (24, 8, "W"), (23, 10, "L"), (24, 9, "l"), (24, 10, "l"), (23, 8, "R")]), "bow")

O["magic"] = ("Stormcaller", {"B": "#3a5ab8", "c": "#263d80", "Z": "#7ff0ff", "T": "#e4ecf8", "t": "#a8b8d0", "N": "#1f2a50", "n": "#161e3a", "F": "#dfe6f2"},
    ("#e0b48e", "#7ff0ff"), (6, """
....NNNNZ
.BBBBBBBB
...cccccc
....TaEaa
....TaEaa
....TTbbT
....TTTTT
.....TTTT
..BBBTTTT
.BBBBBTTT
.BZBNNBTT
..BBNNNBT
....NNNNZ
....GGGGY
....NNNZZ
...BNNNNZ
...BBNNZZ
..BBZNNNZ
..BBBNNNN
..BZBBNNN
..ZZZZZZZ
....kkk..""".split(), [(16, 0, "B"), (17, 0, "B"), (18, 0, "B"), (19, 0, "Z"), (20, 0, "Z"), (20, 1, "Z"), (15, 1, "B"), (16, 1, "B"), (17, 1, "c"), (18, 1, "c")]
     + [(x, 2, "B" if x < 17 else "c") for x in range(14, 19)] + [(x, 3, "B" if x < 17 else "c") for x in range(13, 19)]
     + [(x, 4, "B" if x < 17 else "c") for x in range(12, 20)] + [(x, 5, "B" if x < 17 else "c") for x in range(12, 20)]
     + [(16, 2, "Z"), (15, 3, "Z"), (16, 3, "Z"), (17, 3, "Z"), (16, 4, "Z"), (15, 5, "Z")]), "staff")

WING = ((8, 14), (7, 13), (7, 14), (6, 12), (6, 13), (6, 14), (5, 11), (5, 12), (5, 13), (5, 14), (4, 10), (4, 11), (4, 12), (4, 13), (3, 9), (3, 10), (3, 11), (3, 12), (2, 8), (2, 9), (2, 10), (6, 15), (5, 15), (7, 15))
TIP = ((2, 7), (3, 8), (4, 9), (5, 10), (6, 11), (7, 12), (8, 13))
O["hitpoints"] = ("Phoenix Heart", {"F": "#ff9a3a", "f": "#d9602a", "R": "#c8323a", "r": "#8a1f28", "P": "#f6c65a", "p": "#c8902e", "H": "#ffd9a0", "h": "#f6a860"},
    ("#c8323a", "#f6c65a"), (4, """
.....FFFF
....FFFFF
....GGGGG
....FaaaA
....FaEaa
....FaEaa
....Faaaa
.....aaaa
......bbb
..PPRRRRR
.PFPPRRRR
.FPFRHHRH
.RFRRHHHH
..RRRHHHH
....RRHHH
....RRRHH
....GGGGY
....RRRRR
....RFRRF
...RFFRFF
...FF.FFP""".replace("A", "a").split() + L("r"),
     # flame crest and wings
     [(15, 0, "Y"), (16, 1, "Y"), (15, 1, "F"), (14, 2, "F"), (15, 2, "Y"), (16, 2, "Y"), (17, 2, "f"), (14, 3, "F"), (15, 3, "Y"), (16, 3, "F"), (17, 3, "f"), (13, 3, "f"), (12, 2, "F"), (19, 2, "f"), (18, 3, "f"), (12, 3, "F"), (19, 3, "f")]
     + [(x, y, "F") for x, y in WING] + [(31 - x, y, "f") for x, y in WING]
     + [(x, y, "P") for x, y in TIP] + [(31 - x, y, "p") for x, y in TIP]
     + [(x, y, "R") for x, y in ((5, 15), (4, 13), (3, 12), (2, 10))] + [(31 - x, y, "r") for x, y in ((5, 15), (4, 13), (3, 12), (2, 10))]), "none")

O["questing"] = ("Living Legend", {"C": "#6a3fa0", "c": "#482a70", "W": "#f4efe2", "N": "#c8a24a", "n": "#94702a", "A": "#5fd0ff", "q": "#3a90c0", "H": "#8a5a30", "h": "#5e3c1e", "T": "#e8e2d0", "t": "#b8ae94"},
    ("#8a5a30", "#e0b040"), (4, """
....G.G.G
....GGGGG
....GAGGH
....HHHHH
....HaEaa
....HaEaa
....Haaaa
.....aaaa
......bbb
..CCCGGGG
.CCCCCGGA
.CCCTTCGG
.CCTTTTTT
.CC.TTGTT
.CC.TGGGY
.CC.TTGTT
.CC.KKKKY
.CC.TTTTT
.CC.TTCTT
.CC.TCCCC
.CC.GGGGG""".replace("GGH", "GGR").split() + L("h"), [(15, 3, "Y"), (16, 3, "Y")]), "banner")
