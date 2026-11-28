# -*- coding: utf-8 -*-
r"""**[M1346] S0-3, LA VERIFICA B: LE DIREZIONI INTRINSECHE (2 pi k / g DAL RIFERIMENTO) CONTRO `geo.n`** *(DECISIONE DI LUCA 2026-11-28 13:46; il task
history `19ae8301`; la carta «LA CONNESSIONE DI SPIN, STRATO 0»)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1346_verifica_B.py > doc/referti_l2/m1346_verifica_B.txt

**Sul reticolo di base** *(la scena di C)*: i triangoli dagli archi, orientati antiorari con le posizioni *(l'unico uso del piano, oltre la gauge)*; per ogni
estremita' `(cos, sin, 0)` di `theta_rif(v) + 2 pi k / g_v` contro `geo.n`. **DEVE entro 1e-15.** **Sul cresciuto** *(`M0026/C_R3/stato_018000`: `ii, jj, geo_n,
ori_cicli, m1, m2`)*: l'orientamento salvato contro le posizioni, e la stessa differenza come LETTURA *(dove il piano e la geometria intrinseca si separano)*.
"""
import json
import math
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402  (### anche il percorso di csv/)
import connessione_spin as CS  # noqa: E402

CTRL = os.path.join("E:" + os.sep, "soliton_simulator", "controllo")
F_18 = os.path.join(CTRL, "M0026", "C_R3", "stato_018000.npz")
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-100s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def triangoli(ii, jj, n, m1, m2, L, TO):
    """### i triangoli del grafo *(i 3-cicli)*, orientati antiorari con le posizioni."""
    vic = [set() for _ in range(n)]
    for x, y in zip(ii.tolist(), jj.tolist()):
        vic[x].add(y)
        vic[y].add(x)
    out = set()
    for x, y in zip(ii.tolist(), jj.tolist()):
        for z in vic[x] & vic[y]:
            out.add(tuple(sorted((x, y, z))))
    tri = []
    for a, b, c in sorted(out):
        d = np.asarray(TO.scarti(np.array([m1[b], m1[c]]), np.array([m2[b], m2[c]]), m1[a], m2[a], L))[:, :2]
        tri.append((a, b, c) if d[0, 0] * d[1, 1] - d[0, 1] * d[1, 0] > 0 else (a, c, b))
    return np.array(tri, dtype=np.int64)


def antiorario(tri, m1, m2, L, TO):
    """### per triangolo: True se `(a, b, c)` gira antiorario nelle posizioni."""
    t = np.asarray(tri)
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    db = np.asarray(TO.scarti(m1[b], m2[b], m1[a], m2[a], L))[:, :2]
    dc = np.asarray(TO.scarti(m1[c], m2[c], m1[a], m2[a], L))[:, :2]
    return db[:, 0] * dc[:, 1] - db[:, 1] * dc[:, 0] > 0


def differenze(ii, jj, n, tri, gn):
    """### per estremita': l'angolo di `geo_n` meno quello intrinseco *(avvolto)*, e la differenza vettoriale massima."""
    ordine, posto, arco = CS.ordini(ii, jj, n, tri, gn)
    est, ang, gv = [], [], []
    for v in range(n):
        o = ordine[v]
        if not o:
            continue
        e0 = CS.estremita(ii, jj, v, o[0], arco)
        t0 = math.atan2(gn[e0, 1], gn[e0, 0])
        for k, w in enumerate(o):
            e = CS.estremita(ii, jj, v, w, arco)
            est.append(e)
            ang.append(t0 + 2.0 * math.pi * k / len(o))
            gv.append(len(o))
    est, ang = np.array(est), np.array(ang)
    intr = np.stack([np.cos(ang), np.sin(ang), np.zeros_like(ang)], axis=1)
    dvec = float(np.max(np.abs(intr - gn[est])))
    dang = CS.avvolgi(np.arctan2(gn[est, 1], gn[est, 0]) - ang)
    return dvec, np.abs(dang), np.array(gv), ordine


def main():
    import _presidio
    from solitone import toro as TO
    _presidio.avvia(__file__)
    import connessione_spin
    _presidio.avvia(connessione_spin.__file__)
    print("=" * 134)
    print("[M1346] S0-3, LA VERIFICA B: le direzioni intrinseche (2 pi k / g dal riferimento, l'ordine dai triangoli orientati) contro geo.n")
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        mot = Z["mot"]
        nodo = np.asarray(mot.inc.nodo)
        ii, jj, n = nodo[0::2].astype(np.int64), nodo[1::2].astype(np.int64), int(mot.inc.n)
        gn = np.asarray(mot.geo.n, dtype=float).copy()
        L = int(Z["L"])
        m1, m2 = np.asarray(Z["m1"], float), np.asarray(Z["m2"], float)
        Z["metti"]()
    tri = triangoli(ii, jj, n, m1, m2, L, TO)
    esito("(B) il reticolo di base: 2 V triangoli (toro), ogni stella chiusa di 6", len(tri) == 2 * n, "V %d, triangoli %d" % (n, len(tri)))
    dvec, dang, gv, _o = differenze(ii, jj, n, tri, gn)
    esito("(B) il reticolo di base: (cos, sin, 0) intrinseco = geo.n entro 1e-15, su ogni estremita'", dvec <= 1e-15, "max |differenza| %.3e (%d estremita')" % (dvec, len(dang)))
    print("-" * 134)
    with np.load(F_18) as z:
        ii2, jj2 = z["ii"].astype(np.int64), z["jj"].astype(np.int64)
        gn2 = np.asarray(z["geo_n"], dtype=float)
        tri2 = np.asarray(z["ori_cicli"], dtype=np.int64)
        m1b, m2b = np.asarray(z["m1"], float), np.asarray(z["m2"], float)
        meta = json.loads(str(z["meta"]))
    n2 = len(m1b)
    print("    il cresciuto: %s (nascite %s): V %d, E %d, triangoli salvati %d; geo_n %s" % (os.path.basename(F_18), meta.get("nascite"), n2, len(ii2), len(tri2), gn2.shape))
    aor = antiorario(tri2, m1b, m2b, L, TO)
    print("    (lettura) i triangoli salvati antiorari nelle posizioni: %d su %d (%.4f)" % (int(aor.sum()), len(aor), float(aor.mean())))
    dvec2, dang2, gv2, ordine2 = differenze(ii2, jj2, n2, tri2, gn2)
    g = np.array([len(o) for o in ordine2])
    print("    (lettura) il cresciuto: |angolo di geo_n - intrinseco| per estremita' (gradi): mediana %.3e, 90 percentile %.3f, 99 %.3f, max %.3f; max |differenza vettoriale| %.3e" % (
        float(np.degrees(np.median(dang2))), float(np.degrees(np.percentile(dang2, 90))), float(np.degrees(np.percentile(dang2, 99))), float(np.degrees(dang2.max())), dvec2))
    for gg in sorted(set(gv2.tolist())):
        q = gv2 == gg
        print("      i nodi di grado %2d (%5d estremita'): mediana %.3f gradi, max %.3f" % (gg, int(q.sum()), float(np.degrees(np.median(dang2[q]))), float(np.degrees(dang2[q].max()))))
    lont = np.array([all(g[w] == 6 for w in ordine2[v]) and g[v] == 6 for v in range(n2)])
    print("    (lettura) i nodi di grado 6 coi vicini tutti di grado 6: %d su %d" % (int(lont.sum()), n2))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
