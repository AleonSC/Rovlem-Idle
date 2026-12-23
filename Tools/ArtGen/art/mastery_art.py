"""The mastery outfits, one per skill, unlocked by reaching level 99 in it (Core CharacterLooks, id mastery_<skill>):
pixel by pixel like outfit_art.py, each with its own palette. Approved in mockups/mastery-outfits.

Colours are fixed except the skin (a, b: shades of the default, so the customizer recolours it); outfit_art.check makes
sure none is taken for a part's shade. Shared letters: E eye, G g Y gold (the 99 mark), K k leather, V void, W w white.

A row of OUTFITS: palette; hand and glove rim; leg letter (a robe shows only the boots under the hem); what it holds
("tool" = its own in TOOLS, else a look weapon); FRONT, the 32 px portrait from x 0 (first row's y, rows); SIDE, the
48 px side view facing right from x 6 (the head's first y and rows, the body's).
"""
from .core import hexc, shade

PREFIX = "mastery_"
SKIN = "#e0b48e"
SKIN_DARK = shade(hexc(SKIN), 0.8)


class Mastery(object):
    boot, cuff = hexc("#6b452a"), hexc("#e0b040")

    def __init__(self, palette, hand, rim, legs, robed, holds, front, side_head, side_body):
        self.colour = {k: hexc(v) for k, v in palette.items()}
        self.colour.update(a=hexc(SKIN), b=SKIN_DARK)
        self.hand, self.rim, self.legs, self.robed, self.holds = hexc(hand), hexc(rim), self.colour[legs], robed, holds
        self.front, self.side = _picture(front), (_picture(side_head), _picture(side_body))

    def skirt(self):
        """What the kneeling poses' front leg wears: the robe (its colour behind the belt), else the trousers."""
        if not self.robed:
            return self.legs
        row = self.side[1][1][-4].replace(".", "")
        return self.colour[max(row, key=row.count)]  # a tie: the one further back (never a set, its order changes per run)


def _picture(p):
    return p[0], p[1].strip("\n").split("\n")


OUTFITS = {
    # Elderwood Warden
    "woodcutting": Mastery({"0": "#634226", "B": "#8a5c36", "c": "#5e3c22", "E": "#1c130d", "G": "#e0b040", "K": "#6b452a",
                         "k": "#472c1a", "L": "#5f9a45", "l": "#3f6e33", "M": "#a83a32", "m": "#74251f", "N": "#c98a4a",
                         "n": "#94602f", "Y": "#fff0a0"},
        "#8a5c36", "#e0b040", "c", False, "tool",
        (0, """
.......L..L..........l..l
......LN..NL........ln..nl
.......NNNN..........nnnn
.....LN.NN............nn.nl
..........N.LLLLllll.n
..........LLLLLLllllll
..........LlLLLLllllll
...........GGGGGGGGGG
...........Baaaaaaaa0
...........BaEaaaaEa0
...........BaEaaaaEa0
...........BBaaaaaa00
...........BBBBB00000
...........BBBBB00000
.........LL.BBBB0000.ll
........LLLLMBBB000mllll
........LlLMMMBB00mmmlll
.........LLMmMMMmmmmmll
..........LMmMmMmmmmml
...........MMMMMmmmmm
...........MmMmMmmmmm
...........KKKKYYkkkk
...........MmMmMmmmmm
...........MMMMMmmmmm
............ccc..ccc
............ccc..ccc
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (9, """
..L..L
.LN.NL
..NNN...L
...NN..NN
....LLLLLll
...LLLLLLlll
..LLLLLLLllll
....GGGGGGGGG
....BBBaaaaa
....BBBaaaEa
....BBBaaaEa
....BBBaaaaaa
....BBBBBBBBB
.....BBBBBBBB
......BBBBBcB"""), (24, """
...LLLLBBBcc
..LLlLLLBBcc
..LLLLLlMBcm
..LlLLlLMMcmm
...LLLLMMMMmm
....MmMMmMMmm
....MMMMMMMmm
....KKKKKKKYYk
....MmMMmMMmm
....MMMMMMMmm
...MMmMMmMMmmm
...mmmmmmmmmmm""")),
    # Deepvein Delver
    "mining": Mastery({"0": "#784921", "1": "#3fa1a7", "A": "#58e0e8", "B": "#a8662f", "C": "#6e7786", "c": "#74431d",
                         "d": "#4a5260", "E": "#1c130d", "G": "#e0b040", "H": "#e0b040", "h": "#a87a26", "K": "#6b452a",
                         "k": "#472c1a", "q": "#2f98a8", "W": "#f4efe2", "Y": "#fff0a0"},
        "#6e7786", "#e0b040", "c", False, "tool",
        (3, """
.............HHYYhh
............HHYWWYhh
...........HHHYWWYhhh
...........HHHHYYhhhh
..........HHHHHHHHHHHH
...........Baaaaaaaa0
...........BaEaaaaEa0
...........BaEaaaaEa0
.........A.BBaaaaaa00.A
........A..BBBBB00000..q
........ACCCBBBB0000cccq
........CCCCCBBB000ccccc
........CACCKBBB000kcc1c
........CCCKKKBB00kkkccc
.........CCKCCCKkccckcc
...........CCCCCccccc
...........CCACCcc1cc
...........KKKKYYkkkk
...........CCCCCccccc
...........CCdCCccdcc
............ccc..ccc
............ccc..ccc
............HHH..HHH
............KKK..kkk
...........KKKK..kkkk"""),
        (12, """
......HHHhh
....HHHHHHhh
....HHHHHHhYY
...HHHHHHHYWWY
...HHHHHHHhYY
...GGGGGGGGGGG
....BBBaaaaa
....BBBaaaEa
....BBBaaaEa
....BBBaaaaaa
....BBBBBBBBB
.....BBBBBBBB"""), (24, """
....CACBBBBBc
...CCACCBBBBc
..CACCCCBBBcc
..CCCCCddBBcd
..CCAACdCBBcd
...CCCdCCCBdd
....CCCCCCCdd
....KKKKKKKYYk
....CCCACCCdd
....CCCCCCCdd
...CCdCCdCCddd
...ddddddddddd""")),
    # Leviathan Angler
    "fishing": Mastery({"E": "#1c130d", "F": "#5fd0c8", "f": "#38958f", "G": "#e0b040", "g": "#94702a", "K": "#6b452a",
                         "k": "#472c1a", "O": "#e8b93a", "o": "#b0842a", "R": "#e06a50", "T": "#2f7f94", "t": "#1f5668",
                         "W": "#f4efe2", "w": "#c9c0aa", "Y": "#fff0a0"},
        "#5fd0c8", "#e0b040", "t", False, "tool",
        (2, """
.............OOOooo
............OOOOoooo
...........WOOOOooooo
...........ROOOOooooo.f
...........TRTTTtttttF
.........OOOOOOOooooooo
........OOoooooooooooooo
...........aaaaaaaaaa
...........aaEaaaaEaa
...........aaEaaaaEaa
...........WWaaaaaaww
...........WWWWWwwwww
............WWWWwwww
.........FFTWWWWwwwwtff
........FTFTTWWTtwwttftf
........TFTTOTTTtttottft
.........FTTOTTTtttottf
...........TOFTFftfot
...........TOTFTtftot
...........GGGGYYGGGG
...........TOTFTtftot
...........TOFTFftfot
...........OOOOOooooo
............ttt..ttt
............ttt..ttt
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (11, """
......OOOoo
.....OOOOOoo
....OOOOOOooo
....OOOOOOooo
..WRTTTTTTttF
.OOOOOOOOOooooo
..oooooooooooo
....WWaaaaaa
....WWaaaaEa
....WWaaaaEa
....WWWaaaaaa
....WWWWWWWWW
.....WWWWWWWW"""), (24, """
.....TTWWWWww
....FTFTWWWwt
...FTFTFOWwwtt
...TFTFTOTTott
...FTFTTOTTott
....TFTTOTTott
....TTFTOTFott
....GGGGGGGYYg
....TFTTOTTott
....TTFTOTFott
...TTFTTOTTottt
...OOOOOOOOoooo""")),
    # Starbloom Druid
    "foraging": Mastery({"D": "#557a3a", "d": "#3a5629", "E": "#1c130d", "H": "#b0602f", "h": "#7d4120", "K": "#6b452a",
                         "k": "#472c1a", "L": "#7fae4a", "l": "#567c33", "N": "#8f5a78", "n": "#653c54", "P": "#e58ab4",
                         "p": "#b05c86", "Y": "#fff0a0"},
        "#7fae4a", "#e58ab4", "K", True, "tool",
        (2, """
...............PP
.............PPYYPp
............HHHPPhhh
...........HHHHHhhhhh
..........LPLLPLlpllpl
..........HLLPLLllpllh
..........HHaaaaaaaahh
..........HaaEaaaaEaah
..........HaaEaaaaEaah
..........HHaaaaaaaahh
..........HH.aaaaaa.hh
..........HH..bbbb..hh
..........HDDPDDddpddh
.........LLDDDPDdpdddll
........LLLLDDDLldddllll
.........LPLLDLLlldllpl
..........LDLLLNnllldl
...........DDLNNnnldd
...........KKKKPpkkkk
...........DDDNNnnddd
..........LDDDNNnndddl
..........DLDDNNnnddld
.........LDDLDNNnndlddl
.........DLDDDNNnndddld
.........L.DL.DNnd.ld.l
...........kk......kk"""),
        (12, """
......PYP
.....HHPHhh
....HHHHHHhh
....LPLLPLlpl
....HHHaaaaa
....HHHaaaaa
....HHHaaaEa
....HHHaaaEa
....HHHaaaaaa
....HHHHaaaa
....HHHHHbb
...HHHHHLDd"""), (24, """
..LHHHLLLDdd
..LPLHLLDDdd
..LLLLPLDNnd
...LLPLLDNnd
...LLLLDDNnd
....DDDDDNnd
....KKKKKKPPk
....DDDDDNNnd
....DLDDDNNnd
...DDDDLDNNndd
...DLDDDDNNndd
...DDDLDDNNndd
..LDDDDDDNNndd
..DDLDDLDNNnddd
..LDDDDDDNNnddd
..DDDLDDDNNnddd
..LDLDDLDNNnddd
..DDDDLDDNNnddd
..LDLDDDLNNnddd
..L.LD.DL.N.d.d""")),
    # Midnight Phantom
    "thieving": Mastery({"C": "#4b3f6b", "c": "#322a4a", "D": "#2b2740", "d": "#1e1b2e", "G": "#e0b040", "K": "#6b452a",
                         "k": "#472c1a", "M": "#9a72c4", "m": "#6d4e90", "V": "#0c090e", "W": "#f4efe2", "w": "#c9c0aa",
                         "Y": "#fff0a0"},
        "#3b3450", "#9a72c4", "D", False, "tool",
        (1, """
...............Cc
..............CCcc
............CCCCcccc
...........CCCCCccccc
...........CCddddddcc
..........CCdVVVVVVdcc
..........CCVVVVVVVVcc
..........CGWWWWwwwwGc
..........CGWVWWwwVwGc
..........CCWWWwwwwwcc
..........CCVWWWwwwVcc
...........CCVVVVVVcc
..........MCCCVVVVcccm
.........MMMCCCGGcccmmm
........CMMMMMMGGmmmmmmc
........CCMDDDDDdddddmcc
........CCDGDDDGGdddGdcc
........CCDDGDGDdGdGddcc
........CC.DDGDDddGdd.cc
........CC.KKKKYYkkkk.cc
........CC.DDDDDddddd.cc
........CC.DmDDDdddmd.cc
........CC.DD.dddd.dd.cc
............DDD..ddd
............DDD..ddd
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (11, """
.....CC
....CCCCc
...CCCCCCcc
...CCCCCCccc
...CCCCCdddd
...CCCCdVVVV
...CCCCVWWWWw
...CCCCGWWWVw
...CCCCGWWWVw
...CCCCVWWWWWw
...CCCCVVWWVw
....CCCCVVVV"""), (23, """
...MMCCCCccm
..MMMMMMMGmm
..CMMMMMMmmm
..CCCDDDDDdd
..CCCCGDDGdd
..CCCCDGGDdd
..CCCCDDDDDdd
..CCCCDDDDDdd
..CCCKKKKKKYYk
..CCCCDDDDDdd
..CCCCDmDDDdd
..CCCCDDDDDdd
..CCCC.DDddd
..CCC
..CCC
..CC""")),
    # Harvest King
    "farming": Mastery({"0": "#35567e", "B": "#4a78b0", "c": "#325680", "E": "#1c130d", "G": "#e0b040", "H": "#ecc85a",
                         "h": "#b8923a", "K": "#6b452a", "k": "#472c1a", "L": "#79b048", "l": "#517c30", "O": "#ea8a34",
                         "o": "#b0601f", "R": "#c8503c", "r": "#8e3326", "Y": "#fff0a0"},
        "#c98a4a", "#e0b040", "B", False, "tool",
        (0, """
.........Y
..........Y.Y........L
..........H.HHHHhhh.OOo
...........HHHHHhhhhOOo
...........HHHHHhhhhh
...........HHHHHhhhhh
...........RRRRRrrrrr
........HHHHHHHHhhhhhhhh
.......HHhhhhhhhhhhhhhhhh
...........aaaaaaaaaa
...........aaEaaaaEaa
...........aaEaaaaEaa
...........aaaaaaaaaa
............aaaaaaaa
............HHbbbbhh
..........RHHRRRrrrhhr
.........RRRBRRRrrr0rrr
.........RrRBrRrrrr0rrr
.........RRRBBBB0000rrr
...........RBBGB0G00r
...........RBBBB0000r
...........KKKKYYkkkk
...........BBBBB00000
...........BBcBB00c00
............BBB..000
............BBB..000
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (11, """
..Y...HHHhh
...Y.HHHHHhh
..Y.HHHHHHhLl
...YHHHHHHOOo
....RRRRRROOo
.HHHHHHHHHhhhhh
..hhhhhhhhhhhh
.....aaaaaaa
.....baaaaEa
.....baaaaEa
.....aaaaaaaa
......aaaaaa
......bbb"""), (24, """
.....HHHHhh
....RRRRBRrr
...RRRRRBRrr
...RRrRRBRrr
...RrRRBBBBcc
...RRRRBBBBcc
....RRBBBGBcc
....KKKKKKKYYk
....BBBBBBBcc
....BBcBBBBcc
....BBBBBBBcc
....BBBBBBBcc""")),
    # Beastmaster
    "hunter": Mastery({"C": "#e2c496", "c": "#b08c5c", "D": "#3f7a5c", "d": "#29533e", "E": "#1c130d", "F": "#94643e",
                         "f": "#664229", "G": "#e0b040", "K": "#6b452a", "k": "#472c1a", "T": "#7a6248", "t": "#564432",
                         "V": "#2a1812", "W": "#fbf4e2", "w": "#cdbf9c", "Y": "#fff0a0", "z": "#ffcf4a"},
        "#94643e", "#e2c496", "t", False, "tool",
        (2, """
.........FF..........ff
........FCCF.FFFfff.fccf
........FCFFFFFFffffffcf
.........FFFzFFFfffzfff
.........FFFFCCCcccffff
.........FFWVVVVVVVVWff
.........FFWaaaaaaaaWff
.........FFaaEaaaaEaaff
.........FFaaEaaaaEaaff
..........FFaaaaaaaaff
..........FFFaaaaaafff
...........FFFFFfffff
.......FCFFFFWFWwfwffffcf
......FFFCFFFFFFffffffcfff
......FCFFFCFFFFffffcfffcf
.......FFFDDDDDDddddddfff
........F.DDDDDDdddddd.f
..........DDDDDDdddddd
..........DDDDDDdddddd
..........KKKKKYYkkkkk
..........DDDDDDdddddd
..........FCFFCFfcffcf
..........CFCCFCcfccfc
............TTT..ttt
............ttt..ttt
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (11, """
....FF
...FCCF
...FCFFFFFf
..FFFFFFFFfff
..FFFFFFFzFfff
..FFFFFFFFfCCc
..FFFFFFWaaaaW
..FFFFFFaaaEa
..FFFFFFaaaEa
..FFFFFFaaaaaa
...FFFFFaaaaa
...FFFFFFaaa
...FFFFFFFF"""), (24, """
.FFCFFFFWFWff
.FCFFFCFFFfff
.FFFCFFFFFcff
..FFFDDDDDfff
...FDDDDDDDdd
....DDDDDDDdd
....DDDDDDDdd
....KKKKKKKYYk
....DDDDDDDdd
....DDDDDDDdd
...FCFFCFFCfcf
...CFCCFCCFccf""")),
    # Stargazer
    "divination": Mastery({"E": "#1c130d", "G": "#e0b040", "H": "#dfe6ee", "h": "#a4b0c2", "K": "#6b452a", "k": "#472c1a",
                         "N": "#2b3170", "n": "#1c2050", "S": "#f2fbff", "s": "#a8d8e8", "T": "#2f8f8e", "t": "#1e6268",
                         "Y": "#fff0a0"},
        "#e0b48e", "#e0b040", "T", True, "tool",
        (0, """
..................YY
................NNnY
...............NNSn
..............NNNnn
.............NSNNnnn
.............NNNNnsnn
............NNNSNnnnn
...........GGGGYYGGGG
.......NNNNNNNNNnnnnnnnnn
..........HHaaaaaaaahh
..........HHaEaaaaEahh
..........HHaEaaaaEahh
..........HHaaaaaaaahh
..........HHHaaaaaahhh
...........HGGGGGGGGh
........TTTTTTTYYttttttt
.......TTSTTTTTGGtttttstt
.......TTTTTTSTYYtstttttt
........TTTTTTTGGttttttt
.........TTSTTTYYtttstt
...........GGGGYYGGGG
..........TTNNNNnnnntt
..........TTNSNNnnsntt
.........TTTNNNNnnnnttt
.........TSTNNSNnnnntst
.........TTTNNNNnsnnttt
........TTTTNSNNnnnntttt
........GGGGGGGGGGGGGGGG
...........kkk....kkk"""),
        (3, """
..YNN
...NNNN
....NNNNn
....NSNNNn
....NNNNNn
....NNNNNnn
....NNNSNNnn
....NNNNNNnn
....NSNNNNNnn
....GGGGGGGGYG
.NNNNNNNNNnnnnnn
...HHHHaaaaa
....HHHaaaaa
....HHHaaaEa
....HHaaaaEa
....HHaaaaaaa
....HHHaaaaa
....HHHHaaa
....HHHH
.....HHH"""), (23, """
.....GGGGGG
....TTTTTTtt
..TTTTTTTTYGt
..TSTTTTTTGYt
...TTTTSTTTYt
....TTTTTTTGt
....TTSTTTTYt
....TTTTTTTGt
....GGGGGGGGYG
....TTTTTTNNnt
...TTSTTTTNSnt
...TTTTTTTNNntt
...TTTTTSTNNntt
...TTTTTTTSNntt
..TTSTTTTTNNnttt
..TTTTTTTTNNnttt
..TTTTTSTTNSnttt
..TTTTTTTTNNnttt
..TTSTTTTTNNnttt
..GGGGGGGGGGGGGG""")),
    # Golden Shepherd
    "husbandry": Mastery({"C": "#efe6d0", "c": "#c4b89c", "E": "#1c130d", "F": "#f0d88a", "f": "#c4a452", "G": "#e0b040",
                         "H": "#a8703c", "h": "#744a24", "K": "#6b452a", "k": "#472c1a", "T": "#8a5232", "t": "#5f3620",
                         "W": "#f4efe2", "w": "#c9c0aa", "Y": "#fff0a0"},
        "#c98a4a", "#f0d88a", "t", False, "tool",
        (4, """
............FFFFffff
........WWWFFfFFfffffWWW
.......W..WFfFFffffffw..w
.......w...FFFFFfffff...W
.......W.w.Haaaaaaaah.W.w
........wW.HaEaaaaEah.wW
...........HaEaaaaEah
...........HHaaaaaahh
............HHaaaahh
............HHHHhhhh
.........FFFFHHHhhhffff
........FFfFFFFFffffffff
........FfFFfFFfffffffff
........FFFfFFFFffffffff
.........FFTFFfFfffftff
..........FTTFFFfffttf
...........TTGTTttGtt
...........KKKKYYkkkk
...........TTTTTttttt
...........CTTTTttttc
...........CCTTCcttcc
............ttt..ttt
............ttt..ttt
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (12, """
.....FFFFff
....FFfFFFff
....FfFFfFff
...WWWWFFFfff
..WWwwWWFFfff
..WwHHWwaaaa
..WwWHWwaaaEa
...WWWwHaaaEa
....wwHHaaaaaa
....HHHHHHHHa
.....HHHHHHHH
...FFFHHHHHH"""), (24, """
..FFfFFHHHHff
..FfFFfFFfFff
..FFFFFFfFFff
..FfFFfFFFfff
...FFFFFfFff
....TTFFTTtt
....TTTTTTTtt
....KKKKKKKYYk
....TTTTTTTtt
....TTtTTTTtt
...CTTTCTTCttc
...CCTCCCTCCcc""")),
    # Grand Admiral
    "sailing": Mastery({"0": "#57351e", "B": "#7a4a2a", "C": "#f0ece0", "c": "#c4bda8", "E": "#1c130d", "G": "#e0b040",
                         "g": "#94702a", "K": "#6b452a", "k": "#472c1a", "N": "#2f5a8a", "n": "#1f3d62", "R": "#c4392f",
                         "r": "#84231f", "W": "#f4efe2", "w": "#c9c0aa", "Y": "#fff0a0"},
        "#f0ece0", "#e0b040", "C", False, "tool",
        (0, """
..............WWWw
...............Ww
..............NNnn
............NNNNnnnn
.........N.NNNNNnnnnn.n
........GNNNNNNYYnnnnnnG
........GGNNNNGGGGnnnnGG
..........GGGGGGGGGGGG
...........Baaaaaaaa0
...........BaEaaaaEa0
...........BaEaaaaEa0
...........BBBaaaa000
...........BBBBB00000
............BBBB0000
........YGYNNBBCc00nnYGY
........GYGNNGCCccGnnGYG
.........Y.NNGCCccGnn.Y
..........NNNNGCcGnnnn
..........NNNNRCcrnnnn
..........NNGNRCcrnGnn
..........NNNNNRrnnnnn
..........KKKKKYYkkkkk
..........NNGNCCccnGnn
..........NN.CCCccc.nn
..........NN.CCCccc.nn
..........GG.CCCccc.GG
............KKK..kkk
............KKK..kkk
...........KKKK..kkkk"""),
        (9, """
.....WW
....WWWNNn
....WNNNNNn
...NNNNNNNNn
..NNNNNNNNNnnn
.GNNNNNNNYNnnng
.GGGGGGGGGGGGGg
...GGGGGGGGGgg
....BBBaaaaa
....BBBaaaEa
....BBBaaaEa
....BBBaaaaaa
....BBBBBBBBB
.....BBBBBBBB"""), (23, """
.....BBBBBBB
...GYGNNNCCn
..GYGYGNNGCnn
...YGYNNNGCnn
....NNNNNNGCn
....NNNNNNGnn
....NNNNNNRnn
....NNGNNNRnn
....KKKKKKKYYk
....NNNNNNCnn
....NNGNNNCcn
...NNNNNNNCCcn
...NNNNNNCCCcc
...GGGGGGCCCcc""")),
    # World Surveyor
    "cartography": Mastery({"0": "#402918", "A": "#8fe8ff", "B": "#5a3a22", "C": "#5a7494", "c": "#3d5069", "E": "#1c130d",
                         "G": "#e0b040", "g": "#94702a", "H": "#7a5a38", "h": "#523a22", "K": "#6b452a", "k": "#472c1a",
                         "P": "#e9d8ac", "p": "#c0a870", "R": "#c8402e", "r": "#8a2a1e", "S": "#b9c2cf", "W": "#f4efe2",
                         "w": "#c9c0aa", "Y": "#fff0a0"},
        "#7a5a38", "#e0b040", "h", False, "tool",
        (3, """
.............HHHhhh...w
............HHHHhhhh.W
...........HHHHHhhhhW
...........GGGGGGGGWG
........HHHHSASHhhhhhhhh
.........hhhhhhhhhhhhhh
...........Baaaaaaaa0
...........BaEaaaaEa0
...........BaEaaaaEa0
...........Baaaaaaaa0
............aaaaaaaa
.............bbbbbb
..........CCRRRRrrrrcc
.........CCCPRRPprrpccc
........CCCPPPPPpppppccc
........CCCPRPPPppprpccc
........CC.PPRPppprpR.cc
........CC.PPPRPprRpp.cc
........CC.PpPPRrpppp.cc
........CC.KKKKYYkkkk.cc
........CC.PPPPPppppp.cc
........CC.PPpPPppppp.cc
........CC.CCCCCccccc.cc
............hhh..hhh
............hhh..hhh
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (12, """
......HHHhh
.....HHHHhhW
....HHHHHHWw
....GGGGGGggg
..HHHHHHHHhhhhh
...hhhhhhhhhhh
....BBBaaaaa
....BBBaaaEa
....BBBaaaEa
....BBaaaaaaa
.....aaaaaaa
......bbb"""), (24, """
....CRRRRRrr
...CCCRRRrrp
..CCCCPPPPpp
..CCCCPRPPpp
..CCCPPPRPRpp
..CCCPPPPRppp
..CCCPPpPPPpp
..CCKKKKKKKYYk
..CCCPPPPPPpp
..CCCPpPPPPpp
..CCCPPPPPPpp
..CCCCCCCCccc
..CC""")),
    # Forgeheart Master
    "smithing": Mastery({"0": "#8d3b1e", "B": "#c4532a", "c": "#8a3418", "E": "#1c130d", "F": "#ff9a2e", "f": "#e0571e",
                         "G": "#e0b040", "g": "#94702a", "I": "#5b616e", "i": "#3c414c", "K": "#6b452a", "k": "#472c1a",
                         "L": "#8a4a2a", "l": "#5e2f1a", "Y": "#fff0a0"},
        "#5b616e", "#ff9a2e", "i", False, "tool",
        (0, """
..............FFf
............F.FYFF.f
............FFYYYFff
.............IIIiii
............IIIIiiii
...........IIIIIiiiii
...........IIFFFfffii
...........IGGGGGGGGi
...........aaaaaaaaaa
...........aaEaaaaEaa
...........aaEaaaaEaa
...........BBaaaaaa00
...........BBBBB00000
........FI.BBBBB00000.if
........IIIIBBBB0000iiii
.......FIIIILBBB000liiiif
........IIILLLBLl0llliii
.........IFLLLLLlllllfi
...........LLFFLlffll
...........LFFYFfYffl
...........KKFFYYffkk
...........LLLFFfflll
..........LLLLLLllllll
..........LLlLLLllllll
..........LLLLLLllllll
..........GGGGGGGGGGGG
............iii..iii
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (9, """
......F
....F.FYF
....FFYYFf
....FYYYFf
.....IIIii
....IIIIIii
....IIIIFFff
....IGGGGGGG
....BBBaaaaa
....BBBaaaEa
....BBBaaaEa
....BBBaaaaaa
....BBBBBBBBB
.....BBBBBBcB
......BBBBBcB"""), (24, """
.....IIIBBBcc
...FIIIIIBBBc
...IIIIIIBBcl
..FIIIFIIBLcl
...IIIIIiLLll
....iiiiLLLFf
....LLLLLLFYf
....KKKKKKKYYk
....LLLLLLLFl
....LLLlLLLll
...LLLLLLLLlll
...LLLlLLLLlll
...GGGGGGGGggg""")),
    # Grand Chef
    "cooking": Mastery({"0": "#402517", "B": "#5a3420", "C": "#f6f1e4", "c": "#cfc6b0", "E": "#1c130d", "G": "#e0b040",
                         "K": "#6b452a", "k": "#472c1a", "O": "#e89a3a", "o": "#b46e20", "R": "#c4392f", "r": "#8a2720",
                         "Y": "#fff0a0"},
        "#f6f1e4", "#c4392f", "K", False, "tool",
        (0, """
............CCCCcccc
..........CCCCCCcccccc
.........CCCcCCCccccccc
.........CCCCCCcccccccc
.........CCcCCCCccccccc
..........CCCCcCcccccc
...........CCCCCccccc
...........CcCcCccccc
...........GGGGGGGGGG
...........aaaaaaaaaa
...........aaEaaaaEaa
...........aaEaaaaEaa
...........aBBBaa000a
...........BBaBB00a00
............aaaaaaaa
...........RRRRRrrrrr
.........CCCRRRCcrrrccc
........CCCCCRCCccrccccc
........CCCGCCCCccccGccc
.........CCCCCCCccccccc
...........GCCCCccccG
...........RRRRRrrrrr
...........OOOOOooooo
..........CCCCCYcccccc
..........CCcCCOOccccc
............KKK..kkk
............GGG..GGG
...........KKKK..kkkk"""),
        (9, """
.....CCCCc
...CCCCCCCcc
..CCCCcCCCCcc
..CCCCCCCcCcc
...CCcCCCCCc
....CCCCCCcc
....CcCCcCcc
....GGGGGGGG
....BBaaaaaa
....BBaaaaEa
....BaaaaaEa
....aaaaaaaaa
.....aaaBBBBB
......aaaaaa
.....RRRRRRr"""), (24, """
.....RRRRRRr
....CCRRRRrc
...CCCCCRRrcc
...CCCCCCCCcc
...CCCCCCGCcc
....CCCCCCCcc
....CCCCCCGcc
....RRRRRRRRRr
....OOOOOOOOoo
....CCCCCCCCcc
...CCCCcCCCCcc
...CCCCcCCCCcc
...cccccccccccc""")),
    # Jewelwright
    "crafting": Mastery({"0": "#b74057", "1": "#66a7b7", "A": "#ff5a7a", "D": "#8fe8ff", "E": "#1c130d", "G": "#e0b040",
                         "g": "#94702a", "H": "#3a2a22", "h": "#3a2a22", "K": "#6b452a", "k": "#472c1a", "P": "#7a4a8a",
                         "p": "#54325f", "q": "#c0344f", "S": "#b9c2cf", "T": "#3fa090", "t": "#2a6e63", "V": "#0c090e",
                         "Y": "#fff0a0"},
        "#7a4a8a", "#e0b040", "p", False, "tool",
        (1, """
...............GG
...............Aq
.............HHHHHH
............DHHHHHHA
...........HHHHHHHHHH
...........GGGGGGGGGG
...........HGSDSaaaGH
...........aGDVDaaEaa
...........aaSDSaaEaa
...........aaaaaaaaaa
...........baaaaaaaab
............HHaaaaHH
.............HHHHHH
..........GGTTTGGtttGG
.........TTGGTGGGGtGGtt
........TTTTGGGA0GGGtttt
........TPTTTTGGGGttttpt
.........TPTTTTTtttttpt
...........TKKKTtkkkt
...........TKDKA0k1kt
...........KKKKYYkkkk
...........TKGKGGkGkt
..........TTKKKKkkkktt
..........PTTTTTtttttp
..........PPPPPPpppppp
............ppp..ppp
............ppp..ppp
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (12, """
......GG
.....HHAHhh
....HHHHHHhh
....HDHHHHhh
....GGGGGGGgg
....HHaaaaaa
....HHaaaGSSS
....HHaaaGDDDS
....baaaaGSSS
....baaaaaaaa
.....HHaaHHH
......HHHHHH"""), (24, """
.....TGGGGgg
....TTTGGAgt
...TTTTTGGtt
...TPTTTTTtt
...PTTTTTTTtt
....TTKKKKKkk
....TTKDKKAkk
....KKKKKKKYYk
....TTKGKKGkk
....TTKKKKKkk
...PPTTTTTttp
...PPPPPPPpppp""")),
    # Eagle Fletcher
    "fletching": Mastery({"E": "#1c130d", "F": "#f0ead8", "f": "#bdb294", "G": "#e0b040", "K": "#6b452a", "k": "#472c1a",
                         "L": "#5f8a4a", "l": "#416034", "N": "#8f6236", "n": "#62411f", "R": "#d0653a", "r": "#974222",
                         "Y": "#fff0a0"},
        "#8f6236", "#f0ead8", "n", False, "tool",
        (2, """
...............Ff
..............FRrf
.............LLLlll
............LLLLllll
...........LLLLllllll
.......FR..LLllllllll..rf
........FRLLlnnnnnnlllrf
.........FLLaaaaaaaallf
..........LLaEaaaaEall
..........LLaEaaaaEall
..........LLaaaaaaaall
.........FLLLaaaaaalllf
........FFFLLLLLlllllfff
.......FFfFFLLLGGlllfffff
.......FfFFfFNNNnnnffffff
........FFfFNNNNnnnnffff
........FfFNNGNNnnGnnfff
........Ff.NNNGNnGnnn.ff
........F..NNNNGGnnnn..f
...........KKKKYYkkkk
...........LLLLLlllll
...........LLlLLlllll
...........FFFFFfffff
...........f.f.ff.f.f
............nnn..nnn
............nnn..nnn
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (11, """
.....LL
....LLLLl
...LLLLLLll
...LLLLLLLll
.F.LLLLLLLlll
FFRLLLLLlnnnn
.FFRLLLnaaaa
..FFLLLnaaaEa
...LLLLnaaaEa
...LLLLnaaaaa
...LLLLLLaaaa
....LLLLLLll"""), (23, """
...FFLLLLLll
..FFFFFLLGll
.FFfFFFFNNNnn
.FfFFfFFNNNnn
.FFFFFfFNGNnn
.FfFFfFNNNGnn
..FfFFNNNNNnn
..FfNNNNNNNnn
....KKKKKKKYYk
....LLLLLLLll
....LLlLLLLll
...FFFFFFFFfff
...F.fF.Ff.f.f""")),
    # Runelord Scribe
    "inscription": Mastery({"0": "#35478d", "1": "#669bb7", "B": "#4a63c4", "c": "#31448c", "E": "#1c130d", "G": "#e0b040",
                         "K": "#6b452a", "k": "#472c1a", "P": "#f0e6cc", "p": "#c8b88e", "W": "#f4efe2", "w": "#c9c0aa",
                         "Y": "#fff0a0", "Z": "#8fd8ff"},
        "#e0b48e", "#8fd8ff", "K", True, "tool",
        (2, """
..............BB00
............BBBZZ000
...........BBBBZZ0000
...........BBGGGGGG00
..........BBGbbbbbbG00
..........BBaaaaaaaa00
..........BBaEaaaaEa00
..........BBaEaaaaEa00
..........BBWaaaaaaw00
..........BBWWWWwwww00
..........BBWWWWwwww00
.........BBBBWWWwww0000
........PPBBBBWWww0000pp
........PZPBBPPWwpp00p1p
........PPZPBPZPp1p0p1pp
........PZPBBPPZ1pp00p1p
.........PPBBPZPp1p00pp
...........KKKKYYkkkk
...........BBPPZ1pp00
..........BBBPZPp1p000
..........BZBPPZ1pp010
..........BBBPZPp1p000
.........BBZBPPPppp0100
.........BBBBPPPppp0000
.........GGGGGGGGGGGGGG
...........kkk....kkk"""),
        (12, """
......BBBBB
....BBBBBBBc
...BBBBBBBBZZ
...BBBBBBBBZZ
...BBBBBBBGGG
...BBBBBBGbbb
...BBBBBGaaaa
...BBBBBGaaEa
...BBBBBGaaEa
...BBBBBGaaaaa
...BBBBBWWWWWW
....BBBBWWWWW"""), (24, """
...PBBBBWWWWc
..PPPBBBWWWWcc
..PZPBBBPWWwcc
..PPZPBBPZPpc
..PZPPBBPPZpc
..PPZPBBPZPpc
...PPPBBPPZpc
....BBBBPZPpc
....KKKKKKKYYk
....BBBBBPPZpc
...BBZBBBPZPpc
...BBBBBBPPZpcc
...BZBBZBPZPpcc
...BBBBBBPPZpcc
..BBBZBBBPZPpccc
..BBBBBBBPPZpccc
..BZBBBZBPZPpccc
..BBBBBBBPPZpccc
..BBBBBBBPPPpccc
..GGGGGGGGGGGGGG""")),
    # Master Apothecary
    "herblore": Mastery({"0": "#4c3522", "1": "#8a4ca1", "2": "#70ac4c", "B": "#6a4a30", "C": "#e6dcc0", "c": "#b8ac88",
                         "E": "#1c130d", "G": "#e0b040", "g": "#94702a", "H": "#4e8a4a", "h": "#355f33", "K": "#6b452a",
                         "k": "#472c1a", "P": "#c06ae0", "R": "#3f6b58", "r": "#2b4b3e", "W": "#f4efe2", "Y": "#fff0a0",
                         "Z": "#9cf06a"},
        "#6a4a30", "#9cf06a", "K", True, "tool",
        (1, """
..................hh
.................hhhh
..............HHhh
............ZHHHhhh
...........ZPZHHhhhh
...........HZHHHhhhhh
...........GGGGGGGGGG
.......HHHHHHHHHhhhhhhhhh
........hhhhhhhhhhhhhhhh
...........Baaaaaaaa0
...........BaEaaaaEa0
...........BaEaaaaEa0
...........Baaaaaaaa0
...........BBaaaaaa00
...........BBBbbbb000
..........RRCCCCccccrr
.........RRRRCCCcccrrrr
.........RRRRCCCcccrrrr
.........RKRRCCHhccrrkr
.........RRKRCHCchcrkrr
.........RRRKCCCccckrrr
..........KWKWKYYkWkWk
..........PKZKCCccZ2P1
..........RRRRCCccrrrr
.........RRRRRCCccrrrrr
.........RRRRRCCccrrrrr
.........GGGGGGGGGGGGGG
...........kkk....kkk"""),
        (9, """
...HHH
..H.HHHH
.....HHHHh
.....HHHHhh
....HHHHHhh
....GGZGGGGgg
....GZPZGGGgg
.HHHHZHHHHhhhhh
..hhhhhhhhhhhhh
....BBBaaaaa
....BBBaaaEa
....BBBaaaEa
....BBBaaaaaa
....BBBBaaaaa
....BBBBBbb"""), (24, """
....RRRRCCCrr
...RRRRRCCCrr
..RRRRRRCCCrr
..RRKRRRCHCrr
..RRRKRRCCHrr
..RRRRKRCHCrr
...RRRRKCCCrr
....KKKKKKKKYYk
....WRWRRWCCrr
....PRZRRPCCrr
....RRRRRCCCrr
...RRRRRRCCCrrr
...RRRRRRCCCrrr
...RRRRRRCCCrrr
..RRRRRRRCCCrrr
..RRRRRRRCCCrrrr
..RRRRRRRCCCrrrr
..RRRRRRRCCCrrrr
..RRRRRRRCCCrrrr
..GGGGGGGGGGGGGG""")),
    # High Hierophant
    "devotion": Mastery({"C": "#f4ecd8", "c": "#c8bc9c", "E": "#1c130d", "F": "#ffb347", "f": "#f0742a", "G": "#e0b040",
                         "g": "#94702a", "K": "#6b452a", "k": "#472c1a", "R": "#b03a52", "r": "#7a2538", "Y": "#fff0a0"},
        "#f4ecd8", "#e0b040", "K", True, "tool",
        (0, """
...............Ff
.............CCCccc
............CCCGGccc
...........CCGGGGGGcc
...........CCCCGGcccc
...........CCCCGGcccc
...........CCCCCccccc
...........GRGGRRGGRG
...........Raaaaaaaar
...........RaEaaaaEar
...........RaEaaaaEar
...........Raaaaaaaar
...........RRaaaaaarr
..........RRRRbbbbrrrr
.........RRRGGRRrrGGrrr
........RRRRRGGRrGGrrrrr
........RRRCRRGGGGrrcrrr
.........RRCCRRGGrrccrr
...........CCCGGGGccc
...........CCCGGGGccc
...........CCCCGGcccc
...........GGGGYYGGGG
...........CCRCGGcrcc
..........CCCRCGGcrccc
..........CCCCRGGrcccc
.........CCCCCCGGcccccc
.........CCCCCCGGcccccc
.........GGGGGGGGGGGGGG
...........kkk....kkk"""),
        (10, """
.......F
......CCCc
.....CCCCGcc
....CCCCGGGcc
....CCCCCGccc
....CCCCCGccc
....CCCCCCccc
....GGGGGGGgg
....RRRaaaaa
....RRRaaaEa
....RRRaaaEa
....RRRaaaaaa
....RRRRaaaaa
....RRRRRbb"""), (24, """
...RRRRRGGrr
..RRRRRRRGrr
..RRRRRRGGrrr
..RRRRRRRGCcc
..RRRRRRCGGcc
...RRRRCCCGcc
....CCCCCCGcc
....GGGGGGGYYg
....CCCCCCRGRc
....CCCCCCRGRc
...CCCCCCCRGRcc
...CCCCCCCCGCcc
...CCCCCCCCGCcc
..CCCCCCCCCGCccc
..CCCCCCCCCGCccc
..CCCCCCCCCGCccc
..CCCCCCCCCGCccc
..CCCCCCCCCGCccc
..CCCCCCCCCGCccc
..GGGGGGGGGGGGGG""")),
    # Royal Architect
    "construction": Mastery({"0": "#402918", "1": "#2d5384", "B": "#3f74b8", "C": "#efe6d0", "c": "#2b5388", "d": "#c0b498",
                         "E": "#1c130d", "G": "#e0b040", "H": "#f0b429", "h": "#b8821a", "K": "#6b452a", "k": "#472c1a",
                         "L": "#9a6236", "l": "#6a4122", "N": "#5a3a22", "R": "#c4392f", "Y": "#fff0a0"},
        "#9a6236", "#e0b040", "c", False, "tool",
        (3, """
.............HYHhhh
...........HHHYHhhhhh
..........HHHHYHhhhhhh
..........HHHHHHhhhhhh
..........HHHHHHhhhhhR
.........YHHHHHHhhhhRRY
...........Naaaaaaaa0
...........NaEaaaaEa0
...........NaEaaaaEa0
...........aaaaaaaaaa
...........aNNNN0000a
............aaaaaaaa
..........CCCCbbbbcccc
.........CCCLCCCccclccc
.........CCCLCCCccclccc
.........CC.LLLLllll.cc
...........CLBBB11Clc
...........CLBCB1CBlc
...........CLBCC11Clc
..........KKKKKYYkkkkk
..........KLLLLLlllllk
...........LLlLLlllll
...........LLLLLlllll
...........BLLLB1lll1
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (12, """
......HHhhh
....HHYHHhhh
....HHYHHHhhh
...HHHYHHHhhh
...HHHHHHHHhhh
...HHHHHHHHHHYYY
....NNNaaaaa
....NRRRaaaEa
....NNaaaaaEa
....aaaaaaaaaa
....aaaaaNNNNN
.....aaaaaaa"""), (24, """
.....CCCCCdd
....CCCCLCdd
...CCCCCLCdd
...CCdCLLLLll
...CdCCLLLLll
...CCCLBBCBcl
....CLLBCBBcl
....KKKKKKKYYk
....BLLLLLLll
....BLLlLLLll
...BBLLLLLLlll
...BBBLLLLLlll""")),
    # Astral Archmage
    "arcana": Mastery({"D": "#3a2a72", "d": "#281c52", "G": "#e0b040", "g": "#94702a", "P": "#7a4fc0", "p": "#553690",
                         "V": "#0c090e", "W": "#f4efe2", "w": "#c9c0aa", "Y": "#fff0a0", "Z": "#c8b0ff", "z": "#9a7ae8"},
        "#7a4fc0", "#c8b0ff", "D", True, "tool",
        (1, """
...............ZZ
..............ZZzz
............DDZZzzdd
...........DDDDDddddd
..........DDDDZDdzdddd
..........DDDVVVVVVddd
.........DDDVVVVVVVVddd
.........DDDVVVVVVVVddd
.........DDDVZZVVzzVddd
.........DDDVZWVVwzVddd
.........DDDVVVVVVVVddd
..........DDDVVVVVVddd
........PPDDDDVVVVddddpp
.......PPPPDDDDDdddddpppp
.......PPZPPDDDGGdddppzpp
........PPPDDDGZzGdddppp
.........PDDDDDGGdddddp
..........DZDDDDddddzd
...........GGGGYYGGGG
...........DDDPPppddd
..........DDZDPZzpdzdd
..........DDDDPPppdddd
.........DZDDDPPppdddzd
.........DDDZDPZzpdzddd
.........DDDDDPPppddddd
........DDDZDDPPppddzddd
........ZZZZZZZZzzzzzzzz"""),
        (11, """
......ZZ
.....DZZDd
....DDDDDDDd
...DDDDDDDDdd
...DDZDDDVVVV
..DDDDDDVVVVV
..DDDDDDVVVVVV
..DDDDDDVVZVZV
..DDDDDDVVZVZV
..DDDDZDVVVVVV
..DDDDDDDVVVV
...DDDDDDDVV"""), (23, """
...PPDDDDDDd
..PPPPDDDDDdd
.PPPZPPDDDDdd
.PPPPPPPDDGdd
..PPZPPDDGZGd
..PPPPPDDDGdd
...PPPDDDDDdd
....DZDDDZDdd
....GGGGGGGGYg
....DDDDDDPPpd
...DDZDDDDPZpd
...DDDDDDDPPpdd
...DDDDZDDPPpdd
..DDDDDDDDPZpdd
..DZDDDDDDPPpddd
..DDDDZDDDPPpddd
..DDDDDDDDPZpddd
..DDZDDDDDPPpddd
.DDDDDDDZDPPpddd
.DDDDDDDDDPPpddd
.ZZZZZZZZZZZZzzz""")),
    # Warlord
    "melee": Mastery({"0": "#b7392e", "D": "#4a505c", "d": "#343944", "G": "#e0b040", "K": "#6b452a", "k": "#472c1a",
                         "P": "#c0c8d4", "p": "#828c9c", "R": "#b8322a", "r": "#7c1f1b", "V": "#0c090e", "W": "#f4efe2",
                         "w": "#c9c0aa", "X": "#ff5040", "Y": "#fff0a0"},
        "#8f98a8", "#e0b040", "P", False, "sword",
        (1, """
...............Rr
........W....RRRrrr....w
........W...PPRRrrpp...w
.........W.PPPPRrpppp.w
.........wWPPPPGGppppww
...........PPPPGGpppp
..........GGGGGGGGGGGG
...........PVVVGGVVVp
...........PVXVGGV0Vp
...........PPVVGGVVpp
...........PPPVGGVppp
...........PPPPVVpppp
.........GPPDDDDddddppG
........GPPPPDPPppdppppG
.......RPPDPPPPGGppppdppr
.......RGPPPPPGGGGpppppGr
.......RRGGPPPGYYGpppGGrr
.......RR.DPPPPGGppppd.rr
.......RR.DDPPPPppppdd.rr
.......RR.KKKKKYYkkkkk.rr
.......RR.PPRRRRrrrrpp.rr
.......RR.PPRRGRrGrrpp.rr
.......R..PP.RRRrrr.pp..r
............PPP..ppp
............GGG..GGG
............PPP..ppp
............DDD..ddd
...........PPPP..pppp"""),
        (11, """
...RRRRR
.RRRRRRRRr
RRRrPPPPPpp
RR.WPPPPPppW
R.WWPPPPPppWW
..WwwPPPPppw
....GGGGGGGGGG
....PPPPPPVVVG
....PPPPPVVXVG
....PPPPPVVVVG
....PPPPPPpVVG
....PPPPPPppp
.....PPPPppp"""), (24, """
...GPPPDDDdd
..GPPPPPGPpp
..PPDPPPPGPpp
..PPPPPPGYGpp
..RPPPPPPGPpp
.RRGPPPPPPPpp
.RRRPPPDPPPpp
.RRRKKKKKKKYYk
.RRRPPRRRRRpp
.RRRPRRGRRrpp
.RRRPPRRRRrpp
.RRR..RRRrr
.RR
.RR""")),
    # Dragonscale Hunter
    "ranged": Mastery({"D": "#3f8f5a", "d": "#2a633d", "E": "#1c130d", "G": "#e0b040", "H": "#2f5a40", "h": "#20402d",
                         "K": "#6b452a", "k": "#472c1a", "L": "#7a5232", "l": "#523520", "R": "#c4392f", "V": "#0c090e",
                         "W": "#f4efe2", "Y": "#fff0a0"},
        "#7a5232", "#3f8f5a", "l", False, "bow",
        (1, """
...............DD
..............HDdh
.............HDDhdh
............HHHHhhhh
...........HHHHhhhhhh
..........HHHhhhhhhhhh
..........HHhVVVVVVhhhWWR
..........HHaaaaaaaahhRRW
..........HHaEaaaaEahh.Ll
..........HHaEaaaaEahhLLl
..........HHLLLLllllhh
..........HHLLLLllllhh
...........HHLLLlllhh
.........DDHHHLHhlhhhdd
........DdDdHHHHhhhhdddd
........DDDDDHHGGhhddddd
........HDdDLDdDdddldddh
........HH.LDDDDddddl.hh
........HH.LdDdDddddl.hh
........HH.LDDDDddddl.hh
........HH.KKKKYYkkkk.hh
........HH.DdDdDddddd.hh
........HH.LDDDLldddl.hh
........HH.LL.LLll.ll.hh
............lll..lll
............lll..lll
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (11, """
....DDHH
...DDHHHHh
..DDHHHHHHhh
...DHHHHHHhh
..DDHHHHhhhhh
...HHHHhVVVVV
...HHHHhaaaa
...HHHHhaaaEa
...HHHHhaaaEa
...HHHHLLLLLLL
...HHHHLLLLLL
....HHHHLLLL"""), (21, """
W.W
RWR
.R.HHHHHLLLhh
.LLDDHHHHHGhh
.LLdDdDHHHHhh
.LLDdDdDdDDdd
.LLdDdDDDdDdd
.LLHDDDdDDDdd
..LHHLDDDdDdd
..LHHLDdDDDdd
..HHKKKKKKKYYk
..HHDdDdDdDdd
..HHDDDDDDDdd
..HHLLdDDdLll
..HH.L.LL.l.l
..HH""")),
    # Stormcaller
    "magic": Mastery({"0": "#5bacb7", "1": "#294084", "B": "#3a5ab8", "c": "#263d80", "E": "#1c130d", "G": "#e0b040",
                         "K": "#6b452a", "k": "#472c1a", "N": "#1f2a50", "n": "#161e3a", "T": "#e4ecf8", "t": "#a8b8d0",
                         "Y": "#fff0a0", "Z": "#7ff0ff"},
        "#e0b48e", "#7ff0ff", "K", True, "staff",
        (0, """
................BBBZZ
...............BBcc.Z
..............BBZcc
.............BBZZZc
............BBBBZccc
............BBBZBccc
...........NNNNZ0nnnn
........BBBBBBBB11111111
..........cccccccccccc
...........TaEaaaaEat
...........TaEaaaaEat
...........TTbbTtbbtt
...........TTTTTttttt
............TTTTtttt
.........BBBTTTTtttt111
........BBBBBTTTttt11111
........BZBNNBTTtt1nn101
.........BBNNNBTt1nnn11
...........NNNNZ0nnnn
...........GGGGYYGGGG
...........NNNZZ00nnn
..........BNNNNZ0nnnn1
..........BBNNZZ00nn11
.........BBZNNNZ0nnn011
.........BBBNNNNnnnn111
.........BZBBNNNnnn1101
.........ZZZZZZZ0000000
...........kkk....kkk"""),
        (3, """
...ZBB
....BBBB
.....BBBc
.....BBBBc
....BBZBBc
....BBBZBcc
....BBZZZBcc
....BBBZBBcc
....BBZBBBBcc
....BBBBBBBcc
....NNNNNNNZZN
.BBBBBBBBBcccccc
...ccccccccccccc
....TTTabaaa
....TTTaaaEa
....TTaaaaEa
....TTaaaaaaa
.....TTTTTTTT
......TTTTTTT
......TTTTTTT
.......TTTTT"""), (23, """
.....BBBBBTTT
....BBBBBBTTTT
..BBBBBBBBTTcc
..BZBBBBBNTTnc
...BBZBBBNNTn
....BBBBNNNNnn
....NNNNNNZNnn
....NNNNNZZnnn
....GGGGGGGGYG
....NNNNNNZnnn
...BNNNNNZZnnn
...BBNNNZZNnnn
...BBNNNNZNnnc
...BZBNNNNZnnc
..BBBNNNNNNnnnc
..BBBBNNNNNnnnc
..BZBBBNNNNnnnc
..BBBBBNNNNnnnc
..BBBZBBNNNnnnc
..ZZZZZZZZZZZZZ""")),
    # Phoenix Heart
    "hitpoints": Mastery({"E": "#1c130d", "F": "#ff9a3a", "f": "#d9602a", "G": "#e0b040", "g": "#94702a", "H": "#ffd9a0",
                         "h": "#f6a860", "K": "#6b452a", "k": "#472c1a", "P": "#f6c65a", "p": "#c8902e", "R": "#c8323a",
                         "r": "#8a1f28", "Y": "#fff0a0"},
        "#c8323a", "#f6c65a", "r", False, "none",
        (0, """
...............Y
...............FY
............F.FYYf.f
............FfFYFfff
............FFFFffff
...........FFFFFfffff
...........GGGGGGGGGG
..P........Faaaaaaaaf........p
..FP.......FaEaaaaEaf.......pf
..FFP......FaEaaaaEaf......pff
..RFFP.....Faaaaaaaaf.....pffr
...FFFP.....aaaaaaaa.....pfff
...RFFFP.....bbbbbb.....pfffr
....RFFFPPPRRRRRrrrrrpppfffr
.....FFFFFPPRRRRrrrrppfffff
.....RFFFPFRHHRHhrhhrfpfffr
........RFRRHHHHhhhhrrfr
.........RRRHHHHhhhhrrr
...........RRHHHhhhrr
...........RRRHHhhrrr
...........GGGGYYGGGG
...........RRRRRrrrrr
...........RFRRFfrrfr
..........RFFRFFffrffr
..........FF.FFPpff.ff
............rrr..rrr
............rrr..rrr
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (12, """
......Y
....F.YYF
....FFYYYf
...FFFYYFFf
....FFFFFFFf
....GGGGGGGgg
....FFFaaaaa
....FFaaaaEa
....FFaaaaEa
....FFaaaaaaa
.....aaaaaaa
......bbb"""), (17, """
P
PP
PFP
RFFP
RFFFP
.FFFFP
.RFFFFP
..RFFFFRRRrr
...RFFFFPRRPr
...RRFFFFPPPrr
....RFFRRHHHrr
....RPRRHHHHhr
....RRRRHHHHhr
....RRRRRHHhrr
....GGGGGGGYYg
....RRRRRRRrr
....RFRRFRRfr
...RFFRFFRFFfr
...FF.FFF.FF.f""")),
    # Living Legend
    # Dread Hunter
    "slayer": Mastery({"D": "#4a3f4c", "d": "#332a36", "G": "#e0b040", "g": "#94702a", "K": "#5e3a26", "k": "#40261a",
                         "N": "#e8dfc6", "n": "#b9ab88", "R": "#a8282a", "r": "#6e181c", "V": "#0c090e", "X": "#ff5040",
                         "Y": "#fff0a0"},
        "#5a4c5c", "#e8dfc6", "D", False, "sword",
        (0, """
......N..................n
.....NN..................nn
.....NN..................nn
.....NNN....DDDDdddd....nnn
......NNN..DDDDDddddd..nnn
.......NNNDDDNNNnnndddnnn
........NNDDNNNNnnnnddnn
..........DDNNNNnnnndd
..........DNVVVNnVVVnd
..........DNVXVNnVXVnd
..........DNVVNNnnVVnd
..........DDNNNVVnnndd
...........DNNNNnnnnd
..........RRNVNVnVnVrr
.........RRRRNVNVnVrrrr
.......NNRRRRRRRrrrrrrrnn
......NNNNGRRRRRrrrrrgnnnn
......NDDDDGGRRRrrrggdddnn
......RDDDDDDGYYGGdddddddr
......RRD.DNDDDDddddnd.drr
......RR..DDNDDDdddndd..rr
......RR..DDDNDDddnddd..rr
......RR..KKKKKYYkkkkk..rr
......RR..DDDRRDdrrddd..rr
......RR..DDRRRDdrrrdd..rr
......R...DDRR.D.d.rrd...r
............DDD..ddd
............NNN..nnn
............DDD..ddd
...........KKKK..kkkk"""),
        (8, """
N
NN
.NN...DDDDd
..NN.DDDDDDd
..NNNDDDDNNNn
...NNNDDNNNNNn
...DNDDDNNNNNN
...DDDDDNNNVVVN
...DDDDDNNNVXVN
...DDDDDNNNVVVN
...RDDDDDNNNNNV
..RRRDDDDNNNNNN
.RRRRRDDDDVNVNV
.RRRRRRRRRNVNV.
RRR.RRRRRRRr"""), (24, """
..NNNRRRRRRrr
..NNNNGRRRrdd
.RNNDDDGRRGdd
.RRDDDDDGYGdd
.RRDDNDDDDDdd
.RRRDDNDDDDdd
.RRRDDDNDDDdd
.RRRKKKKKKKYYk
.RRRDDRRRDDdd
.RRRDRRRRDDdd
.RRRDRRRRRDdd
.RRR.RRR.R
.RR..RR
.R""")),
    "questing": Mastery({"0": "#4495b7", "A": "#5fd0ff", "C": "#6a3fa0", "c": "#482a70", "E": "#1c130d", "G": "#e0b040",
                         "g": "#94702a", "H": "#8a5a30", "h": "#5e3c1e", "K": "#6b452a", "k": "#472c1a", "R": "#c4392f",
                         "r": "#84231f", "T": "#e8e2d0", "t": "#b8ae94", "Y": "#fff0a0"},
        "#8a5a30", "#e0b040", "h", False, "tool",
        (3, """
...............YY
...........G.G.GG.G.G
...........GGGGGGGGGG
...........GAGGRrGG0G
...........HHHHHhhhhh
...........HaEaaaaEah
...........HaEaaaaEah
...........Haaaaaaaah
............aaaaaaaa
.............bbbbbb
.........CCCGGGGGGGGccc
........CCCCCGGA0GGccccc
........CCCTTCGGGGcttccc
........CCTTTTTTttttttcc
........CC.TTGTTttGtt.cc
........CC.TGGGYYGGGt.cc
........CC.TTGTTttGtt.cc
........CC.KKKKYYkkkk.cc
........CC.TTTTTttttt.cc
........CC.TTCTTttctt.cc
........CC.TCCCCcccct.cc
........CC.GGGGGGGGGG.cc
............hhh..hhh
............hhh..hhh
............GGG..GGG
............KKK..kkk
...........KKKK..kkkk"""),
        (14, """
....G..G..G
....GG.GG.GG
....GGGGGGGGg
....GAGGRGGAg
....HHHHaaaa
....HHHaaaEa
....HHHaaaEa
....HHHaaaaaa
....HHaaaaaaa
......bbbb"""), (24, """
...CCCGGGGgg
..CCCCCGGAgg
..CCCCTTTGGtt
..CCCCTTTTTtt
..CCCCTTGTTtt
..CCCCTGYGTtt
..CCCCTTGTTtt
..CCCKKKKKKYYk
..CCCCTTTTTtt
..CCCCTTCTTtt
..CCCCTCCCCcc
..CCCCGGGGGgg
..CCCC
..CCC""")),
}

# The tools they hold in the portrait, in a golden finish: rows, the grip's pixel in them, the grip's pixel in the portrait.
TOOL_COLOURS = {
    "W": hexc("#94623a"), "w": hexc("#643f22"), "S": hexc("#b9c2cf"), "s": hexc("#7d8794"), "L": hexc("#f2f6fb"), "G": hexc("#e0b040"), "g": hexc("#94702a"),
    "Y": hexc("#fff0a0"), "K": hexc("#472c1a"), "R": hexc("#c4392f"), "r": hexc("#84231f"), "F": hexc("#ff9a2e"), "f": hexc("#e0571e"), "A": hexc("#58e0e8"),
    "a": hexc("#2f98a8"), "P": hexc("#c06ae0"), "p": hexc("#8a44a8"), "t": hexc("#efe6d0"), "T": hexc("#c4b89c"), "V": hexc("#4a3aa0"), "v": hexc("#8f7af0"),
    "H": hexc("#e8dcff"), "Q": hexc("#7ab048"), "q": hexc("#4f7a30"), "i": hexc("#3c414c"), "I": hexc("#5b616e"), "O": hexc("#e58ab4"), "B": hexc("#3f74b8"),
}
TOOLS = {
    "woodcutting": ("""
...GG....
...Ww.YG.
..GWwGYYY
.GGWwGGYY
.GGGGQGGY
.GGWwGGYY
..GWwGYYY
...Ww.YG.
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...GG....""".split(), (4, 15), (26, 21)),
    "mining": ("""
...GYG...
.GGWwYYG.
GG.Ww.GYG
G..Ww..GG
...Ww...G
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...GG....""".split(), (4, 14), (26, 21)),
    "fishing": ("""
...GGG...
...W..t..
...W..t..
...W..t..
...W..t..
...Ww.t..
...Ww.R..
...Ww.G..
...WwGG..
...Ww....
...Ww....
...Ww....
...Ww....
...GYG...
...KK....
...KK....
...KK....
...KK....
...GG....""".split(), (4, 15), (26, 21)),
    "foraging": ("""
..GGG..
.G...G.
GOQ.OQG
OYOQOYO
QOQOQOQ
GGGGGGG
WwWwWwW
wWwWwWw
.wWwWw.""".split(), (3, 0), (26, 22)),
    "thieving": ("""
..GGG..
.GY.YG.
.G...G.
.GY.YG.
..GGG..
...G...
...G...
...G...
...G...
...GGG.
...G...
...GG..
...G...""".split(), (3, 6), (26, 20)),
    "farming": ("""
G..G..G
Y..Y..Y
G..G..G
G..G..G
GGGGGGG
...G...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...G...""".split(), (3, 15), (26, 21)),
    "husbandry": ("""
..GGGG...
.GY..GG..
.G....G..
......GG.
......G..
.....GG..
....GG...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....Ww...
....GG...""".split(), (4, 14), (26, 20)),
    "divination": ("""
.....Y...
....YAY..
.G.YAHAY.
.G..YAY.G
.GG..Y.GG
..GGGGGG.
....GG...
....YG...
....Ww...
....YG...
....Ww...
....Ww...
....Ww...
....GG...
....Y....""".split(), (4, 10), (26, 21)),
    "hunter": ("""
....GGGG.
...GYVVYG
...GYYYYG
....GGGG.
....tTT..
...tTT...
..tTT....
..GGg....
..tT.....
...tT....
....GG...
.....G...""".split(), (3, 7), (26, 21)),
    "sailing": ("""
..YG.
.GGGg
.WWWw
.WWWw
.GGGg
..Ww.
..Ww.
..GG.
..WW.
..WW.
..GG.""".split(), (3, 8), (26, 21)),
    "cartography": ("""
.ttttttt
tttRtttT
ttRttqtT
tRttqqtT
tttttttT
TTTTTTT.""".split(), (4, 4), (26, 22)),
    "smithing": ("""
.IIIIII..
IIIFFIIG.
IIFYYFIG.
IIIFFIIG.
.iiiiii..
...Ww....
...Ww....
...Ww....
...Ww....
...Ww....
...KK....
...KK....
...GG....""".split(), (4, 10), (26, 21)),
    "cooking": ("""
..GGG..
.GYFFG.
.GFFFG.
..GGG..
...G...
...G...
...G...
...G...
...G...
...W...
...W...
...G...""".split(), (3, 9), (26, 21)),
    "crafting": ("""
...Y...
..AAA..
.AAYAa.
AAYAAaa
.AAAaa.
..Aaa..
...a...
.......
.......""".split(), (3, 8), (26, 21)),
    "fletching": ("""
...L...
..LSs..
..LSs..
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
...W...
..tRt..
.ttRtt.
.ttRtt.
.tt.tt.""".split(), (3, 13), (26, 21)),
    "inscription": ("""
.....tt
....ttt
...tttT
..tBtTT
..ttBT.
..tBT..
..GT...
..G....
..G....
.G.....""".split(), (2, 7), (26, 21)),
    "herblore": ("""
..WW..
..tt..
..tt..
.tPPt.
tPYPPt
tPPPpt
tPppPt
.tttt.""".split(), (3, 7), (26, 21)),
    "devotion": ("""
..GYG..
.GFYFG.
.GFFFG.
..GGG..
...G...
..GYG..
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...
...G...""".split(), (3, 14), (26, 20)),
    "construction": ("""
.GWWWWWG.
.GWWWWwG.
.GWWWWwG.
.GwwwwwG.
....WW...
....WW...
....WW...
....WW...
....KK...
....KK...
....GG...""".split(), (4, 8), (26, 21)),
    "arcana": ("""
...Y...
..vvv..
.vHHvV.
YvHvvVY
.vvvVV.
..VVV..
...Y...
.......
.......""".split(), (3, 8), (26, 21)),
    "questing": ("""
....Y....
....GRRRR
....GRYRR
....GYYYR
....GRYRR
....GRRRR
....GRR..
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....W....
....G....""".split(), (4, 14), (25, 20)),
}


def of(outfit):
    """The mastery outfit of this wardrobe id, or None for the others."""
    return OUTFITS.get(outfit[len(PREFIX):]) if outfit.startswith(PREFIX) else None


def put_tool(c, skill, at=None):
    """The skill's tool with its grip on pixel at (default: where the portrait holds it)."""
    rows, grip, held = TOOLS[skill]
    at = at or held
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            q = (at[0] + x - grip[0], at[1] + y - grip[1])
            if ch != "." and 0 <= q[0] < c.n and 0 <= q[1] < c.n:
                c.img.putpixel(q, TOOL_COLOURS[ch])


def icon(skill):
    """The tool alone, in the middle of the sprite (the Weapon picker)."""
    rows, grip, _ = TOOLS[skill]

    def draw(c):
        put_tool(c, skill, ((c.n - len(rows[0])) // 2 + grip[0], (c.n - len(rows)) // 2 + grip[1]))
    return draw


ICONS = {"look_tool_" + s: icon(s) for s in TOOLS}
