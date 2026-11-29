# python3 test_mannaggia.py — offline: parser, flags, player chain, fallback
import os
import mannaggia as m

PAGE = '''<p class="list-count">Schede totali: 1.076 · Pagina 1 di 22 · Schede visualizzate: 50</p>
<a href="/dettaglio/27150"><strong>Sant&#039; Achilleo</strong></a> <span>Martire</span>
<a href="/dettaglio/1"><strong>Beato Qerim Sadiku</strong></a> <span>Laico, martire</span>'''

# parser
assert m.pages(PAGE) == 22 and m.pages("niente") == 1
assert m.saints(PAGE) == ["Sant' Achilleo Martire", "Beato Qerim Sadiku Laico, martire"]

# flags
a = m.args(["--off"])
assert (a.nds, a.shutdown, a.spm, a.audio, a.wall) == (1, True, 60, False, False)
assert m.args(["--spm", "2", "--nds", "3"]).nds == 3

# player chain: $PLAYER wins, missing binary -> None
os.environ["PLAYER"] = "sh -c 'cat'"
assert m.player() == ["sh", "-c", "cat"]
os.environ["PLAYER"] = "nonesiste-davvero"
assert m.player() is None

# rete giu' -> San Kernel Panic
def boom(url): raise OSError("offline")
m.get = boom
assert m.santo() == m.FALLBACK

print("ok")
