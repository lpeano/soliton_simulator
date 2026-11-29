# -*- coding: utf-8 -*-
r"""**[M1233-29] S1-0c, `geo.n` INTRINSECO, L'INTERRUTTORE SEPARATO: IL COLLAUDO K-N0** *(DECISIONE DI LUCA 2026-11-29 12:33; [M1420] 14:20; il task history
`6c644097`)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1233_29_S1_0c.py > doc/referti_l2/m1233_29_S1_0c.txt

**L'interruttore** e' `mot.n_intrinseco` *(assente = spento)*; acceso, `mot.geo.n` = `connessione_spin.n_intrinseco` e si ricalcola a ogni nascita.
**TICK DICHIARATO** *(par.15)*: (K-N0b) 3 tick di `tick_chi_v2` sulla coppia G3 *(chi da 0, U(1), F0, lapse; nascite nessuna)*; (K-N0d, e) la nascita di K-nascita
*(d1L/18000)* e un tick. (a) regolare: intrinseco = geo.n entro 1e-15; (b) 3 tick acceso contro spento entro 1e-12 *(NON al bit: dichiarato)*; (c) 18000:
unitario, e i triangoli rovesciati *(il prodotto vettore delle direzioni di `a` verso `b` e `c` <= 0)* con l'intrinseco e col planare; (d) solo N acceso:
dopo la nascita geo.n = intrinseco del grafo nuovo AL BIT, U = u I, un tick gira; (e) N e R accesi: R_spin = R_archi(grafo nuovo, geo.n intrinseco) AL BIT.
"""
import math
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import cp0_tick as CP0  # noqa: E402
import connessione_spin as CS  # noqa: E402
import m1346_verifica_B as VB  # noqa: E402
import m1233_29_S1_0b as B  # noqa: E402

CFM, CT, CV2, NVE = CP0.CFM, CP0.CT, CP0.CV2, CP0.NVE
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def rovesciati(ii, jj, tri, gn):
    """### i triangoli `(a, b, c)` col prodotto vettore `n_a(b) x n_a(c) <= 0`."""
    est = {}
    for a_, (x, y) in enumerate(zip(ii.tolist(), jj.tolist())):
        est[(x, y)] = 2 * a_
        est[(y, x)] = 2 * a_ + 1
    c = 0
    for a, b, cc in np.asarray(tri).tolist():
        u, v = gn[est[(a, b)]], gn[est[(a, cc)]]
        c += int(u[0] * v[1] - u[1] * v[0] <= 0)
    return c


def nascita(conN, conR):
    import contatore as COn
    with CFM.V6.GD.TC.scena() as Z:
        R = CFM.CF.Ripresa10(Z, CFM.F_K_NASCITA, 18000, "M1233_29_S1_0c")
        C, X, P = R.C, R.X, R.P
        a = int(np.argmax(np.abs(X["theta_a"])))
        m0_ = Z["mot"].inc.m
        CFM.converti(Z, C)
        cont = COn.Contatore(X["theta_a"])
        cont.theta = X["theta_a"]
        NS = CFM.NasciteChi(cont, np.zeros(m0_), R.meta["centro_coppia"], CFM.Energia(Z, P), X)
        mot = Z["mot"]
        if conN:
            ii, jj, n, tri, gn = B.grafo(Z, C)
            mot.geo.n[...] = CS.n_intrinseco(ii, jj, n, tri, gn)
            mot.n_intrinseco = True
        if conR:
            ii, jj, n, tri, gn = B.grafo(Z, C)
            mot.R_spin = CS.R_archi(ii, jj, n, tri, gn)
        b, Lp = NS.nasci(Z, C, a, 18000, "K-N0 N %s R %s" % (conN, conR), R.Lp)
        X = NS.X
        ii, jj, n, tri, gn = B.grafo(Z, C)
        out = {"b": b, "N_attr": bool(getattr(mot, "n_intrinseco", False)), "R_attr": hasattr(mot, "R_spin")}
        out["geo_intr"] = bool(np.array_equal(gn, CS.n_intrinseco(ii, jj, n, tri, gn)))
        u = C.campo.u()
        U = np.array(mot.geo.U, copy=True)
        if conR:
            out["R_ok"] = bool(np.array_equal(mot.R_spin, CS.R_archi(ii, jj, n, tri, gn)) and np.array_equal(U, u[:, None, None] * mot.R_spin))
        else:
            out["U_I"] = bool(np.array_equal(U[:, 0, 0], u) and np.array_equal(U[:, 1, 1], u) and not np.any(U[:, 0, 1]))
        CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, X)
        out["tick"] = bool(np.all(np.isfinite(Z["st"]["psi_h"])) and np.array_equal(np.asarray(mot.geo.n), gn))
    return out


def main():
    import _presidio
    _presidio.avvia(__file__)
    for f in ("cp0_tick.py", "connessione_spin.py", "m1346_verifica_B.py", "m1233_29_S1_0b.py", "mitosi_regola_v2.py", "mitosi_regola.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    CFM.avvia()
    from solitone import toro as TO
    print("=" * 134)
    print("[M1233-29] S1-0c, K-N0: geo.n intrinseco (mot.n_intrinseco), separato da R")
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        mot = Z["mot"]
        nodo = np.asarray(mot.inc.nodo)
        ii, jj, n = nodo[0::2].astype(np.int64), nodo[1::2].astype(np.int64), int(mot.inc.n)
        tri = VB.triangoli(ii, jj, n, np.asarray(Z["m1"], float), np.asarray(Z["m2"], float), int(Z["L"]), TO)
        gn = np.array(mot.geo.n, dtype=float, copy=True)
        ni = CS.n_intrinseco(ii, jj, n, tri, gn)
        da = float(np.max(np.abs(ni - gn)))
        esito("(K-N0a) il regolare: n_intrinseco = geo.n entro 1e-15 (NON al bit: S0-3)", da <= 1e-15, "max |differenza| %.3e; al bit %s" % (da, np.array_equal(ni, gn)))
        C0, _info, _X0 = CFM.V6.costruisci(Z, 2, CFM.V6.STATO_G3)
        P, _Pon, _m0 = CFM.D.parametri(Z, C0, True)
        s0 = CP0.istantanea(Z, C0)
        Lp = CT.Laplaciano(mot)
        fine = []
        for acceso in (False, True):
            CP0.rimetti(Z, C0, s0)
            mot.geo.n[...] = ni if acceso else gn
            X = {"chi": np.zeros(n), "pi": np.zeros(n), "theta_a": np.zeros(len(ii))}
            with NVE.contesti():
                for _ in range(3):
                    CV2.tick_chi_v2(Z["z"], C0.campo, P, Lp, X)
            fine.append(CP0.istantanea(Z, C0))
        mot.geo.n[...] = gn
        dp = float(np.max(np.abs(fine[0]["st"]["psi_h"] - fine[1]["st"]["psi_h"]))) / float(np.max(np.abs(fine[0]["st"]["psi_h"])))
        esito("(K-N0b) 3 tick di C (la coppia G3), geo.n intrinseco contro planare: psi_h entro 1e-12 relativo", dp <= 1e-12,
              "%.3e; al bit %s" % (dp, np.array_equal(fine[0]["st"]["psi_h"], fine[1]["st"]["psi_h"])))
        CP0.rimetti(Z, C0, s0)
        Z["metti"]()
    with np.load(VB.F_18) as z:
        ii2, jj2 = z["ii"].astype(np.int64), z["jj"].astype(np.int64)
        gn2 = np.asarray(z["geo_n"], dtype=float)
        tri2 = np.asarray(z["ori_cicli"], dtype=np.int64)
        n2 = len(z["m1"])
    ni2 = CS.n_intrinseco(ii2, jj2, n2, tri2, gn2)
    un = float(np.max(np.abs(np.linalg.norm(ni2, axis=1) - 1.0)))
    ang = np.degrees(np.abs(CS.avvolgi(np.arctan2(ni2[:, 1], ni2[:, 0]) - np.arctan2(gn2[:, 1], gn2[:, 0]))))
    rp, ri = rovesciati(ii2, jj2, tri2, gn2), rovesciati(ii2, jj2, tri2, ni2)
    esito("(K-N0c) 18000: n_intrinseco unitario entro 1e-15, e nessun triangolo rovesciato con l'intrinseco", un <= 1e-15 and ri == 0,
          "unitarieta' %.2e; rovesciati: planare %d, intrinseco %d (su %d)" % (un, rp, ri, len(tri2)))
    print("  (K-N0c, lettura) |angolo intrinseco - planare| per estremita' (gradi): mediana %.3e, 90 %.3f, 99 %.3f, max %.3f" % (
        float(np.median(ang)), float(np.percentile(ang, 90)), float(np.percentile(ang, 99)), float(ang.max())))
    print("-" * 134)
    d = nascita(True, False)
    print("  SOLO N: il lato %d, DH %+.6e, P9 %.1e" % (d["b"]["scelto"], d["b"]["DH"], d["b"]["P9"]))
    esito("(K-N0d) solo N acceso: dopo la nascita geo.n = n_intrinseco del grafo nuovo AL BIT, U = u I, nessun R_spin; un tick gira e non tocca geo.n",
          d["N_attr"] and d["geo_intr"] and d["U_I"] and not d["R_attr"] and d["tick"])
    e = nascita(True, True)
    print("  N E R: il lato %d, DH %+.6e, P9 %.1e" % (e["b"]["scelto"], e["b"]["DH"], e["b"]["P9"]))
    esito("(K-N0e) N e R accesi: geo.n intrinseco AL BIT, R_spin = R_archi(grafo nuovo, geo.n intrinseco) e U = u R_spin AL BIT; un tick gira",
          e["N_attr"] and e["geo_intr"] and e["R_ok"] and e["tick"])
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
