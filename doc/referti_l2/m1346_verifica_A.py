# -*- coding: utf-8 -*-
r"""**[M1346] S0-2, LA VERIFICA A: NESSUN PEZZO DEL NUCLEO ASSUME U DIAGONALE O REALE?** *(DECISIONE DI LUCA 2026-11-28 13:46; il task history
`doc/TASK_HISTORY/2026-11-28_m1346_connessione_spin_strato0.md`, scritto prima; la carta `doc/CARTA_mitosi.md`, «LA CONNESSIONE DI SPIN, STRATO 0»)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1346_verifica_A.py > doc/referti_l2/m1346_verifica_A.txt

**La tabella** *(la lettura del codice, per funzione: generica o assume)* e **la sonda**: la scena a triangoli piccola di `csv/_triangoli.scena`, `U` = una SU(2)
casuale per arco per una fase casuale *(scritta in posto: il nucleo non si tocca)*, 20 camminate *(`_triangoli.camminata`, l'ORDINE intero)*. **DEVE:** la norma di
psi e di phi conservata entro 1e-12 *(relativo)*. **DEVE FALLIRE:** `Geometria` rifiuta una U non unitaria; e una U non unitaria scritta in posto rompe la norma.
"""
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
_RADICE = os.path.dirname(os.path.dirname(_QUI))
for p in (os.path.join(_RADICE, "csv"), os.path.join(_RADICE, "primo_ordine")):
    if p not in sys.path:
        sys.path.insert(0, p)

LATO, DTAU, PASSI = 8, 0.3, 20
OK = {}
TABELLA = (
    ("primo_ordine/flussi_parziali.py", "hop_psi", "einsum 'aji,aj->ai' con conj(U) e 'aij,aj->ai' con U: la 2x2 PIENA", "generica"),
    ("primo_ordine/motore_numba.py", "k_hop", "U[a,0,0], U[a,1,0], U[a,0,1], U[a,1,1] uno per uno, coniugati sul verso inverso", "generica"),
    ("primo_ordine/motore.py", "_spostamento_trasporto", "chiama FP.hop_psi; il docstring: unitario per qualunque U unitaria", "generica"),
    ("primo_ordine/motore.py", "Geometria.__init__", "assert U^dagger U = I entro 1e-12, forma (m, 2, 2)", "generica (controlla l'unitarieta', non la diagonale)"),
    ("primo_ordine/motore.py", "elicita", "s . n con geo.n; U non entra", "non usa U"),
    ("primo_ordine/energia.py", "corrente (il flusso J)", "einsum 'aij,aj->ai' con U, 'aji,aj->ai' con conj(U)", "generica"),
    ("primo_ordine/energia_pesata.py", "termini_di_h", "il termine incrociato einsum 'ai,aji,aj->a' con conj(U): la 2x2 PIENA", "generica"),
    ("primo_ordine/crescita_dati.py", "geometria", "copia U_v[...] = geo_U[...] la matrice intera; i nuovi da iniziali['geo_U']", "generica"),
    ("primo_ordine/checkpoint.py", "salva", "d['trasporto'] = geo.U.copy(): l'array intero", "generica"),
    ("primo_ordine/_collauda_checkpoint.py", "(la ripresa)", "np.array_equal(ripreso.geo.U, mot.geo.U)", "generica"),
    ("primo_ordine/_collauda_motore.py", "(la crescita)", "array_equal della U degli archi vivi; la forma (m, 2, 2)", "generica"),
    ("primo_ordine/bande.py", "coniuga_U / controllo_C_completa", "sigma_y U* sigma_y; MISURA mean |det U - 1| (non lo impone)", "generica"),
    ("csv/_u1_prototipo.py", "scrivi_U (FUORI dal nucleo)", "U[:,0,0] = U[:,1,1] = u: scrive la diagonale SCALARE", "ASSUME U = u I: cancellerebbe R (lo strato 1)"),
    ("doc/referti_l2/mitosi_regola_v2.py", "candidato (FUORI dal nucleo)", "U3 a zero con la sola diagonale u", "ASSUME U = u I per gli archi nuovi (lo strato 1)"),
)


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-100s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def su2_casuale(rng, m):
    """### `(m, 2, 2)`: `e^{i theta}` per una SU(2) dai quaternioni unitari."""
    q = rng.normal(size=(m, 4))
    q /= np.linalg.norm(q, axis=1)[:, None]
    a, b = q[:, 0] + 1j * q[:, 3], q[:, 2] + 1j * q[:, 1]
    V = np.empty((m, 2, 2), dtype=complex)
    V[:, 0, 0], V[:, 0, 1], V[:, 1, 0], V[:, 1, 1] = a, -np.conj(b), b, np.conj(a)
    return np.exp(1j * rng.uniform(-np.pi, np.pi, m))[:, None, None] * V


def main():
    import _presidio
    _presidio.avvia(__file__)
    import _triangoli as TR
    import motore as MO
    print("=" * 134)
    print("[M1346] S0-2, LA VERIFICA A: la tabella per funzione, e la sonda con U in SU(2) x U(1) casuale su una scena a triangoli %d x %d, %d camminate" % (LATO, LATO, PASSI))
    print("=" * 134)
    for f, fn, riga, ver in TABELLA:
        print("    %-38s %-34s %-78s -> %s" % (f, fn, riga, ver))
    assume = [t for t in TABELLA if t[3].startswith("ASSUME") and t[0].startswith("primo_ordine")]
    esito("(A) nessun pezzo del NUCLEO (primo_ordine/) assume U diagonale o reale (la tabella)", not assume, "nel nucleo: %d; fuori dal nucleo: %d (lo strato 1)" % (
        len(assume), sum(1 for t in TABELLA if t[3].startswith("ASSUME"))))
    print("-" * 134)
    rng = np.random.default_rng(1346)
    risultati = {}
    for nome in ("U = I (il controllo)", "U in SU(2) x U(1) casuale", "U NON unitaria in posto (DEVE FALLIRE)"):
        inc, mot, st, par = TR.scena(TR.TRIANGOLI, LATO, DTAU, TR.X)
        st["psi_h"][...] = st["psi_h"] * np.exp(1j * rng.uniform(-np.pi, np.pi, st["psi_h"].shape))
        if nome.startswith("U in"):
            mot.geo.U[...] = su2_casuale(rng, inc.m)
        elif nome.startswith("U NON"):
            mot.geo.U[...] = 1.05 * su2_casuale(rng, inc.m)
        n0 = (float(np.sum(np.abs(st["psi_h"]) ** 2)), float(np.sum(np.abs(st["phi_h"]) ** 2)))
        for _ in range(PASSI):
            TR.camminata(st, mot, par)
        n1 = (float(np.sum(np.abs(st["psi_h"]) ** 2)), float(np.sum(np.abs(st["phi_h"]) ** 2)))
        risultati[nome] = (abs(n1[0] / n0[0] - 1.0), abs(n1[1] / n0[1] - 1.0))
        print("    %-42s la norma di psi: %.15e -> %.15e (scarto relativo %.2e); di phi: scarto %.2e; max |U^dagger U - I| %.2e" % (
            nome, n0[0], n1[0], risultati[nome][0], risultati[nome][1],
            float(np.max(np.abs(np.einsum("aji,ajk->aik", np.conj(mot.geo.U), mot.geo.U) - np.eye(2)[None])))))
    esito("(A sonda) U = I: la norma di psi e di phi conservata entro 1e-12", max(risultati["U = I (il controllo)"]) <= 1e-12, "%.2e" % max(risultati["U = I (il controllo)"]))
    esito("(A sonda) U in SU(2) x U(1) casuale (piena, non diagonale): la norma conservata entro 1e-12", max(risultati["U in SU(2) x U(1) casuale"]) <= 1e-12,
          "%.2e" % max(risultati["U in SU(2) x U(1) casuale"]))
    esito("(A DEVE FALLIRE) U non unitaria in posto: la norma di psi NON conservata (scarto > 1e-6)", risultati["U NON unitaria in posto (DEVE FALLIRE)"][0] > 1e-6,
          "%.2e" % risultati["U NON unitaria in posto (DEVE FALLIRE)"][0])
    # ### (aggiunto dopo il primo giro, 5bc405b1: la norma finale con U = I e con U casuale coincideva alla cifra) la U in posto ENTRA nel passo?
    psi_dopo = []
    for casuale in (False, True):
        inc, mot, st, par = TR.scena(TR.TRIANGOLI, LATO, DTAU, TR.X)
        st["psi_h"][...] = st["psi_h"] * np.exp(1j * np.random.default_rng(9).uniform(-np.pi, np.pi, st["psi_h"].shape))
        if casuale:
            mot.geo.U[...] = su2_casuale(rng, inc.m)
        TR.camminata(st, mot, par)
        psi_dopo.append(st["psi_h"].copy())
    dd = float(np.max(np.abs(psi_dopo[0] - psi_dopo[1])))
    esito("(A sonda) la U scritta in posto ENTRA nel passo: lo stesso psi dopo una camminata con U = I e con U casuale DIFFERISCE (> 1e-3)", dd > 1e-3, "max |differenza| %.3e" % dd)
    nv = mot.geo.n.copy()
    try:
        MO.Geometria(nv, 1.05 * su2_casuale(rng, inc.m))
        rifiutata = False
    except AssertionError:
        rifiutata = True
    esito("(A DEVE FALLIRE) Geometria rifiuta una U non unitaria", rifiutata)
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
