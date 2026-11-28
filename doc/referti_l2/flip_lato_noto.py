# -*- coding: utf-8 -*-
r"""**[M1333] N6 = (b6): IL CASO NOTO CP-flip** *(DECISIONE DI LUCA, 2026-11-28 13:33; la carta `doc/CARTA_mitosi.md`, «N6 = (b6)»; nessun tick)*.
[[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/flip_lato_noto.py > doc/referti_l2/flip_lato_noto.txt

Sul vuoto fresco della scena, l'arco `39123`: il nodo solo «per lato» *(`mitosi_coppia.estremita_lato`, (a) e (a'))*, poi il flip su ciascuno dei
quattro lati con `mitosi_coppia.flip_lato` (b6). **(CP-flip)** l'arco girato `n - m` con `s = -1`, nessun arco del nato con `|phi| < 1e-6`, i
triangoli del nato a pi. **(CP-flip-neg, DEVE FALLIRE)** lo stesso col `flip_array` di oggi *(la media)*: buchi su `n - m`.
"""
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import flusso_nascite as FN  # noqa: E402
import mitosi_coppia as MC2  # noqa: E402

MR = FN.MR
ARCO = 39123
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def main():
    import _presidio
    _presidio.avvia(os.path.join(_QUI, "mitosi_coppia.py"))
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1333] N6 = (b6): CP-flip sul vuoto fresco (l'arco %d); nessun tick" % ARCO)
    print("=" * 134)
    with FN.CFM.V6.GD.TC.scena() as Z:
        nodo0 = np.asarray(Z["mot"].inc.nodo)
        ii, jj, n0 = nodo0[0::2].astype(np.int64), nodo0[1::2].astype(np.int64), int(Z["mot"].inc.n)
        pv = np.asarray(Z["phi_v"]).copy()
        ori0 = FN.RV.ori_toro(Z)
        Z["metti"]()
    a = ARCO
    i, j, k, l = MC2.stella(ii, jj, ori0, a)
    n = n0
    nodi = {"i": i, "j": j, "k": k, "l": l, "n": n}
    keep = np.ones(len(ii), bool)
    keep[a] = False
    ii2, jj2 = np.concatenate([ii[keep], [n] * 4]), np.concatenate([jj[keep], [i, j, k, l]])
    buchi_media = 0
    for lato, s in (("(a)", i), ("(a')", j)):
        y = MC2.estremita_lato(ii, jj, a, nodi, pv, "i" if s == i else "j")
        for x_, y_ in ((i, k), (j, k), (j, l), (i, l)):
            m = int(sorted((MR.vicini(ii2, jj2, x_) & MR.vicini(ii2, jj2, y_)) - {n})[0])
            e = MR.arco_fra(ii2, jj2, x_, y_)
            k3 = np.ones(len(ii2), bool)
            k3[e] = False
            I3, J3 = np.concatenate([ii2[k3], [n]]), np.concatenate([jj2[k3], [m]])
            y3 = MC2.flip_lato(ii2, jj2, dict(nodi, m=m), x_, y_, m, y, s)
            f3 = y3.reshape(len(I3), 2)
            s_nm = int(np.sign(np.real(f3[-1, 0] * np.conj(f3[-1, 1]))))
            nat = (I3 == n) | (J3 == n)
            amp = float(np.min(np.abs(f3[nat])))
            T = FN.triangoli(FN.adiacenza(I3, J3), solo=[n])
            d = FN.delta_di(I3, J3, y3, T)
            esito("(CP-flip) %s il lato girato %d - %d (m %d): s(n - m) = -1, nessun buco sul nato, i %d triangoli a pi" % (lato, x_, y_, m, len(T)),
                  s_nm == -1 and amp >= 1e-6 and np.all(np.abs(d) < 1e-12), "s %+d; |phi| min %.3e; delta max %.1e" % (s_nm, amp, float(np.nanmax(np.abs(d)))))
            y4 = MR.flip_array(ii2, jj2, dict(nodi, m=m), x_, y_, m, y, "ampiezza", "stella")
            buchi_media += int(np.min(np.abs(y4.reshape(len(I3), 2)[-1])) < 1e-6)
    esito("(CP-flip-neg) DEVE FALLIRE: col flip_array di oggi (la media) l'arco n - m ha buchi", buchi_media == 8, "%d casi su 8" % buchi_media)
    fall = [k_ for k_, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
