# python3 test_mannaggia.py — tutto: live (se Dio e la rete vogliono), parser, flag,
# catene audio e privilegi, loop completo con wall/systemd/audio/halt, errori.
import contextlib, http.client, io, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import mannaggia as m

m.CACHE = Path(tempfile.mkdtemp()) / "santiebeati.txt"  # mai toccare la cache vera

santo = m.santo  # quello vero, prima dei finti


def quiet(f, *a):
    """Chiama f, ritorna (stdout, stderr, exit code o None)."""
    out, err, code = io.StringIO(), io.StringIO(), None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            f(*a)
        except SystemExit as e:
            code = e.code
    return out.getvalue(), err.getvalue(), code


# --- live: scraper e Google TTS veri
try:
    m.get(m.SITE)
except OSError:
    print("offline: salto i test live")
else:
    assert m.santo() != m.FALLBACK and m.online, "santiebeati.it ha cambiato HTML: pregate"
    assert len(m.CACHE.read_text().splitlines()) > 1, "la cache non si riempie"
    mp3 = m.get(m.TTS + "Mannaggia")
    assert mp3[:3] == b"ID3" or mp3[0] == 0xFF, "Google TTS non manda mp3"

# --- run vero: i fallimenti si dicono
assert "exit 1" in quiet(m.run, ["false"])[1]
assert "nonesiste-davvero" in quiet(m.run, ["nonesiste-davvero"])[1]
assert quiet(m.run, ["true"])[1] == ""

# --- cache: append senza doppioni, sopravvive al riavvio
m.CACHE.write_text("San Vecchio\n")
m.saved = None
m.remember(["San Nuovo", "San Vecchio"])
m.remember(["San Nuovo", "Sant' Altro"])
assert sorted(m.CACHE.read_text().splitlines()) == ["San Nuovo", "San Vecchio", "Sant' Altro"]

# --- parser
PAGE = '''<p class="list-count">Schede totali: 1.076 · Pagina 1 di 22 · Schede visualizzate: 50</p>
<a href="/dettaglio/27150"><strong>Sant&#039; Achilleo</strong></a> <span>Martire</span>
<a href="/dettaglio/1"><strong>Beato Qerim Sadiku</strong></a> <span>Laico, martire</span>'''
assert m.pages(PAGE) == 22 and m.pages("niente") == 1
assert m.saints(PAGE) == ["Sant' Achilleo Martire", "Beato Qerim Sadiku Laico, martire"]

# --- flag
a = m.args(["--off"])
assert (a.nds, a.shutdown, a.spm, a.audio, a.wall) == (1, True, 60, False, False)
assert m.args(["--spm", "2", "--nds", "3"]).nds == 3
assert quiet(m.args, ["--spm", "0"])[2] == 2

# --- catena audio: primo installato vince, $PLAYER scavalca i PLAYERS
assert m.first(["nonesiste-davvero", "sh -c cat"]) == ["sh", "-c", "cat"]
assert m.first(["nonesiste-davvero"]) is None
os.environ["PLAYER"] = "sh -c 'cat'"
assert m.voices()[0] == ["sh", "-c", "cat"]
os.environ["PLAYER"] = "nonesiste-davvero"
assert "$PLAYER non trovato" in quiet(m.voices)[1]

# --- pipe chiusa (`mannaggia | head -1`): niente traceback
p = subprocess.run(f"{sys.executable} -c \"import mannaggia as m; m.santo=lambda: 'x'; "
                   f"m.main(['--spm', '1e9'])\" | head -1", shell=True, capture_output=True, text=True)
assert p.stdout.count("\n") == 1 and p.stderr == "", p.stderr

# --- catena privilegi: root diretto, poi sudo, poi niente
which = shutil.which
os.geteuid = lambda: 0
assert m.priv(["halt"]) == ["halt"]
os.geteuid = lambda: 1000
m.shutil.which = lambda c: "/usr/bin/sudo"
assert m.priv(["halt"]) == ["sudo", "halt"]
m.shutil.which = lambda c: None
assert m.priv(["halt"]) is None
assert "root o sudo" in quiet(m.main, ["--wall"])[1]
assert quiet(m.main, ["--off"])[2] == 1
assert quiet(m.main, ["--audio"])[2] == 255  # niente player, niente espeak
m.shutil.which = which

# --- loop completo, tutto finto: 50 santi in wall, audio, halt
calls = []
m.run = lambda cmd, data=None: calls.append(cmd)
m.santo = lambda: "San Test"
m.get = lambda url: b"mp3"
m.time.sleep = lambda s: None
m.voices = lambda: (["player"], None)
os.geteuid = lambda: 0
out, err, code = quiet(m.main, ["--nds", "50", "--wall", "--audio", "--shutdown"])
assert code is None and err == ""
assert calls.count(["wall", "-n"]) == 49 and calls.count(["player"]) == 50
assert calls[-1] == ["halt"] and "systemd merda" in out

# --- stdout senza wall, Ctrl-C = Amen
calls.clear()
out = quiet(m.main, ["--nds", "2"])[0]
assert out.count("Mannaggia San Test") == 2 and calls == []
def ctrl_c(): raise KeyboardInterrupt
m.santo = ctrl_c
_, err, code = quiet(m.main, [])
assert code == 130 and "Amen" in err

# --- rete caduta a meta': offline per il resto del run, santi dalla cache, voce a espeak
def boom(url): raise http.client.IncompleteRead(b"")
m.get, m.online = boom, True
_, err, _ = quiet(santo)
assert "pregate" in err and not m.online
assert santo() in m.cached()
m.saved = set()
assert santo() == m.FALLBACK  # cache vuota: San Kernel Panic
m.online, m.warn = True, lambda msg: None
m.say("Mannaggia", ["player"], ["espeak"])
assert calls == [["espeak", "Mannaggia"]] and not m.online
m.say("Mannaggia", ["player"], ["espeak"])  # offline: Google non si riprova
assert calls == [["espeak", "Mannaggia"]] * 2

print("ok")
