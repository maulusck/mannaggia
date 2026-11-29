# mannaggia

> Mannaggiatore automatico per VUA depressi.
> Automatic saint invocation for depressed Veteran Unix Admins.

Questo programma provvede a nominare tutti i santi per voi quando vi sentite depressi.
I santi arrivano freschi da [santiebeati.it](https://www.santiebeati.it), uno a caso,
per tutto il tempo che serve. Sviluppato in italiano, facilmente adattabile ad altre lingue.

Funziona finché santiebeati.it non cambia HTML. Quello è nelle mani di Dio: noi speriamo e preghiamo.

## Installazione

Python 3.8+, nessuna dipendenza.

```sh
pipx install .        # comando `mannaggia` nel PATH
./mannaggia.py        # oppure, senza installare niente
```

## Uso

```sh
mannaggia                  # all'infinito, un santo al secondo
mannaggia --nds 3          # tre santi e basta
mannaggia --spm 10 --audio # dieci al minuto, ad alta voce
mannaggia | zenity --text-info --auto-scroll   # vuoi una GUI? eccola
```

| flag | effetto |
|------|---------|
| `--audio` | pronuncia i santi |
| `--spm <n>` | santi per minuto (default 60) |
| `--nds <n>` | numero di santi da invocare (default: all'infinito) |
| `--wall` | invia l'output a tutte le console via `sudo wall -n`; ogni 50 santi, omaggio a systemd |
| `--shutdown` | se si è root, spegne il computer al termine delle invocazioni (dipende da `--nds`) |
| `--off` | equivale a `--nds 1 --shutdown` |

**Audio**: Google TTS suonato dal primo player disponibile tra `$PLAYER` (deve leggere mp3
da stdin), `mpv`, `mplayer`, `ffplay`. Se Google non risponde o non c'è un player, usa
`espeak-ng` / `espeak` offline. Senza nessuno dei due, nessuna pietà: exit 255.

**Colori**: solo su terminale; `NO_COLOR=1` li spegne.

## Edizioni

| file | cosa |
|------|------|
| `mannaggia.py` | edizione principale |
| `mannaggia.sh` | l'OG in bash + curl, tenuto per la lore: stessi flag, niente espeak |

## Test

```sh
python3 test_mannaggia.py  # offline: parser, flag, catena audio, fallback
./mannaggia.py --nds 1     # live, se Dio vuole
```

## Storia

* idea originale by Alexiobash dallo script `incazzatore.sh`
* ampliata, riscritta e mantenuta da Pietro "Legolas" Suffritti
* convertita in `mannaggia.sh` rel 0.2
* edizione Python con GUI tkinter (via Claude.ai), di Pietro "Legolas" Suffritti
* sistemata e ottimizzata da @maulusck e Claude: scraper aggiornato al nuovo santiebeati.it,
  zero dipendenze, interfaccia unificata, installabile, voce di riserva offline

**Collaborators**: Enrico "Henryx" Bianchi, Alessandro "Aleskandro" Di Stefano, Davide "kk0nrad" Corrado

**Patcher e contributors**: Marco Placidi, Maurizio "Tannoiser" Lemmo, Matteo Panella, Mattia Munari, Paolo Fabbri

Thanks to: Veteran Unix Admins group on Facebook

## Licenza

GNU GPL v3
