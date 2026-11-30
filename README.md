# ✝ mannaggia ✝

**Mannaggiatore automatico per VUA depressi.**
*Automatic saint invocation for depressed Veteran Unix Admins.*

```
$ mannaggia -n3
✝ MANNAGGIATORE ✝ automatico per VUA depressi
─────────────────────────────────────────────
0001 10:38:32 Mannaggia Sant' Achilleo Martire
0002 10:38:33 Mannaggia Beato Qerim Sadiku Laico, martire
0003 10:38:34 Mannaggia San Kilian (Chiliano) Vescovo e martire
─────────────────────────────────────────────
TOTALE                                3 santi
Amen.
```

Questo script provvede a nominare tutti i santi per voi quando vi sentite depressi.

Quando il kernel panica, systemd si riavvia da solo e il cliente chiama alle tre di notte,
non sprecate fiato: ci pensa lui. Un santo a caso da [santiebeati.it](https://www.santiebeati.it),
uno al secondo, per sempre.

*It's developed in Italian, it can be easily adapted in other languages.*

> Funziona finché santiebeati.it non cambia HTML.
> Quello è nelle mani di Dio: noi speriamo e preghiamo.

## Installa

Python 3.8+. Zero dipendenze. Linux, BSD, macOS, Windows: basta Python.

```sh
pipx install .     # `mannaggia` nel PATH
./mannaggia.py     # o così, senza installare niente
```

## Bestemmia

| flag | cosa fa |
|------|---------|
| `-n`, `--nds <n>` | quanti santi (default: infiniti) |
| `-s`, `--spm <n>` | santi per minuto, al massimo: ognuno va tirato giù dal paradiso (default 60) |
| `-a`, `--audio` | li grida |
| `-w`, `--wall` | li manda a tutte le console; ogni 50, omaggio a systemd |
| `-S`, `--shutdown` | finiti i santi, spegne la macchina |
| `-o`, `--off` | un santo e spegni (`-n1 -S`) |

I flag corti si combinano: `mannaggia -aw -s3`.

```sh
mannaggia -n3                  # tre e basta
mannaggia -as10                # dieci al minuto, ad alta voce
mannaggia -w                   # che sentano tutti
mannaggia -o                   # l'ultima parola prima del buio
```

Ognuno col suo comando nativo:

| OS | `--wall` | `--shutdown` |
|----|----------|--------------|
| Linux | `wall -n` | `shutdown -h now` |
| macOS | `wall` | `shutdown -h now` |
| BSD | `wall` | `shutdown -p now` |
| Windows | `msg *` | `shutdown /s /t 0` |

Su Unix vogliono root o `sudo`, altrimenti si rifiuta, e fa bene. Su Windows basta il comando.

## Voce

Google TTS, suonato dal primo che trova:

```
$PLAYER  →  mpv  →  mplayer  →  ffplay  →  espeak-ng  →  espeak  →  say  →  SAPI  →  exit 255
```

`$PLAYER` deve leggere mp3 da stdin (su Windows: path tra virgolette).
Se Google non risponde, passa alla voce offline: espeak su Linux/BSD, `say` su macOS,
SAPI via PowerShell su Windows, che c'è sempre.
Se non trova niente: *"Ok, vuoi l'audio, ma il player dove sta?"*
`-p`/`--prete`: Google più basso, monotono, con l'eco da chiesa. Vuole mpv con rubberband
(c'è su Debian & co.), implica `--audio`. Senza: avvisa e parla normale.
`-m`/`--om`: 6 secondi di ommm da basso profondo sotto ogni santo, da solo o insieme alla voce.
Lo genera mpv o ffplay, niente rete.

## Offline

Ogni pagina scaricata finisce in `~/.cache/mannaggia/santi.txt`, un santo per riga, senza doppioni
(`$XDG_CACHE_HOME` se c'è, `%LOCALAPPDATA%` su Windows). Più lo usi, più santi conosci.

```
santiebeati.it  →  ~/.cache/mannaggia/santi.txt  →  San Kernel Panic
```

Alla prima caduta di rete resta offline per tutto il run: santi dalla cache, voce offline,
nessun timeout ripetuto. Niente flag da ricordare: stacca il cavo e prega.

## Pipe

Niente GUI. È Unix, si compone:

```sh
mannaggia | zenity --text-info --auto-scroll --title Mannaggia     # finestra
mannaggia | while read -r l; do notify-send "$l"; done              # notifiche desktop
mannaggia | tee -a ~/.mannaggia.log                                 # memoria eterna
mannaggia --nds 1 | cowsay                                          # per le occasioni
```

Lo scontrino (intestazione, totale, Amen) va su stderr: in pipe passano solo i santi, numerati e con l'ora.
Fuori dal terminale i colori spariscono da soli. `NO_COLOR=1` li spegne sempre.

## Test

```sh
python3 test_mannaggia.py
```

Copre tutto: scraper e Google TTS live (se c'è rete), cache, offline, parser, flag,
catena voce, root/sudo, loop completo con wall, systemd, audio e shutdown, pipe chiusa, Ctrl-C e kill, errori.
La cache vera non la tocca. Se fallisce il live, santiebeati.it ha cambiato HTML: pregate.

## Limiti

Siamo VUA, non santi:

* **santiebeati.it**: se cambia HTML, lo scraper muore. Resta la cache, poi San Kernel Panic.
* **Google TTS**: endpoint non ufficiale, può sparire domani. Resta la voce offline.
* **Offline**: una caduta di rete vale per tutto il run; riavvia per tornare online.
* **Windows**: `msg` non c'è sulle edizioni Home, `--wall` lì si rifiuta. La voce SAPI parla
  italiano solo se la voce italiana è installata. Test scritti portabili, provati solo su Linux.
* **`lore/mannaggia.sh`**: niente cache, niente espeak. È lore, non si tocca.

## Lore

[`lore/mannaggia.sh`](lore/mannaggia.sh) è l'originale in bash + curl, tenuto in vita per rispetto.
Stessi flag, voce senza espeak, `--shutdown` solo da root.

* idea originale by Alexiobash dallo script `incazzatore.sh`
* ampliata, riscritta e mantenuta da Pietro "Legolas" Suffritti
* convertita in `mannaggia.sh` rel 0.2
* edizione Python con GUI tkinter (via Claude.ai), di Pietro "Legolas" Suffritti
* sistemata e ottimizzata da @maulusck e Claude: scraper per il nuovo santiebeati.it,
  zero dipendenze, una sola interfaccia, installabile, cache dei santi e modalità offline,
  multipiattaforma

**Collaborators**: Enrico "Henryx" Bianchi, Alessandro "Aleskandro" Di Stefano, Davide "kk0nrad" Corrado

**Patcher e contributors**: Marco Placidi, Maurizio "Tannoiser" Lemmo, Matteo Panella, Mattia Munari, Paolo Fabbri

*Thanks to: Veteran Unix Admins group on Facebook.*

## Licenza

GNU GPL v3. Amen.
