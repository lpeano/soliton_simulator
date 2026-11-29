# [M1330] LE TRE LETTURE A COSTO ZERO: L-A (IL GAS), L-B (IL CALORE COME GRILLETTO DI THETA), L-C2 (LA CURVATURA DELLE NASCITE) [[PROGETTO-MITOSI]]

*(DECISIONE DI LUCA 2026-11-28 13:30, la posta `2026-11-28_1330_M1330.md`; ripresa per ordine di Luca dopo `bfa421fb`. Scritto e committato PRIMA di ogni script e di ogni numero.)*

**FISICA ACCESA** *(le corse lette, nessun tick qui)*: chi dinamico, U(1), lapse, F0; le nascite accese in C, spente in S1 e S2; spento: niente.

## 1. LE PREMESSE DAL CODICE *(cosa credo prima di guardare, e cosa NON so)*

- **Theta** *(`csv/solitone/contatore.py`, `ritmo`)*: `Theta_a += pi (cs_i - cs_j)` a ogni tick, **FIRMATO**, senza rettifica; scatta a `|Theta| >= 2 pi`. Nelle corse senza nascite *(S1, S2)* non e' mai consumato.
- **Gli stati** *(dal disco)*: C = `M0026/C` *(0-16250)* poi `M0026/C_R3` *(16500-18000)*, ogni 250; il k 11500 e' prima della prima nascita *(11588)*. S1 = `M2034/coppia/d1L` *(6250-18000)*, `M1519/d1T` *(18250-31000)*, `M1519/d1T_r` *(30250-54000)*. S2 = `M1519/puntofisso_2M/giro_3r` *(0-6000, 25 stati)*. Tutti sullo stesso grafo di base *(26244 nodi, 78732 archi)* finche' non nasce niente.
- **I lobi** *(`due_corpi_fondo.corpi`)*: dal `centro_coppia` del meta, `dy < 0` e `dy >= 0`. **L'asse della coppia e' y.**
- **Le nascite di C** *(`C_R3/nascite.json`, 963)*: i nodi `i, j` *(l'arco diviso)*, `k, l` *(i vertici)*, `n` *(il nato)*, `m` *(il flip di R3)*.
- **NON so:** il periodo dell'oscillazione di R *(con gli stati ogni 250 puo' essere sotto-campionato)*; se S1 e S2 hanno la stessa norma *(si misura e si dichiara)*; se il vuoto lontano ha un Theta che cresce abbastanza da fare un rapporto sensato.

## 2. PROGETTAZIONE DEL RAGIONAMENTO *(le letture fissate QUI)*

### L-A, il gas *(`doc/referti_l2/m1330_LA_gas.py`)*
- `R(k)` come in `lettura_c4.stato` *(il raggio quadratico medio di `rho_psi` attorno a `toro.centro`; le righe copiate)*, per C e S1 a k 11500-18000 ogni 250 *(27 punti)*.
- **Il proxy, dichiarato:** l'energia dell'oscillazione e' la VARIANZA DI R ATTORNO ALLA TENDENZA *(H del corpo per tick non c'e' negli stati)*; per unita' di massa e' la stessa cosa, perche' la norma e' costante *(1.99e6 in `lettura_c4`)*. Se la frequenza cambia con R il proxy non e' l'energia: lo si scrive.
- **Le finestre:** NON sovrapposte di 5 stati *(1000 tick)*: 5 finestre da 11500. In ognuna, la retta di R su k; `E_osc` = la media dei quadrati dei residui; `R_med` la media. **Il fit:** `log E_osc = a - gamma log R_med`, minimi quadrati, l'errore di gamma dalla covarianza del fit. Accanto *(lettura, non il numero)*: le finestre scorrevoli di 5.
- **IL CASO NOTO** *(la soglia della posta: gamma = 2 entro il 5%)*: lo stesso campionamento *(gli stessi k)* su un gas sintetico: la tendenza di C *(la retta su tutta la corsa)* piu' `A (R/R0)^-1 sin(2 pi k / P)`, quindi `E_osc ~ R^-2`. **Per QUATTRO periodi** `P` = 600, 830, 1300, 2100 tick *(fissati qui)*: passa solo se TUTTI ridanno 2 entro il 5%. **Se fallisce: il metodo con gli stati ogni 250 non risolve gamma; FERMO su L-A** *(si committa il fallimento)* e si lavora la coda *(L-B)*.
- **Si scrive:** gamma con la barra per C; per S1 *(R fermo)* gamma e se e' coerente *(l'intervallo di log R e' stretto: si dice quanto)*.

### L-B, il calore come grilletto *(`doc/referti_l2/m1330_LB_calore.py`)*
- **(B1)** S1 caldo = `M1519/d1T` *(18250-31000, come la posta)*; S2 freddo = `giro_3r` *(0-6000)*. Per ogni coppia di stati consecutivi *(250 tick)*: per arco `|DTheta| / 250`; il raggio dell'arco = la media dei raggi dei due capi dal centro di `rho_psi` dello stato di prima. Anelli di 4. Per anello e per coppia di stati: la mediana e il 90 percentile; poi la media sulle coppie e l'errore *(dev. std / sqrt(n))*. **Il rapporto caldo/freddo** per anello, con l'errore propagato. La norma di S1 e S2 si stampa.
- **IL CASO NOTO B1:** negli anelli con `r > 3 R` *(R di S1, primo stato)* il rapporto della mediana e' 1 entro 2 sigma. Se non lo e': si scrive, e il resto di B1 si legge come lettura con quel difetto dichiarato *(il vuoto lontano NON e' uguale nel caldo e nel freddo)*. **Non e' un FERMO:** e' la scoperta della posta stessa, non uno strumento rotto. **Prima** di questo: il caso noto dello strumento, l'arco in un anello sintetico *(una Theta inventata con DTheta noto per anello: il rapporto ridato al bit)*.
- **(B2)** dentro S1 *(`d1L`, 6250-18000)*. **Il bersaglio:** gli archi con `|Theta(18000)| > 2 pi` *(DEVE: sono 1596, il numero della posta)*. **Le due parti**, per arco, dagli incrementi fra stati consecutivi: MEDIA `|mean(DTheta)| / (250 pi)` *(la differenza media di cs fra i capi)* e FLUTTUANTE `std(DTheta) / (250 pi)`.
  - **(B2-p) LA LETTURA PRINCIPALE, predittiva:** le due parti su `[6250, 12000]`, il bersaglio a 18000. **Perche' non tutta la corsa:** con Theta firmato, `Theta(18000) - Theta(6250)` E' `n * mean`: sulla corsa intera la media predice per costruzione *(circolare)*.
  - **(B2-c) accanto, la lettura letterale su `[6250, 18000]`**, dichiarata circolare per la media.
  - **AUC** di ciascuna parte per il bersaglio, e **Spearman** contro `|Theta(18000)|` su tutti gli archi.
- **I CASI NOTI B2** *(sintetici, stesse forme: 78732 archi, gli stessi incrementi e le stesse finestre; il bersaglio = il 2% piu' alto di |Theta| finale, come 1596/78732)*:
  - **solo deriva** *(derive diverse per arco, rumore uguale)*: AUC media >= 0.95, AUC fluttuante in `[0.45, 0.55]`;
  - **solo rumore** *(firmato, a media zero: Theta firmato non ha rettifica; ampiezze diverse per arco)*: AUC fluttuante >= 0.70 e almeno 0.10 sopra quella della media. **Perche' non «tutto e niente»:** una passeggiata a caso non si predice esattamente nemmeno conoscendo sigma, e la media stimata su n incrementi vale circa sigma/sqrt(n), quindi un po' predice anche lei. Le soglie sono scritte qui, prima.
  - **Se uno fallisce: FERMO su B2.**

### L-C2, la curvatura delle nascite *(`doc/referti_l2/m1330_LC2_curvatura.py`)*
- I gradi `g` per nodo da `ii, jj` *(gli stati cresciuti)* o dal grafo di base *(k 11500)*. Il deficit `delta = (6 - g) * 60 gradi`.
- **DEVE (Gauss-Bonnet sul toro):** `sum (6 - g) = 0` ESATTO *(interi)* a OGNI stato da 11500 a 18000; e `E = 3 V`.
- **I CASI NOTI:** il grafo di base: tutti i gradi 6, i dipoli zero; **DEVE FALLIRE:** il grafo di base con un arco tolto da' `sum (6 - g) = +2`.
- **Le letture** *(ogni 1000 e a 18000)*: la distribuzione dei gradi; per lobo la carica `Q = sum delta` e il dipolo `p = sum delta * d` *(`d` lo scarto dal `centro_coppia`)*, il suo angolo con l'asse y; se `Q != 0` il dipolo dipende dall'origine, e lo si scrive.
- **Per nascita** *(le 963)*: l'ASSE della nascita, da `n` al punto medio di `k, l` *(«il nato positivo, k e l negativi»)*, e il suo angolo con l'asse y in `[0, 90]` gradi. **Allineato** = sotto 30. **Isotropia:** un terzo per terzo *(sotto 30, 30-60, sopra 60)*. In piu' il dipolo dai gradi *(i nodi `i, j, k, l, n, m` nel primo stato salvato dopo la nascita, contro `n`)*, con il limite dichiarato: altre nascite nei 250 tick cambiano i gradi.

**COSA MI FAREBBE FERMARE:** un caso noto che fallisce *(FERMO sul suo pezzo, e la coda continua: `L-DOPO-STOP`)*; Gauss-Bonnet che non torna su un grafo cresciuto *(il grafo non e' piu' una triangolazione: FERMO e si scrive al guardiano)*; il conto 1596 che non torna *(lo stato non e' quello della posta)*.

## 3. TODO DEL NEXT STEP
1. Questo task history: commit e push, PRIMA.
2. `m1330_LA_gas.py`: commit; poi il referto `m1330_LA_gas.txt` e la relazione: commit.
3. `m1330_LB_calore.py`: commit; poi il referto e la relazione: commit.
4. `m1330_LC2_curvatura.py`: commit; poi il referto e la relazione: commit.
5. Le previsioni del guardiano contro i numeri, nella relazione.
6. Poi [M1346] *(il suo task history PRIMA)*, poi [M1401]; poi FERMO.

## ANNOTAZIONE *(2026-11-29, [M2235], DECISIONE DI LUCA 2026-11-28 22:35)*
- **B2 non eseguita: B1 risponde.** Il caso noto «solo rumore» era caduto *(`6eda136e`)*, quindi su S1 B2 non ha mai dato un numero valido. Luca la chiude: nel caldo Theta cresce piu' piano *(B1, `0.62` al centro)*, il grilletto e' il gradiente statico e il predittore t non serve.
- **Il referto `m1330_LB_calore.txt` non si ritocca a mano:** e' l'uscita dello script al suo blob. La riga sta qui e nella relazione.
- **L-A:** la corsa con R a ogni tick si fa A FINE FASE 0 della stella del trasloco *(`doc/TODO_fase0_trasloco_3D.md`)*; non adesso.
