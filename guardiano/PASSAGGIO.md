# Lo stato in volo (per una sessione nuova del guardiano)

Aggiornato: 2026-11-24, 23:50.

## Dove siamo
- Rami del Cantiere: `lapse-u` (nucleo ricongelato il 22/11; l'oggetto al fondo a K) e `mitosi` (lapse-u fuso dentro il 24/11, 13:40). Nucleo: 5 file su lapse-u, 9 su mitosi (vedi SKILL.md).
- L'oggetto al fondo a K (il punto fisso del giro 4, [M1932], respiro 6,8%, w 10,9, m* +18,9 in tre misure): orologio come N in V2; caduta VERSO il tempo lento; la legge a = −∇ω/m* vale all'1% nella prima finestra (gradiente pesato, convenzione della cima), per l'oggetto compatto e per quello fermo largo 11; K cala nel tempo (1,00 → 0,89 → 0,77) uguale per forme, scale, velocità; la rampa lo attenua (0,83) ma non lo toglie; le onde di ritorno di ψ NON lo spiegano (norma lontana 3e-4).
- Il vento del vuoto ([M2245], 22:59): in V2 il vuoto φ (ω −0,471) cade nel gradiente di N con v_φ = ω_φ k ⟨dN/dy⟩ entro il 7% (28,8σ), 7–14 volte la velocità dell'oggetto; non si ammassa. Nel seno dipinto. Nel modello intero (χ dalla materia) è in corsa: [M2330] due oggetti del fondo con χ vero (d1), senza (d2), uno solo con χ (d3), 6000 tick, stati ogni 250; previsioni nel mandato.
- Lo specchio è chiuso (V3 etichetta, 5σ). E(p): newtoniano fino a un terzo di c, poi si spezza. Eötvös: 0,11 sull'intera corsa, 0,01–0,02 nella prima finestra.
- Idee in attesa (stella polare, MAPPA sez. 6): H1 elemento/aggregato; H2 somma di configurazioni; H3 mitosi come assorbitore; H4 la fiammata delle nascite come scarica del toro. Condizione per tutte: prima il freno.

## Decisioni di Luca in vigore
Un solo lanciatore (coda_m1446.py); nessuna gestione nuova senza «DECISIONE DI LUCA (hh:mm)»; F0 predefinita; niente era 3; il bordo assorbente spento (toro, g_e = 0); il guardiano scrive solo sul ramo `guardiano` ([M2345]); la diagnosi delle retroazioni si fa nel modello intero, non sul seno (24/11, 23:27).

## Pendenti
- [M2330] in corsa (fine ~01:00): leggere d1/d2/d3.
- La decisione sullo zero del vuoto (V2 fa cadere il vuoto; lo zero vero no): rimandata a dopo [M2330].
- Le schede [M1751] (cadute quattro volte): contesto pulito, prova a secco.
- [M1739-E2] la deriva dell'energia senza nascite: mandato a parte.
- Il post Itaca «Il Big Bang era un gong» (scritto, non so se pubblicato); il documento «La materia al fondo a K» nel progetto Claude (artefatto Docs, aggiornato al 24/11 sera).

## Aggiornamento 2026-11-25 01:40
- [M2330] chiuso: d1 si avvicina (63,46 -> 8,47), d2 no; vento radiale verso l'oggetto cresce; ma la coppia era a 63,46 in diagonale (A2) e chi partiva fuori equilibrio (-9,4 -> -150, oscilla), respiro 0,90: numeri non quantitativi.
- [M0105] eseguito via posta (137baaf9) e portato su lapse-u (33737d2d): la posta funziona.
- [M0137] in posta (DECISIONE DI LUCA 01:37): punto fisso con chi acceso, poi coppia a (+24,+48) = 41,57 lungo y; criterio C 10%/10%/3 giri.
- Il coordinatore in Python: progetto a parte, Luca lo vedra' poi.

## Aggiornamento 2026-11-25 09:25 (sospensione)
- [M0414] fatto: l'oggetto con chi esiste (w 4,5, omega 0,0833, pozzo -102 +-4), con un modo normale Omega_b = 2 pi / 2500 (D). Cinque previsioni su cinque dalla parte giusta.
- La coppia dal giro 3 NON si compone: il vuoto del giro 3 non e' a phi_v (|a| 0,019, residuo 52; chi lontano -24). Via decisa da Luca (09:25): psi e chi dal giro 3, phi FRESCO; d3' controllo; lettura solo sulle finestre con w, omega entro 5% del giro 3.
- [M0237] mitosi: H cala lungo la fiammata e va nelle nascite (H + E_persa costante); K3, K4 falliti, pezzi 3-4 fermi (D1: provenienza di MITOSI; D2: residuo senza rho).
- Le corse della rampa [M0137] pezzo 6 (d1', d2', d3' in rampa, chiuse 05:23) esistono ma sono fuori mandato: non lette.
- Repo: 4860 commit, 1,07 GB su GitHub, RELAZIONE 27.500 righe: un mandato di gestione (binari fuori da git, RELAZIONE per mese) da proporre a coda vuota.
- Il postino non interrompe: il «leggi la posta» viene eseguito a fine passo (la rampa e' partita 1 minuto dopo il comando).

## Aggiornamento 2026-11-27 09:51 (chiusura)
- La coppia nel modello intero ([M2034-B], [M0024], [M0106]): d1' (chi on) 41,57 -> 6,80 (k 3230) -> 27,87 (k 5020) -> 21 (k 6000): sistema legato, oscillazione radiale; d2' (chi off) +1,50 VIA. VERSO 8 / VIA 4. omega dei corpi segue il pozzo (0,0755 a chi -191).
- Il vuoto non propaga increspature ([M2053]): banda piatta allo zero simmetrico, c_phi ~ 0: una luce sola (quella della materia). L'anisotropia -8% e' rumore.
- chi contro phi ([M2048]): phi NON porta il lapse (Spearman 0,20 / 0,24, segno che cambia con l'anello). La via «N dal vincolo di Poisson» resta (E del TODO).
- Il vuoto del giro 3 ([M2034-A]): non svuotato (1,03), corrente radiale verso l'oggetto, chi -22 a d 75-90 (il pozzo riempie il toro: portata 100 > raggio).
- Mitosi: H cala lungo la fiammata e va nelle nascite; MITOSI viene da mitosi_rami.py; la soglia 2 pi e' strutturale (pi ingolfa, 4 pi non e' misurato); il vuoto puro con le nascite accese: 0 nascite in 6000 tick.
- Errori del guardiano: n.253-258 (vedi ERRORI.md). Previsioni della settimana: circa meta' giuste; le sbagliate con contenuto: vuoto svuotato (no), c_phi > c_psi (no: c_phi 0), chi da phi vicino all'oggetto (no), d2' VERSO (no: VIA).
- Il TODO per la sessione successiva e' in [M0951] (A coppia lunga e Keplero 2D, B vento a due corpi, C mitosi: ritmo, vuoto con lapse, a(k); D semine e passo; E N-vincolo; F gestione repo).

## Sospensione 2026-11-27 18:30 (riavvio del PC, C: pieno) — IL TODO PER LA RIPRESA
Stato: S1 (corsa libera del corpo fuso) caduta a k 31000 (ultimo stato M1519/S1/stato_030750); S2 (punto fisso 2M) caduta a 2 giri su 3; causa: impegnabile esaurito, C: a 0 MB. Il repo principale (5,4 GB di .git) sta ancora su C:\Users\lpeano\soliton_simulator; i worktree su E: puntano li'. CC FERMO, non puo' leggere la posta ne' committare finche' C: non ha spazio. Il suo riscontro delle 18:26 NON e' nel repo (lo scrive dopo).
Alla ripresa, nell'ordine:
1. Luca: C: con spazio (dopo il riavvio); se possibile il file di paging su E:.
2. CC: «leggi la posta» -> [M1824] (la ripresa di S1 da 30750 e S2 dal terzo giro, con l'impegnabile letto prima; il referto dei giri 1-2 committato subito).
3. Gestione, DECISIONE DI LUCA con l'ora: il repo principale su E:\soliton_lavoro\soliton_simulator (copia + git fsck + terza safe.directory + git worktree repair + fetch di prova; la copia su C: rinominata _OLD, non cancellata); CLAUDE.md par. 2 aggiornato. Da fare a corse ferme, meglio PRIMA del punto 2.
4. Poi [M1519] pezzi 3-4: le letture di S1 e S2, il verdetto S3 (esiste e ci arriva / esiste ma non ci arriva / si spezza / collassa), il video v4, la ricevuta.
5. In attesa (idee di oggi, da mandato): il corpo fuso con la mitosi accesa (si raffredda facendo spazio? previsione 60%); il costo di un nodo lungo la fiammata (potenziale chimico dello spazio, a costo zero); la nascita nel vuoto CON il lapse; N come vincolo di Poisson.
Post Itaca pronti oggi: «Il numero del mondo» (con la correzione sul reticolo triangolare e la riga sul toro), «Due filmati per chi mi chiede cosa gira dentro» (camminata.mp4, spinori.mp4), «La freccia e la tassa».

## 2026-11-27 22:05 — la pulizia
La coda aperta e' in guardiano/CODA.md (20 voci vive, 10 chiuse con il perche'). Il TODO di [M0951] (doc/TODO_prossima_sessione_2026-11-27.md) e' superato da CODA.md: CC lo allinea nella prossima lettera. Il repo principale e' su E:/soliton_lavoro/soliton_simulator; i worktree su E:; C: mai. La stella polare nel progetto ha H5-H11 e le previsioni della settimana.

## Aggiornamento 2026-11-30 07:20 — FERMO per decisione di Luca
- Stato: fase 0 del trasloco quasi chiusa. Fatti: strato 0 (14/14), Berry B-0 (tessitura solo con le nascite), voce del vuoto via s_v MORTA (V-A, V-B), S1-1 chiusa: la materia sente «qualcosa» (R +12%, massa entro r 10 −30%, nascite −18%) ma la sequenza delle nascite si separa alla nona: serve il controllo nullo (N1 pura gauge, N2 1e-12), SCRITTO NEI TODO, NON lanciato. Filmati sulla release media (3). Luca ha fermato l'attività alle 07:17: nessuna corsa finché non dà il via.
- Alla ripresa: «Leggi la posta» per [M0717] se non letta; poi il via a N1/N2 (una lettera con l'ora); poi L-A, la carta finale del 2D, poi la fase 1 (il reticolo: decisione di Luca).
- Errori: ultimo n.272. Previsioni del 28–30/11: segnate nelle lettere; mancate con contenuto: calore come grilletto (NO), nato vuoto compatto (NO), si assesta (NO), tessitura nel corpo fuso (NO), DH>0 del nato vuoto (NO).
- Regole nuove: CLAUDE.md §15 FISICA ACCESA, §16 la fila; etichette già usate con il giorno; i binari sulla release media; il pattern ha un nome (Human-Gated Builder/Auditor).
