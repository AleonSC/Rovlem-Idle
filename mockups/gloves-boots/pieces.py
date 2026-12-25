"""The mockup's pixels: gloves and boots for tiers 1, 5 and 10 of plate, leather and robes.

LEGS: the set's legs with plain shoes, since its own feet move to the boots. BOOTS: worn over them, in the letters of
Tools/ArtGen/art/worn. HANDS: (hand, rim) letters or colours of the gloves; without gloves your hands are bare, with the body's cuff."""

SHOES = "....kkkK.kkKK\n....kkkkKkkkkK"
LEGS = {
    "copper": (37, "....TTTt.Tttt\n....TTTt.Tttt\n...1222..22233\n....333..3333\n....1223.2233\n....1223.2233\n" + SHOES),
    "titanium": (37, "....1223.2233\n....3333.3333\n...11223.12233\n....3333.3333\n....1223.2233\n....3333.3333\n" + SHOES),
    "astralite": (37, "....1223.2233\n....1223.2233\n...AAAAA.AAAAA\n...A1Z2A.A1Z2A\n....1223.2233\n....1223.2233\n" + SHOES),
    "leather": (37, "....122D.223d\n....122D.223d\n....122D.223d\n....222D.233d\n....122D.223d\n....222D.233d\n" + SHOES),
    "crocskin": (37, "....1242.2243\n....1422.2433\n....1242.2243\n....1422.2433\n....1242.2243\n....1422.2433\n" + SHOES),
    "rifthide": (37, "....1z23.2z33\n....12z3.22z3\n....1z23.2z33\n....z223.z233\n....1z23.2z33\n....12z3.22z3\n" + SHOES),
    "lotus": (37, "..PppqqPppqqPppqP\n..2PpqP2PpqP2PpqP\n.122PqP22PqP22PqP\n.PpqPPPpqPPPpqPPP\n.PpqP2PpqP2PpqP2P\n.2PqP22PqP22PqP2P\n...P....P....P..\n....kkkK.kkkKK"),
}
BOOTS = {
    # copper: a brown boot with a copper cuff and a round copper toe
    "copper": (41, "...12222.12223\n....kkkK.kkKK\n....k122.k1223\n....k22223k2223"),
    # titanium: teal cuff, banded like the rest of it, a long plated toe
    "titanium": (39, "...55556.55566\n...12223.12233\n....3333.3333\n....1223.2233\n....3333.3333\n...1222231222 23"),
    # astralite: a gold wing at each heel, a star on the shin
    "astralite": (38, "A\nAA..AAAA.AAAA\n.AA.1223.1223\n.AAA1z23.1z33\n..AA1Z23.1Z33\n....1223.1223\n...AAA223AAA223"),
    # leather: a turned-down cuff, cream lacing up the front
    "leather": (39, "...12222.12223\n...DdDdD.DdDdD\n....33D3.33D3\n....22D3.22D3\n....33D3.33D3\n....2222322223"),
    # crocskin: a cream cuff cut in teeth, white claws
    "crocskin": (39, "...DDDDD.DDDDD\n...D2D2D.D2D2D\n....1422.2433\n....1242.2243\n....1422.2433\n...2222WW2222WW"),
    # rifthide: cracked with light, black mist where the feet should be
    "rifthide": (39, "...z.zVz.z.zVz\n...VVzVV.VVzVV\n....VzVV.VzVV\n....VVzV.VVzV\n....VzVV.VzVV\n...VVVVzVVVVVz"),
    # robes: shoes, since the hem hides the rest
    "linen": (42, "....2233.2233\n....BBBB.BBBB\n....2223322233"),
    "lotus": (43, "....DllD.DllDD\n....PqppPPqppP"),
    "astral": (43, "...............\n....DWWDDDWWDD"),
}
HANDS = {
    "copper": ("2", "K"), "titanium": ("2", "5"), "astralite": ("2", "A"),
    "leather": ("G2", "D"), "crocskin": ("G2", "D"), "rifthide": ("G2", "z"),
    "linen": ("1", "B"), "lotus": ("q", "D"), "astral": ("2", "D"),
}
