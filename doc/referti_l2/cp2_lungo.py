# -*- coding: utf-8 -*-
r"""**[M1513] CP2 PROLUNGATE A 5000 TICK: IL VUOTO SI ASSESTA SUL GRAFO CRESCIUTO?** *(DECISIONE DI LUCA 2026-11-28 15:13; la carta
`doc/CARTA_mitosi.md`, «DOPO CP2»)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/cp2_lungo.py corsa zero|a|due        (dalla coda: 5000 tick di tick_GU)
    E:\python\py3132\python.exe doc/referti_l2/cp2_lungo.py lettura > doc/referti_l2/cp2_lungo.txt

La scena e la nascita come `cp2_vuoto.scena_e_nascita` *(riga per riga, coi suoi pezzi: `cp2_vuoto` importato, NON modificato, perche' le CP2-chi
lo usano)*, in piu' `P` e il DH della nascita; 5000 tick di `MT.PBR.tick_GU`; ogni 250 le letture di `cp2_vuoto.letture` e l'energia del vuoto
`H` *(`corpo_fuso_mitosi.Energia`, `chi = 0`)*. **La lettura** *(la carta)*: (alfa) le pendenze di `q1 = max |rho(k) - rho(0)|`, `q2 = max |J|`,
`q3 = max delta` su `[2500, 5000]` contro `[0, 500]` *(sotto 1/10: si assesta)* e il tempo *(la prima finestra `[k, k + 1000]` sotto 1/10 da cui
tutte restano sotto)*; (beta) `H(5000) - H(0)` meno quello della zero, piu' il DH della nascita, per nodo nato; (gamma) `rho` per anello a 5000 e `delta`.
"""
import argparse
import json
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import cp2_vuoto as CP2  # noqa: E402

CFM, NVE, NC, CT = CP2.CFM, CP2.NVE, CP2.NC, CP2.CT
D_OUT = os.path.join(CP2.D_CP2, "CP2lungo")
N_TICK, OGNI = 5000, 250
MODI = ("zero", "a", "due")


def scena(Z, modo):
    """### `cp2_vuoto.scena_e_nascita` riga per riga, in piu' `P`, l'`Energia` e il DH della nascita."""
    C0, _i, _x = CFM.V6.costruisci(Z, 2, CFM.V6.STATO_G3)
    P, _Pon, _m0 = CFM.D.parametri(Z, C0, True)
    C, MT = CP2.CP0.vuoto(Z)
    CFM.converti(Z, C)
    mot = Z["mot"]
    n, m = int(mot.inc.n), int(mot.inc.m)
    ii, jj = np.asarray(mot.inc.nodo[0::2]), np.asarray(mot.inc.nodo[1::2])
    from solitone import posizioni as PZ
    centro = PZ.nuova(Z["m1"], Z["m2"], int(ii[CP2.ARCO]), int(jj[CP2.ARCO]), Z["L"])
    X = {"chi": np.zeros(n), "pi": np.zeros(n), "theta_a": np.zeros(m)}
    Lp = CT.Laplaciano(mot)
    import contatore as COn
    cont = COn.Contatore(X["theta_a"])
    cont.theta = X["theta_a"]
    en = CFM.Energia(Z, P)
    nati, DH = [], 0.0
    with NVE.contesti():
        if modo == "a":
            NS = CFM.NasciteChi(cont, np.zeros(m), centro, en, X)
            NS.regola = CP2.regola_nas
            with NC.regola_lato(Z, "i"):
                b, Lp = NS.nasci(Z, C, CP2.ARCO, 0, "forzata (CP2 lunga a)", Lp)
            nati, X, DH = [n], NS.X, b["DH"]
        elif modo == "due":
            NS = NC.NasciteCoppia(cont, np.zeros(m), centro, en, X)
            b, Lp = NS.nasci(Z, C, CP2.ARCO, 0, "forzata (CP2 lunga due)", Lp)
            nati, X, DH = [n, n + 1], NS.X, b["DH"]
    C.e_prec = C.campo.e
    return C, MT, X, Lp, centro, nati, en, DH


def corsa(modo):
    CFM.avvia()
    import _presidio
    _presidio.avvia(os.path.join(_QUI, "cp2_vuoto.py"))
    _presidio.avvia(__file__)
    CP2.d2_cp2()
    d_out = D_OUT + "_" + modo
    os.makedirs(d_out, exist_ok=True)
    f_out = os.path.join(d_out, "letture.json")
    assert not os.path.exists(f_out), "%s c'e' gia'" % f_out
    with CFM.V6.GD.TC.scena() as Z:
        C, MT, X, Lp, centro, nati, en, DH = scena(Z, modo)
        phi0 = Z["st"]["phi_h"].copy()

        def H():
            with NVE.contesti():
                return float(en.H(C, X, Lp)[0])
        serie = {0: dict(CP2.letture(Z, C, phi0, centro, Z["L"]), H=H())}
        print("### [M1513] CP2 lunga %s: i nati %s; DH della nascita %+.6e; 5000 tick di tick_GU" % (modo, nati, DH))
        sys.stdout.flush()
        for k in range(1, N_TICK + 1):
            with MT.PBR.con_rampa(1.0):
                MT.PBR.tick_GU(Z["z"], Z["s"], C.legge, C.e0, C.campo)
            if k % OGNI == 0:
                serie[k] = dict(CP2.letture(Z, C, phi0, centro, Z["L"]), H=H())
                print("    k %d: max |J| %.3e; max delta %.3e; H %+.10e" % (k, max(abs(x) for x in serie[k]["J"]), serie[k]["delta"], serie[k]["H"]))
                sys.stdout.flush()
        json.dump({"modo": modo, "nati": nati, "DH": DH, "anelli": CP2.ANELLI, "serie": serie}, open(f_out, "w", encoding="utf-8"))
    return 0


def pendenza(ks, v, a, b):
    s = [(k, x) for k, x in zip(ks, v) if a <= k <= b]
    x, y = np.array([p[0] for p in s], float), np.array([p[1] for p in s], float)
    return abs(float(np.polyfit(x, y, 1)[0])) if len(s) >= 2 else float("nan")


def lettura():
    import _presidio
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1513] CP2 A 5000 TICK: (alfa) si assesta? (beta) quanto costa? (gamma) il vuoto nuovo al difetto")
    print("=" * 134)
    R = {}
    for modo in MODI:
        f = os.path.join(D_OUT + "_" + modo, "letture.json")
        if os.path.exists(f):
            d = json.load(open(f, encoding="utf-8"))
            R[modo] = (d, {int(k): v for k, v in d["serie"].items()})
    if "zero" not in R:
        print("### la zero non c'e'")
        return 1
    Hz = R["zero"][1]
    dHz = Hz[max(Hz)]["H"] - Hz[0]["H"]
    out = {}
    for modo, (d, S) in R.items():
        ks = sorted(S)
        q = {"q1 rho": [max(abs(S[k]["rho"][i] - S[0]["rho"][i]) for i in range(len(CP2.ANELLI))) for k in ks],
             "q2 J": [max(abs(x) for x in S[k]["J"]) for k in ks], "q3 delta": [S[k]["delta"] for k in ks]}
        ass, t_ass = True, None
        print("  %s (i nati %s; DH della nascita %+.6e):" % (modo, d["nati"], d["DH"]))
        for nome, v in q.items():
            p0, p1 = pendenza(ks, v, 0, 500), pendenza(ks, v, 2500, 5000)
            r = p1 / p0 if p0 > 0 else float("nan")
            ok = (p0 == 0 and p1 == 0) or (p0 > 0 and r < 0.1)
            ass = ass and ok
            print("    %-8s pendenza [0, 500] %.3e, [2500, 5000] %.3e: il rapporto %.3f (%s); a 500 %.3e, a 5000 %.3e" % (nome, p0, p1, r, "ok" if ok else "NO", v[ks.index(500)], v[-1]))
        for kk in ks:
            if kk + 1000 > ks[-1]:
                break
            if all((pendenza(ks, v, j, j + 1000) <= 0.1 * pendenza(ks, v, 0, 500) or pendenza(ks, v, 0, 500) == 0) for v in q.values() for j in ks if kk <= j and j + 1000 <= ks[-1]):
                t_ass = kk
                break
        dH = S[ks[-1]]["H"] - S[0]["H"] - dHz
        nn = max(len(d["nati"]), 1)
        out[modo] = (ass, t_ass, dH, d["DH"], nn)
        print("    (alfa) %s; il tempo dell'assestamento %s" % ("SI ASSESTA" if ass else "NON si assesta: il difetto irradia", t_ass))
        print("    (beta) H(5000) - H(0) meno la zero: %+.6e; il DH della nascita %+.6e; per nodo nato %+.6e" % (dH, d["DH"], (dH + d["DH"]) / nn))
        print("    (gamma) rho per anello a 5000: %s; delta %.3e" % (" ".join("%.4f" % x for x in S[ks[-1]]["rho"]), S[ks[-1]]["delta"]))
    if "a" in out and "due" in out:
        a_, d_ = out["a"], out["due"]
        costa_meno = (d_[2] + d_[3]) / d_[4] < (a_[2] + a_[3]) / a_[4]
        piu_fretta = d_[1] is not None and (a_[1] is None or d_[1] < a_[1])
        print("### LA COPPIA PREFERITA (la carta: costa meno per nodo nato E si assesta piu' in fretta): %s (costa meno %s, piu' in fretta %s)" % (
            "SI'" if costa_meno and piu_fretta else "NO", costa_meno, piu_fretta))
    print("=" * 134)
    return 0


def main(argv):
    a = argparse.ArgumentParser()
    a.add_argument("modo", choices=("corsa", "lettura"))
    a.add_argument("quale", nargs="?", choices=MODI)
    x = a.parse_args(argv)
    return corsa(x.quale) if x.modo == "corsa" else lettura()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
