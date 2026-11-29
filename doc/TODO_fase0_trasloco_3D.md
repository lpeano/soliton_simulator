# TODO della fase 0 del trasloco in 3D — la chiusura del 2D *(dal 2026-11-29)*

[[PROGETTO-MITOSI]]

**Il piano:** `doc/STELLA_POLARE_trasloco_3D.md`, «il piano dopo la chiusura del 2D» *([M2130], Luca 2026-11-28 21:30)*. Nessuna fase 1 parte senza il «via» di Luca.

La lista operativa del Cantiere per la fase 0. La coda del guardiano sta sul ramo `guardiano`, dove CC non scrive.

## Le voci

| voce | stato | da dove |
|---|---|---|
| **L-A, la corsa del gas con R a ogni tick** | ⏳ **A FINE FASE 0**, non prima. Si lancia solo con la riga di Luca con l'ora | [M2235], DECISIONE DI LUCA 2026-11-28 22:35 |

**L-A, cosa e' deciso:** una ripresa di C *(`M0026/C_R3`)* da `11500` a `18000`, che scriva a ogni tick R, max rho e H del corpo *(niente stati in piu')*.
- FISICA ACCESA: chi dinamico, U(1), lapse, F0, nascite si' *(come C)*; spento: niente.
- **Perche':** con gli stati ogni `250` tick gamma non si ricava *(il caso noto di L-A, `b3d9fb6e`)*.

**LA VOCE DEL VUOTO VIA s_v: MORTA** *([M1735-29], il verdetto scritto dal guardiano PRIMA, DECISIONE DI LUCA 2026-11-29 17:35; il referto `doc/referti_l2/vb_sv.txt`)*. A s_v 1 il difetto (a) NON si smorza: l'inviluppo ultima/prima vale rho 1.02, J 2.72, delta 1.87, ammaccatura 1.42, |pi| 3.65. La banda piatta e' di Grover: V-B0 ha misurato la stessa frazione dispersiva, 0.1225, a ogni s_v. **In 2D il raffreddamento non passa di qui. Niente V-C.**
