# ✝ mannaggia ✝

**Mannaggiatore automatico per VUA depressi.**
*Automatic saint invocation for depressed Veteran Unix Admins.*

```
$ mannaggia
  ✝ MANNAGGIA ✝ automatico per VUA depressi

[001] Mannaggia Sant' Achilleo Martire
[002] Mannaggia Beato Qerim Sadiku Laico, martire
[003] Mannaggia San Kilian (Chiliano) Vescovo e martire
```

Questo script provvede a nominare tutti i santi per voi quando vi sentite depressi.

Quando il kernel panica, systemd si riavvia da solo e il cliente chiama alle tre di notte,
non sprecate fiato: ci pensa lui. Un santo a caso da [santiebeati.it](https://www.santiebeati.it),
uno al secondo, per sempre.

*It's developed in Italian, it can be easily adapted in other languages.*

> Funziona finché santiebeati.it non cambia HTML.
> Quello è nelle mani di Dio: noi speriamo e preghiamo.

## Installa

Python 3.8+. Zero dipendenze.

```sh
pipx install .     # `mannaggia` nel PATH
./mannaggia.py     # o così, senza installare niente
```

## Bestemmia

| flag | cosa fa |
|------|---------|
| `--nds <n>` | quanti santi (default: infiniti) |
| `--spm <n>` | santi per minuto (default 60) |
| `--audio` | li grida |
| `--wall` | li manda a tutte le console; ogni 50, omaggio a systemd |
| `--shutdown` | finiti i santi, spegne la macchina |
| `--off` | un santo e spegni (`--nds 1 --shutdown`) |

```sh
mannaggia --nds 3              # tre e basta
mannaggia --spm 10 --audio     # dieci al minuto, ad alta voce
mannaggia --wall               # che sentano tutti
mannaggia --off                # l'ultima parola prima del buio
```

`--wall` e `--shutdown` vogliono root o `sudo`. Altrimenti si rifiuta, e fa bene.

## Voce

Google TTS, suonato dal primo che trova:

```
$PLAYER  →  mpv  →  mplayer  →  ffplay  →  espeak-ng  →  espeak  →  exit 255
```

`$PLAYER` deve leggere mp3 da stdin. Se Google non risponde, passa a espeak offline.
Se non trova niente: *"Ok, vuoi l'audio, ma il player dove sta?"*

## Offline

Ogni pagina scaricata finisce in `~/.cache/santiebeati.txt`, un santo per riga, senza doppioni
(`$XDG_CACHE_HOME` se c'è, `%LOCALAPPDATA%` su Windows). Più lo usi, più santi conosci.

```
santiebeati.it  →  ~/.cache/santiebeati.txt  →  San Kernel Panic
```

Alla prima caduta di rete resta offline per tutto il run: santi dalla cache, voce da espeak,
nessun timeout ripetuto. Niente flag da ricordare: stacca il cavo e prega.

## Pipe

Niente GUI. È Unix, si compone:

```sh
mannaggia | zenity --text-info --auto-scroll --title Mannaggia     # finestra
mannaggia | while read -r l; do notify-send "$l"; done              # notifiche desktop
mannaggia | tee -a ~/.mannaggia.log                                 # memoria eterna
mannaggia --nds 1 | cowsay                                          # per le occasioni
```

Fuori dal terminale i colori spariscono da soli. `NO_COLOR=1` li spegne sempre.

## Test

```sh
python3 test_mannaggia.py
```

Copre tutto: scraper e Google TTS live (se c'è rete), cache, offline, parser, flag,
catena voce, root/sudo, loop completo con wall, systemd, audio e halt, pipe chiusa, Ctrl-C, errori.
La cache vera non la tocca. Se fallisce il live, santiebeati.it ha cambiato HTML: pregate.

## Limiti

Siamo VUA, non santi:

* **santiebeati.it**: se cambia HTML, lo scraper muore. Resta la cache, poi San Kernel Panic.
* **Google TTS**: endpoint non ufficiale, può sparire domani. Resta espeak.
* **Offline**: una caduta di rete vale per tutto il run; riavvia per tornare online.
* **`--shutdown`**: usa `halt` come l'originale; con systemd ferma la macchina ma non la spegne.
* **Windows**: niente `wall` né `halt`; i colori servono un terminale moderno (`NO_COLOR=1` se no).
* **`lore/mannaggia.sh`**: niente cache, niente espeak. È lore, non si tocca.

## Lore

[`lore/mannaggia.sh`](lore/mannaggia.sh) è l'originale in bash + curl, tenuto in vita per rispetto.
Stessi flag, voce senza espeak, `--shutdown` solo da root.

* idea originale by Alexiobash dallo script `incazzatore.sh`
* ampliata, riscritta e mantenuta da Pietro "Legolas" Suffritti
* convertita in `mannaggia.sh` rel 0.2
* edizione Python con GUI tkinter (via Claude.ai), di Pietro "Legolas" Suffritti
* sistemata e ottimizzata da @maulusck e Claude: scraper per il nuovo santiebeati.it,
  zero dipendenze, una sola interfaccia, installabile, cache dei santi e modalità offline

**Collaborators**: Enrico "Henryx" Bianchi, Alessandro "Aleskandro" Di Stefano, Davide "kk0nrad" Corrado

**Patcher e contributors**: Marco Placidi, Maurizio "Tannoiser" Lemmo, Matteo Panella, Mattia Munari, Paolo Fabbri

*Thanks to: Veteran Unix Admins group on Facebook.*

## Licenza

GNU GPL v3. Amen.
