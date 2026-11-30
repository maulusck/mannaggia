# python3 test_mannaggia.py — tutto: live (se Dio e la rete vogliono), parser, flag,
# catene audio e privilegi, loop completo con wall/systemd/audio/shutdown, errori.
import contextlib
import http.client
import io
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import mannaggia as m

m.CACHE = Path(tempfile.mkdtemp()) / "santi.txt"  # mai toccare la cache vera

M = m.Mannaggiatore
santo = M.santo  # quello vero, prima dei finti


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
    live = M(m.CACHE)
    assert (
        live.santo() != m.FALLBACK and live.santo() and live.online
    ), "santiebeati.it ha cambiato HTML: pregate"
    assert len(live.pages) >= 1, "il numero di pagine non si ricorda"
    assert len(m.CACHE.read_text().splitlines()) > 1, "la cache non si riempie"
    mp3 = m.get(m.TTS + "Mannaggia")
    assert mp3[:3] == b"ID3" or mp3[0] == 0xFF, "Google TTS non manda mp3"

# --- run vero: i fallimenti si dicono
assert "exit 1" in quiet(m.run, [sys.executable, "-c", "exit(1)"])[1]
assert "nonesiste-davvero" in quiet(m.run, ["nonesiste-davvero"])[1]
assert quiet(m.run, [sys.executable, "-c", ""])[1] == ""

# --- cache: append senza doppioni, sopravvive al riavvio
m.CACHE.write_text("San Vecchio\n")
c = M(m.CACHE)
c.remember(["San Nuovo", "San Vecchio"])
c.remember(["San Nuovo", "Sant' Altro"])
assert sorted(m.CACHE.read_text().splitlines()) == [
    "San Nuovo",
    "San Vecchio",
    "Sant' Altro",
]

# --- parser
PAGE = """<p class="list-count">Schede totali: 1.076 · Pagina 1 di 22 · Schede visualizzate: 50</p>
<a href="/dettaglio/27150"><strong>Sant&#039; Achilleo</strong></a> <span>Martire</span>
<a href="/dettaglio/1"><strong>Beato Qerim Sadiku</strong></a> <span>Laico, martire</span>"""
assert m.pages(PAGE) == 22 and m.pages("niente") == 1
assert m.saints(PAGE) == ["Sant' Achilleo Martire", "Beato Qerim Sadiku Laico, martire"]

# --- flag
a = m.args(["--off"])
assert (a.nds, a.shutdown, a.spm, a.audio, a.wall) == (1, True, 60, False, False)
assert m.args(["--spm", "2", "--nds", "3"]).nds == 3
assert quiet(m.args, ["--spm", "0"])[2] == 2
a = m.args(["-aw", "-s3", "-n2"])  # corti e combinati, come Unix comanda
assert (a.audio, a.wall, a.spm, a.nds, a.shutdown) == (True, True, 3, 2, False)
assert m.args(["-aSn5"]).shutdown and m.args(["-o"]).nds == 1

# --- catena audio: primo installato vince, $PLAYER scavalca i PLAYERS
py = shlex.quote(sys.executable)  # path Windows con backslash e spazi
assert m.first(["nonesiste-davvero", f"{py} -V"]) == [sys.executable, "-V"]
assert m.first(["nonesiste-davvero"]) is None
os.environ["PLAYER"] = f"{py} -c 'pass'"
assert m.voices()[0] == [sys.executable, "-c", "pass"]
os.environ["PLAYER"] = "nonesiste-davvero"
assert "$PLAYER non trovato" in quiet(m.voices)[1]
assert (
    "vuole mpv" in quiet(m.prete, ["ffplay", "-"])[1]
    and "vuole mpv" in quiet(m.prete, None)[1]
)
assert m.args(["-p"]).audio
if shutil.which("mpv"):  # filtro vero dentro mpv vero; poi un filtro che non c'e'
    assert (
        m.prete(["mpv", "-"])[1] == f"--af=lavfi=[{m.PRETE}]"
    ), "mpv senza rubberband?"
    prete, m.PRETE = m.PRETE, "nonesiste"
    assert "non ha rubberband" in quiet(m.prete, ["mpv", "-"])[1]
    m.PRETE = prete

# --- pipe chiusa (`mannaggia | head -1`): niente traceback
p = subprocess.Popen(
    [
        sys.executable,
        "-c",
        "import mannaggia as m; m.Mannaggiatore.santo=lambda s: 'x'; m.main(['--spm', '1e9'])",
    ],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)
p.stdout.readline()
p.stdout.close()
assert (
    p.wait(30) == 141 and b"Traceback" not in p.stderr.read()
), "pipe chiusa: traceback"

# --- stdout non UTF-8 (Windows in pipe): niente crash sui santi polacchi
p = subprocess.run(
    [
        sys.executable,
        "-c",
        "import mannaggia as m; m.Mannaggiatore.santo=lambda s: 'San \u0141ukasz'; "
        "m.main(['--nds', '1'])",
    ],
    capture_output=True,
    env={**os.environ, "PYTHONIOENCODING": "cp1252"},
)
assert p.returncode == 0 and b"San ?ukasz" in p.stdout, p.stderr

# --- catena privilegi: root diretto, poi sudo, poi niente
which = shutil.which
os.geteuid = lambda: 0
assert m.priv(["halt"]) == ["halt"]
os.geteuid = lambda: 1000
m.shutil.which = lambda c: "/usr/bin/sudo"
assert m.priv(["halt"]) == ["sudo", "halt"]
m.shutil.which = lambda c: None
assert m.priv(["halt"]) is None
osname, m.os.name = (
    os.name,
    "nt",
)  # Windows: niente root ne' sudo, basta che il comando ci sia
assert m.priv(["msg", "*"]) is None
m.shutil.which = lambda c: "C:/Windows/System32/" + c
assert m.priv(["msg", "*"]) == ["msg", "*"]
os.name, m.shutil.which = osname, lambda c: None
assert (
    m.system("win32")[1] == ["shutdown", "/s", "/t", "0"]
    and m.system("freebsd14")[1][1] == "-p"
)
assert "root o sudo" in quiet(m.main, ["--wall"])[1]
assert quiet(m.main, ["--off"])[2] == 1
assert quiet(m.main, ["--audio"])[2] == 255  # niente player, niente espeak
assert (
    quiet(m.main, ["--om"])[2] == 255 and m.ommm() is None
)  # niente mpv, niente ffplay
m.shutil.which = lambda c: c == "ffplay"
assert m.ommm()[-1] == m.OM
m.shutil.which = which

# --- loop completo, tutto finto: 50 santi in wall, audio, shutdown
calls = []
m.run = lambda cmd, data=None: calls.append(cmd)
M.santo = lambda self: "San Test"
m.get = lambda url: b"mp3"
m.time.sleep = lambda s: None
m.voices = lambda: (["player"], None)
os.geteuid = lambda: 0
out, err, code = quiet(m.main, ["--nds", "50", "--wall", "--audio", "--shutdown"])
assert code is None and "mannaggia:" not in err and "TOTALE" in err
assert calls.count(m.system()[0]) == 49 and calls.count(["player"]) == 50
assert calls[-1] == m.system()[1] and "systemd merda" in out
calls.clear()
m.shutil.which = lambda c: c == "mpv"
popen, m.subprocess.Popen = m.subprocess.Popen, lambda cmd, **k: calls.append(
    cmd
) or popen([sys.executable, "-V"], **k)
quiet(m.main, ["--nds", "2", "--om"])  # ommm da solo: niente voce
assert calls == [m.ommm()] * 2
calls.clear()
m.voices = lambda: (["player"], None)
quiet(
    m.main, ["--nds", "1", "--om", "--audio"]
)  # insieme: prima parte l'ommm, poi la voce
assert calls == [m.ommm(), ["player"]]
m.subprocess.Popen = popen
m.shutil.which = lambda c: None

# --- stdout senza wall
calls.clear()
out, err, _ = quiet(m.main, ["--nds", "2"])
assert out.count("Mannaggia San Test") == 2 and calls == []
assert (
    out.splitlines()[1].startswith("0002 ")
    and err.startswith("✝ MANNAGGIATORE ✝")
    and "2 santi\nAmen." in err
)
for sig in (m.signal.SIGINT, m.signal.SIGTERM):  # Ctrl-C e kill: Amen, mai traceback
    M.santo = lambda self: m.signal.raise_signal(sig)
    _, err, code = quiet(m.main, [])
    assert code == 128 + sig and "0 santi\nAmen." in err, (sig, code, err)
m.signal.signal(m.signal.SIGINT, m.signal.default_int_handler)


# --- rete caduta a meta': offline per il resto del run, santi dalla cache, voce locale
def boom(url):
    raise http.client.IncompleteRead(b"")


m.get = boom
c = M(m.CACHE)
_, err, _ = quiet(santo, c)
assert "pregate" in err and not c.online
assert santo(c) in c.saved
c.saved = set()
assert santo(c) == m.FALLBACK  # cache vuota: San Kernel Panic
c, m.warn = M(m.CACHE), lambda msg: None
m.run = lambda cmd, data=None: calls.append((cmd, data))
c.say("Mannaggia", ["player"], ["espeak"])
assert calls == [(["espeak"], b"Mannaggia")] and not c.online
c.say("Mannaggia", ["player"], ["espeak"])  # offline: Google non si riprova
assert calls == [(["espeak"], b"Mannaggia")] * 2

# --- una sola tagline: pyproject e README dicono quello che dice il codice
here = Path(__file__).parent
assert f'description = "{m.TAGLINE}"' in (here / "pyproject.toml").read_text(
    encoding="utf-8"
)
assert f"**{m.TAGLINE}.**" in (here / "README.md").read_text(encoding="utf-8")

print("ok")
