# -*- coding: utf-8 -*-
r"""**[M1236] C-4 ESTESO: LE LETTURE UGUALI PER C, C'', C', C'''** *(DECISIONE DI LUCA, 2026-11-28 12:36; il verdetto C4 di [M0026]; la carta
`doc/CARTA_mitosi.md`, «C-4 ESTESO»; nessun tick)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/lettura_c4.py > doc/referti_l2/lettura_c4.txt

Gli stati da 11500 a 18000 ogni 250 di ogni regola che c'e' *(C = `M0026/C` fino a 16250, poi `M0026/C_R3`)* e di S1 *(`M2034/coppia/d1L`)*:
`R(k)`; il profilo radiale di `rho_psi`; la massa entro `r 10` contro S1; la mappa delle nascite rispetto all'asse `y`; il ritmo *(i numeri; il
verdetto aspetta la cura di L1)*; `H` e `H + E_persa` dai log; la norma di `psi`; il respiro C4 su `[15500, 18000]` contro `d1L` e il verdetto di
[M0026]. **Casi noti:** L-S1, L-nascite; per le tre regole nuove *(cura di `925ff0c8`)* L-partenza e L-nascite.
"""
import json
import math
import os
import re
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402  (### anche il percorso di csv/)
import corpo_fuso_mitosi_lettura as CML  # noqa: E402

CTRL = os.path.join("E:" + os.sep, "soliton_simulator", "controllo")
M26, LOGD = os.path.join(CTRL, "M0026"), os.path.join(CTRL, "M1446", "log")
D_S1 = os.path.join(CTRL, "M2034", "coppia", "d1L")
REGOLE = (("C", (os.path.join(M26, "C"), os.path.join(M26, "C_R3")), ("M0026_C.txt", "M0026_C_R3.txt")),
          ("C'' (nodo, eredita' per lato)", (os.path.join(M26, "C_nodo_lato"),) * 2, ("M1513_C_nodo_lato.txt",) * 2),
          ("C' (la coppia)", (os.path.join(M26, "C_coppia"),) * 2, ("M1513_C_coppia.txt",) * 2),
          ("C''' (il nato vuoto)", (os.path.join(M26, "C_vuoto"),) * 2, ("M1513_C_vuoto.txt",) * 2))
# ### [M1513] (cura di 925ff0c8) le tre regole nuove PARTONO da qui (`corse_h2.F_DA`) e salvano da 11750: il loro k 11500 E' questo file
PARTENZA = os.path.join(M26, "C", "stato_011500.npz")
KS = list(range(11500, 18001, 250))
PROFILO_K, ANELLO, R_MAX, R_DENTRO = (11500, 14000, 16250, 18000), 2.0, 30.0, 10.0
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def main():
    import _presidio
    from solitone import toro as TO
    _presidio.avvia(os.path.join(_QUI, "corpo_fuso_mitosi_lettura.py"))
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1236] C-4 ESTESO: le letture uguali per C, C'', C', C''' e S1 (d1L), da k %d a %d ogni 250; nessun tick" % (KS[0], KS[-1]))
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        nodo0 = np.asarray(Z["mot"].inc.nodo)
        L = int(Z["L"])
        m1s, m2s = np.asarray(Z["m1"], float), np.asarray(Z["m2"], float)
        Z["metti"]()

    def stato(f):
        with np.load(f) as z:
            psi = z["psi_h"]
            meta = json.loads(str(z["meta"])) if "meta" in z.files else {}
            if "ii" in z.files:
                ii, jj, m1, m2 = z["ii"], z["jj"], z["m1"], z["m2"]
                nodo = np.empty(2 * len(ii), dtype=np.int64)
                nodo[0::2], nodo[1::2] = ii, jj
            else:
                nodo, m1, m2 = nodo0, m1s, m2s
        rho = np.bincount(nodo, weights=np.sum(np.abs(psi) ** 2, axis=1), minlength=len(m1))
        c1, c2, _x, _y = TO.centro(rho, m1, m2, L)
        d = np.asarray(TO.scarti(m1, m2, c1, c2, L))[:, :2]
        r = np.hypot(d[:, 0], d[:, 1])
        M = float(rho.sum())
        return {"R": float(np.sqrt(np.sum(rho * r ** 2) / M)), "M": M, "dentro": float(rho[r <= R_DENTRO].sum() / M), "rho": rho, "r": r,
                "c": (c1, c2), "norma": float(np.sum(np.abs(psi) ** 2)), "meta": meta, "psi": psi}

    def H_log(nomi):
        out = {}
        for nm in nomi:
            f = os.path.join(LOGD, nm)
            if os.path.exists(f):
                for riga in open(f, encoding="utf-8", errors="replace"):
                    m = re.match(r"^    k (\d+): .*; H ([+\-\d.e]+), E_persa ([+\-\d.e]+)", riga)
                    if m:
                        out[int(m.group(1))] = (float(m.group(2)), float(m.group(3)))
        return out
    S1 = {k: stato(os.path.join(D_S1, "stato_%06d.npz" % k)) for k in KS}
    T = {}
    for nome, (d_a, d_b), logs in REGOLE:
        fs = [os.path.join(d_a if k <= 16250 else d_b, "stato_%06d.npz" % k) for k in KS]
        if nome != "C":
            fs[KS.index(11500)] = PARTENZA
        if not all(os.path.exists(f) for f in fs):
            print("### %s: gli stati non ci sono tutti (%d su %d): la regola si legge quando la corsa c'e'" % (nome, sum(os.path.exists(f) for f in fs), len(fs)))
            continue
        T[nome] = {"S": {k: stato(f) for k, f in zip(KS, fs)}, "H": H_log(logs), "B": json.load(open(os.path.join(d_b, "nascite.json"), encoding="utf-8"))}
    C = T["C"]
    esito("(L-S1) prima della prima nascita: C/stato_011500 = d1L/stato_011500 (psi_h AL BIT; R uguale)",
          np.array_equal(C["S"][11500]["psi"], S1[11500]["psi"]), "R %.12f contro %.12f" % (C["S"][11500]["R"], S1[11500]["R"]))
    import hashlib
    sha = hashlib.sha1(open(PARTENZA, "rb").read()).hexdigest()
    for nome, (d_a, _d_b), logs in REGOLE[1:]:
        if nome not in T:
            continue
        da = T[nome]["S"][11750]["meta"].get("da", "")
        esito("(L-partenza) %s: il meta 'da' = M0026/C/stato_011500, e il suo sha1 = il .sha1 accanto" % nome.split()[0],
              os.path.normcase(os.path.abspath(da)) == os.path.normcase(PARTENZA) and open(PARTENZA + ".sha1", encoding="utf-8").read().split()[0] == sha, sha[:8])
        fin = [re.match(r"^### \S+: il codice (\d+); nascite (\d+)", r) for r in open(os.path.join(LOGD, logs[1]), encoding="utf-8", errors="replace")]
        fin = [m for m in fin if m]
        nl = int(fin[-1].group(2)) if fin else None
        esito("(L-nascite) %s: il registro = meta di stato_018000 = la riga finale del log (codice 0)" % nome.split()[0],
              bool(fin) and fin[-1].group(1) == "0" and len(T[nome]["B"]) == T[nome]["S"][18000]["meta"].get("nascite") == nl,
              "%d, %s, %s (eventi: per C' una coppia = 2 nodi)" % (len(T[nome]["B"]), T[nome]["S"][18000]["meta"].get("nascite"), nl))
    nb = len([b for b in C["B"] if b["k"] <= 18000])
    esito("(L-nascite) il registro di C fino a 18000 = meta di C_R3/stato_018000 = 963", nb == C["S"][18000]["meta"].get("nascite") == 963, "%d, %s" % (nb, C["S"][18000]["meta"].get("nascite")))
    print("-" * 134)
    print("### R(k), la massa entro r %.0f, la norma (ogni 1000; S1 = d1L)" % R_DENTRO)
    print("    %6s  %-34s" % ("k", "S1: R, dentro") + "".join("  %-44s" % (n + ": R, dentro, norma") for n in T))
    for k in KS:
        if k % 1000 == 0 or k in (11500, 16250, 18000):
            print("    %6d  R %7.3f, %.4f              " % (k, S1[k]["R"], S1[k]["dentro"]) + "".join("  R %7.3f, %.4f (S1 x %.3f), %.10e" % (
                t["S"][k]["R"], t["S"][k]["dentro"], t["S"][k]["dentro"] / S1[k]["dentro"], t["S"][k]["norma"]) for t in T.values()))
    print("### il profilo radiale: la frazione di massa per anello di %.0f" % ANELLO)
    bordi = np.arange(0.0, R_MAX + ANELLO, ANELLO)
    for k in PROFILO_K:
        for nome, s in [("S1", S1[k])] + [(n, t["S"][k]) for n, t in T.items()]:
            h, _ = np.histogram(s["r"], bins=bordi, weights=s["rho"])
            print("    k %5d %-6s %s" % (k, nome[:6], " ".join("%.3f" % v for v in h / s["M"])))
    print("### le nascite rispetto all'asse y (dallo stato salvato prima): per 1000, la mediana della distanza dal centro e dall'asse")
    for nome, t in T.items():
        dc, da, kk = [], [], []
        # ### [M1513] (cura di f319aa2c) un NATO = una voce: per C' `pos` e' la coppia `[[x1, y1], [x2, y2]]`, e la mappa e il ritmo contano NODI
        nati = [(b["k"], p) for b in t["B"] for p in (b["pos"] if np.ndim(b["pos"]) == 2 else [b["pos"]])]
        for bk, pos in nati:
            if bk > 18000:
                continue
            ks = ((bk - 1) // 250) * 250
            s = t["S"][max(ks, 11500)]
            d = np.asarray(TO.scarti(np.array([pos[0]]), np.array([pos[1]]), s["c"][0], s["c"][1], L))[0, :2]
            dc.append(float(np.hypot(*d)))
            da.append(abs(float(d[0])))
            kk.append(bk)
        dc, da, kk = np.array(dc), np.array(da), np.array(kk)
        for a in range(11000, 18000, 1000):
            q = (kk >= a) & (kk < a + 1000)
            if q.sum():
                print("    %-6s [%5d, %5d): %4d nascite; dal centro %.2f, dall'asse %.2f (entro 2 R: %.1f%%)" % (
                    nome[:6], a, a + 1000, int(q.sum()), float(np.median(dc[q])), float(np.median(da[q])), 100.0 * float(np.mean(dc[q] <= 2.0 * t["S"][a if a >= 11500 else 11500]["R"]))))
        print("    %-6s TUTTE: %d nascite; entro 2 R dello stato prima: %d" % (nome[:6], len(kk), int(sum(1 for b, x in zip(kk, dc) if x <= 2.0 * t["S"][max(((b - 1) // 250) * 250, 11500)]["R"]))))
        kb = kk
        bordi_r = np.arange((int(kb.min()) // 250) * 250, 18001, 250)
        y, _ = np.histogram(kb, bins=bordi_r)
        F = CML.adatta(0.5 * (bordi_r[:-1] + bordi_r[1:]), y.astype(float))
        print("    %-6s il ritmo (NESSUN verdetto: L1 aspetta la cura): devianza retta %.3f, esponenziale %.3f (il raddoppio %.0f tick); per 250: %s" % (
            nome[:6], F["retta"][1], F["esponenziale"][1], math.log(2.0) * (1.0 / F["esponenziale"][0][1]), " ".join(str(int(v)) for v in y)))
    print("### H e H + E_persa dai log (ogni 1000)")
    for nome, t in T.items():
        for k in sorted(t["H"]):
            if 11000 <= k <= 18000 and (k % 1000 == 0 or k == 18000):
                h, e = t["H"][k]
                print("    %-6s k %5d: H %+.6e, E_persa %+.6e, H + E_persa %+.6e" % (nome[:6], k, h, e, h + e))
    print("-" * 134)
    print("### IL RESPIRO C4 su [15500, 18000] (la definizione di S1: (max R - min R) / R medio; accanto, senza la tendenza)")
    kw = [k for k in KS if 15500 <= k <= 18000]

    def respiro(Rs):
        Rs = np.asarray(Rs)
        x = np.asarray(kw, float)
        res = Rs - np.polyval(np.polyfit(x, Rs, 1), x)
        return float((Rs.max() - Rs.min()) / Rs.mean()), float((res.max() - res.min()) / Rs.mean())
    r_s1, r_s1d = respiro([S1[k]["R"] for k in kw])
    print("    S1 (d1L): il respiro %.4f; senza la tendenza %.4f" % (r_s1, r_s1d))
    for nome, t in T.items():
        rr, rrd = respiro([t["S"][k]["R"] for k in kw])
        nati = len([b for b in t["B"] if b["k"] <= 18000])
        ver = ("SI RAFFREDDA FACENDO SPAZIO" if rr < 0.5 * r_s1 else "FA SPAZIO MA NON SI RAFFREDDA") if nati else "NON FA SPAZIO"
        print("    %-6s il respiro %.4f (%.3f di S1); senza la tendenza %.4f (%.3f di S1); IL VERDETTO C4 (la definizione di Luca): %s" % (nome[:6], rr, rr / r_s1, rrd, rrd / r_s1d, ver))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
