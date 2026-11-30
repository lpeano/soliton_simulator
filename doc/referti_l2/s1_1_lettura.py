# -*- coding: utf-8 -*-
r"""**[M1735-29] S1-1, LA LETTURA A CORSE CHIUSE: (i-a) R ACCESA E (i-b) R E n INTRINSECO, CONTRO C** *(DECISIONE DI LUCA 2026-11-29 17:35 e
[M1233-29] 12:33; il task history `doc/TASK_HISTORY/2026-11-29_m1735_29_S1_1.md`, sez. 2 e 4, le definizioni scritte PRIMA dei numeri, `9bc8ac6f`;
nessun tick)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/s1_1_lettura.py > doc/referti_l2/s1_1_lettura.txt

Le letture di `lettura_c4` *(R(k), la massa entro r 10, il profilo, le nascite contro l'asse y, il respiro C4)* per C, (i-a), (i-b) e S1, piu' i lobi,
il centro, le nascite per 1000, il costo per nodo, l'olonomia sui nati, lo spin del corpo. **Le soglie** *(la carta, S1-1)*:
- «la materia sente la curvatura» se almeno una fra R, la massa entro r 10, le nascite per 1000 cambia oltre il 5% rispetto a C a 18000;
- «cambia la struttura» se i lobi passano nell'altro settore *(confine a 45 gradi)* o la massa entro r 2 a 18000 non scende sotto quella a 11500.
- **«(i-b) differisce da C piu' di (i-a)»** *(la previsione; definita QUI, nel commit dello script, prima dei numeri)*: il massimo dei tre scarti
  relativi `|x / x_C - 1|` di (i-b) supera quello di (i-a).
- **«Si raffredda»**: il verdetto C4 di `lettura_c4` *(il respiro sotto la meta' di S1)*.
**Casi noti prima:** L-S1, L-partenza, L-nascite, K-R' dal registro, K-H0 *(l'olonomia sul regolare = 0)*, K-pol *(la polarizzazione di C a 18000 =
B-0, 0.7042)*.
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
import connessione_spin as CS  # noqa: E402
import m1346_verifica_B as VB  # noqa: E402

CTRL = os.path.join("E:" + os.sep, "soliton_simulator", "controllo")
M26, LOGD = os.path.join(CTRL, "M0026"), os.path.join(CTRL, "M1446", "log")
D_S1 = os.path.join(CTRL, "M2034", "coppia", "d1L")
PARTENZA = os.path.join(M26, "C", "stato_011500.npz")
REGOLE = (("C", (os.path.join(M26, "C"), os.path.join(M26, "C_R3")), ("M0026_C.txt", "M0026_C_R3.txt")),
          ("(i-a)", (os.path.join(M26, "C_S1_1_ia"),) * 2, ("M1735-29_S1_1_ia.txt",) * 2),
          ("(i-b)", (os.path.join(M26, "C_S1_1_ib"),) * 2, ("M1735-29_S1_1_ib.txt",) * 2))
KS = list(range(11500, 18001, 250))
PROFILO_K, ANELLO, R_MAX, R_DENTRO, R_CENTRO = (11500, 14000, 16250, 18000), 2.0, 30.0, 10.0, 2.0
SOGLIA, ANNI = 0.05, 6.5          # ### le soglie della carta: il 5%; le nascite per 1000 = il totale su [11500, 18000] / 6.5
POL_B0 = "0.7042"                 # ### B-0 (`m1401_berry_B0.txt`, C a 18000): il caso noto K-pol, confrontato come B-0 lo stampa
RHO_MIN = 1e-6
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def main():
    import _presidio
    from solitone import toro as TO
    for f in ("connessione_spin.py", "m1346_verifica_B.py", "corpo_fuso_mitosi.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1735-29] S1-1, LA LETTURA: C, (i-a) R accesa, (i-b) R e n intrinseco, e S1 (d1L), da k %d a %d ogni 250; nessun tick" % (KS[0], KS[-1]))
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        nodo0 = np.asarray(Z["mot"].inc.nodo)
        n0 = int(Z["mot"].inc.n)
        geo_n0 = np.array(Z["mot"].geo.n, dtype=float, copy=True)
        L = int(Z["L"])
        m1s, m2s = np.asarray(Z["m1"], float), np.asarray(Z["m2"], float)
        Z["metti"]()

    def stato(f, pieno=False):
        with np.load(f) as z:
            psi = z["psi_h"]
            meta = json.loads(str(z["meta"])) if "meta" in z.files else {}
            if "ii" in z.files:
                ii, jj, m1, m2 = z["ii"], z["jj"], z["m1"], z["m2"]
                nodo = np.empty(2 * len(ii), dtype=np.int64)
                nodo[0::2], nodo[1::2] = ii, jj
                extra = {"ii": np.asarray(ii, np.int64), "jj": np.asarray(jj, np.int64), "tri": np.asarray(z["ori_cicli"], np.int64),
                         "geo_n": np.asarray(z["geo_n"], float)} if pieno else {}
            else:
                nodo, m1, m2 = nodo0, m1s, m2s
                extra = {}
        nn = len(m1)
        rho = np.bincount(nodo, weights=np.sum(np.abs(psi) ** 2, axis=1), minlength=nn)
        c1, c2, _x, _y = TO.centro(rho, m1, m2, L)
        d = np.asarray(TO.scarti(m1, m2, c1, c2, L))[:, :2]
        r = np.hypot(d[:, 0], d[:, 1])
        M = float(rho.sum())
        out = {"R": float(np.sqrt(np.sum(rho * r ** 2) / M)), "M": M, "dentro": float(rho[r <= R_DENTRO].sum() / M), "rho": rho, "r": r, "d": d,
               "c": (c1, c2), "meta": meta, "psi": psi, "centro": float(rho[r < R_CENTRO].sum() / M)}
        if pieno:
            # ### la polarizzazione di B-0, riga per riga (`m1401_berry_B0.main`)
            S = np.zeros((nn, 2), dtype=complex)
            np.add.at(S, nodo, psi)
            sp = np.zeros((nn, 3))
            a_, b_ = psi[:, 0], psi[:, 1]
            ab = np.conj(a_) * b_
            for q, comp in enumerate((2 * ab.real, 2 * ab.imag, np.abs(a_) ** 2 - np.abs(b_) ** 2)):
                sp[:, q] = np.bincount(nodo, weights=comp, minlength=nn)
            with np.errstate(invalid="ignore", divide="ignore"):
                pol = np.linalg.norm(sp, axis=1) / rho
            s2 = np.abs(S[:, 0]) ** 2 + np.abs(S[:, 1]) ** 2
            vivo = s2 >= RHO_MIN
            out["pol"] = float(np.nanmedian(pol[(r <= out["R"]) & vivo]))
            out.update(extra)
        return out

    def lobi(s):
        Q = np.einsum("v,vi,vj->ij", s["rho"], s["d"], s["d"]) / s["M"]
        w, V = np.linalg.eigh(Q)
        v = V[:, 1]
        ang = math.degrees(math.atan2(v[1], v[0])) % 180.0
        return ang, float(w[1] / w[0]), ("y" if abs(ang - 90.0) < 45.0 else "x")

    def H_log(nomi):
        out = {}
        for nm in dict.fromkeys(nomi):
            f = os.path.join(LOGD, nm)
            if os.path.exists(f):
                for riga in open(f, encoding="utf-8", errors="replace"):
                    m = re.match(r"^    k (\d+): .*; H ([+\-\d.e]+), E_persa ([+\-\d.e]+)", riga)
                    if m:
                        out[int(m.group(1))] = (float(m.group(2)), float(m.group(3)))
        return out

    def olonomia(s, nati):
        om, _nm, (ordine, _posto, arco) = CS.omega_archi(s["ii"], s["jj"], len(s["rho"]), s["tri"], s["geo_n"])
        hol, _W = CS.olonomie(s["ii"], om, ordine, arco)
        g = np.array([len(o) for o in ordine])
        h = np.degrees(np.abs(hol[nati]))
        return float(h.mean()), float(np.mean(np.abs(hol)) * 180.0 / math.pi), np.bincount(g[nati], minlength=12)

    S1 = {k: stato(os.path.join(D_S1, "stato_%06d.npz" % k)) for k in KS}
    T = {}
    for nome, (d_a, d_b), logs in REGOLE:
        fs = [os.path.join(d_a if k <= 16250 else d_b, "stato_%06d.npz" % k) for k in KS]
        if nome != "C":
            fs[KS.index(11500)] = PARTENZA
        assert all(os.path.exists(f) for f in fs), "%s: gli stati non ci sono tutti" % nome
        T[nome] = {"S": {k: stato(f, pieno=(k == 18000)) for k, f in zip(KS, fs)}, "H": H_log(logs),
                   "B": [b for b in json.load(open(os.path.join(d_b, "nascite.json"), encoding="utf-8")) if b["k"] <= 18000], "logs": logs, "d": d_b}
    C = T["C"]
    esito("(L-S1) prima della prima nascita: C/stato_011500 = d1L/stato_011500 (psi_h AL BIT)", np.array_equal(C["S"][11500]["psi"], S1[11500]["psi"]))
    esito("(L-nascite) il registro di C fino a 18000 = meta di C_R3/stato_018000 = 963", len(C["B"]) == C["S"][18000]["meta"].get("nascite") == 963,
          "%d, %s" % (len(C["B"]), C["S"][18000]["meta"].get("nascite")))
    for nome in ("(i-a)", "(i-b)"):
        t = T[nome]
        da = t["S"][11750]["meta"].get("da", "")
        esito("(L-partenza) %s: il meta 'da' = M0026/C/stato_011500" % nome, os.path.normcase(os.path.abspath(da)) == os.path.normcase(PARTENZA), da)
        fin = [re.match(r"^### S1-1 \S+: il codice (\d+); nascite (\d+)", r) for r in open(os.path.join(LOGD, t["logs"][1]), encoding="utf-8", errors="replace")]
        fin = [m for m in fin if m]
        nl = int(fin[-1].group(2)) if fin else None
        esito("(L-nascite) %s: il registro = meta di stato_018000 = la riga finale del log (codice 0)" % nome,
              bool(fin) and fin[-1].group(1) == "0" and len(t["B"]) == t["S"][18000]["meta"].get("nascite") == nl,
              "%d, %s, %s" % (len(t["B"]), t["S"][18000]["meta"].get("nascite"), nl))
        esito("(K-R') %s: la prima nascita (k, arco) = quella di C" % nome, (t["B"][0]["k"], t["B"][0]["a"]) == (C["B"][0]["k"], C["B"][0]["a"]),
              "(%d, %d) contro (%d, %d)" % (t["B"][0]["k"], t["B"][0]["a"], C["B"][0]["k"], C["B"][0]["a"]))
        sep = next((q for q, (x, y) in enumerate(zip(t["B"], C["B"])) if (x["k"], x["a"]) != (y["k"], y["a"])), None)
        print("    %s: la sequenza delle nascite (k, arco) = C fino alla nascita %s; la prima diversa a k %s (in C a k %s)" % (
            nome, sep, t["B"][sep]["k"] if sep is not None else "-", C["B"][sep]["k"] if sep is not None else "-"))
        esito("(L-nati) %s: i nodi nati del registro = gli id da 26244 in su, uno per nascita" % nome,
              [b["nodi"]["n"] for b in t["B"]] == list(range(n0, n0 + len(t["B"]))), "")
    ii0, jj0 = nodo0[0::2].astype(np.int64), nodo0[1::2].astype(np.int64)
    tri0 = VB.triangoli(ii0, jj0, n0, m1s, m2s, L, TO)
    om0, _n, (ord0, _p, arc0) = CS.omega_archi(ii0, jj0, n0, tri0, geo_n0)
    hol0, _W = CS.olonomie(ii0, om0, ord0, arc0)
    esito("(K-H0) l'olonomia sul regolare (C a 11500) = 0 su tutti i nodi, entro 1e-12", float(np.max(np.abs(hol0))) <= 1e-12, "max %.3e" % float(np.max(np.abs(hol0))))
    esito("(K-pol) la polarizzazione di C a 18000 = B-0 (%s, come B-0 la stampa)" % POL_B0, "%.4f" % C["S"][18000]["pol"] == POL_B0, "%.10f" % C["S"][18000]["pol"])
    noti = all(OK.values())
    print("-" * 134)
    print("### R(k), la massa entro r %.0f (ogni 1000; S1 = d1L)" % R_DENTRO)
    print("    %6s  %-24s" % ("k", "S1: R, dentro") + "".join("  %-36s" % (n + ": R, dentro (x S1)") for n in T))
    for k in KS:
        if k % 1000 == 0 or k in (11500, 16250, 18000):
            print("    %6d  R %7.3f, %.4f      " % (k, S1[k]["R"], S1[k]["dentro"]) + "".join("  R %7.3f, %.4f (S1 x %.3f)          " % (
                t["S"][k]["R"], t["S"][k]["dentro"], t["S"][k]["dentro"] / S1[k]["dentro"]) for t in T.values()))
    print("### il profilo radiale: la frazione di massa per anello di %.0f" % ANELLO)
    bordi = np.arange(0.0, R_MAX + ANELLO, ANELLO)
    for k in PROFILO_K:
        for nome, s in [("S1", S1[k])] + [(n, t["S"][k]) for n, t in T.items()]:
            h, _ = np.histogram(s["r"], bins=bordi, weights=s["rho"])
            print("    k %5d %-6s %s" % (k, nome, " ".join("%.3f" % v for v in h / s["M"])))
    print("### le nascite rispetto all'asse y (dallo stato salvato prima): per 1000, la mediana della distanza dal centro e dall'asse")
    for nome, t in T.items():
        dc, da_, kk = [], [], []
        for b in t["B"]:
            ks = ((b["k"] - 1) // 250) * 250
            s = t["S"][max(ks, 11500)]
            d = np.asarray(TO.scarti(np.array([b["pos"][0]]), np.array([b["pos"][1]]), s["c"][0], s["c"][1], L))[0, :2]
            dc.append(float(np.hypot(*d)))
            da_.append(abs(float(d[0])))
            kk.append(b["k"])
        dc, da_, kk = np.array(dc), np.array(da_), np.array(kk)
        t["kk"] = kk
        for a in range(11000, 18000, 1000):
            q = (kk >= a) & (kk < a + 1000)
            if q.sum():
                print("    %-6s [%5d, %5d): %4d nascite; dal centro %.2f, dall'asse %.2f" % (nome, a, a + 1000, int(q.sum()), float(np.median(dc[q])), float(np.median(da_[q]))))
    print("### H e H + E_persa dai log (ogni 1000)")
    for nome, t in T.items():
        for k in sorted(t["H"]):
            if 11000 <= k <= 18000 and (k % 1000 == 0 or k == 18000):
                h, e = t["H"][k]
                print("    %-6s k %5d: H %+.6e, E_persa %+.6e, H + E_persa %+.6e" % (nome, k, h, e, h + e))
    print("### IL RESPIRO C4 su [15500, 18000] ((max R - min R) / R medio, la definizione di S1)")
    kw = [k for k in KS if 15500 <= k <= 18000]

    def respiro(Rs):
        Rs = np.asarray(Rs)
        return float((Rs.max() - Rs.min()) / Rs.mean())
    r_s1 = respiro([S1[k]["R"] for k in kw])
    print("    S1 (d1L): il respiro %.4f" % r_s1)
    for nome, t in T.items():
        rr = respiro([t["S"][k]["R"] for k in kw])
        t["C4"] = ("SI RAFFREDDA FACENDO SPAZIO" if rr < 0.5 * r_s1 else "FA SPAZIO MA NON SI RAFFREDDA") if t["B"] else "NON FA SPAZIO"
        print("    %-6s il respiro %.4f (%.3f di S1): IL VERDETTO C4: %s" % (nome, rr, rr / r_s1, t["C4"]))
    print("-" * 134)
    print("### A 18000: i lobi, il centro, le nascite, il costo, l'olonomia sui nati, lo spin del corpo")
    for nome, t in T.items():
        s = t["S"][18000]
        ang, ell, sett = lobi(s)
        nati = np.array([b["nodi"]["n"] for b in t["B"]], dtype=np.int64)
        hn, htutti, gradi = olonomia(s, nati)
        dh = np.array([b["DH"] for b in t["B"]])
        t["v"] = {"R": s["R"], "dentro": s["dentro"], "ritmo": len(t["B"]) / ANNI}
        t["lobi"], t["centro"] = sett, (s["centro"], t["S"][11500]["centro"])
        print("    %-6s i lobi: l'asse maggiore a %.2f gradi da x (settore %s), autovalori %.3f a 1; il centro (r < 2): %.4f a 18000 contro %.4f a 11500" % (
            nome, ang, sett, ell, s["centro"], t["S"][11500]["centro"]))
        print("    %-6s le nascite %d: per 1000 %.2f (su 6.5); in [17000, 18000) %d; DH medio %+.4f, E_persa / nascite %.4f (E_persa %.6e)" % (
            nome, len(t["B"]), len(t["B"]) / ANNI, int(((t["kk"] >= 17000) & (t["kk"] < 18000)).sum()), float(dh.mean()),
            s["meta"]["E_persa"] / len(t["B"]), s["meta"]["E_persa"]))
        print("    %-6s l'olonomia sui nati: media |hol| %.3f gradi (su tutti i nodi %.3f); i gradi dei nati a 18000: %s; lo spin del corpo (p, mediana entro R): %.4f" % (
            nome, hn, htutti, {g: int(c) for g, c in enumerate(gradi) if c}, s["pol"]))
    print("-" * 134)
    print("### I VERDETTI (le soglie della carta, scritte prima)%s" % ("" if noti else "  ### i casi noti sono FALLITI: NON valgono"))
    vc, lc, cc = C["v"], C["lobi"], C["centro"]
    scarto = {}
    for nome in ("(i-a)", "(i-b)"):
        t = T[nome]
        sc = {q: t["v"][q] / vc[q] - 1.0 for q in ("R", "dentro", "ritmo")}
        scarto[nome] = max(abs(x) for x in sc.values())
        sente = any(abs(x) > SOGLIA for x in sc.values())
        strut = t["lobi"] != lc or not (t["centro"][0] < t["centro"][1])
        print("    %-6s gli scarti da C: R %+.4f, la massa entro r 10 %+.4f, le nascite per 1000 %+.4f: %s" % (
            nome, sc["R"], sc["dentro"], sc["ritmo"], "LA MATERIA SENTE LA CURVATURA" if sente else "LA MATERIA NON SENTE LA CURVATURA (entro il 5%)"))
        print("    %-6s i lobi nel settore %s (C: %s); il centro %.4f -> %.4f (%s): %s" % (
            nome, t["lobi"], lc, t["centro"][1], t["centro"][0], "si svuota" if t["centro"][0] < t["centro"][1] else "NON si svuota",
            "CAMBIA LA STRUTTURA" if strut else "LA STRUTTURA NON CAMBIA"))
        print("    %-6s C4: %s (C: %s)" % (nome, t["C4"], C["C4"]))
    print("    (i-b) differisce da C piu' di (i-a)? il massimo scarto %.4f contro %.4f: %s" % (
        scarto["(i-b)"], scarto["(i-a)"], "SI'" if scarto["(i-b)"] > scarto["(i-a)"] else "NO"))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
