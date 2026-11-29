# mannaggia

> Mannaggiatore automatico per VUA depressi.
> Automatic saint invocation for depressed Veteran Unix Admins.

Questo programma provvede a nominare tutti i santi per voi quando vi sentite depressi.
I santi arrivano freschi da [santiebeati.it](https://www.santiebeati.it), uno a caso,
per tutto il tempo che serve. Sviluppato in italiano, facilmente adattabile ad altre lingue.

## Edizioni

Due edizioni, stessa interfaccia, stessi flag, stessa magia:

| file | cosa | requisiti |
|------|------|-----------|
| `mannaggia.py` | edizione principale | Python 3, solo stdlib |
| `mannaggia.sh` | l'OG, tenuto per la lore | bash, curl, shuf (`gshuf` su macOS) |

```sh
./mannaggia.py                 # all'infinito, un santo al secondo
./mannaggia.py --nds 3         # tre santi e basta
./mannaggia.sh --spm 10 --audio
```

## Parametri

| flag | effetto |
|------|---------|
| `--audio` | pronuncia i santi (Google TTS) |
| `--spm <n>` | santi per minuto (default 60) |
| `--nds <n>` | numero di santi da invocare (default: all'infinito) |
| `--wall` | invia l'output a tutte le console via `sudo wall -n`; ogni 50 santi, omaggio a systemd |
| `--shutdown` | se si e' root, spegne il computer al termine delle invocazioni (dipende da `--nds`) |
| `--off` | equivale a `--nds 1 --shutdown` |

**Audio**: usa `$PLAYER` se impostato (deve leggere mp3 da stdin), altrimenti il primo
trovato tra `mpv`, `mplayer`, `ffplay`. Nessun player, nessuna pieta': exit 255.

**Colori**: solo su terminale; `NO_COLOR=1` li spegne.

## Test

```sh
python3 test_mannaggia.py      # offline: parser, flag, catena dei player, fallback
./mannaggia.py --nds 1         # live
```

## Storia

* idea originale by Alexiobash dallo script `incazzatore.sh`
* ampliata, riscritta e mantenuta da Pietro "Legolas" Suffritti
* convertita in `mannaggia.sh` rel 0.2
* edizione Python con GUI tkinter (via Claude.ai), di Pietro "Legolas" Suffritti
* sistemata e ottimizzata da @maulusck e Claude: scraper aggiornato al nuovo santiebeati.it,
  zero dipendenze, interfaccia unificata tra le due edizioni

**Collaborators**: Enrico "Henryx" Bianchi, Alessandro "Aleskandro" Di Stefano, Davide "kk0nrad" Corrado

**Patcher e contributors**: Marco Placidi, Maurizio "Tannoiser" Lemmo, Matteo Panella, Mattia Munari, Paolo Fabbri

Thanks to: Veteran Unix Admins group on Facebook

## Licenza

GNU GPL v3
