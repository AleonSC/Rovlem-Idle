"""The training gear (ContentDb.Training.cs): a quilted padded set, an archer's drill kit and a novice's patched smock.
Rows as in plate.py."""

COLOUR = {"plate": "#d8ccb0", "leather": "#7a8a4a", "robes": "#8a7a9a"}
OWN = {
    "plate": {"i": "#9aa0a4", "h": "#5a3a22"},
    "leather": {"h": "#8a5a2e", "L": "#c8b88a", "l": "#96875e", "R": "#c2483f", "W": "#ece4c8", "w": "#b8b098"},
    "robes": {"h": "#3a2a20", "o": "#c9a46a", "p": "#b8a27a"},
}

HEAD = {
    "plate": (12, """
.......1222
.....12232233
....1223222332
...122322233223
...122322233223
...KKKKKKKKiKKK
...1232ssssisS
...1223sssEis
...2232sssEis
...3223ssssss
....33.sssss
.......SSSS"""),
    "leather": (10, """
..W
..Ww
...Ww
...Wwhhhhh
...hwhhhhhhh
...hhhhhhhhhh
..221222222233
.2.12222222233
.22.hhhssssss
2.2.hhhsssEs
.3..hhhsssEs
.....hhssssss
......hsssss
.......SSSS"""),
    "robes": (12, """
.....1122
...11222222
..112222222233
.1122222222233
.22322222222333
.2.3333333333333
.3..hhhssssss
.o..hhhsssEs
.o..hhhsssEs
.....hhssssss
......hsssss
.......SSSS"""),
}
BODY = {
    "plate": (25, """
....1223222233
...11232223223 3
..112322232232 33
..122322232232 33
..123222322322 33
..223222322322 3
...3332232232 3
....KKKKiKKKKKK
....2232223223
....2232223223
...122322232233
...122322232233
...KKKKKKKKKKKK"""),
    "leather": (25, """
....1122222233
...112222222233
...122WWWW222333
..122WRRRRW22333
..122WRWWRW22333
..122WRWWRW22333
..122WRRRRW22333
...222WWWW222333
....KKKKKKKKKYK
....1222222233
...122222222333
...122222222333
...333333333333"""),
    "robes": (25, """
....1122222233
...1122223222 3
..11222223222 33
..12222223222 33
..12222232222 33
..22222232222 3
..333333.222223
....oooooooooo
....1222222o33
....1pp2222o33
...12pp22222333
...122222222333
...333333333333"""),
}
LEGS = {
    "plate": (37, """
....1232.2323
....1232.2323
....1232.2323
...kkKKk.kkKKK
....1232.2323
....1232.2323
....3333.3333
....kkkkKkkkkK"""),
    "leather": (37, """
....2222.2333
....2222.2333
....3333.3333
....LLLl.LLll
....llll.llll
....LLLl.LLll
....llll.llll
....kkkkKkkkkK"""),
    "robes": (37, """
....1222.2233
....1222.2233
...1pp22.22333
...1pp22.22333
....1222.2233
....4444.4444
....kkkK.kkKK
....kkkkKkkkkK"""),
}
ITEMS = {"plate": ("training_helmet", "training_platebody", "training_platelegs"), "leather": ("training_coif", "training_body", "training_chaps"),
         "robes": ("training_hat", "training_robe_top", "training_robe_bottom")}
