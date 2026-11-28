# `par14.md` — IL DETTAGLIO DEL PARAGRAFO `14`: **I BINARI**

> **L'intestazione rimanda al paragrafo `14` di `CLAUDE.md`, e nient'altro di questa
> cartella.**

## **DA DOVE VIENE** *(DECISIONE DI LUCA, [M1159] 2026-11-28 `11:59`, corretta `12:02`; [M1226] `12:26`)*

I video e gli stati che si passano al guardiano o a Luca **non vanno nel repo**: il repo resta testo e codice, e il presidio dei non tracciati
*(`H-NON-TRACCIATI`)* e il `.gitignore` *(`*.mp4`)* restano come sono. Vanno sulla release **`media`** di GitHub:
`https://github.com/lpeano/soliton_simulator/releases/tag/media`.

## **COME SI CARICA**

- `gh` sta in `C:\Program Files\GitHub CLI\gh.exe` *(installato da Luca; nella shell di Claude Code puo' NON essere nel PATH: si chiama col
  percorso intero)*. Prima `gh auth status`: deve dire `lpeano`, con lo scope `repo`.
- **Il nome del file e' l'etichetta piu' il nome** *(`M0026_C_corpo_fuso_nascite.mp4`)*: si COPIA il file con quel nome *(su `E:`, mai `C:`)* e si carica la
  copia con `gh release upload media <copia> --clobber -R lpeano/soliton_simulator`.
- ### ⚠ **La sintassi `file#nome` di `gh` imposta l'ETICHETTA dell'asset, NON il nome del file:** il 2026-11-28 il primo caricamento e' uscito
  `anima_corpo_fuso_nascite.mp4` con l'etichetta giusta, ed e' stato rifatto.
- Lo stesso video aggiornato *(per esempio fino a `18000`)* va con lo stesso nome e `--clobber`.
- La ricevuta porta il nome, i byte, lo `sha256` *(il `digest` di `gh release view media --json assets`)* e l'url.
