# -*- coding: utf-8 -*-
r"""**[M1226]/[M1249] H2-2: I CASI NOTI DELLA COPPIA E DEL NODO «PER LATO» A LIVELLO DI ARRAY** *(DECISIONI DI LUCA 2026-11-28 12:26, 12:33, 12:49;
la carta `doc/CARTA_mitosi.md`, «H-2, N1-N5 DECISE»; nessun tick, nessun motore)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/coppia_noto.py > doc/referti_l2/coppia_noto.txt

Sul vuoto fresco della scena *(`phi_v`, `A = 0`)*, l'arco `39123` *(il centro)*, `mitosi_coppia`:
- **(CP1)** i sei triangoli nuovi a flusso pi, nessun arco nuovo con `|phi| < 1e-6`, il cammino `i - n1 - n2 - j` col segno `s_ij`;
- **(CP1-neg, DEVE FALLIRE)** l'estremita' di `n2` sull'arco `n1 - n2` col segno rovesciato *(`B = -s_ij`)*: due triangoli NON a pi;
- **(CP-D1)** i sette archi con `s = -1` *(= P3 di `conto_parita.py` a meno del gauge su `n1`, `n2`)*: il cammino e il flusso dei sei;
- **(CP-A)** su un `A` CASUALE del toro: il cammino `i -> n1 -> n2 -> j` = `A(i -> j)` AL BIT; `B` dei triangoli di lato 0 e di quelli di mezzo il vecchio,
  entro `1e-12`;
- **(CP-ori)** l'orientamento: ogni arco nuovo e' percorso nei due versi dai suoi due triangoli, e i triangoli sono `+4`;
- **(CP-vec)** i vettori d'arco chiudono ogni triangolo nuovo entro `1e-12`;
- **(CP-arco)** il nodo solo «per lato», (a) e (a'): i quattro archi nuovi con `s = -1`, i quattro triangoli a pi, nessun buco; e quante estremita'
  differiscono fra (a) e (a') *(stampato)*.
"""
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import flusso_nascite as FN  # noqa: E402
import mitosi_coppia as MC2  # noqa: E402

CFM, MR, RV, CO = FN.CFM, FN.MR, FN.RV, MC2.CO
ARCO = 39123
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def segni(ii, jj, phi, archi):
    f = np.asarray(phi).reshape(len(ii), 2)
    out = []
    for p, q in archi:
        r = MR.arco_fra(ii, jj, p, q)
        out.append(int(np.sign(np.real(f[r, 0] * np.conj(f[r, 1])))))
    return out


def main():
    import _presidio
    _presidio.avvia(os.path.join(_QUI, "mitosi_coppia.py"))
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1226]/[M1249] H2-2: I CASI NOTI DELLA COPPIA E DEL NODO «PER LATO» (l'arco %d del vuoto fresco); nessun tick" % ARCO)
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        nodo0 = np.asarray(Z["mot"].inc.nodo)
        ii, jj, n0 = nodo0[0::2].astype(np.int64), nodo0[1::2].astype(np.int64), int(Z["mot"].inc.n)
        pv = np.asarray(Z["phi_v"]).copy()
        ori0 = RV.ori_toro(Z)
        from solitone import toro as TO
        A1, A2 = TO.vettori()
        A1, A2 = np.asarray(A1, float)[:2], np.asarray(A2, float)[:2]
        vec0 = np.tile(np.stack([A1, A2, A1 + A2]), (n0, 1))
        Z["metti"]()
    a = ARCO
    i, j, k, l = MC2.stella(ii, jj, ori0, a)
    n1, n2 = n0, n0 + 1
    nodi = {"i": i, "j": j, "k": k, "l": l, "n1": n1, "n2": n2}
    print("  la stella: i %d, j %d, k %d, l %d; n1 %d, n2 %d" % (i, j, k, l, n1, n2))
    ii2, jj2, _keep = MC2.grafo_coppia(ii, jj, a, nodi)
    ph = MC2.estremita_coppia(ii, jj, a, nodi, pv)
    T = FN.triangoli(FN.adiacenza(ii2, jj2), solo=[n1, n2])
    d = FN.delta_di(ii2, jj2, ph, T)
    amp = np.min(np.abs(ph.reshape(len(ii2), 2)[-7:]), axis=1)
    sij = segni(ii, jj, pv, [(i, j)])[0]
    s7 = segni(ii2, jj2, ph, MC2.archi_coppia(i, j, k, l, n1, n2))
    cam = s7[0] * s7[1] * s7[2]
    esito("(CP1) i 6 triangoli nuovi a flusso pi, nessun arco nuovo con |phi| < 1e-6, il cammino i - n1 - n2 - j col segno s_ij",
          len(T) == 6 and np.all(np.abs(d) < 1e-12) and np.all(amp >= 1e-6) and cam == sij, "triangoli %s; delta %s; |phi| min %.3e; cammino %+d, s_ij %+d" % (
              T, ["%.1e" % v for v in d], float(amp.min()), cam, sij))
    phn = ph.copy()
    b = len(ii2) - 7
    phn[2 * (b + 1) + 1] = -phn[2 * (b + 1) + 1]
    dn = FN.delta_di(ii2, jj2, phn, T)
    esito("(CP1-neg) DEVE FALLIRE: B = -s_ij (l'estremita' di n2 su n1 - n2 rovesciata): due triangoli NON a pi", int(np.sum(np.abs(dn - np.pi) < 1e-12)) == 2,
          "delta %s" % ["%.2f" % v for v in dn])
    esito("(CP-D1) i sette archi con s = -1 (P3 a meno del gauge su n1, n2): il cammino = s_ij e i 6 a pi", all(s == -1 for s in s7) and cam == sij, "s %s" % s7)
    rng = np.random.default_rng(20261128)
    A = rng.uniform(-1.0, 1.0, len(ii))
    A2 = MC2.A_coppia(ii, jj, A, a, nodi)
    da = MR.A_da
    cam_A = da(ii2, jj2, A2, i, n1) + da(ii2, jj2, A2, n1, n2) + da(ii2, jj2, A2, n2, j)
    Aij = da(ii, jj, A, i, j)

    def B(ii_, jj_, A_, c):
        return da(ii_, jj_, A_, c[0], c[1]) + da(ii_, jj_, A_, c[1], c[2]) + da(ii_, jj_, A_, c[2], c[0])
    Bk_old, Bl_old = B(ii, jj, A, (i, j, k)), B(ii, jj, A, (j, i, l))
    lati = [B(ii2, jj2, A2, c) for c in ((i, n1, k), (n2, j, k), (n1, i, l), (j, n2, l))]
    mezzo = [B(ii2, jj2, A2, (n1, n2, k)), B(ii2, jj2, A2, (n2, n1, l))]
    esito("(CP-A) A casuale: il cammino i -> n1 -> n2 -> j = A(i -> j) AL BIT; B di lato 0 e di mezzo il vecchio entro 1e-12",
          cam_A == Aij and max(abs(x) for x in lati) < 1e-12 and abs(mezzo[0] - Bk_old) < 1e-12 and abs(mezzo[1] - Bl_old) < 1e-12,
          "cammino %r contro %r; B di lato max %.1e; mezzo %.6f / %.6f contro %.6f / %.6f" % (cam_A, Aij, max(abs(x) for x in lati), mezzo[0], mezzo[1], Bk_old, Bl_old))
    ori2 = MC2.ori_coppia(ori0, nodi)
    nuovi_tri = [c for c in ori2 if n1 in c or n2 in c]
    versi_ok = True
    for p, q in MC2.archi_coppia(i, j, k, l, n1, n2):
        tri = [c for c in ori2 if p in c and q in c]
        avanti = [CO.contiene(list(ori2[c]), p, q) for c in tri]
        versi_ok = versi_ok and len(tri) == 2 and avanti[0] != avanti[1]
    esito("(CP-ori) ogni arco nuovo percorso nei due versi dai suoi due triangoli; i triangoli +4", versi_ok and len(ori2) == len(ori0) + 4 and len(nuovi_tri) == 6,
          "triangoli %d -> %d; nuovi %d" % (len(ori0), len(ori2), len(nuovi_tri)))
    v2 = MC2.vec_coppia(ii, jj, vec0, a, nodi)
    chiu = max(float(np.linalg.norm(MR._v(ii2, jj2, v2, c[0], c[1]) + MR._v(ii2, jj2, v2, c[1], c[2]) + MR._v(ii2, jj2, v2, c[2], c[0]))) for c in nuovi_tri)
    esito("(CP-vec) i vettori d'arco chiudono ogni triangolo nuovo entro 1e-12", chiu < 1e-12, "max %.1e" % chiu)
    print("-" * 134)
    keep = np.ones(len(ii), dtype=bool)
    keep[a] = False
    n = n0
    iiS, jjS = np.concatenate([ii[keep], [n] * 4]), np.concatenate([jj[keep], [i, j, k, l]])
    Y = {}
    for lato in ("i", "j"):
        y = MC2.estremita_lato(ii, jj, a, {"i": i, "j": j, "k": k, "l": l, "n": n}, pv, lato)
        Y[lato] = y
        TS = FN.triangoli(FN.adiacenza(iiS, jjS), solo=[n])
        dS = FN.delta_di(iiS, jjS, y, TS)
        sS = segni(iiS, jjS, y, [(n, i), (n, j), (n, k), (n, l)])
        aS = np.min(np.abs(y.reshape(len(iiS), 2)[-4:]), axis=1)
        esito("(CP-arco, %s) il nodo solo dal lato di %s: i 4 archi nuovi con s = -1, i 4 triangoli a pi, nessun buco" % ("(a)" if lato == "i" else "(a')", lato),
              all(s == -1 for s in sS) and len(TS) == 4 and np.all(np.abs(dS) < 1e-12) and np.all(aS >= 1e-6), "s %s; delta %s; |phi| min %.3e" % (sS, ["%.1e" % v for v in dS], float(aS.min())))
    diff = int(np.sum(np.any(Y["i"] != Y["j"], axis=tuple(range(1, Y["i"].ndim))) if Y["i"].ndim > 1 else Y["i"] != Y["j"]))
    print("  (a) contro (a'): %d estremita' diverse su %d (nel fresco: entrambe a pi; la chiralita' si legge in CP2)" % (diff, len(Y["i"])))
    fall = [k_ for k_, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
