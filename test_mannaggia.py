# python3 test_mannaggia.py — offline: parser, flag, catena audio, fallback
import os
import mannaggia as m

PAGE = '''<p class="list-count">Schede totali: 1.076 · Pagina 1 di 22 · Schede visualizzate: 50</p>
<a href="/dettaglio/27150"><strong>Sant&#039; Achilleo</strong></a> <span>Martire</span>
<a href="/dettaglio/1"><strong>Beato Qerim Sadiku</strong></a> <span>Laico, martire</span>'''

# parser
assert m.pages(PAGE) == 22 and m.pages("niente") == 1
assert m.saints(PAGE) == ["Sant' Achilleo Martire", "Beato Qerim Sadiku Laico, martire"]

# flag
a = m.args(["--off"])
assert (a.nds, a.shutdown, a.spm, a.audio, a.wall) == (1, True, 60, False, False)
assert m.args(["--spm", "2", "--nds", "3"]).nds == 3

# catena: primo installato vince, $PLAYER scavalca i PLAYERS
assert m.first(["nonesiste-davvero", "sh -c cat"]) == ["sh", "-c", "cat"]
assert m.first(["nonesiste-davvero"]) is None
os.environ["PLAYER"] = "sh -c 'cat'"
assert m.voices()[0] == ["sh", "-c", "cat"]

# rete giu': San Kernel Panic, e la voce passa a espeak
def boom(url): raise OSError("offline")
m.get, m.warn = boom, lambda msg: None
assert m.santo() == m.FALLBACK
calls = []
m.run = lambda cmd, data: calls.append(cmd)
m.say("Mannaggia", ["player"], ["espeak"])
assert calls == [["espeak", "Mannaggia"]]

print("ok")
