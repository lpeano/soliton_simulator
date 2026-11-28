# -*- coding: utf-8 -*-
r"""**[M1346] LA SONDA DI CS6** *(dopo il fallimento in `connessione_spin_noto.txt`)*: gli archi del giro attorno al nodo di grado 5 modello, il verso in cui sono
percorsi e il loro omega. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/connessione_spin_cs6_sonda.py > doc/referti_l2/connessione_spin_cs6_sonda.txt
"""
import math
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import connessione_spin as CS  # noqa: E402
import m1346_verifica_B as VB  # noqa: E402

V_MODELLO = 14188


def main():
    import _presidio
    _presidio.avvia(__file__)
    with np.load(VB.F_18) as z:
        ii, jj = z["ii"].astype(np.int64), z["jj"].astype(np.int64)
        om, _nm, (o, _p, arco) = CS.omega_archi(ii, jj, len(z["m1"]), z["ori_cicli"], z["geo_n"])
    L = o[V_MODELLO]
    print("[M1346] la sonda di CS6: il nodo %d (grado %d), i vicini %s di grado %s" % (V_MODELLO, len(L), L, [len(o[w]) for w in L]))
    for k in range(len(L)):
        x, y = L[k], L[(k + 1) % len(L)]
        a = arco[(x, y)]
        print("    %d -> %d: l'arco %d percorso %s; omega %.3f gradi" % (x, y, a, "DIRITTO" if int(ii[a]) == x else "INVERSO", math.degrees(om[a])))
    print("    gli archi del nodo: %s" % ", ".join("%d: %.1f" % (w, math.degrees(om[arco[(V_MODELLO, w)]])) for w in L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
