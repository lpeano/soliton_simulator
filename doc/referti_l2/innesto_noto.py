# -*- coding: utf-8 -*-
r"""**[M1226]/[M1249]/[M1353] H-2: I CASI NOTI DELL'INNESTO NEL MOTORE** *(DECISIONI DI LUCA 2026-11-28 12:26, 12:49, 13:53; la carta
`doc/CARTA_mitosi.md`; nessuna corsa: una nascita forzata e un tick)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/innesto_noto.py > doc/referti_l2/innesto_noto.txt

Su `M0026/C/stato_016250` *(`corpo_fuso_mitosi.riprendi`)*, dentro i contesti di `ciclo` *(`nato_vuoto_energia.contesti`)*, sull'arco di `|Theta|`
massimo:
- **(CP-cont) la coppia** *(`nascita_coppia.NasciteCoppia`)*: P9 entro `1e-12` *(dentro `nasci`)*, F3; `n + 2` nodi e `m + 6` archi; `chi`, `pi` dei nati a
  1/3 e 2/3 AL BIT; `Theta = 0` sui sette archi nuovi; la norma di `psi` invariata entro `1e-12`; `H + E_persa` invariato entro `1e-9` relativo *(la formula
  `E_persa -= H1 - H0`)*; il cammino di `A` `i -> n1 -> n2 -> j` = `A(i -> j)` di prima AL BIT; un tick dopo gira e `C.residuo()` e' finito;
- **(CP-lato) il nodo «per lato» (a)** con R3 *(`nascita_coppia.regola_lato`)*: P9 *(dentro `nasci`)*; sugli archi `n - k`, `n - l` che restano,
  la fase dell'estremita' del nato = quella di `i` verso `k` (`l`) nello stato, entro `1e-12` *(nessuna media)*;
- **(CP-vuoto) il nato vuoto** *(C''')*: `psi` = 0 su tutte le estremita' del nato.
"""
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import nascita_coppia as NC  # noqa: E402
import nato_vuoto_energia as NVE  # noqa: E402

CFM, MR, MR2, CT, CV2 = NC.CFM, NC.MR, NC.MR2, NC.CT, NC.CV2
F = os.path.join(CFM.D_OUT, "stato_016250.npz")
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def coppia():
    with CFM.V6.GD.TC.scena() as Z:
        C, P, NS, Lp, meta = CFM.riprendi(Z, F)
        NSC = NC.NasciteCoppia(NS.cont, NS.gacc, NS.centro, NS.en, NS.X)
        NSC.e_persa, NSC.nascite, NSC.bilanci = NS.e_persa, NS.nascite, NS.bilanci
        with NVE.contesti():
            X = NSC.X
            a = int(np.argmax(np.abs(X["theta_a"])))
            mot = Z["mot"]
            ii, jj, n, m = np.asarray(mot.inc.nodo[0::2]), np.asarray(mot.inc.nodo[1::2]), int(mot.inc.n), int(mot.inc.m)
            i, j = int(ii[a]), int(jj[a])
            Aij = MR.A_da(ii, jj, C.campo.A, i, j)
            chi_i, chi_j, pi_i, pi_j = X["chi"][i], X["chi"][j], X["pi"][i], X["pi"][j]
            H0 = NSC.en.H(C, X, Lp)[0]
            E0, N0 = NSC.e_persa, float(np.sum(np.abs(Z["st"]["psi_h"]) ** 2))
            print("  la coppia sull'arco %d (%d - %d), |Theta| %.4f; n %d, m %d; H %+.10e" % (a, i, j, float(abs(X["theta_a"][a])), n, m, H0))
            b, Lp = NSC.nasci(Z, C, a, int(meta["k"]), "forzata (CP-cont)", Lp)
            X = NSC.X
            mot = Z["mot"]
            n2, m2 = int(mot.inc.n), int(mot.inc.m)
            ii2, jj2 = np.asarray(mot.inc.nodo[0::2]), np.asarray(mot.inc.nodo[1::2])
            esito("(CP-cont) P9 entro 1e-12 e F3 (dentro nasci); n + 2 nodi, m + 6 archi; chi, pi, theta seguono il grafo",
                  b["P9"] <= 1e-12 and b["F3"] and n2 == n + 2 and m2 == m + 6 and X["chi"].size == n2 and X["pi"].size == n2 and X["theta_a"].size == m2 and Lp.ii.size == m2,
                  "P9 %.1e; n %d -> %d, m %d -> %d" % (b["P9"], n, n2, m, m2))
            c_ok = X["chi"][-2] == (2.0 * chi_i + chi_j) / 3.0 and X["chi"][-1] == (chi_i + 2.0 * chi_j) / 3.0 and X["pi"][-2] == (2.0 * pi_i + pi_j) / 3.0 and X["pi"][-1] == (pi_i + 2.0 * pi_j) / 3.0
            esito("(CP-cont) chi e pi dei nati a 1/3 e 2/3 lungo i - j AL BIT (D3)", c_ok, "chi %+.6f %+.6f" % (X["chi"][-2], X["chi"][-1]))
            esito("(CP-cont) Theta = 0 sui sette archi nuovi (D4)", bool(np.all(X["theta_a"][-7:] == 0.0)), "%s" % X["theta_a"][-7:].tolist())
            N1 = float(np.sum(np.abs(Z["st"]["psi_h"]) ** 2))
            esito("(CP-cont) la norma di psi invariata entro 1e-12 relativo (_fattore sulla stella)", abs(N1 / N0 - 1.0) < 1e-12, "%.2e" % abs(N1 / N0 - 1.0))
            H1 = NSC.en.H(C, X, Lp)[0]
            esito("(CP-cont) H + E_persa invariato entro 1e-9 relativo (la contabilita' D6)", abs((H1 + NSC.e_persa) - (H0 + E0)) <= 1e-9 * abs(H0 + E0),
                  "DH %+.6e; H + E_persa %+.10e -> %+.10e" % (b["DH"], H0 + E0, H1 + NSC.e_persa))
            n1, nn2 = b["nodi"]["n1"], b["nodi"]["n2"]
            cam = MR.A_da(ii2, jj2, C.campo.A, i, n1) + MR.A_da(ii2, jj2, C.campo.A, n1, nn2) + MR.A_da(ii2, jj2, C.campo.A, nn2, j)
            esito("(CP-cont) il cammino di A i -> n1 -> n2 -> j = A(i -> j) di prima AL BIT (N1; poi Gauss tocca E, non A)", cam == Aij, "%r contro %r" % (cam, Aij))
            CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, X)
            r = C.residuo()
            esito("(CP-cont) un tick dopo la coppia gira e C.residuo() e' finito", np.isfinite(r) and np.all(np.isfinite(X["chi"])), "residuo %r" % (r,))


def lato(vuoto):
    with CFM.V6.GD.TC.scena() as Z:
        C, P, NS, Lp, meta = CFM.riprendi(Z, F)
        NS.regola = MR2.regola_r3
        with NVE.contesti(), NC.regola_lato(Z, "i", vuoto=vuoto):
            X = NS.X
            a = int(np.argmax(np.abs(X["theta_a"])))
            mot = Z["mot"]
            ii, jj, n = np.asarray(mot.inc.nodo[0::2]), np.asarray(mot.inc.nodo[1::2]), int(mot.inc.n)
            i, j, k, l = NC.MC2.stella(ii, jj, C.campo.ori, a)
            phi0 = Z["st"]["phi_h"].copy()
            ref = {c: complex(phi0[MR.h_in(ii, jj, i, c)]) for c in (k, l)}
            b, Lp = NS.nasci(Z, C, a, int(meta["k"]), "forzata (CP-lato)", Lp)
            mot = Z["mot"]
            ii2, jj2 = np.asarray(mot.inc.nodo[0::2]), np.asarray(mot.inc.nodo[1::2])
            nodo2 = MR.nodo_h(ii2, jj2)
            if not vuoto:
                dif = []
                for c in (k, l):
                    if c in MR.vicini(ii2, jj2, n):
                        h = MR.h_in(ii2, jj2, n, c)
                        dif.append(abs(float(np.angle(complex(Z["st"]["phi_h"][h]) / ref[c]))))
                esito("(CP-lato) (a): P9 (dentro nasci); la fase del nato su n - k, n - l = quella di i verso k, l, entro 1e-12 (nessuna media)",
                      b["P9"] <= 1e-12 and len(dif) >= 1 and max(dif) < 1e-12, "P9 %.1e; il lato %d; gli archi controllati %d, scarto max %.1e" % (b["P9"], b["scelto"], len(dif), max(dif) if dif else float("nan")))
            else:
                mx = float(np.max(np.abs(Z["st"]["psi_h"][nodo2 == n])))
                esito("(CP-vuoto) il nato vuoto: psi = 0 su tutte le estremita' del nato; P9 (dentro nasci)", mx == 0.0 and b["P9"] <= 1e-12, "max |psi| %.1e; P9 %.1e" % (mx, b["P9"]))


def main():
    CFM.avvia()
    import _presidio
    for f in ("nascita_coppia.py", "mitosi_coppia.py", "nato_vuoto_energia.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1226]/[M1249]/[M1353] H-2: I CASI NOTI DELL'INNESTO NEL MOTORE (da %s)" % F)
    print("=" * 134)
    coppia()
    print("-" * 134)
    lato(False)
    print("-" * 134)
    lato(True)
    fall = [k_ for k_, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
