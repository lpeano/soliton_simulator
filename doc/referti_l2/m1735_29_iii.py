# -*- coding: utf-8 -*-
r"""**[M1735-29] LA (iii) DI S1-0 NELLA FORMA (B): IL PACCHETTO DI M FERMO SU UN GRADO 5 (b1) E SU UN GRADO 6 (b2) DI C A 18000, R ACCESA E SPENTA**
*(DECISIONE DI LUCA 2026-11-29 17:35; il task history `a9a0a849` e la sua annotazione)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1735_29_iii.py scelta > doc/referti_l2/m1735_29_iii_scelta.txt
    E:\python\py3132\python.exe doc/referti_l2/m1735_29_iii.py corsa b1 acceso          (dalla coda: 500 tick; b1|b2, acceso|spento)
    E:\python\py3132\python.exe doc/referti_l2/m1735_29_iii.py film b1 acceso           ([M2223]: la stessa corsa, rho ogni 10 tick, in iii_film_*)
    E:\python\py3132\python.exe doc/referti_l2/m1735_29_iii.py lettura > doc/referti_l2/m1735_29_iii.txt

**TICK DICHIARATO** *(par.15)*: `tick_chi_v2` *(chi dinamico, U(1), lapse, F0)* dentro `nato_vuoto_energia.contesti()`, sulla scena di C a 18000
*(`M0026/C_R3/stato_018000`, `nato_vuoto_energia.carica`: chi, pi, A, E, phi come sono)*; `psi_h` = SOLO il pacchetto di M
*(`M0414/puntofisso_accoppiato/giro_3/stato_006000`)* traslato sul nodo scelto. **Spento:** le nascite *(il mandato)*, `n_intrinseco`.
**L'interruttore:** `mot.R_spin = connessione_spin.R_archi` *(acceso)* o assente *(spento)*.
"""
import hashlib
import json
import os
import sys
from collections import deque

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import cp0_tick as CP0  # noqa: E402
import connessione_spin as CS  # noqa: E402
import m1346_verifica_B as VB  # noqa: E402
import m1233_29_S1_0b as B  # noqa: E402

CFM, CV2, NVE = CP0.CFM, CP0.CV2, CP0.NVE
CTRL = os.path.join("E:" + os.sep, "soliton_simulator", "controllo")
F_M = os.path.join(CTRL, "M0414", "puntofisso_accoppiato", "giro_3", "stato_006000.npz")
F_18 = VB.F_18
D_OUT = os.path.join(CTRL, "M1735_29")
N_TICK = 500
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def avvia():
    CFM.avvia()
    import _presidio
    for f in ("cp0_tick.py", "connessione_spin.py", "m1346_verifica_B.py", "m1233_29_S1_0b.py", "nato_vuoto_energia.py", "chi_tick_v2.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    _presidio.avvia(__file__)


def vicini(ii, jj, n):
    v = [[] for _ in range(n)]
    for x, y in zip(ii.tolist(), jj.tolist()):
        v[x].append(y)
        v[y].append(x)
    return v


def bfs(vic, sorgenti, n):
    """### multi-sorgente: `(distanza, etichetta della sorgente piu' vicina)`."""
    d = np.full(n, -1, dtype=np.int64)
    lab = np.full(n, -1, dtype=np.int64)
    q = deque()
    for s in sorgenti:
        d[s], lab[s] = 0, s
        q.append(s)
    while q:
        x = q.popleft()
        for y in vic[x]:
            if d[y] < 0:
                d[y], lab[y] = d[x] + 1, lab[x]
                q.append(y)
    return d, lab


def scegli(ii, jj, n, n_vecchi):
    """### (b1) il nodo vecchio di grado 5 piu' lontano dal difetto piu' vicino diverso da se'; (b2) il vecchio di grado 6 piu' lontano da ogni difetto."""
    g = np.bincount(ii, minlength=n) + np.bincount(jj, minlength=n)
    dif = np.flatnonzero(g != 6)
    vic = vicini(ii, jj, n)
    d, lab = bfs(vic, dif.tolist(), n)
    best = {int(s): np.inf for s in dif}
    for x, y in zip(ii.tolist(), jj.tolist()):
        if lab[x] != lab[y]:
            c = d[x] + d[y] + 1
            best[int(lab[x])] = min(best[int(lab[x])], c)
            best[int(lab[y])] = min(best[int(lab[y])], c)
    c5 = [s for s in dif.tolist() if g[s] == 5 and s < n_vecchi]
    b1 = max(c5, key=lambda s: (best[s], -s))
    c6 = np.flatnonzero((g == 6) & (np.arange(n) < n_vecchi))
    b2 = int(c6[np.lexsort((c6, -d[c6]))[0]])
    return {"b1": int(b1), "b2": b2, "d_b1_altro": float(best[b1]), "d_b2_difetto": int(d[b2]), "difetti": int(len(dif)),
            "gradi": {int(k): int(v) for k, v in zip(*np.unique(g, return_counts=True))}, "g": g, "vic": vic}


def trapianta(psi_M, nodo_reg, nodo18, n_vecchi, L, cM, c):
    """### `psi_M` traslato: il centro `cM` su `c`; l'estremita' `(a -> b)` del regolare su `(T a -> T b)` di 18000 se l'arco c'e'. `(psi, persa)`."""
    t1, t2 = c // L - cM // L, c % L - cM % L

    def T(v):
        return ((v // L + t1) % L) * L + (v % L + t2) % L
    e = np.arange(len(nodo_reg))
    a, b = T(nodo_reg.astype(np.int64)), T(nodo_reg[e ^ 1].astype(np.int64))
    BIG = np.int64(len(nodo18) + 10)
    f = np.arange(len(nodo18))
    k18 = nodo18.astype(np.int64) * BIG + nodo18[f ^ 1].astype(np.int64)
    o = np.argsort(k18)
    k = a * BIG + b
    pos = np.minimum(np.searchsorted(k18[o], k), len(k18) - 1)
    hit = k18[o][pos] == k
    psi = np.zeros((len(nodo18), 2), dtype=complex)
    psi[o[pos[hit]]] = psi_M[hit]
    tot = float(np.sum(np.abs(psi_M) ** 2))
    return psi, float(np.sum(np.abs(psi_M[~hit]) ** 2)) / tot, int((~hit).sum())


def bloch(mot, psi):
    S = np.zeros((int(mot.inc.n), 2), dtype=complex)
    np.add.at(S, np.asarray(mot.inc.nodo), psi)
    a, c = S[:, 0], S[:, 1]
    w = np.abs(a) ** 2 + np.abs(c) ** 2
    ac = np.conj(a) * c
    v = np.array([2 * np.sum(np.real(ac)), 2 * np.sum(np.imag(ac)), np.sum(np.abs(a) ** 2 - np.abs(c) ** 2)]) / np.sum(w)
    return v.tolist(), int(np.argmax(w))


def prepara(Z, quale):
    """### la scena di C a 18000 col pacchetto su `quale`. `(C, P, X, Lp, info)`."""
    nodo_reg = np.array(Z["mot"].inc.nodo, copy=True)
    L, n_vecchi = int(Z["L"]), int(Z["mot"].inc.n)
    C, P, X, Lp, _H = NVE.carica(Z, F_18)
    mot = Z["mot"]
    nodo18 = np.asarray(mot.inc.nodo)
    with np.load(F_18) as z:
        assert np.array_equal(nodo18[0::2], z["ii"]) and np.array_equal(nodo18[1::2], z["jj"]), "il grafo caricato NON e' quello del file"
    ii, jj, n = nodo18[0::2].astype(np.int64), nodo18[1::2].astype(np.int64), int(mot.inc.n)
    sc = scegli(ii, jj, n, n_vecchi)
    with np.load(F_M) as z:
        psi_M, rho_M = z["psi_h"].copy(), z["rho"].copy()
    cM = int(np.argmax(rho_M))
    c = sc[quale]
    psi, persa, n_perse = trapianta(psi_M, nodo_reg, nodo18, n_vecchi, L, cM, c)
    Z["st"]["psi_h"][...] = psi
    info = {k: v for k, v in sc.items() if k not in ("g", "vic")}
    info.update(quale=quale, centro=int(c), centro_M=cM, persa=persa, estremita_perse=n_perse, grado=int(sc["g"][c]), rho_M_min=float(rho_M.min()))
    return C, P, X, Lp, info, sc


def scelta():
    avvia()
    print("=" * 134)
    print("[M1735-29] (iii) B: la scelta dei nodi su C a 18000 e il trapianto del pacchetto di M")
    print("=" * 134)
    for quale in ("b1", "b2"):
        with CFM.V6.GD.TC.scena() as Z:
            C, P, X, Lp, info, sc = prepara(Z, quale)
            ii, jj, n, tri, gn = B.grafo(Z, C)
            R = CS.R_archi(ii, jj, n, tri, gn)
            nonI = np.any(R != np.eye(2), axis=(1, 2))
            d, _l = bfs(sc["vic"], [info["centro"]], n)
            dm = np.minimum(d[ii], d[jj])
            psi = Z["st"]["psi_h"]
            w_arco = np.sum(np.abs(psi[0::2]) ** 2, axis=1) + np.sum(np.abs(psi[1::2]) ** 2, axis=1)
            print("  %s: il nodo %d (grado %d); il centro di M %d; i difetti %d, i gradi %s" % (quale, info["centro"], info["grado"], info["centro_M"], info["difetti"], info["gradi"]))
            print("    il difetto piu' vicino a b1, diverso da se': a %s archi; b2 dal difetto piu' vicino: a %d archi" % (info["d_b1_altro"], info["d_b2_difetto"]))
            print("    il trapianto: la norma persa %.3e (estremita' %d); rho di M min %.4f (nessuno zero: il pacchetto copre il toro)" % (info["persa"], info["estremita_perse"], info["rho_M_min"]))
            print("    gli archi con R != I: %d in tutto, %d entro 2 archi dal centro; il peso di |psi|^2 sugli archi con R != I: %.3e del totale" % (
                int(nonI.sum()), int((nonI & (dm <= 2)).sum()), float(w_arco[nonI].sum() / w_arco.sum())))
            print("    la direzione di Bloch media a k 0: %s" % (bloch(Z["mot"], psi)[0],))
    print("=" * 134)
    return 0


def corsa(quale, r, film=False):
    """### `film` ([M2223]): la stessa corsa in `iii_film_*`, e ogni 10 tick rho per nodo in `film.npz`."""
    avvia()
    d = os.path.join(D_OUT, ("iii_film_%s_%s" if film else "iii_%s_%s") % (quale, r))
    os.makedirs(d, exist_ok=True)
    f_out = os.path.join(d, "letture.json")
    assert not os.path.exists(f_out), "%s c'e' gia'" % f_out
    with CFM.V6.GD.TC.scena() as Z:
        C, P, X, Lp, info, _sc = prepara(Z, quale)
        mot = Z["z"]["mot"]
        if r == "acceso":
            ii, jj, n, tri, gn = B.grafo(Z, C)
            mot.R_spin = CS.R_archi(ii, jj, n, tri, gn)
        print("### [M1735-29] (iii) %s %s: %s" % (quale, r, json.dumps(info)))
        sys.stdout.flush()
        serie, rho_f = [], []

        def leggi(k):
            psi = Z["st"]["psi_h"]
            if film and k % 10 == 0:
                rho_f.append(np.bincount(np.asarray(mot.inc.nodo), weights=np.sum(np.abs(psi) ** 2, axis=1), minlength=int(mot.inc.n)))
            v, cm = bloch(mot, psi)
            serie.append({"k": k, "n": v, "centro": cm, "norma": float(np.sum(np.abs(psi) ** 2)), "sha1": hashlib.sha1(np.ascontiguousarray(psi).tobytes()).hexdigest()})
        leggi(0)
        with NVE.contesti():
            for k in range(1, N_TICK + 1):
                CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, X)
                leggi(k)
                if k % 50 == 0:
                    print("    k %d: n %s, |n| %.6f, il nodo del massimo %d, la norma %.9e" % (k, ["%+.6f" % x for x in serie[-1]["n"]], float(np.linalg.norm(serie[-1]["n"])), serie[-1]["centro"], serie[-1]["norma"]))
                    sys.stdout.flush()
        assert int(mot.inc.n) == n_di(Z), "il grafo e' cambiato: una nascita?"
        json.dump({"quale": quale, "R": r, "info": info, "serie": serie}, open(f_out, "w", encoding="utf-8"))
        if film:
            np.savez(os.path.join(d, "film.npz"), rho=np.array(rho_f), k=np.arange(0, N_TICK + 1, 10))
    return 0


def n_di(Z):
    with np.load(F_18) as z:
        return len(z["m1"])


def angolo(u, v):
    u, v = np.asarray(u), np.asarray(v)
    return float(np.degrees(np.arccos(np.clip(np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v)), -1.0, 1.0))))


def lettura():
    import _presidio
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1735-29] (iii) B, LA LETTURA: l'angolo fra la direzione di Bloch media acceso e spento, per tick; b1 (grado 5) contro b2 (grado 6)")
    print("=" * 134)
    S = {}
    for q in ("b1", "b2"):
        for r in ("acceso", "spento"):
            f = os.path.join(D_OUT, "iii_%s_%s" % (q, r), "letture.json")
            if not os.path.exists(f):
                print("### %s %s: la corsa non c'e'" % (q, r))
                return 1
            S[(q, r)] = json.load(open(f, encoding="utf-8"))["serie"]
    th = {}
    for q in ("b1", "b2"):
        a, s = S[(q, "acceso")], S[(q, "spento")]
        esito("(K-iii0) %s: a k 0 acceso e spento hanno psi_h uguale AL BIT (lo sha1)" % q, a[0]["sha1"] == s[0]["sha1"])
        diff = [x["k"] for x, y in zip(a, s) if x["sha1"] != y["sha1"]]
        t = np.array([angolo(x["n"], y["n"]) for x, y in zip(a, s)])
        th[q] = t
        k = np.arange(len(t))
        sel = (k >= 1) & (k <= 100)
        pend = float(np.sum(k[sel] * t[sel]) / np.sum(k[sel] ** 2))
        res = t[sel] - pend * k[sel]
        r2 = 1.0 - float(np.sum(res ** 2)) / float(np.sum((t[sel] - t[sel].mean()) ** 2)) if np.ptp(t[sel]) > 0 else float("nan")
        print("  %s: il primo tick con acceso != spento: %s; l'angolo (gradi) a k 1 %.3e, 10 %.3e, 100 %.3e, 250 %.3e, 500 %.3e; il massimo %.3e a k %d" % (
            q, diff[0] if diff else None, t[1], t[10], t[100], t[250], t[500], float(t.max()), int(t.argmax())))
        print("    la pendenza dei minimi quadrati di theta = a t su [1, 100]: %.4e gradi per tick, R^2 %.4f (lineare se R^2 >= 0.95: %s)" % (pend, r2, "SI'" if r2 >= 0.95 else "NO"))
        print("    |n| acceso a k 0, 500: %.6f, %.6f; spento: %.6f, %.6f; il nodo del massimo acceso a 500 %d, spento %d; la norma acceso/spento a 500 %.12f" % (
            np.linalg.norm(a[0]["n"]), np.linalg.norm(a[-1]["n"]), np.linalg.norm(s[0]["n"]), np.linalg.norm(s[-1]["n"]), a[-1]["centro"], s[-1]["centro"], a[-1]["norma"] / s[-1]["norma"]))
        if q == "b1":
            esito("(K-iii-b1) b1: acceso != spento entro i 500 tick", bool(diff))
    esito("(K-iii-b2) max_t theta_b2 < max_t theta_b1 su [1, 500] (R conta meno dove non c'e' curvatura)", float(th["b2"].max()) < float(th["b1"].max()),
          "il rapporto %.3e" % (float(th["b2"].max()) / float(th["b1"].max()) if th["b1"].max() > 0 else float("nan")))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


def main(argv):
    if argv[0] in ("corsa", "film"):
        assert argv[1] in ("b1", "b2") and argv[2] in ("acceso", "spento"), argv
        return corsa(argv[1], argv[2], film=(argv[0] == "film"))
    return {"scelta": scelta, "lettura": lettura}[argv[0]]()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
