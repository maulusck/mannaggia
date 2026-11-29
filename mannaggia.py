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
import argparse, html, os, random, re, shlex, shutil, signal, string, subprocess, sys, time
from http.client import HTTPException
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

SITE = "https://www.santiebeati.it"
TTS = "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=it&q="
FALLBACK = "San Kernel Panic protettore dei programmatori disperati"
SYSTEMD = ("systemd merda, poettering vanaglorioso fonte di danni, "
           "ti strafulmini santa cunegonda bipalluta protrettice dei VUA")
PLAYERS = ("mpv --really-quiet --no-video -",  # leggono l'mp3 di Google da stdin
           "mplayer -really-quiet -noconsolecontrols -cache 1024 -",
           "ffplay -nodisp -autoexit -loglevel quiet -")
ESPEAK = ("espeak-ng -v it", "espeak -v it")  # offline, il testo va in coda
SAINT = re.compile(r"<strong>([^<]+)</strong></a>\s*<span>([^<]*)</span>")
PAGES = re.compile(r"Pagina \d+ di (\d+)")
COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ
NET = (OSError, HTTPException)  # rete giu', timeout, risposta troncata
# XDG su Linux/BSD, %LOCALAPPDATA% su Windows, ~/.cache per tutti gli altri (macOS compreso)
CACHE = Path(os.environ.get("XDG_CACHE_HOME") or os.environ.get("LOCALAPPDATA")
             or Path.home() / ".cache") / "santiebeati.txt"
online = True  # ponytail: alla prima caduta di rete si resta offline per tutto il run
saved = None   # santi gia' in CACHE, caricati alla prima occasione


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


def saints(page):
    return [html.unescape(f"{n} {t}".strip()) for n, t in SAINT.findall(page)]


def pages(page):
    m = PAGES.search(page)
    return int(m[1]) if m else 1


def cached():
    global saved
    if saved is None:
        try:
            saved = set(CACHE.read_text(encoding="utf-8", errors="replace").splitlines())
        except OSError:
            saved = set()
    return saved


def remember(found):
    """Aggiunge alla CACHE i santi nuovi, senza doppioni."""
    new = set(found) - cached()
    saved.update(new)
    if new:
        try:
            CACHE.parent.mkdir(parents=True, exist_ok=True)
            with CACHE.open("a", encoding="utf-8") as f:
                f.writelines(f"{s}\n" for s in sorted(new))
        except OSError as e:
            warn(f"cache: {e}")


def santo():
    """santiebeati.it, poi la CACHE, poi San Kernel Panic."""
    global online
    if online:
        try:
            url = f"{SITE}/{random.choice(string.ascii_uppercase)}/index.html"
            first = get(url).decode(errors="replace")
            n = random.randint(1, pages(first))
            found = saints(first if n == 1 else get(f"{url}?page={n}").decode(errors="replace"))
            remember(found)
            return random.choice(found)
        except (*NET, IndexError):  # IndexError: pagina senza santi, HTML cambiato
            online = False
            warn(f"santiebeati.it non risponde o ha cambiato HTML: pregate. Santi da {CACHE}")
    return random.choice(tuple(cached())) if cached() else FALLBACK


def first(cmds):
    """Il primo comando installato della lista, o None."""
    for c in map(shlex.split, cmds):
        if c and shutil.which(c[0]):
            return c


def voices():
    """(player per Google TTS, espeak di riserva): $PLAYER vince sui PLAYERS."""
    env = os.environ.get("PLAYER")
    player = first([env] if env else PLAYERS)
    if env and not player:
        warn(f"$PLAYER non trovato: {env}")
    return player, first(ESPEAK)


def priv(cmd):
    """cmd se sei root, sudo cmd se c'e' sudo, None se non c'e' speranza."""
    if getattr(os, "geteuid", lambda: -1)() == 0:  # Windows non ha root
        return cmd
    if shutil.which("sudo"):
        return ["sudo", *cmd]


def run(cmd, data=None):
    try:
        rc = subprocess.run(cmd, input=data, stdout=subprocess.DEVNULL).returncode
    except OSError as e:
        return warn(f"{cmd[0]}: {e}")
    if rc:
        warn(f"{shlex.join(cmd)}: exit {rc}")


def say(text, player, espeak):
    """Google TTS col player; offline o Google giu', espeak; se manca pure quello, silenzio."""
    global online
    if player and online:
        try:
            return run(player, get(TTS + quote(text)))
        except NET as e:
            online = False
            warn(f"Google TTS: {e}. Si passa a espeak")
    if espeak:
        run(espeak + [text])


def args(argv=None):
    ap = argparse.ArgumentParser(prog="mannaggia", description="Mannaggiatore automatico per VUA depressi")
    ap.add_argument("--audio", action="store_true", help="pronuncia i santi (Google TTS via $PLAYER|mpv|mplayer|ffplay, poi espeak)")
    ap.add_argument("--spm", type=float, default=60, metavar="N", help="santi per minuto (default 60)")
    ap.add_argument("--nds", type=int, default=-1, metavar="N", help="numero di santi da invocare (default -1 = infinito)")
    ap.add_argument("--wall", action="store_true", help="invia l'output a tutte le console (wall -n, root o sudo)")
    ap.add_argument("--shutdown", action="store_true", help="spegne al termine delle invocazioni (halt, root o sudo)")
    ap.add_argument("--off", action="store_true", help="equivale a --nds 1 --shutdown")
    a = ap.parse_args(argv)
    if a.off:
        a.nds, a.shutdown = 1, True
    if a.spm <= 0:
        ap.error("--spm deve essere > 0")
    return a


def main(argv=None):
    a = args(argv)
    if hasattr(signal, "SIGPIPE"):  # `mannaggia | head` muore zitto, non con un traceback
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    voice = voices() if a.audio else (None, None)
    if a.audio and not any(voice):
        die("Ok, vuoi l'audio, ma il player dove sta?", 255)
    wall, halt = priv(["wall", "-n"]), priv(["halt"])
    if a.wall and not wall or a.shutdown and not halt:
        die("--wall e --shutdown vogliono root o sudo")
    if COLOR:
        print(paint("1;31", "  ✝ MANNAGGIA ✝ ") + paint("2", "automatico per VUA depressi\n"))
    n = 0
    try:
        while a.nds < 0 or n < a.nds:
            n += 1
            special = a.wall and n % 50 == 0
            text = SYSTEMD if special else f"Mannaggia {santo()}"
            if a.wall and not special:
                run(wall, text.encode())
            else:
                print(paint("2", f"[{n:03}]"), paint("1;35" if special else "1;33", text), flush=True)
            if any(voice):
                say(text, *voice)
            if a.nds < 0 or n < a.nds:
                time.sleep(60 / a.spm)
    except KeyboardInterrupt:
        print(paint("2", "\nAmen."), file=sys.stderr)
        sys.exit(130)
    if a.shutdown:
        run(halt)


if __name__ == "__main__":
    main()
