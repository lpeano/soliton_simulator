# -*- coding: utf-8 -*-
r"""**[M1233-29] S1-0b, R A OGNI NASCITA: IL COLLAUDO K-R1** *(DECISIONE DI LUCA 2026-11-29 12:33; [M1420] 14:20; il task history `6c644097`)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1233_29_S1_0b.py > doc/referti_l2/m1233_29_S1_0b.txt

**La nascita a mano** e' quella del caso noto K-nascita di `corpo_fuso_mitosi` *(d1L/stato_018000, l'arco col massimo |Theta|, `NasciteChi.nasci` con
`MR2.regola`, cioe' il candidato, la scelta del flip e `MR.applica` della corsa)*, fatta due volte: SPENTA *(nessun `R_spin`)* e ACCESA *(`mot.R_spin` =
`connessione_spin.R_archi` prima della nascita)*. **TICK DICHIARATO** *(par.15)*: dopo la nascita un tick di `tick_chi_v2` *(chi, U(1), F0, lapse)*.
**I DEVE:** spenta, U = u I come oggi e nessun `R_spin`; accesa, `R_spin` del motore = `R_archi` del grafo nuovo AL BIT, `U = u R_spin` AL BIT, `det(U)/u^2 = 1`,
R = I sugli archi coi due estremi a distanza >= 3 dal nato; dopo un tick `U = u R_spin` AL BIT *(R sopravvive al tick)*.
"""
import os
import sys
from collections import deque

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402
import connessione_spin as CS  # noqa: E402

OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def grafo(Z, C):
    mot = Z["mot"]
    nodo = np.asarray(mot.inc.nodo)
    ii, jj, n = nodo[0::2].astype(np.int64), nodo[1::2].astype(np.int64), int(mot.inc.n)
    tri = np.array([C.campo.ori[t] for t in sorted(C.campo.ori)], dtype=np.int64)
    return ii, jj, n, tri, np.asarray(mot.geo.n, dtype=float)


def distanze(ii, jj, n, s):
    vic = [[] for _ in range(n)]
    for x, y in zip(ii.tolist(), jj.tolist()):
        vic[x].append(y)
        vic[y].append(x)
    d = np.full(n, -1)
    d[s] = 0
    q = deque([s])
    while q:
        x = q.popleft()
        for y in vic[x]:
            if d[y] < 0:
                d[y] = d[x] + 1
                q.append(y)
    return d


def una(acceso):
    """### la nascita di K-nascita, SPENTA o ACCESA; il dizionario delle letture."""
    import contatore as COn
    import time
    with CFM.V6.GD.TC.scena() as Z:
        R = CFM.CF.Ripresa10(Z, CFM.F_K_NASCITA, 18000, "M1233_29_S1_0b")
        C, X, P = R.C, R.X, R.P
        t = np.abs(X["theta_a"])
        a = int(np.argmax(t))
        m0_ = Z["mot"].inc.m
        CFM.converti(Z, C)
        cont = COn.Contatore(X["theta_a"])
        cont.theta = X["theta_a"]
        NS = CFM.NasciteChi(cont, np.zeros(m0_), R.meta["centro_coppia"], CFM.Energia(Z, P), X)
        out = {"a": a}
        if acceso:
            ii, jj, n, tri, gn = grafo(Z, C)
            t0 = time.time()
            Z["mot"].R_spin = CS.R_archi(ii, jj, n, tri, gn)
            out["t_R"] = time.time() - t0
            out["R_prima_I"] = bool(np.array_equal(Z["mot"].R_spin, np.broadcast_to(np.eye(2, dtype=complex), Z["mot"].R_spin.shape)))
        b, Lp = NS.nasci(Z, C, a, 18000, "K-R1 %s" % ("accesa" if acceso else "spenta"), R.Lp)
        X = NS.X
        mot = Z["mot"]
        ii, jj, n, tri, gn = grafo(Z, C)
        u = C.campo.u()
        U = np.array(mot.geo.U, copy=True)
        out.update(b=b, n=n, m=len(ii), ha_R=hasattr(mot, "R_spin"))
        if acceso:
            Rm = np.array(mot.R_spin, copy=True)
            out["R_uguale"] = bool(np.array_equal(Rm, CS.R_archi(ii, jj, n, tri, gn)))
            out["U_uR"] = bool(np.array_equal(U, u[:, None, None] * Rm))
            out["det"] = float(np.max(np.abs(np.linalg.det(U) / u ** 2 - 1.0)))
            d = distanze(ii, jj, n, n - 1)
            dm = np.minimum(d[ii], d[jj])
            nonI = np.any(Rm != np.eye(2), axis=(1, 2))
            out["lontani_I"] = bool(not np.any(nonI & (dm >= 3)))
            out["nonI"] = int(nonI.sum())
            out["dmax_nonI"] = int(dm[nonI].max()) if nonI.any() else -1
        else:
            out["U_oggi"] = bool(np.array_equal(U[:, 0, 0], u) and np.array_equal(U[:, 1, 1], u) and not np.any(U[:, 0, 1]) and not np.any(U[:, 1, 0]))
        CFM.CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, X)
        u2 = C.campo.u()
        U2 = np.array(mot.geo.U, copy=True)
        if acceso:
            out["dopo_tick"] = bool(np.array_equal(U2, u2[:, None, None] * mot.R_spin))
        else:
            out["dopo_tick"] = bool(np.array_equal(U2[:, 0, 0], u2) and not np.any(U2[:, 0, 1]))
        # ### la scena NON si rimette dopo una crescita (posizioni.py alza): come K-nascita di corpo_fuso_mitosi
    return out


def main():
    import _presidio
    _presidio.avvia(__file__)
    for f in ("connessione_spin.py", "mitosi_regola_v2.py", "mitosi_regola.py", "corpo_fuso_mitosi.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    CFM.avvia()
    print("=" * 134)
    print("[M1233-29] S1-0b, K-R1: la nascita di K-nascita (d1L/18000) SPENTA e ACCESA; R ricalcolata sul grafo nuovo, portata nel motore, sopravvive al tick")
    print("=" * 134)
    s = una(False)
    print("  SPENTA: l'arco %d; n %d, m %d; il lato del flip %d; DH %+.6e; P9 %.1e; %.1f s" % (s["a"], s["n"], s["m"], s["b"]["scelto"], s["b"]["DH"], s["b"]["P9"], s["b"]["t"]))
    esito("(K-R1 spenta) dopo la nascita U = u I come oggi AL BIT, e il motore NON ha R_spin", s["U_oggi"] and not s["ha_R"])
    esito("(K-R1 spenta) dopo un tick U = u I AL BIT", s["dopo_tick"])
    print("-" * 134)
    c = una(True)
    print("  ACCESA: l'arco %d; R_archi prima della nascita in %.2f s (= I al bit: %s); n %d, m %d; il lato del flip %d; DH %+.6e; P9 %.1e; la nascita %.1f s" % (
        c["a"], c["t_R"], c["R_prima_I"], c["n"], c["m"], c["b"]["scelto"], c["b"]["DH"], c["b"]["P9"], c["b"]["t"]))
    esito("(K-R1 accesa) R_spin del motore dopo la nascita = connessione_spin.R_archi del grafo nuovo AL BIT", c["ha_R"] and c["R_uguale"])
    esito("(K-R1 accesa) U = u R_spin AL BIT, e det(U)/u^2 = 1 entro 1e-15", c["U_uR"] and c["det"] <= 1e-15, "det %.2e" % c["det"])
    esito("(K-R1 accesa) R = I AL BIT sugli archi coi due estremi a distanza >= 3 dal nato", c["lontani_I"],
          "archi con R != I: %d; la loro distanza massima dal nato %d" % (c["nonI"], c["dmax_nonI"]))
    esito("(K-R1 accesa) dopo un tick di tick_chi_v2 U = u R_spin AL BIT (R sopravvive al tick)", c["dopo_tick"])
    print("  (lettura) accesa contro spenta: lo stesso arco %s, lo stesso lato %s; DH %+.6e contro %+.6e" % (
        c["a"] == s["a"], c["b"]["scelto"] == s["b"]["scelto"], c["b"]["DH"], s["b"]["DH"]))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
