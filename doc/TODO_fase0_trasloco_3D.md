# TODO della fase 0 del trasloco in 3D — la chiusura del 2D *(dal 2026-11-29)*

[[PROGETTO-MITOSI]]

**Il piano:** `doc/STELLA_POLARE_trasloco_3D.md`, «il piano dopo la chiusura del 2D» *([M2130], Luca 2026-11-28 21:30)*. Nessuna fase 1 parte senza il «via» di Luca.

La lista operativa del Cantiere per la fase 0. La coda del guardiano sta sul ramo `guardiano`, dove CC non scrive.

## Le voci

| voce | stato | da dove |
|---|---|---|
| **L-A, la corsa del gas con R a ogni tick** | ⏳ **A FINE FASE 0**, non prima. Si lancia solo con la riga di Luca con l'ora | [M2235], DECISIONE DI LUCA 2026-11-28 22:35 |
| **N1, il controllo nullo di S1-1: la R di pura gauge** | ⏳ **SCRITTO, NON SI LANCIA**: aspetta il via di Luca | [M0717], DECISIONE DI LUCA 2026-11-30 07:17 |
| **N2, il controllo nullo di S1-1: la perturbazione minima** | ⏳ **SCRITTO, NON SI LANCIA**: aspetta il via di Luca | [M0717], DECISIONE DI LUCA 2026-11-30 07:17 |
| **La carta finale del 2D** | ⏳ da scrivere a fine fase 0 | [M0717], DECISIONE DI LUCA 2026-11-30 07:17 |
| **T-L1, la luce del vortice** *(Poynting su t120, una lettura)* | ⏳ **SCRITTO, NON SI LANCIA**: aspetta il via di Luca | [M0846], DECISIONE DI LUCA 2026-11-30 08:46 |
| **T-L2, la portata di chi sotto il respiro** *(una corsa, cambia A1)* | ⏳ **SCRITTO, NON SI LANCIA**: aspetta il via di Luca | [M0846], DECISIONE DI LUCA 2026-11-30 08:46 |

**L-A, cosa e' deciso:** una ripresa di C *(`M0026/C_R3`)* da `11500` a `18000`, che scriva a ogni tick R, max rho e H del corpo *(niente stati in piu')*.
- FISICA ACCESA: chi dinamico, U(1), lapse, F0, nascite si' *(come C)*; spento: niente.
- **Perche':** con gli stati ogni `250` tick gamma non si ricava *(il caso noto di L-A, `b3d9fb6e`)*.

**LA VOCE DEL VUOTO VIA s_v: MORTA** *([M1735-29], il verdetto scritto dal guardiano PRIMA, DECISIONE DI LUCA 2026-11-29 17:35; il referto `doc/referti_l2/vb_sv.txt`)*. A s_v 1 il difetto (a) NON si smorza: l'inviluppo ultima/prima vale rho 1.02, J 2.72, delta 1.87, ammaccatura 1.42, |pi| 3.65. La banda piatta e' di Grover: V-B0 ha misurato la stessa frazione dispersiva, 0.1225, a ogni s_v. **In 2D il raffreddamento non passa di qui. Niente V-C.**

**I CONTROLLI NULLI DI S1-1, cosa e' deciso** *([M0717], DECISIONE DI LUCA 2026-11-30 07:17; la riserva di `fe72a3a5`)*. Il verdetto di S1-1 «la materia sente la curvatura» e' **SOSPESO** finche' non c'e' il nullo.
- **N1, la R di pura gauge:** rotazioni di riferimento per nodo `g_v` a caso, `R_ij = g_i g_j^dagger`, con la stessa distribuzione di angoli per arco della R geometrica di S0-4 *(stessa mediana e stessi quantili di omega, dichiarati)*, e olonomia ZERO su ogni ciclo per costruzione. **Il caso noto:** l'olonomia attorno a ogni nodo di `stato_018000` sotto 1e-12. Per covarianza la materia NON deve sentirla. La corsa: C da 11500 a 18000 con R_gauge accesa. FISICA ACCESA: tutta, come (i-a).
- **N2, la perturbazione minima:** C da 11500 con psi perturbata di 1e-12 *(relativo; un nodo o tutti: da dichiarare)* e nient'altro. Misura quanto divergono due storie quasi identiche: la sequenza delle nascite; R, la massa entro r 10 e le nascite per 1000 a 18000.
- **Il verdetto, scritto prima:** la curvatura e' reale se gli scarti di (i-a) e (i-b) su R, massa entro r 10 e nascite superano quelli di ENTRAMBI i nulli di piu' della differenza fra i due nulli. Se N1 da' scarti come (i-a), l'effetto e' caos e non curvatura. Se N2 da solo da' scarti oltre il 5%, la soglia del 5% sta sotto il pavimento del caos e va rifatta con barre *(tre semi per corsa)*.
- **Le previsioni del guardiano:** N1 sotto il 5% su R e massa, 65%; N2: la sequenza si separa entro 500 tick, 80%, e gli scarti a 18000 restano sotto il 5%, 55%; «la curvatura e' reale», 55%.

**LA LUCE, cosa e' deciso** *([M0846], DECISIONE DI LUCA 2026-11-30 08:46; le premesse sono del guardiano, e CC le conferma DAL CODICE quando si fara')*.
- **Le premesse del guardiano:** phi no *(la banda piatta di Grover)*; chi ha onde ma massa m = 1/portata = 1/100, e il corpo fuso respira a Omega circa 2 pi / 2500, cioe' sotto m: e' evanescente e non irraggia; U(1) ha onde senza massa, e irraggia una corrente che GIRA *(le correnti del corpo fuso sono radiali, B circa 1e-6)*. **L'indizio non letto:** il vortice t120 con A acceso muore a 15-20k tick *(A4)*.
- **T-L1, la luce del vortice** *(una lettura, costo zero)*: sugli stati di t120 con A acceso *(A4)*, ogni 1000 tick, si leggono:
  - il flusso uscente di energia elettromagnetica, cioe' il vettore di Poynting sul reticolo *(E x B per arco e placchetta, la definizione dichiarata)*, integrato su un anello a r = 2R e a r = 4R attorno al vortice;
  - l'energia del campo fuori dal corpo nel tempo;
  - accanto, la circolazione J_theta *(gia' misurata)*.
  **Il caso noto:** un'onda piana di A sul reticolo regolare da' flusso = densita' x velocita' entro l'1%. **Il verdetto, scritto prima:**
  - «il vortice irraggia» se l'energia EM fuori da 2R cresce mentre J_theta cala, col flusso uscente positivo e coerente con dE/dt entro un fattore 2;
  - «non irraggia» se il flusso e' compatibile con zero *(sotto il rumore del caso noto)*.
  **La previsione del guardiano:** irraggia, 55%.
- **T-L2, la portata di chi sotto il respiro** *(una corsa)*: il corpo fuso S1 da 9000, 9000 tick, con la portata di chi da 100 a 1000. Cosi' m passa da 1/100 a 1/1000, sotto Omega_b circa 1/400: la soglia la decide il numero, dichiarato in carta. FISICA ACCESA: tutta; le nascite spente come S1. **Le letture:** l'energia di chi fuori da 3R nel tempo, il flusso radiale di energia di chi a 3R, il respiro del corpo *(la definizione di C4)*. **Il caso noto:** con portata 100, i primi 250 tick al bit con S1. **Il verdetto, scritto prima:** «chi irraggia» se l'energia fuori da 3R cresce e il respiro scende sotto 0.5 di S1 entro 9000 tick. **Le previsioni del guardiano:** chi irraggia *(l'energia fuori cresce)*, 60%; il corpo si raffredda *(respiro sotto 0.5)*, 35%.
  - ### ⚠ **Cambia un parametro della gravita'** *(la portata e' `A1`)*: si fa come esperimento separato, e il punto fisso con portata 1000 va ricalcolato prima oppure dichiarato diverso.
