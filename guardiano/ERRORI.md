# Il registro degli errori del guardiano

**Ultimo numero: 272** (2026-11-29, 20:50). Il conto è cumulativo e non torna indietro. Una sessione nuova riparte dall'ultimo numero di questo file (la copia nel progetto Claude, `claude/ERRORI_del_guardiano.md`, è la stessa).

Regola: ogni errore del guardiano si dichiara a Luca con il suo numero, nel momento in cui lo si scopre; qui si registra con data, numero e una riga. Le previsioni mancate non sono errori (hanno la loro percentuale); lo sono le affermazioni false, i criteri sbagliati, le convenzioni scambiate, le cose dette senza averle lette.

## Dal 223 (22–24 novembre 2026)

| n. | data | errore |
|---|---|---|
| 223 | 22/11 | detto che chi-mattone-v2 era finita (era la corsa vecchia) |
| 224 | 22/11 | proposta una prova (coniugare lo stato) che non provava niente |
| 225 | 22/11 | criterio K3 col segno dato per scontato |
| 226 | 22/11 | zero della V3 sbagliato (corretto da CC: 1,103) |
| 227 | 22/11 | doppia copertura descritta come raddoppio dello spettro (è il mezzo angolo) |
| 228 | 22/11 | «lo zero simmetrico non l'abbiamo mai cercato» (è nel nucleo dall'8/11) |
| 229 | 22/11 | non previsto che v_max del solitone > banda fosse reale |
| 230 | 22/11 | θ dei pezzi liberi e dτ della non linearità creduti manopole separate |
| 231 | 22/11 | criterio K-T ±30% attorno a w(500) nel transitorio |
| 232 | 22/11 | controllo negativo del fondo dimenticato |
| 233 | 22/11 | «esiste un mattone sotto il fondo» scritto prima del controllo negativo |
| 234 | 22/11 | carica di U detta σ_z (è ρ) |
| 235 | 22/11 | riferimento della coppia preso da uno stato diverso |
| 236 | 22/11 | K3 della tenuta lunga misurava il respiro, non lo scioglimento |
| 237 | 22/11 | soglia di stazionarietà 1e-6 fuori scala |
| 238 | 23/11 | ω contata in assoluto invece che dal vuoto (lo specchio) |
| 239 | 23/11 | Pound–Rebka della luce mal posto; [M1633] ritirato |
| 240 | 23/11 | «il fondo della banda» letto come minimo dello spettro invece del fondo a K |
| 241 | 23/11 | nascite credute da k 0 (sono tutte dopo k 35976) |
| 242 | 23/11 | 6 gradi di libertà per nascita invece di 12 |
| 243 | 23/11 | la ripresa P8 fino alla nascita è una corsa, non «solo lettura» |
| 244 | 23/11 | sospettato CC di iniziativa su [M1658] 1b/1c/(iii): il mandato era mio, dimenticato dopo il taglio del contesto |
| 245 | 23/11 | `git ls-tree -l` su un clone senza blob (fetch dell'intero albero) |
| 246 | 23/11 | previsione «orologio come N in V3 e non in V2» copiata dalla cima senza specchiarla |
| 247 | 23/11 | tenuta a L 162 chiesta come robustezza: la scena era già L 162 |
| 248 | 24/11 | lo slogan della cima («va dove l'orologio accelera») riusato per il fondo, dove è falso |
| 249 | 24/11 | la convenzione dell'orologio di CC (Δ dal vuoto) detta ragionevole senza accorgersi che non era quella della cima: un fattore 6 scambiato per fisica |
| 250 | 24/11 | criterio «solo 5 file» applicato al ramo mitosi (che ne ha 9 propri) |
| 251 | 24/11 | criterio del periodo del respiro (minimi su w ogni 100) ingenuo: prende le increspature |
| 252 | 24/11 | criterio v3 (due minimi lisciati) non verificato sulla serie: un solo minimo, ripiego fuori dal giro |

## Prima del 223
I numeri 1–222 sono nelle sessioni di settembre–novembre; il dettaglio non è stato riportato qui. Si ricostruisce da RELAZIONE_PER_CLAUDE.md e dai documenti `claude/*` del progetto.

## Errori ricorrenti (per non rifarli)
- Misurare con precisione la cosa sbagliata: convenzioni (238, 249), finestre (236), scene (247).
- Scrivere il verdetto prima del controllo negativo (232, 233).
- Scrivere un criterio senza guardare la serie su cui si applica (231, 237, 251, 252).
- Credere al riassunto del contesto invece che al log (244).
- n.253 (2026-11-25 04:14) — [M0137] criterio B: «chi NON si media, si riparte da (psi medio, chi, pi) di fine giro». Il respiro è un modo accoppiato psi-chi (periodo ~2500): lasciare chi con il suo impulso rimette in moto l'oscillazione a ogni giro. Corretto in [M0414] (chi medio, pi = 0).
- n.254 (2026-11-25 04:14) — [M0137] criterio B: il periodo da w lisciata 500 con P = 2(k_min - k_max), già errore n.251, riusato: nel giro 2 ha dato P 200 con il massimo al bordo, e la media di psi è stata fatta su 200 tick. Corretto in [M0414] (P dai picchi di max|chi|(k)).
- n.256 (2026-11-27 00:24) — [M2034] criterio C: w entro il 5% per finestra di 500, dodici ore dopo aver dichiarato (D di [M0414]) che il respiro di w è un modo normale a ±20% con periodo 2500. Il riferimento fallisce il proprio criterio (0 su 12). Corretto in [M0024] (w sul periodo).
- n.257 (2026-11-27 01:06) — [M0024] D2': «nello stesso verso» al posto di «nello stesso intervallo»: una caduta 80 volte la deriva, nel verso opposto alla deriva, è finita «non distinguibile». CC ha applicato alla lettera e segnalato. Corretto in [M0106].
- n.258 (2026-11-27 01:06) — [M0024] K4': soglia |Delta H| < 1e-12 con H del vuoto puro 1,2e-10: sotto il pavimento dell'arrotondamento; CC l'aveva previsto. Corretto in [M0106] (la norma come criterio).
- n.259 (2026-11-27 14:33) — Il video didattico dell'esagono fatto sul nido d'ape (3 vicini) invece che sul reticolo triangolare (6 vicini, la moneta a sei vie, A2 = (-1/2, sqrt3/2)). Corretto da Luca, rifatto.
- n.260 (2026-11-27 15:22) — git ls-tree -l sul clone senza blob: l'errore n.245 rifatto identico. Fermato dopo 120 s.
- n.261 (2026-11-27 22:18) — Detto due volte, con sicurezza, che Theta sommato su un giro chiuso è l'olonomia del tempo (l'elica di Deser-Jackiw-'t Hooft) e che la mitosi «scarica» la non chiusura del tempo. Falso: la somma su un giro delle differenze di una funzione dei nodi è identicamente zero; Theta accumula nel tempo su UN arco. In più: la composizione palindroma cancella gli errori dell'integratore, non le proprietà della geometria; non risponde a Einstein. La risposta vera: la scala di W sta solo nel tempo ed è un potenziale (chi scalare): integrabile, nessun secondo effetto di orologio, e nessun gravitomagnetismo. Corretti: [M-GM] (P4, P5 tolte), la stella polare H10, CODA.md voce 14; il post Itaca «Il giorno in cui ho discusso con Einstein» NON pubblicato, da riscrivere.
- n.262 (2026-11-27 23:12) — L'etichetta [M2245] riusata (era già del 24/11, il d/dy lungo y). CC l'ha distinta con «(27/11)». Regola da ora: un'etichetta già usata porta il giorno ([M2245-27]); il guardiano controlla con git log --grep prima di assegnarla.
- n.263 (2026-11-28 00:21) — In [M-GM], [M0016] e nella stella polare H10: «A è a zero e U non ha un'equazione del moto». Falso: il campo U(1) ha spinta/deriva/energia magnetica/Gauss (csv/_u1_prototipo.py, porto) e gira in ogni corsa con chi. Avevo letto la condizione iniziale («A = 0, E da Gauss») come dinamica assente, dopo aver avuto il codice davanti. Il vortice di t120 è morto con A acceso: P1 già risposta NO. [M-GM] ritirato salvo P3; H10 da correggere.
- n.264 (2026-11-28 01:10) — [M0037] G disegnato senza il fondo: il vuoto fresco era messo per ULTIMO, come curiosità, e invece è il riferimento. Risultato: Phi = ±pi su OGNI placchetta già nel vuoto a riposo (il vuoto di phi è uno stato a flusso pi, frustrato), quindi negli stati con l'oggetto Phi è saturo (rms 2,6–2,9 su un massimo di 3,14) e la correlazione con eB misura il rumore del wrap, non la fisica. La variabile giusta era la DEVIAZIONE dal fondo, wrap(Phi − Phi_vuoto). Previsione mia «rms Phi piccolo ma non zero» e quella di CC «zero» sbagliate tutte e due. Inoltre: max|eB| ~1e-6 con max|A| ~1e3 in tutti e tre gli stati: A è quasi puro gauge (la corrente di psi è irrotazionale, il vento è radiale: A5), quindi il verdetto onesto non è NO ma «non misurabile con B». Il mandato ha prodotto comunque due fatti: il flusso pi del vuoto e l'A puro gauge.
- n.265 (2026-11-28 02:10) — [M0141] K2 «la carica totale dell'aggregato è zero entro 1e-9»: falso per la carica U(1) (e·rho_psi è la massa, positiva per tutt'e due i triangoli) e vuoto per la sorgente di Gauss (somma zero per costruzione). La carica che si annulla è quella topologica (giri +1 −1). Corretto da CC in 6d61b104; K2 controlla i giri e stampa le altre due.
- n.266 (2026-11-28 10:51) — [M1013] DECISIONE 1: la cura (rifiutare la nascita) proposta prima della diagnosi, con una premessa falsa («come gli altri casi di rifiuto già previsti»: nella regola non ce n'è nessuno, grep di CC). Un rifiuto avrebbe soppresso le nascite dove il reticolo è più fitto, cioè la quantità che C misura. Luca ha dubitato, CC ha letto il codice: l'illegalità è nel FLIP dopo la nascita, non nella nascita. Corretto con [M1056]: R3, si scarta il lato, la nascita resta.
- n.267 (2026-11-28 11:59) — [M1058] H-1: soglia «3σ dello scarto da π nel vuoto fresco» scritta sapendo dal referto di G che nel fresco lo scarto è esattamente zero: soglia nulla, lettura degenere. CC l'ha eseguita e dichiarata degenere (errore anche suo, di progetto). Corretto con [M1205]: la premessa è il fatto del buco di φ, senza soglia.
- n.268 (2026-11-28 12:23) — Detto a Luca che il conto della parità rende la sua idea «un teorema del reticolo» (la coppia conserva il segno del cammino, il nodo singolo no). Il segno del cammino confronta con l'arco TOLTO, che dopo la nascita non c'è: non è un osservabile del grafo cresciuto; e nel fresco ogni arco ha s = −1, per cui anche il nodo singolo con la regola d'arco ridà il vuoto a π esatto (CC, 53d8b08b). La coppia non è necessaria per il flusso; l'invisibilità è una proprietà dinamica. Corretto con [M1233]: CP2 due volte.
- n.269 (2026-11-28 13:51) — [M1333] (b6) scritta come «le estremità di n e m ereditano dal lato del nodo t»: dà il prodotto di due estremità uguali di t, lo stesso inciampo della media allo specchio; CP-flip fallisce 8 su 8. La lettura giusta, già usata per la coppia (D1): l'arco girato eredita l'arco tolto, n da t e m da u. Trovata da CC con la sonda. Corretto con [M1353].
- n.270 (2026-11-28 16:30) — [M1058]/[M1226] D7: per CP2 ho scritto «il tick di C» ma con una clausola di ripiego mia: se non coincideva al bit con il tick del vuoto puro, CP2 col vuoto puro (χ = 0 fermo). Sapevo che χ deriva nel vuoto per c0 (l'avevo previsto in CP0) e la soluzione giusta era partire dal vuoto in equilibrio (χ_eq), non spegnere χ. Contro la regola di Luca del 27/11 «tutta la fisica accesa». Luca se n'è accorto (15:04); corretto con [M1506] (CP2-χ). Costo: quattro corse corte e ~40 minuti.
- n.271 (2026-11-29 14:16) — [M1233-29] Parte I: premessa «il vuoto usa Grover puro, θ_v = π, e la banda piatta viene da lì». Dal codice il Grover del vuoto è G(θ) con θ = π s N, s = 0,15: quasi identità. La tabella su θ_v ∈ {π, 0,9π, …} riduceva l'angolo nel verso sbagliato. Trovato da CC (26c45fef). Corretto con [M1420]: l'asse è s_v.
- n.272 (2026-11-29 20:50) — [M1735] etichetta già usata il 28/11 senza il giorno (la regola del n.262); CC l'ha presa come [M1735-29].
