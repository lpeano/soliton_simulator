# -*- coding: utf-8 -*-
r"""**[M1330] L-C2, LA CURVATURA DELLE NASCITE: I GRADI, IL DEFICIT ANGOLARE, GAUSS-BONNET, I DIPOLI** *(DECISIONE DI LUCA 2026-11-28 13:30;
il task history `doc/TASK_HISTORY/2026-11-28_m1330_letture_LA_LB_LC2.md`, scritto prima)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1330_LC2_curvatura.py > doc/referti_l2/m1330_LC2_curvatura.txt

Gli stati di C *(`M0026/C` fino a 16250, poi `M0026/C_R3`)* da 11500 a 18000 ogni 250. Il grado `g` per nodo; il deficit `delta = 6 - g` *(in unita' di 60
gradi)*. **DEVE** a ogni stato: `sum (6 - g) = 0` ESATTO e `E = 3 V`. **I casi noti:** il grafo di base *(tutti 6, dipoli zero)*; **DEVE FALLIRE** il grafo di
base con un arco tolto *(`sum = +2`)*. **Le letture:** la distribuzione dei gradi ogni 1000; per lobo *(`dy` dal `centro_coppia`)* la carica `Q` e il dipolo
`p = sum delta d`, il suo angolo con l'asse y; per nascita l'ASSE da `n` al punto medio di `k, l` e il suo angolo con y *(allineato sotto 30 gradi)*, e il
dipolo dai gradi dei nodi `i, j, k, l, n, m` nel primo stato dopo la nascita. Nessun tick.
"""
import json
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402  (### anche il percorso di csv/)

CTRL = os.path.join("E:" + os.sep, "soliton_simulator", "controllo")
M26 = os.path.join(CTRL, "M0026")
KS = list(range(11500, 18001, 250))
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-100s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def angolo_y(v):
    """### l'angolo (gradi, in [0, 90]) fra il vettore e l'asse y, senza verso."""
    n = float(np.hypot(v[0], v[1]))
    return float(np.degrees(np.arccos(min(1.0, abs(float(v[1])) / n)))) if n > 0 else float("nan")


def main():
    import _presidio
    from solitone import toro as TO
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1330] L-C2, LA CURVATURA DELLE NASCITE: i gradi, il deficit 6 - g (unita' di 60 gradi), Gauss-Bonnet, i dipoli; C da %d a %d ogni 250" % (KS[0], KS[-1]))
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        nodo0 = np.asarray(Z["mot"].inc.nodo)
        L = int(Z["L"])
        m1s, m2s = np.asarray(Z["m1"], float), np.asarray(Z["m2"], float)
        Z["metti"]()

    def stato(k):
        f = os.path.join(M26, "C" if k <= 16250 else "C_R3", "stato_%06d.npz" % k)
        with np.load(f) as z:
            if "ii" in z.files:
                nodo = np.empty(2 * len(z["ii"]), dtype=np.int64)
                nodo[0::2], nodo[1::2] = z["ii"], z["jj"]
                m1, m2 = np.asarray(z["m1"], float), np.asarray(z["m2"], float)
            else:
                nodo, m1, m2 = nodo0, m1s, m2s
            meta = json.loads(str(z["meta"]))
        return {"nodo": nodo, "m1": m1, "m2": m2, "g": np.bincount(nodo, minlength=len(m1)), "meta": meta}

    def scarto(S, v, c1, c2):
        return np.asarray(TO.scarti(np.array([S["m1"][v]]), np.array([S["m2"][v]]), c1, c2, L))[0, :2]

    # ### I CASI NOTI
    print("### i casi noti")
    g0 = np.bincount(nodo0, minlength=len(m1s))
    esito("(C2 noto) il grafo di base: tutti i gradi 6, sum (6 - g) = 0, E = 3 V", np.all(g0 == 6) and int(np.sum(6 - g0)) == 0 and len(nodo0) // 2 == 3 * len(m1s),
          "V %d, E %d" % (len(m1s), len(nodo0) // 2))
    g1 = np.bincount(nodo0[2:], minlength=len(m1s))
    esito("(C2 DEVE FALLIRE) il grafo di base con un arco tolto: sum (6 - g) = +2, NON zero", int(np.sum(6 - g1)) == 2, "sum %d" % int(np.sum(6 - g1)))
    print("-" * 134)
    # ### GAUSS-BONNET A OGNI STATO
    S = {k: stato(k) for k in KS}
    cc = S[KS[-1]]["meta"]["centro_coppia"]
    rotti = [(k, int(np.sum(6 - s["g"])), len(s["nodo"]) // 2 - 3 * len(s["m1"])) for k, s in S.items() if int(np.sum(6 - s["g"])) != 0 or len(s["nodo"]) // 2 != 3 * len(s["m1"])]
    esito("(C2 Gauss-Bonnet) sum (6 - g) = 0 ed E = 3 V a OGNI stato (%d stati)" % len(KS), not rotti, "rotti: %s" % (rotti[:5] or "nessuno"))
    print("### la distribuzione dei gradi; per lobo (dy < 0, dy >= 0 dal centro_coppia %.3f, %.3f) la carica Q e il dipolo p (unita' 60 gradi x passo)" % tuple(cc))
    for k in KS:
        if k % 1000 and k != KS[-1]:
            continue
        s = S[k]
        gs, cnt = np.unique(s["g"], return_counts=True)
        d = np.asarray(TO.scarti(s["m1"], s["m2"], cc[0], cc[1], L))[:, :2]
        dl = (6 - s["g"]).astype(float)
        righe = []
        for nome, q in (("dy<0", d[:, 1] < 0.0), ("dy>=0", d[:, 1] >= 0.0)):
            p = (dl[q, None] * d[q]).sum(axis=0)
            righe.append("%s Q %+d, p (%+.1f, %+.1f), |p| %.1f, l'angolo con y %.1f" % (nome, int(dl[q].sum()), p[0], p[1], float(np.hypot(*p)), angolo_y(p)))
        print("    k %5d: V %d; i gradi %s; %s" % (k, len(s["m1"]), " ".join("%d:%d" % (a, b) for a, b in zip(gs, cnt)), "; ".join(righe)))
    print("-" * 134)
    # ### PER NASCITA
    B = sorted(json.load(open(os.path.join(M26, "C_R3", "nascite.json"), encoding="utf-8")), key=lambda b: b["k"])
    B = [b for b in B if b["k"] <= KS[-1]]
    ang_asse, ang_dip, carica = [], [], []
    for b in B:
        kb = int(-(-b["k"] // 250) * 250)
        s = S[kb]
        nd = b["nodi"]
        c1, c2 = s["m1"][nd["n"]], s["m2"][nd["n"]]
        # ### [M1330] (cura di 37bdc6e6) l'asse e' la direzione k - l (il quadrupolo): n e' il punto medio di k, l, e l'asse di prima era degenere
        ang_asse.append(angolo_y(scarto(s, nd["k"], c1, c2) - scarto(s, nd["l"], c1, c2)))
        vv = [nd[x] for x in ("i", "j", "k", "l", "n", "m") if x in nd]
        p = sum((6 - int(s["g"][v])) * scarto(s, v, c1, c2) for v in vv)
        ang_dip.append(angolo_y(p))
        carica.append(sum(6 - int(s["g"][v]) for v in vv))
    # ### il caso noto dell'asse: la prima nascita sul grafo di base, k - l perpendicolare a i - j
    n0 = B[0]["nodi"]
    sb = {"m1": m1s, "m2": m2s}
    u = scarto(sb, n0["k"], m1s[n0["i"]], m2s[n0["i"]]) - scarto(sb, n0["l"], m1s[n0["i"]], m2s[n0["i"]])
    w = scarto(sb, n0["j"], m1s[n0["i"]], m2s[n0["i"]])
    cosu = float(abs(np.dot(u, w)) / (np.hypot(*u) * np.hypot(*w)))
    esito("(C2 noto) l'asse: sul grafo di base, per la prima nascita, k - l e' perpendicolare a i - j", cosu <= 1e-9, "|cos| %.2e" % cosu)
    a = np.array(ang_asse)
    ad = np.array([x for x in ang_dip if np.isfinite(x)])
    print("### le %d nascite: l'ASSE k - l (il quadrupolo, cura di 37bdc6e6) contro l'asse y (isotropia: un terzo per terzo)" % len(B))
    print("    l'asse: sotto 30 gradi %.3f, 30-60 %.3f, sopra 60 %.3f; la mediana %.1f gradi" % (np.mean(a < 30), np.mean((a >= 30) & (a <= 60)), np.mean(a > 60), float(np.median(a))))
    print("    il dipolo dai gradi (i, j, k, l, n, m nel primo stato dopo): sotto 30 %.3f, 30-60 %.3f, sopra 60 %.3f (%d con p != 0); la carica dei sei nodi: %s" % (
        np.mean(ad < 30), np.mean((ad >= 30) & (ad <= 60)), np.mean(ad > 60), len(ad), " ".join("%d:%d" % (x, y) for x, y in zip(*np.unique(carica, return_counts=True)))))
    # ### [M1330] (lettura aggiunta dopo d9124263) sul reticolo le direzioni sono TRE: gli angoli che ammette, e l'istogramma a 10 gradi
    amm = []
    vic = sorted(set(int(x) for x in np.concatenate([nodo0[1::2][nodo0[0::2] == n0["i"]], nodo0[0::2][nodo0[1::2] == n0["i"]]])))
    for v in vic:
        e = scarto(sb, v, m1s[n0["i"]], m2s[n0["i"]])
        amm.append(round(angolo_y(np.array([-e[1], e[0]])), 6))
    print("    il reticolo di base: gli angoli che l'asse k - l puo' avere con y (perpendicolari ai 6 archi del nodo i): %s" % sorted(set(amm)))
    h, _e = np.histogram(a, bins=np.arange(0, 91, 10))
    print("    l'istogramma dell'asse a 10 gradi (0-10, ..., 80-90): %s" % " ".join("%.3f" % x for x in h / len(a)))
    for a0 in range(11000, 18000, 1000):
        q = np.array([a0 <= b["k"] < a0 + 1000 for b in B])
        if q.any():
            print("    [%5d, %5d): %3d nascite; l'asse sotto 30 gradi %.3f, sopra 60 %.3f" % (a0, a0 + 1000, int(q.sum()), np.mean(a[q] < 30), np.mean(a[q] > 60)))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
