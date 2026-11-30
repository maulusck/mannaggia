#!/usr/bin/env python3
############################################################
# Mannaggiatore automatico per VUA depressi - Python Edition
# idea originale by Alexiobash dallo script incazzatore.sh
# ampliata, riscritta e mantenuta da Pietro "Legolas" Suffritti
# convertita in mannaggia.sh rel 0.2
# Collaborators:
# Enrico "Henryx" Bianchi, Alessandro "Aleskandro" Di Stefano,
# Davide "kk0nrad" Corrado
# patcher e contributors:
# Marco Placidi, Maurizio "Tannoiser" Lemmo, Matteo Panella
# Mattia Munari, Paolo Fabbri
# thanks to : Veteran Unix Admins group on Facebook
# released under GNU-GPLv3
############################################################
import argparse
import html
import os
import random
import re
import shlex
import shutil
import signal
import string
import subprocess
import sys
import time
from http.client import HTTPException
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

SITE = "https://www.santiebeati.it"
TTS = "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=it&q="
FALLBACK = "San Kernel Panic protettore dei programmatori disperati"
SYSTEMD = (
    "systemd merda, poettering vanaglorioso fonte di danni, "
    "ti strafulmini santa cunegonda bipalluta protrettice dei VUA"
)
PLAYERS = (
    "mpv --really-quiet --no-video -",  # leggono l'mp3 di Google da stdin
    "mplayer -really-quiet -noconsolecontrols -cache 1024 -",
    "ffplay -nodisp -autoexit -loglevel quiet -",
)
# voci offline, tutte leggono il testo da stdin: Linux/BSD, macOS, Windows (SAPI, c'e' sempre)
LOCAL = (
    "espeak-ng -v it",
    "espeak -v it",
    "say -v Alice",
    'powershell -NoProfile -Command "[Console]::InputEncoding=[Text.Encoding]::UTF8; '
    "Add-Type -AssemblyName System.Speech; "
    '(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak([Console]::In.ReadToEnd())"',
)
# voce da prete per mpv: -10% stessa velocita', scura, un po' monotona (copia robot a 24000/144 Hz), un filo d'eco
PRETE = (
    "rubberband=pitch=0.9:formant=preserved:pitchq=quality,lowpass=f=3500,asplit[a][b];"
    r"[b]afftfilt=real=hypot(re\,im):imag=0:win_size=576:overlap=0.75,volume=0.4[r];"
    "[a]volume=0.7[o];[o][r]amix=inputs=2:normalize=0,aecho=0.8:0.6:60|150:0.25|0.12"
)
# ommm da basso profondo sotto la voce: Do a 65.4 Hz con 12 armoniche (8a e 12a spinte, fischio di gola), 6 s
OM = (
    "aevalsrc='0.06*("
    + "+".join(
        f"{w}*sin(2*PI*{65.4 * n:g}*t)"
        for n, w in enumerate(
            (1, 0.8, 0.6, 0.45, 0.35, 0.25, 0.18, 0.3, 0.06, 0.05, 0.04, 0.12), 1
        )
    )
    + ")*(1+0.04*sin(2*PI*5*t))':s=24000:d=6,equalizer=f=450:t=q:w=1.5:g=6,lowpass=f=1200,"
    "afade=t=in:d=0.5,afade=t=out:st=4:d=2,aecho=0.8:0.7:60|160|320:0.35|0.22|0.12"
)
SAINT = re.compile(r"<strong>([^<]+)</strong></a>\s*<span>([^<]*)</span>")
PAGES = re.compile(r"Pagina \d+ di (\d+)")
COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ
NET = (OSError, HTTPException)  # rete giu', timeout, risposta troncata
# XDG su Linux/BSD, %LOCALAPPDATA% su Windows, ~/.cache per tutti gli altri (macOS compreso)
CACHE = (
    Path(
        os.environ.get("XDG_CACHE_HOME")
        or os.environ.get("LOCALAPPDATA")
        or Path.home() / ".cache"
    )
    / "mannaggia"
    / "santi.txt"
)
TAGLINE = "Mannaggiatore automatico per VUA depressi"  # pyproject e README la copiano, il test controlla
RULE = "─" * (
    len(TAGLINE) + 4
)  # largo quanto l'intestazione: la TAGLINE piu' le due croci


def paint(code, s):
    return f"\033[{code}m{s}\033[0m" if COLOR else s


def warn(msg):
    print(paint("31", f"mannaggia: {msg}"), file=sys.stderr)


def die(msg, code=1):
    warn(msg)
    sys.exit(code)


def get(url):
    # il default User-Agent di urllib si becca un 403 da Cloudflare
    with urlopen(Request(url, headers={"User-Agent": "mannaggia"}), timeout=10) as r:
        return r.read()


def fetch(url):
    return get(url).decode(errors="replace")


def saints(page):
    return [html.unescape(f"{n} {t}".strip()) for n, t in SAINT.findall(page)]


def pages(page):
    m = PAGES.search(page)
    return int(m[1]) if m else 1


class Mannaggiatore:
    """Il mannaggiatore vero e proprio: tira giù i santi dal paradiso, li ricorda, li pronuncia."""

    def __init__(self, cache):
        self.cache = cache
        self.online = True  # ponytail: alla prima caduta di rete si resta offline per tutto il run
        self.pages = (
            {}
        )  # quante pagine ha ogni lettera: contate una volta, poi una richiesta per santo
        try:
            self.saved = set(
                cache.read_text(encoding="utf-8", errors="replace").splitlines()
            )
        except OSError:
            self.saved = set()

    def remember(self, found):
        """Aggiunge alla cache i santi nuovi, senza doppioni."""
        new = set(found) - self.saved
        if not new:
            return
        self.saved |= new
        try:
            self.cache.parent.mkdir(parents=True, exist_ok=True)
            with self.cache.open("a", encoding="utf-8") as f:
                f.writelines(f"{s}\n" for s in new)
        except OSError as e:
            warn(f"cache: {e}")

    def scrape(self):
        url = f"{SITE}/{random.choice(string.ascii_uppercase)}/index.html"
        if url not in self.pages:
            self.pages[url] = pages(fetch(url))
        found = saints(fetch(f"{url}?page={random.randint(1, self.pages[url])}"))
        self.remember(found)
        return random.choice(
            found
        )  # pagina senza santi (HTML cambiato): IndexError, lo gestisce santo()

    def santo(self):
        """Un santo a caso: da santiebeati.it, poi dalla cache, poi San Kernel Panic."""
        if self.online:
            try:
                return self.scrape()
            except (*NET, IndexError):
                self.online = False
                warn(
                    f"santiebeati.it non risponde o ha cambiato HTML: pregate. Santi da {self.cache}"
                )
        return random.choice(tuple(self.saved)) if self.saved else FALLBACK

    def say(self, text, player, local):
        """Google TTS col player; offline o Google giu', voce locale; se manca pure quella, silenzio."""
        if player and self.online:
            try:
                return run(player, get(TTS + quote(text)))
            except NET as e:
                self.online = False
                warn(f"Google TTS: {e}. Si passa alla voce locale")
        if local:
            run(local, text.encode())


def first(cmds):
    """Il primo comando installato della lista, o None."""
    for c in map(shlex.split, cmds):
        if c and shutil.which(c[0]):
            return c


def voices():
    """(player per Google TTS, voce offline di riserva): $PLAYER vince sui PLAYERS."""
    env = os.environ.get("PLAYER")
    player = first([env] if env else PLAYERS)
    if env and not player:
        warn(f"$PLAYER non trovato: {env}")
    return player, first(LOCAL)


def prete(player):
    """mpv con la voce da prete. Senza mpv, o se il suo ffmpeg non ha rubberband, voce normale."""
    if (
        not player or Path(player[0]).stem != "mpv"
    ):  # ffplay esce 0 anche col filtro rotto: non si fida
        warn("--prete vuole mpv: niente tonaca")
        return player
    fx = f"--af=lavfi=[{PRETE}]"
    try:  # 50 ms di silenzio nel filtro: se mpv esce male, manca qualcosa
        ok = not subprocess.run(
            [player[0], "--ao=null", fx, "av://lavfi:anullsrc=d=0.05"],
            timeout=10,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ).returncode
    except (OSError, subprocess.TimeoutExpired):
        ok = False
    if not ok:
        warn("--prete: l'mpv di questo sistema non ha rubberband, niente tonaca")
        return player
    return player[:1] + [fx] + player[1:]


def ommm():
    """mpv o ffplay, che l'ommm se lo generano da soli (niente rete), o None."""
    for cmd in (
        ["mpv", "--really-quiet", "--no-video", "av://lavfi:" + OM],
        ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", "-f", "lavfi", OM],
    ):
        if shutil.which(cmd[0]):
            return cmd


def system(plat=sys.platform):
    """(wall, spegnimento) come li chiama ogni OS."""
    if plat == "win32":  # msg.exe manca su Windows Home
        return ["msg", "*"], ["shutdown", "/s", "/t", "0"]
    if plat.startswith("linux"):  # -n: niente banner, solo util-linux
        return ["wall", "-n"], ["shutdown", "-h", "now"]
    if plat == "darwin":
        return ["wall"], ["shutdown", "-h", "now"]
    return ["wall"], ["shutdown", "-p", "now"]  # BSD: -h ferma soltanto, -p spegne


def priv(cmd):
    """cmd se sei root, sudo cmd se c'e' sudo, None se non c'e' speranza."""
    if (
        os.name == "nt"
    ):  # niente root: basta che ci sia (il sudo di Windows 11 non serve)
        return cmd if shutil.which(cmd[0]) else None
    if os.geteuid() == 0:
        return cmd
    if shutil.which("sudo"):
        return ["sudo", *cmd]


def run(cmd, data=None):
    try:
        # stderr muto (pw.conf & co.): un fallimento esce comunque come "exit N"; sudo chiede su /dev/tty
        rc = subprocess.run(
            cmd, input=data, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        ).returncode
    except OSError as e:
        return warn(f"{cmd[0]}: {e}")
    if rc:
        warn(f"{shlex.join(cmd)}: exit {rc}")


def args(argv=None):
    ap = argparse.ArgumentParser(prog="mannaggia", description=TAGLINE)
    ap.add_argument(
        "-a",
        "--audio",
        action="store_true",
        help="pronuncia i santi (Google TTS via $PLAYER|mpv|mplayer|ffplay, poi espeak|say|SAPI)",
    )
    ap.add_argument(
        "-p",
        "--prete",
        action="store_true",
        help="voce da prete: piu' bassa, monotona, con eco (mpv con rubberband, implica --audio)",
    )
    ap.add_argument(
        "-m",
        "--om",
        action="store_true",
        help="ommm da basso profondo sotto ogni santo, con o senza voce (mpv|ffplay)",
    )
    ap.add_argument(
        "-s",
        "--spm",
        type=float,
        default=60,
        metavar="N",
        help="santi per minuto, al massimo: ognuno va tirato giù dal paradiso (default 60)",
    )
    ap.add_argument(
        "-n",
        "--nds",
        type=int,
        default=-1,
        metavar="N",
        help="numero di santi da invocare (default -1 = infinito)",
    )
    ap.add_argument(
        "-w",
        "--wall",
        action="store_true",
        help="invia l'output a tutte le console (wall, root o sudo; msg su Windows)",
    )
    ap.add_argument(
        "-S",
        "--shutdown",
        action="store_true",
        help="spegne al termine delle invocazioni (shutdown, root o sudo)",
    )
    ap.add_argument(
        "-o", "--off", action="store_true", help="equivale a --nds 1 --shutdown"
    )
    a = ap.parse_args(argv)
    if a.off:
        a.nds, a.shutdown = 1, True
    a.audio |= a.prete
    if a.spm <= 0:
        ap.error("--spm deve essere > 0")
    return a


def amen(sig, frame):
    sys.exit(128 + sig)  # 130 Ctrl-C, 143 kill: come vuole la shell


def receipt(n):
    total = f"{n} {'santo' if n == 1 else 'santi'}"
    print(
        paint("2", f"\r{RULE}\nTOTALE{total:>{len(RULE) - 6}}\nAmen."), file=sys.stderr
    )  # \r copre il ^C


def main(argv=None):
    a = args(argv)
    for sig in (
        signal.SIGINT,
        signal.SIGTERM,
    ):  # ovunque: startup, sudo, player, shutdown
        signal.signal(sig, amen)
    if hasattr(
        sys.stdout, "reconfigure"
    ):  # Windows in pipe scrive cp1252: San Łukasz non deve crashare
        sys.stdout.reconfigure(errors="replace")
    voice = voices() if a.audio else (None, None)
    if a.audio and not any(voice):
        die("Ok, vuoi l'audio, ma il player dove sta?", 255)
    if a.prete:
        voice = prete(voice[0]), voice[1]
    om = ommm() if a.om else None
    if a.om and not om:
        die("Ok, vuoi l'ommm, ma mpv o ffplay dove stanno?", 255)
    wall, off = map(priv, system())
    if a.wall and not wall or a.shutdown and not off:
        die(
            "--wall e --shutdown vogliono root o sudo (su Windows: msg.exe, niente su Home)"
        )
    if os.name == "nt":
        os.system(
            ""
        )  # ponytail: accende i colori ANSI nella vecchia console di Windows
    m = Mannaggiatore(CACHE)
    # lo scontrino va su stderr, i santi su stdout: in pipe passano solo loro
    name, rest = TAGLINE.split(" ", 1)
    print(
        paint("1;31", f"✝ {name.upper()} ✝ ") + paint("2", rest),
        paint("2", RULE),
        sep="\n",
        file=sys.stderr,
    )
    n = 0  # santi stampati
    try:
        while a.nds < 0 or n < a.nds:
            t = time.monotonic()  # il tempo di rete, voce e wall si scala dalla pausa
            ticket = n + 1
            special = a.wall and ticket % 50 == 0
            text = SYSTEMD if special else f"Mannaggia {m.santo()}"
            if a.wall and not special:
                run(wall, text.encode())
            else:
                print(
                    paint("2", f"{ticket:04} {time.strftime('%H:%M:%S')}"),
                    paint("1;35" if special else "1;33", text),
                    flush=True,
                )
            n = ticket
            # ponytail: due player insieme, li mischia PipeWire/Pulse/CoreAudio; su ALSA nudo senza dmix uno tace
            drone = (
                subprocess.Popen(
                    om, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
                if om
                else None
            )
            if any(voice):
                m.say(text, *voice)
            if drone:
                drone.wait()
            if a.nds < 0 or n < a.nds:
                time.sleep(max(0, 60 / a.spm - (time.monotonic() - t)))
    except (
        OSError
    ):  # stdout chiuso (`mannaggia | head`): niente traceback, anche senza SIGPIPE
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(141)
    finally:
        receipt(n)
    if a.shutdown:
        run(off)


if __name__ == "__main__":
    main()
