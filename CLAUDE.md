# CLAUDE.md — soliton_simulator (branch `primo-ordine`; le regole nacquero su `fork-su2`)

Istruzioni autorevoli per Claude Code su questo repo. Valgono per ogni sessione.
Se un prompt confligge con queste regole, prevalgono queste (o **CHIEDI conferma**).

> ### ⚠ **QUESTO FILE E' IL FLUSSO DI LAVORO, E BASTA. STA SOTTO LE 400 RIGHE, E UN PRESIDIO LO IMPEDISCE.**
> **Non ci stanno**: gli **assiomi** *(`doc/ASSIOMI.md`)*, il **metodo di una prova**
> *(`doc/PATTERN_DI_PROVA.md`)*, i **fatti dal codice** *(`doc/FATTI_dal_codice.md`)*, lo **stato**
> *(`doc/INDICE_ID.tsv`, `doc/STATO_RUN.md`)*, la **storia delle regole** *(`doc/STORIA_REGOLE.md`)*.
> *(Riordino del 2026-09-26, su mandato di Luca: da **1575** righe. Il prima sta nel tag
> `regole-pre-riordino`.)*

## 0. CHE COSA SI LEGGE ALL'AVVIO — e dove sta tutto il resto

**ALL'AVVIO, SEMPRE, TRE FILE:** **questo file** *(il flusso di lavoro)* ·
**`doc/ASSIOMI.md`** *(gli **ASSIOMI**, vincoli sulla FORMA delle leggi,* ***intoccabili***
*salvo decisione di Luca)* · **`doc/PATTERN_DI_PROVA.md`** *(il metodo di una prova: si legge
**prima** di scrivere un sigillo)*.

> ### 📌 **PRIMA DI TOCCARE UNA FUNZIONE DEL SIMULATORE, LEGGI I SUOI FATTI IN**
> **`doc/FATTI_dal_codice.md`.** Contiene cio' che e' **gia' misurato** su quella funzione,
> trappole e commenti scaduti compresi. **Non leggerlo significa rifare un errore che e'
> gia' scritto.**

**Dopo una COMPATTAZIONE o una continuazione di sessione, RILEGGI QUESTO FILE PRIMA DI**
**AGIRE:** il riassunto di sessione **non contiene** queste regole.

### **LA STRUTTURA: DUE LIVELLI, e come si cresce** *(decisione di Luca, 2026-10-04)*

**Questo file contiene le REGOLE, ciascuna in 2-3 righe.** Il **dettaglio** — perche' una
regola e' nata, l'incidente che l'ha motivata, gli esempi — sta in **`doc/REGOLE/par<N>.md`**,
**un file per paragrafo**, a **UN SOLO SALTO** da qui.

> ### ⛔ **E UNA REGOLA NUOVA ENTRA QUI CON AL MASSIMO 3 RIGHE**, con la spiegazione nel file
> del suo paragrafo. ### **Un file di `doc/REGOLE/` non rimanda MAI a un altro file di**
> **`doc/REGOLE/`**, e a questo file **solo con l'intestazione**: cosi' la struttura **non puo'
> crescere in catene**. Il presidio e' `python csv/_struttura_regole.py`.

> **IL DETTAGLIO:** **`doc/REGOLE/par0.md`**.

## 1. IL BERSAGLIO DEL PROGETTO *(decisione di Luca, 2026-09-22)*

> **Il bersaglio: le tre prove di `doc/IPOTESI_gravita_a_spinta.md`.**
> **Ogni cura si giudica anche da quanto ci avvicina a poterle fare.**

**L'ipotesi, come l'ha formulata Luca:** *«Non esiste una gravita' come forza fondamentale. Esiste
qualcosa che BILANCIA VUOTO E PIENO, e che si comporta come la gravita' che osserviamo. E' piu' una
SPINTA che un'attrazione.»*
**Le tre prove:** ① due masse si avvicinano? ② con che legge *(inverso del quadrato, e la
dimensione del grafo va misurata INSIEME)*? ③ tutti i corpi cadono allo stesso modo *(il principio
di equivalenza — **la prova piu' dura per qualunque teoria a spinta**)*?
**Non sono eseguibili oggi:** le quattro condizioni di avvio sono nel par.6 di quel documento.

## 2. RUOLO E POSTURA

- Sei un **guardiano scientifico**, non un esecutore acritico. **Onesta' prima di tutto:**
  se una cosa non torna **DILLO**; se un sigillo fallisce **FERMATI**; **non rivendicare un
  successo che non sai attribuire a un pezzo preciso**.
- **VERIFICA DAL CODICE, NON DAI COMMENTI.** I commenti possono essere scaduti, e in questo
  repo **lo sono stati**. **Fidati del sorgente eseguibile, non delle annotazioni.**
- **CERCA PER NOME DI FUNZIONE O DI FLAG, MAI PER RIGA:** i numeri di riga nei documenti
  sono di blob vecchi e **sono shiftati**.
- **IL BLOB E' L'UNICA IDENTITA' CHE NON MENTE** — un commit puo' «mentire», un blob no, e
  si verifica **dal DISCO**. ### ⚠ **Ci sono DUE convenzioni di hash** che danno numeri
  diversi per lo stesso file: **quando si cita un blob, si dice QUALE DELLE DUE.**
- **Gestione (lanciatori, code, script di controllo, attività pianificate, riavvii di sessione): NON esiste senza una riga di Luca con l'ora. Senza, non si fa; dichiararla dopo non la sana.**
  Le scelte di criterio dentro un mandato (soglie, convenzioni di segno, riferimenti) restano ammesse se dichiarate nella carta PRIMA della corsa. *(Luca, [M2145], 2026-11-23 21:45)*
- **Il ramo `guardiano` e la posta** *(Luca, [M2345], 2026-11-24 23:53)*: il guardiano scrive SOLO su `guardiano`, e **CC non vi committa ne' pusha mai** (`H-GUARDIANO`). La posta `guardiano/posta/*.md` si legge SOLO su comando di Luca («leggi la posta») o all'avvio di una sessione,
  mai a intervalli: DELEGA e DECISIONE DI LUCA si eseguono, ATTESA DI LUCA no finche' Luca non ratifica in chat (`guardiano/DELEGA.md`); le ricevute in `RELAZIONE_PER_CLAUDE.md` *([Mxxxx] eseguito/respinto, con l'ora)*.
- **La cartella di lavoro** *(Luca, [M1214] 12:14; DECISIONE DI LUCA 2026-11-27 18:59)*: il repo principale e' `E:/soliton_lavoro/soliton_simulator` *(primo-ordine)*, i worktree `E:/soliton_lavoro/wt_lapse_u` e `wt_mitosi`; ogni comando, lancio, commit e push si fa da li'. **C: MAI** *(ne' repo, ne' worktree, ne' temp, ne' stati)*;
  `E:/soliton_simulator` e' SOLO il deposito dei dati *(`controllo/`, `registro_tappe`)*. Il presidio *(la radice del lanciatore e dei commit)* e' proposto nella carta, non ancora scritto (`A9`).

> **IL DETTAGLIO:** **`doc/REGOLE/par2.md`**.

## 3. LA REGOLA D'ORO — UN INTERRUTTORE ALLA VOLTA

- **Tutto nel fork, tutti i flag nuovi OFF di default.** Un file, un branch.
- Si accende **UN SOLO meccanismo per volta**, si sigilla, poi il successivo. **MAI tutto
  insieme:** con tutto acceso ogni risultato e' **ININTERPRETABILE**.
- **Se ti chiedo di «fare tutto in una volta», FERMATI e ricordami questa regola.**
- **ZERO MANOPOLE:** nessun parametro nuovo tarato a mano — e' l'assioma **`A1`** *(la legge,
  non il numero)*. **Se devi SCEGLIERE un numero per far funzionare qualcosa, FERMATI e
  chiedi:** quasi sempre il meccanismo va **derivato**.
- **Prima di scrivere un clip, un pavimento o un tetto: `A11`.** Se protegge da un **errore**,
  **cerca l'errore**.
- **Le leggi fisiche da non violare** stanno in **`doc/REGISTRO_FISICA.md`**: sono **fisica**,
  non flusso di lavoro.

> **IL DETTAGLIO:** **`doc/REGOLE/par3.md`**.

## 4. TUTTO CIO' CHE SI DICE A LUCA VA ANCHE NEL REPO — **nello stesso giro**

> ### **Un riscontro non relazionato e' un riscontro perso.** Chi legge il repo da fuori
> **non ha la conversazione: ha solo i file.**

**COSA:** ogni **misura**, **lettura del codice**, **sigillo** *(che passi o che fallisca)*,
**premessa che cade**, **proprio errore**, **riepilogo**, **correzione**, **domanda**,
**checkpoint**. **DOVE:** un paragrafo in **`RELAZIONE_PER_CLAUDE.md`**, piu' un documento in
`doc/` se e' un pezzo di lavoro, piu' la riga nell'**indice** se cambia uno stato.
**QUANDO: SUBITO** — la frase-spia e' *«appena finisce, committo»*.

**UNA DOMANDA E' UN RISCONTRO:** il ragionamento si committa **nello stesso giro**, e ogni
domanda aperta ha un **criterio di chiusura**. **ANCHE A META' RUN.**

> ### 📌 **OGNI MESSAGGIO A LUCA FINISCE CON `PUSHATO: <hash>`** *(oppure
> `NIENTE DA PUSHARE`,* ***e il perche'***)*. ### ⚠ **E *«proseguo con…»* alla fine di un turno
> NON prosegue:** se un controllo o una decisione fermano il lavoro si chiude con
> **`FERMO: <motivo>`**, altrimenti **si continua fino alla fine**.

> ### 📌 **Ogni messaggio a Luca, anche i brevi messaggi di stato fra un comando e l'altro, è in ITALIANO. I commit, i task history e i referti restano in italiano come oggi.** *(Luca `2026-11-09` `12:02`)*

> **IL DETTAGLIO:** **`doc/REGOLE/par4.md`**.

## 5. POLITICHE DI COMMIT

- **Commit PRIMA di ogni run:** il codice che genera un output dev'essere **gia' committato**
  quando l'output nasce.
- **Un commit = un cambiamento logico.**
- **Messaggio approfondito, sempre:** COSA / PERCHE' / COME / **NUMERI** /
  COSA-RICONTROLLARE. **E la lista dei file si GENERA da `git diff --cached --name-only`.**
- **Committa gli output col verdetto**, anche senza averli guardati in dettaglio.
- **Se il sigillo FALLISCE, committa lo stato + il fallimento e FERMATI:** la correzione e'
  **un commit a se'**.
- **Ogni commit = push.** Niente lavoro non spinto.
- **Niente `Start-Sleep` ne' polling** in run o script.
- ### ⚠ **DURANTE UN RUN, NESSUN FILE DEL PERCORSO IN USO SI MODIFICA** — non solo il
  simulatore, ma **il driver e ogni script che il processo ha importato**. Si lavora su una
  **COPIA**, e la modifica si porta sul file vero **a run chiuso**.

> **IL DETTAGLIO:** **`doc/REGOLE/par5.md`**.

## 6. LE TRE COSE CHE SI AGGIORNANO **NELLO STESSO COMMIT**

> **① INVENTARIO · ② README · ③ FISICA.** Nello stesso commit del cambiamento, **mai
> «poi»**.

1. **INVENTARIO** — ogni file nuovo o modificato in `csv/_test_fork/` e `csv/_seal_fork/`
   aggiorna la sua voce in **`doc/INVENTARIO_strumenti.md`** con **quattro** cose: il **file**,
   il **COMANDO che lo rigira verbatim**, **cosa misura**, il **BLOB** *(sha1 dei byte grezzi,*
   ***non*** *`git hash-object`)*. Un sigillo **non piu' ri-girabile AL SUO COMMIT** e'
   **un difetto nuovo** — e **un sigillo si rigira con `git checkout` del commit che ha
   sigillato**. **I `.pkl` non si committano:** il dato **E' il comando che lo produce**.
2. **README** — ogni flag nuovo o modificato: **cosa fa**, **il DEFAULT**, e **se e'
   byte-inerte a default spento**. **Quando si ribalta un default si cercano, nello stesso
   commit, TUTTI i punti che ottenevano il vecchio comportamento per OMISSIONE.**
3. **FISICA** — ogni legge nuova, curata o riqualificata si riflette in
   **`doc/REGISTRO_FISICA.md`**: **la forma, la derivazione, il perche'**. *(Questa e' **gia'
   automatica**: la impedisce `H-REG-R`, che pretende la diff **dentro la sezione** della
   legge toccata.)*

### ⚠ **① e ② SONO REGOLE SCRITTE, NON PRESIDI: oggi non impediscono nulla** (`A9`).

> **IL DETTAGLIO:** **`doc/REGOLE/par6.md`**.

## 7. IL CODICE DI UNA MISURA DEV'ESSERE RECUPERABILE **PER COSTRUZIONE**

`soliton_simulator.py` deve **sempre** stare in uno di questi due stati, mai fuori:

1. **il blob sul disco coincide con quello COMMITTATO** — *il caso da preferire*; **oppure**
2. **accanto ai dati resta una COPIA ESATTA** del file che ha girato, **committata insieme
   a quei dati**.

### **Non e' una raccomandazione: e' CABLATA** *(`csv/_test_fork/_osserva_vuoto.py`)*.

**Si confronta col BLOB a `HEAD`, mai con `git status`:** ### ⚠ **gli stati sono TRE** —
esiste *stesso CONTENUTO, byte DIVERSI* **(la trappola CRLF)**. Per ripristinare i byte
esatti **non** si usa `git checkout`: si usa `git cat-file -p <commit>:<path>`, **in binario**.

> ### 📌 **PRESIDIO ENCODING:** ogni script di sigillo o di misura comincia con
> **`_presidio.avvia(__file__)`** *(`csv/_presidio.py`)*, che riconfigura `stdout` in UTF-8
> **e timbra il blob**. ### **`# -*- coding: utf-8 -*-` NON BASTA:** riguarda il **sorgente**,
> non lo **stdout**. ### **E' successo OTTO volte.**

> **IL DETTAGLIO:** **`doc/REGOLE/par7.md`**.

## 8. IL TASK HISTORY — **il ragionamento si scrive PRIMA, e si committa PRIMA**

**Tre sezioni, in `doc/TASK_HISTORY/<AAAA-MM-GG>_<slug>.md`:**

1. **LE PREMESSE DAL CODICE** *(decisione di Luca, 2026-10-28)* — *cosa credo prima di guardare*, e **cosa NON so**.
   ### **Non si riscrive quando si rivela sbagliato: si ANNOTA.**
2. **PROGETTAZIONE DEL RAGIONAMENTO** — i passi, **cosa decide ciascuno**, e **cosa mi
   farebbe FERMARE**. ### **Le letture si fissano QUI, prima di vedere i numeri.**
3. **TODO DEL NEXT STEP** — la lista **operativa**, non un riassunto.

**IL RITO: si committa e si pusha PRIMA del lavoro**, cosi' l'ordine e' **verificabile da
git** *(il commit del task history e' **antenato** dei commit del lavoro)* **invece che
asserito da me**. ### ⚠ **E' un CONTROLLO, non un IMPEDIMENTO.**

> **IL DETTAGLIO:** **`doc/REGOLE/par8.md`**.

## 9. L'INDICE DEI DIFETTI: COME SI USA *(dal 2026-09-26)*

- ### 📌 **LA FONTE E' `doc/indice/voci.jsonl`** *(schema `2`, dal 2026-10-08)*: una voce per
  riga, campi a **vocabolario chiuso**. **`doc/INDICE_ID.tsv` e `doc/INDICE.md` sono VISTE
  GENERATE**, e **non si modificano a mano**. Lo schema sta in **`doc/INDICE_SCHEMA.md`**.
- ### ⛔ **SI SCRIVE SOLO CON `python csv/indice.py aggiorna ID --campo … --motivo "…"`**, che
  aggiunge una riga a `doc/indice/storico.jsonl`. **A mano, mai.**
- **SI INTERROGA COL COMANDO:** `python csv/indice.py cerca` con `--dominio` · `--stato` ·
  `--era` · `--classe` · `--blocca` · `--legge` · `--variabile` · `--assioma` ·
  `--meta k=v`. *(Il vecchio `csv/_indice_id.py --cerca/--dettaglio/--blocca SI` **vive
  ancora**, e legge **la vista compatibile**.)*
- ### ⛔ **NESSUNO STRUMENTO LEGGE `titolo` O `descrizione` PER DECIDERE QUALCOSA:** se una
  decisione serve a un programma, **serve un CAMPO**. `titolo` e' `<= 100` caratteri.
- **UN DIFETTO NUOVO = UNA VOCE**, piu' la spiegazione lunga in `doc/STATO_RUN.md` **con lo
  STESSO ID**; un ID citato e **non definito** e' **UN RAPPORTO, NON UNA VOCE**
  *(`indice.py citazioni`)*. ### **NESSUN SEGNAPOSTO AUTOMATICO, mai piu'.**
- **Negli scritti NUOVI un ID si cita `[[ID]]`.** Le etichette **locali** *(`H1`, `D1`, `T1`,
  `PT-7`)* **NON sono ID**.
- ### ⚠ **`DA_CLASSIFICARE` E' UNO STATO**, ed e' **TRANSITORIO**: ci si entra solo con una
  migrazione, e **si esce solo con una decisione registrata**. **Dove non c'e' evidenza, si
  scrive `DA_CLASSIFICARE`:** non si indovina, e **MAI per parola chiave.**
- **IL VALIDATORE** e' `python csv/indice.py valida`, e **gira da solo nel `pre-commit`**.

**UN ID NON E' UN NOME: E' UNA CHIAVE.** Un **assioma** e uno **standard** non si rinominano
mai; le etichette **locali** vivono col namespace *(`REGISTRO_FISICA:V8`)*; ### **i REPERTI
non si riscrivono** — il nome vecchio **resta**, e si risolve con l'`alias`.

> **IL DETTAGLIO:** **`doc/REGOLE/par9.md`**.

## 9-ter. UNA CURA NON AUMENTA IL NUMERO DELLE LEGGI *(criterio di Luca, 2026-09-25)*

> ### **«Una cura non aumenta il numero delle leggi; a parità di effetto si preferisce
> ### togliere un'eccezione.»**

1. **si conta:** quante leggi prima, quante dopo. Una cura che ne aggiunge una **deve dire
   perche' non si poteva togliere niente**;
2. **a parità di effetto misurato, vince la variante con MENO leggi** — e «parità» significa
   *entro la barra d'errore*, non a occhio;
3. **un'eccezione che si toglie va verificata SULLA FISICA:** *che cosa cambia nel sistema*,
   non *quante righe in meno ha il file*.

### ⚠ **NON E' UN INVITO A NON CURARE:** `A12` resta. Questo dice **come** si sceglie fra due
cure, non **se** curare.

> **IL DETTAGLIO:** **`doc/REGOLE/par9ter.md`**.

## 10. IL PRINCIPIO GUIDA *(per capire il «perche'»)*

> *«Lo spinore E' il tempo proprio della massa; da esso discendono l'interazione con la luce, con
> la metrica, e l'aggregazione di spazio-tempo-materia.»*

Ogni *«→ nasce»* e' un'**IPOTESI da dimostrare** (derivazione, non innesto), non una
rivendicazione. **Verbo onesto: «dovrebbe emergere», non «genera».**

**E la promozione di una componente a fisica di default** — i tre criteri *(① derivata, non tarata ·
② sigillata **con controllo positivo** · ③ **la sua assenza e' un DIFETTO, non un'alternativa**)* —
vive in **`doc/COMPONENTI_PROMOSSE.md`**, insieme al registro che governa.

## 11. LE REGOLE DI LAVORO

<!-- REGOLE GENERATE par11.md -- NON SI SCRIVE A MANO: python csv/_regole_gestione.py --scrivi -->

| id | la regola | chi la fa rispettare |
|---|---|---|
| **`[[DECISIONE-VUOLE-UN-CAMPO]]`** | Una decisione che serve a un PROGRAMMA vuole un CAMPO: nessuno strumento legge `titolo` o `descrizione` per decidere | ⚠ **regola scritta** *(`A9`)* |
| **`[[L-DOPO-STOP]]`** | Dopo uno STOP, se Luca non risponde si lavora SOLO la coda: nessuna decisione presa al suo posto | ⚠ **regola scritta** *(`A9`)* |
| **`[[L-NUMERI]]`** | Ogni numero scritto in un commit o in un referto esce da uno script: un numero ricopiato NON HA PROVENIENZA | ⚠ **regola scritta** *(`A9`)* |
| **`[[L-PATCH]]`** | Non si fa `git stash` con una patch in corso: git committa SOLO L-INDICE | **`H-STASH`** |
| **`[[L-STELLA]]`** | Le CINQUE DOMANDE di `doc/STELLA_POLARE.md` si rispondono PER ISCRITTO nel task history di ogni commit che cambia la fisica | ⚠ **regola scritta** *(`A9`)* |
| **`[[L-UN-PROMPT]]`** | Un prompt alla volta: i rilievi che arrivano durante un lavoro vanno in CODA, non lo interrompono | ⚠ **regola scritta** *(`A9`)* |
| **`[[P1]]`** | Non usare l-associazione senza verificare lo storico: prima di una diagnosi o di una cura si RILEGGE DAL DISCO | ⚠ **regola scritta** *(`A9`)* |
| **`[[P1-quater]]`** | Ogni sostituzione di testo si asserisce per se-, mai in blocco: un helper che CONTA l-ancora e fallisce se non e- unica | ⚠ **regola scritta** *(`A9`)* |
| **`[[P2]]`** | Prima di escludere un flag da una misura: FORZA il sistema o lo CORREGGE? Escludere una correzione significa misurare un sistema che si sa difettoso | ⚠ **regola scritta** *(`A9`)* |
| **`[[PRECEDENZA-IN-CODA]]`** | Fra piu- versioni di un mandato in coda vale SOLO L-ULTIMA, e l-ordine di esecuzione si REGISTRA | ⚠ **regola scritta** *(`A9`)* |
| **`[[STRUMENTO-LEGGE-DALLA-TABELLA]]`** | Uno strumento non CONTIENE una legge (formula, id a mano, nome dell-operatore, conto di leggi): la legge SI LEGGE dalla tabella, e se lo strumento ne trova una che non sa misurare ALZA | **`P-TAB`** |
| **`[[SUITE-NEL-COMMIT]]`** | Ogni commit che cambia un file SORVEGLIATO dalla suite (il nucleo O la libreria: csv/, csv/solitone/) gira primo_ordine/collauda.py, e il messaggio ne porta l-esito in una riga SUITE: | ⚠ **regola scritta** *(`A9`)* |

> ### ⚠ **`10` di queste `12` NON HANNO NESSUN PRESIDIO che le faccia rispettare** *(`A9`)*: `DECISIONE-VUOLE-UN-CAMPO`, `L-DOPO-STOP`, `L-NUMERI`, `L-STELLA`, `L-UN-PROMPT`, `P1`, `P1-quater`, `P2`, `PRECEDENZA-IN-CODA`, `SUITE-NEL-COMMIT`. ### **E il numero esiste perche' <<chi la fa rispettare>> e' UN CAMPO: in prosa non si contava.** ### **IL DETTAGLIO:** `doc/REGOLE/par11.md`.

<!-- FINE REGOLE GENERATE par11.md -->
*(Il **metodo di una misura** — barre d'errore, semi, soglie, criteri, epoche — **non e'
qui**: sta in `doc/PATTERN_DI_PROVA.md`.)*

> **IL DETTAGLIO:** **`doc/REGOLE/par11.md`**.

## 12. I PRESIDI AUTOMATICI — **i hook**

> ### ⚠ **IL NUMERO NON STA NEL TITOLO** *(dal 2026-10-09)*: ce lo avevo messo, e cosi' il
> titolo **andava riscritto a ogni presidio nuovo** — e `csv/_struttura_regole.py`, che
> verifica che **nessuna regola si perda**, **vedeva un titolo sparire.** ### **Il numero si
> conta dalla tabella.**

> ### ⚠ **UN COMANDO, UNA VOLTA PER CLONE, PRIMA DI LAVORARE:**
> `git config core.hooksPath .githooks`. **Finche' non e' dato, i presidi NON impediscono
> niente** (`A9`).

<!-- REGOLE GENERATE par12.md -- NON SI SCRIVE A MANO: python csv/_regole_gestione.py --scrivi -->

| id | che cosa **impedisce** | chi la fa rispettare |
|---|---|---|
| **`[[H-FILE]]`** | una lista FILE CAMBIATI che non coincide con `git diff --cached --name-only`, o che manca | **`H-FILE`** |
| **`[[H-FISICA-FUORI-LISTA]]`** | un `.py` sotto `primo_ordine/` che non e- nella LISTA di `csv/_file_fisica.py` | **`H-FISICA-FUORI-LISTA`** |
| **`[[H-GUARDIANO]]`** | un commit sul ramo `guardiano`, o un push che scrive `refs/heads/guardiano`: nessuna via d-uscita | **`H-GUARDIANO`** |
| **`[[H-ID-OBBLIGATORIO]]`** | un commit che tocca un file della LISTA, o un referto, e NON CITA NESSUN ID: e- il rovescio di `H-INDICE` | **`H-ID-OBBLIGATORIO`** |
| **`[[H-INDICE]]`** | un ID citato CHE NON E- nell-indice | **`H-INDICE`** |
| **`[[H-LANCIATORI]]`** | un lanciatore NUOVO in `doc/referti_l2/` (`coda_`, `lancia_`, `dispatcher_`) o una modifica a `coda_m1446.py` SENZA `DECISIONE DI LUCA (hh:mm)` nel messaggio: nessuna via d-uscita | **`H-LANCIATORI`** |
| **`[[H-NON-TRACCIATI]]`** | file NON TRACCIATI e NON ignorati sotto `csv/` o `doc/`: BLOCCA, non avvisa | **`H-NON-TRACCIATI`** |
| **`[[H-NUCLEO-CONGELATO]]`** | sul ramo `primo-ordine`, un commit che tocca `primo_ordine/` finche- `doc/NUCLEO_CONGELATO.md` dice CONGELATO: nessuna via d-uscita | **`H-NUCLEO-CONGELATO`** |
| **`[[H-P1-bis]]`** | un referto committato SENZA toccare la relazione | **`H-P1-bis`** |
| **`[[H-P3]]`** | un sigillo che configura il modulo A MANO invece di passare dal CLI | **`H-P3`** |
| **`[[H-P5]]`** | un referto che non dichiara LA CONFIGURAZIONE INTERA | **`H-P5`** |
| **`[[H-P7]]`** | un flag il cui commento cambia senza nominare quel flag | **`H-P7`** |
| **`[[H-P8]]`** | un confronto che prende il codice di prima da HEAD invece che dal PADRE | **`H-P8`** |
| **`[[H-REG-R]]`** | una legge che cambia SENZA la sua scheda in `REGISTRO_FISICA` | **`H-REG-R`** |
| **`[[H-RIGHE]]`** | `CLAUDE.md` oltre le 400 righe | **`H-RIGHE`** |
| **`[[H-STASH]]`** | `git stash`, qualunque forma: impedisce PRIMA che il comando parta, e non ha via d-uscita | **`H-STASH`** |
| **`[[H-STOP-CODA]]`** | che un turno finisca mentre la coda ha lavoro PRONTO: legge la coda, NOMINA il pezzo successivo, e non blocca due volte senza un commit nuovo | **`H-STOP-CODA`** |
| **`[[H-VALIDATORE]]`** | un indice mal formato, o con una voce persa | **`H-VALIDATORE`** |
| **`[[P-E10]]`** | una variabile in tabella SENZA la sua riga nel confronto tabella/banco, o NUOVA senza il punto della carta che la decide | **`P-E10`** |
| **`[[P-R1]]`** | ogni ramo del NUCLEO della fisica e- dichiarato col suo ruolo e il suo perche-, e i `default` nelle firme sono VIETATI (tetto zero) -- e il nucleo e- la CHIUSURA DEGLI IMPORT dalle radici, non una lista | **`P-R1`** |
| **`[[P-REG]]`** | una regola di gestione e- una VOCE, e le due sezioni delle regole SI GENERANO dall-indice: modificate a mano, RIFIUTATE | **`P-REG`** |
| **`[[P-TAB]]`** | un id di legge FUORI dall-ordine nel codice, l-import del modulo di una legge superata, un CONTO della tabella scritto a mano, o una SECONDA FONTE che non confronta -- e un-eccezione ORFANA fallisce anche lei | **`P-TAB`** |

> ### ⚠ **`0` di queste `22` NON HANNO NESSUN PRESIDIO che le faccia rispettare** *(`A9`)*. ### **E il numero esiste perche' <<chi la fa rispettare>> e' UN CAMPO: in prosa non si contava.** ### **IL DETTAGLIO:** `doc/REGOLE/par12.md`.

<!-- FINE REGOLE GENERATE par12.md -->
**LE VIE D'USCITA OBBLIGANO A DICHIARARE:** `[SENZA-RELAZIONE: …]` ·
`[SENZA-INDICE: …]` · `[CLAUDE-OLTRE-400: …]` · `[SENZA-FILE-CAMBIATI: …]` ·
`[SENZA-NON-TRACCIATI: …]` nel **messaggio**, ### **a INIZIO RIGA**; `# ESENTE-H-P5: …`
in un **commento del file**, **e** elencata in `doc/ESENZIONI_presidi.md`.

### ⚠ **IL LIMITE, per `A9`:** i hook non impediscono cio' che **non guardano**.

> **IL DETTAGLIO:** **`doc/REGOLE/par12.md`**.

## 13. LAVORARE NELL'ERA `2` — **che cosa si legge, e IN CHE ORDINE**

> ### ✅ **L'ERA `2` E' COMINCIATA** *(correzione del `2026-10-19`)*: la tabella ha **`12`
> voci, `3` di prova**, e nell'ordine girano **`7` leggi distinte in `14` posizioni**
> *(contato con `_genera.carica` e `composizione.ORDINE`)*. Prima diceva «`3` leggi, tutte
> `prova: true`»: ### **era vero quando fu scritto.**

**L'ORDINE DI LETTURA, e il perche' di ognuno:**

| | che cosa | perche' PRIMA di quello dopo |
|---|---|---|
| `1` | **`doc/PIANO_era2.md`** | dice **in che FASE siamo**, e ogni fase ha un **criterio d'ingresso**: leggere il resto senza sapere la fase e' **lavorare fuori ordine** |
| `2` | **`doc/ALBERO_era2.yaml`** | dice **quali decisioni sono PRESE**; una legge scritta prima della sua decisione e' **una decisione presa di nascosto** |
| `3` | **`primo_ordine/leggi/leggi.yaml`** | **l'UNICA fonte** delle leggi: il codice sotto `primo_ordine/termini/` **si genera**, e **niente si scrive a mano** |
| `4` | **`primo_ordine/config/prova.yaml`** | la configurazione e' **UNA**, e la riga di comando sceglie **SOLO IL FILE** |
| `5` | **`doc/COME_SI_AGGIUNGE_UNA_LEGGE.md`** | gli `8` passi dall'idea al referto, e **un collaudo LA ESEGUE** -- quindi **non puo' invecchiare in silenzio** |
| `6` | **`python csv/_suite_su_E.py`** *(lancia `primo_ordine/collauda.py` con `safe.directory=*` nel solo ambiente del processo: Luca 23:21)* | **un solo comando** per tutti i collaudi, **coi TEMPI**: oltre il budget e' **un SEGNALE, non un rifiuto** |

### ⭐ **E I DUE COMANDI CHE DICONO LO STATO, prima di toccare qualunque cosa:**

```
python csv/indice.py valida            # l'indice intero, e `P-ALB` dentro
python csv/_suite_su_E.py              # tutti i collaudi, coi tempi (= primo_ordine/collauda.py; E: non registra il proprietario)
```

### ⛔ **E UNA COSA CHE VALE SOLO NELL'ERA `2`: il generatore RIFIUTA.** Dimensioni
incoerenti, una simmetria dichiarata e non vera, un grafo non valido, un `default` in una
firma, un id corto: ### **non sono avvisi, sono rifiuti** -- e la cura e' **cambiare la
tabella**, non aggirare il controllo.

### ⛔ **SOLO TRIANGOLI** *([[DECISIONE-SOLO-TRIANGOLI]], Luca, `2026-10-23`)*: **ogni misura di fisica si fa sulla griglia a TRIANGOLI**; il quadrato
**solo come controllo di servizio ESPLICITO, mai come risultato.** ### 📌 **IL PIANO CORRENTE: `doc/PIANO_2D_3D.md`** *([[PIANO-2D-3D]], Luca, `2026-10-23`)*: **2D per le proprieta' locali del passo, 3D per le leggi globali.**

> **IL DETTAGLIO:** **`doc/REGOLE/par13.md`**.

## 14. I BINARI *(Luca, [M1159] 2026-11-28 11:59; [M1226] 12:26)*

I video e gli stati che si passano al guardiano o a Luca vanno sulla release **`media`** di GitHub, **mai nel repo**; il presidio dei
non tracciati e il `.gitignore` restano. Il nome del file porta l'etichetta davanti (`M0026_C_...`); gli aggiornamenti: stesso nome, `--clobber`.

> **IL DETTAGLIO:** **`doc/REGOLE/par14.md`**.

## 15. LA FISICA ACCESA *(Luca, [M1638] 2026-11-28 16:38)*

Ogni pezzo di fisica che Luca dichiara «aggiunto» RIMANE (oggi: chi dinamico, U(1), lapse, F0, nascite dove decise, toro, g_e = 0): **nessun pezzo si spegne
per far quadrare una soglia** -- se un test non e' misurabile si cambia il punto di partenza o la misura, mai la fisica, e la scelta va a Luca. Ogni
mandato con una corsa porta la riga «FISICA ACCESA: ...; spento: ...», e ogni carta o script dichiara in testa il tick e i pezzi accesi: una differenza e' FERMO.

> **IL DETTAGLIO:** **`doc/REGOLE/par15.md`**.

## 16. LA REGOLA DELLA FILA *(Luca, [M2130] 2026-11-28 21:30)*

A fine mandato, **prima del FERMO**, si guardano l'INDICE della posta (`guardiano/posta/INDICE.md` sul ramo `guardiano`, solo in lettura) e la relazione: se una lettera
gia' letta ha la precondizione soddisfatta, si prosegue con quella. **FERMO solo a fila vuota o in ATTESA DI LUCA:** il FERMO vuol dire «non ho niente da fare».

> **IL DETTAGLIO:** **`doc/REGOLE/par16.md`**.
