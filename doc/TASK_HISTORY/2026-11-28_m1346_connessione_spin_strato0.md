# [M1346] LA CONNESSIONE DI SPIN, STRATO 0: CARTA, VERIFICHE A E B, `connessione_spin.py` ISOLATA, CS1-CS6, LA CARTA DELLO STRATO 1 [[PROGETTO-MITOSI]]

*(DECISIONE DI LUCA 2026-11-28 13:46, la posta `2026-11-28_1346_M1346.md`; ripresa per ordine di Luca dopo [M1330]. Scritto e committato PRIMA di ogni script e di ogni numero. **Nucleo intatto: `primo_ordine/` non si tocca; nessuna corsa; nessun lancio.**)*

**FISICA ACCESA:** nessuna corsa. Le verifiche leggono il nucleo e chiamano il motore in memoria *(un passo su una scena piccola, fuori dal repo dei dati)*; la funzione e' isolata e nessuno la chiama.

## 1. LE PREMESSE DAL CODICE *(del guardiano; confermate o smentite con la funzione)*

- **CONFERMATA:** `geo.U` e' `(m, 2, 2)`; lo spostamento `alpha I + beta S_U` usa `U` e `U^dagger` come matrici 2x2 PIENE *(`flussi_parziali.hop_psi`: einsum `aij`/`aji`; `motore_numba.k_hop`: i quattro elementi uno per uno)*.
- **DA CORREGGERE:** «`bande.py` controlla `det U = 1`». In realta' `controllo_C_completa` MISURA `mean |det U - 1|` *(`det_meno_uno`)* e non lo impone. Con `U = e^{ieA} I` il determinante e' `e^{2ieA}`, non 1.
- **CONFERMATA, E UNA TRAPPOLA PER LO STRATO 1:** `csv/_u1_prototipo.scrivi_U` scrive `U00 = U11 = u`. `R = exp(-i omega sigma_z / 2)` e' DIAGONALE ma con `U00 != U11`: **`scrivi_U` cosi' com'e' CANCELLEREBBE R.** Nello strato 1 servira' scrivere il prodotto `u R`. Lo stesso vale per il candidato delle nascite *(`mitosi_regola_v2.candidato`: `U3` con la sola diagonale `u`)*.
- **SMENTITA come scritta:** «`ori_cicli` = l'ordine ciclico dei vicini per nodo». **E' la lista dei TRIANGOLI ORIENTATI** *(`campo_orientato.CampoOrientato.ori_cicli`: i cicli canonici, ordinati)*. L'ordine ciclico dei vicini di un nodo si RICAVA: in un triangolo orientato `(a, b, c)`, attorno ad `a` il vicino `c` segue `b`.
- **`geo.n`** *(`csv/_triangoli.versori`, la scena di C)*: per estremita', il versore NEL PIANO *(z = 0)* dal nodo verso il vicino. Sul reticolo di base coincide con le posizioni *(gli archi 0, 1, 2 del nodo 0: (1, 0), (-0.5, 0.866), (0.5, 0.866))*.
- **IL CONTO CHE CAMBIA CS3** *(mio, dalla definizione della posta, prima dei numeri)*:
  - **Che cosa vale.** Con `phi_v(w_k) = 2 pi k / g_v` e `omega_ij = phi_i(j) - phi_j(i) - pi`, il vettore trasportato attorno a un triangolo orientato `(a, b, c)` ruota di `2 pi sum_{v in t} (1/g_v - 1/6)`. **La curvatura sta sulle FACCE:** un nodo di grado g la distribuisce in parti uguali sui suoi g triangoli.
  - **L'olonomia attorno a un nodo** *(il giro dei vicini, che racchiude la stella di v)* vale `hol(v) = delta_v + sum_{w ~ v} (2 / g_w) delta_w`, con `delta = (6 - g) pi / 3`.
  - **Quindi `hol(v) = delta_v` SOLO se i vicini hanno tutti grado 6.** La somma su tutto il toro e' comunque 0, perche' `sum_v sum_w (2/g_w) delta_w = 2 sum_w delta_w = 0`.
  - **Il CS3 letterale** *(«su tutti i nodi di `stato_018000`, l'angolo = delta»)* **DEVE fallire dove i difetti si toccano.** A 18000 i nodi `n, k, l` di ogni nascita sono vicini.
- **IL RIFERIMENTO DI OGNI NODO** *(la gauge; la posta: «la fase del riferimento fissata da un vicino»)*: il vicino il cui versore `geo.n` ha l'angolo piu' vicino a 0 *(sul reticolo di base: quello lungo (1, 0))*.
  - **Perche' questo:** coi riferimenti allineati, sul regolare `omega = 0` ESATTO e `R = I` al bit *(CS1)*. Con un riferimento puramente combinatorio *(il vicino di indice minimo)* R non sarebbe I: sarebbe una gauge pura, con l'olonomia identica *(CS4)*.
  - **Il piano entra SOLO qui,** nella scelta della gauge, che non cambia l'olonomia.
- **Gli angoli come frazioni intere:** `omega / 2 pi = (k_i g_j - k_j g_i) / (g_i g_j) - 1/2`, ridotto in `(-1/2, 1/2]` IN ARITMETICA INTERA. Cosi' lo zero e' esatto.
- **SU(2) contro SO(2):** l'olonomia come rotazione e' definita modulo 2 pi; come elemento di SU(2), modulo 4 pi *(il segno: la struttura di spin)*. **Il confronto di CS3 e' sull'angolo SO(2);** il segno SU(2) si stampa come lettura.
- **NON so:** se il vuoto `phi` e `chi` toccano `U` in un posto che non ho letto *(la verifica A lo cerca)*.

## 2. PROGETTAZIONE *(le letture fissate qui)*

- **S0-1, la carta** *(`doc/CARTA_mitosi.md`, la sezione «La connessione di spin, strato 0»)*: le premesse sopra con le funzioni; la definizione; il verso *(il giro antiorario dei triangoli orientati; l'angolo di olonomia = la rotazione del vettore trasportato = `- sum omega`)*; che cosa resta identico; le mie previsioni.
- **S0-2, la verifica A** *(`m1346_verifica_A.py`)*:
  - la tabella per funzione: generica o assume;
  - **in piu' una sonda numerica:** una scena a triangoli piccola *(`csv/_triangoli.scena`)*, `U` = una SU(2) casuale per arco per `e^{i theta}`, 20 passi del tick di materia del motore *(`composizione`)*. **DEVE:** la norma di psi conservata entro 1e-12. **DEVE FALLIRE:** una `U` NON unitaria la rompe *(o il motore la rifiuta: `Geometria` la controlla)*.
  - Se qualcosa assume: FERMO.
- **S0-3, la verifica B** *(`m1346_verifica_B.py`)*: sul reticolo di base della scena di C, le direzioni intrinseche `(cos, sin, 0)` di `2 pi k / g` dal riferimento contro `geo.n` per estremita'. **DEVE: entro 1e-15.** **Sul grafo cresciuto** *(`stato_018000`)*: la stessa differenza, come lettura; li' il piano e la geometria intrinseca si separano.
- **S0-4, `doc/referti_l2/connessione_spin.py`** *(fuori dal nucleo; nessuno la chiama; un collaudo a parte, `connessione_spin_noto.py`)*: `R_archi(ii, jj, ori_cicli, geo_n) -> (m, 2, 2)`. **Si scosta dalla firma della posta** *(`R_archi(ii, jj, ori_cicli)`)*: `geo_n` serve per la gauge di CS1, ed e' dichiarato.
  - **(CS1)** il regolare: R = I al bit; quindi `U = e^{ieA} R` uguale alla `U` di oggi al bit.
  - **(CS2)** `stato_018000`: R != I solo sugli archi che toccano un nodo di grado != 6. Il conto, e la frazione sul totale.
  - **(CS3)** in tre parti:
    - (a) i casi modello, una stella di grado 5, una di 7 e una di 6 con i vicini di grado 6 *(sui nodi isolati di `stato_018000`)*: 60, -60, 0 gradi entro 1e-12;
    - (b) su `stato_018000`, i nodi coi vicini tutti di grado 6: `hol = delta` entro 1e-12;
    - (c) su TUTTI i nodi: `hol = delta_v + sum (2/g_w) delta_w` entro 1e-12, e la somma su tutto il toro = 0.
    - **Il CS3 letterale su tutti i nodi si stampa** col numero dei nodi dove fallisce, **previsto prima.**
  - **(CS4)** ruotare il riferimento di un nodo *(far partire il suo ordine da un altro vicino)* cambia R solo sugli archi del nodo, per `exp(-+ i alpha sigma_z/2)` ai due capi, e l'olonomia non cambia.
  - **(CS5)** `R^dagger R = I` e `det R = 1` su tutti gli archi.
  - **(CS6, DEVE FALLIRE)** col segno di omega sbagliato su un verso *(`R_ji = R_ij` invece di `R_ij^dagger`)*, l'olonomia attorno al grado 5 e' 0 o comunque diversa da 60.
- **S0-5, la carta dello strato 1** *(solo carta)*: le tre corse della posta, con le mie previsioni; la trappola di `scrivi_U`; la coerenza di `geo.n` *(S0-3)*.

**COSA MI FAREBBE FERMARE:** un pezzo del nucleo che assume U diagonale *(S0-2)*; CS1, CS4, CS5 o CS3 (a)-(c) che falliscono *(FERMO su S0-4)*; CS6 che passa *(il controllo negativo non distingue)*.

## 3. TODO
1. Questo task history: commit e push.
2. S0-1 la carta: commit.
3. S0-2: lo script; poi il referto: commit ciascuno.
4. S0-3: lo script; poi il referto.
5. S0-4: la funzione e il collaudo; poi il referto.
6. S0-5 la carta dello strato 1: commit.
7. Poi [M1401] B-0, col suo task history prima; poi FERMO.
