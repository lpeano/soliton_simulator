# -*- coding: utf-8 -*-
r"""**[M1506] CP2-chi: L'INVISIBILITA' CON TUTTA LA FISICA, DAL VUOTO ALL'EQUILIBRIO DI chi** *(DECISIONE DI LUCA 2026-11-28 15:06; la carta
`doc/CARTA_mitosi.md`, «CP2-chi»)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/cp2_chi.py noto > doc/referti_l2/cp2_chi_noto.txt     (chi_eq e K-eq)
    E:\python\py3132\python.exe doc/referti_l2/cp2_chi.py corsa zero|a|ap|due                       (dalla coda: 500 tick di tick_chi_v2)
    E:\python\py3132\python.exe doc/referti_l2/cp2_chi.py lettura > doc/referti_l2/cp2_chi.txt

La scena e le nascite di `cp2_vuoto` *(il vuoto L 162, l'arco 39123, (a), (a'), la coppia)*; il tick di C *(`tick_chi_v2`, nei contesti di `ciclo`)*;
`chi = chi_eq` uniforme *(`brentq` su `<chi_tick.forza(chi 1)> = 0`)*, `pi = 0`, eventualmente rilassato *(K-eq)*. Le letture di CP2 piu' l'ammaccatura
`|chi - chi_eq|` e `|pi|` per anello; le soglie della carta.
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

NC, NVE, CFM, MR, CT, CV2 = CP2.NC, CP2.NVE, CP2.CFM, CP2.MR, CP2.CT, CP2.NC.CV2
D_OUT = os.path.join(CP2.D_CP2, "CP2chi")
N_TICK, OGNI, BLOCCO, RILASSO_MAX, TOL_EQ = 500, 50, 100, 2000, 1e-9
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def avvia():
    CFM.avvia()
    import _presidio
    for f in ("cp2_vuoto.py", "nascita_coppia.py", "cp0_tick.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    _presidio.avvia(__file__)
    CP2.d2_cp2()


def chi_equilibrio(Z, P, Lp):
    """### `chi_eq`: la radice di `<forza(chi 1)>` *(rho = 0)*; `(chi_eq, max |F| alla radice, -c0/m2)`."""
    from scipy.optimize import brentq
    mot, st, par = Z["mot"], Z["st"], Z["par"]
    n = int(mot.inc.n)

    def f(c):
        return float(np.mean(CT.forza(mot, st, par, P, Lp, np.full(n, c))))
    c_lin = -P.c0 / P.m2
    a, b = c_lin - 50.0, c_lin + 50.0
    assert f(a) * f(b) < 0, "la forza non cambia segno in [%g, %g]" % (a, b)
    c = brentq(f, a, b, xtol=1e-14, rtol=1e-15, maxiter=500)
    return c, float(np.max(np.abs(CT.forza(mot, st, par, P, Lp, np.full(n, c))))), c_lin


def prepara(Z, modo):
    """### la scena senza materia, `chi_eq`, il rilassamento (K-eq), poi la nascita. `(C, X, Lp, centro, nati, chi_eq, rilassati)`."""
    C0, _i, _x = CFM.V6.costruisci(Z, 2, CFM.V6.STATO_G3)
    P, _Pon, _m0 = CFM.D.parametri(Z, C0, True)
    C, _MT = CP2.CP0.vuoto(Z)
    CFM.converti(Z, C)
    mot = Z["mot"]
    n, m = int(mot.inc.n), int(mot.inc.m)
    Lp = CT.Laplaciano(mot)
    chi_eq, Fmax, c_lin = chi_equilibrio(Z, P, Lp)
    X = {"chi": np.full(n, chi_eq), "pi": np.zeros(n), "theta_a": np.zeros(m)}
    rilassati, ok_eq, dmax = 0, False, float("nan")
    with NVE.contesti():
        while rilassati < RILASSO_MAX:
            c_prima = X["chi"].copy()
            for _ in range(BLOCCO):
                CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, X)
            rilassati += BLOCCO
            dmax = float(np.max(np.abs(X["chi"] - c_prima)))
            if dmax < TOL_EQ:
                ok_eq = True
                break
    X["theta_a"][...] = 0.0
    from solitone import posizioni as PZ
    ii, jj = np.asarray(mot.inc.nodo[0::2]), np.asarray(mot.inc.nodo[1::2])
    centro = PZ.nuova(Z["m1"], Z["m2"], int(ii[CP2.ARCO]), int(jj[CP2.ARCO]), Z["L"])
    import contatore as COn
    cont = COn.Contatore(X["theta_a"])
    cont.theta = X["theta_a"]
    en = CFM.Energia(Z, P)
    nati = []
    with NVE.contesti():
        if modo in ("a", "ap"):
            NS = CFM.NasciteChi(cont, np.zeros(m), centro, en, X)
            NS.regola = CP2.regola_nas
            with NC.regola_lato(Z, "i" if modo == "a" else "j"):
                _b, Lp = NS.nasci(Z, C, CP2.ARCO, 0, "forzata (CP2-chi uno %s)" % modo, Lp)
            nati, X = [n], NS.X
        elif modo == "due":
            NS = NC.NasciteCoppia(cont, np.zeros(m), centro, en, X)
            _b, Lp = NS.nasci(Z, C, CP2.ARCO, 0, "forzata (CP2-chi due)", Lp)
            nati, X = [n, n + 1], NS.X
    return C, P, X, Lp, centro, nati, {"chi_eq": chi_eq, "Fmax": Fmax, "c_lin": c_lin, "rilassati": rilassati, "ok_eq": ok_eq, "dmax": dmax}


def letture_chi(Z, C, phi0, centro, X, chi_eq):
    from solitone import toro as TO
    out = CP2.letture(Z, C, phi0, centro, Z["L"])
    d = np.asarray(TO.scarti(np.asarray(Z["m1"], float), np.asarray(Z["m2"], float), centro[0], centro[1], Z["L"]))[:, :2]
    r = np.hypot(d[:, 0], d[:, 1])
    out["amm"] = [float(np.abs(X["chi"][(r >= a) & (r < b)] - chi_eq).mean()) for a, b in CP2.ANELLI]
    out["pi"] = [float(np.abs(X["pi"][(r >= a) & (r < b)]).mean()) for a, b in CP2.ANELLI]
    return out


def noto():
    avvia()
    print("=" * 134)
    print("[M1506] CP2-chi, I CASI NOTI: chi_eq e K-eq (il rilassamento a blocchi di %d tick, fino a %d)" % (BLOCCO, RILASSO_MAX))
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        _C, P, X, _Lp, _c, _n, info = prepara(Z, "zero")
        print("  chi_eq %.15f (-c0/m2 %.6f); max |F| alla radice %.3e; rilassati %d tick; l'ultimo blocco max |Delta chi| %.3e" % (
            info["chi_eq"], info["c_lin"], info["Fmax"], info["rilassati"], info["dmax"]))
        esito("(K-eq) da chi_eq: 100 tick senza nascita con max |Delta chi| < 1e-9 (senza rilassamento)", info["ok_eq"] and info["rilassati"] == BLOCCO,
              "rilassati %d tick" % info["rilassati"])
        esito("(K-eq') lo stato di partenza e' stazionario entro 1e-9 (dopo il rilassamento dichiarato)", info["ok_eq"], "l'ultimo blocco %.3e" % info["dmax"])
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


def corsa(modo, lunga=False):
    """### `lunga` ([M1513], la carta «DOPO CP2»): 5000 tick, letture ogni 250, in `CP2chi5000_<modo>`."""
    global N_TICK, OGNI
    if lunga:
        N_TICK, OGNI = 5000, 250
    avvia()
    d_out = os.path.join((D_OUT + "5000" if lunga else D_OUT) + "_" + modo)
    os.makedirs(d_out, exist_ok=True)
    f_out = os.path.join(d_out, "letture.json")
    assert not os.path.exists(f_out), "%s c'e' gia'" % f_out
    with CFM.V6.GD.TC.scena() as Z:
        C, P, X, Lp, centro, nati, info = prepara(Z, modo)
        phi0 = Z["st"]["phi_h"].copy()
        serie = {0: letture_chi(Z, C, phi0, centro, X, info["chi_eq"])}
        print("### [M1506] CP2-chi-%s: i nati %s; %s" % (modo, nati, json.dumps(info)))
        sys.stdout.flush()
        with NVE.contesti():
            for k in range(1, N_TICK + 1):
                CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, X)
                if k % OGNI == 0:
                    serie[k] = letture_chi(Z, C, phi0, centro, X, info["chi_eq"])
                    print("    k %d: max |J| %.3e; max delta %.3e; max ammaccatura %.3e; max |pi| %.3e" % (
                        k, max(abs(x) for x in serie[k]["J"]), serie[k]["delta"], max(serie[k]["amm"]), max(serie[k]["pi"])))
                    sys.stdout.flush()
        json.dump({"modo": modo, "nati": nati, "info": info, "anelli": CP2.ANELLI, "serie": serie}, open(f_out, "w", encoding="utf-8"))
    return 0


def lettura():
    import _presidio
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1506] CP2-chi, LA LETTURA: le soglie di CP2 %s; l'ammaccatura <= 2 x la deriva di zero; |pi| < 1e-9" % CP2.SOGLIE)
    print("=" * 134)
    S = {}
    for modo in CP2.MODI:
        f = os.path.join(D_OUT + "_" + modo, "letture.json")
        if os.path.exists(f):
            S[modo] = {int(k): v for k, v in json.load(open(f, encoding="utf-8"))["serie"].items()}
    if "zero" not in S:
        print("### la corsa zero non c'e'")
        return 1
    esiti = {}
    for modo, T in S.items():
        ks = sorted(T)
        r_ok = all(abs(T[k]["rho"][q] - T[0]["rho"][q]) <= CP2.SOGLIE["rho_per_tick"] * k for k in ks for q in range(len(CP2.ANELLI)))
        J_max = max(abs(x) for k in ks for x in T[k]["J"])
        d_max = max(T[k]["delta"] for k in ks)
        n_max = max(abs(T[k]["norma"] / T[0]["norma"] - 1.0) for k in ks)
        a_ok = all(T[k]["amm"][q] <= 2.0 * S["zero"][k]["amm"][q] + 1e-300 for k in ks for q in range(len(CP2.ANELLI))) if modo != "zero" else True
        a_rap = max(T[k]["amm"][q] / max(S["zero"][k]["amm"][q], 1e-300) for k in ks for q in range(len(CP2.ANELLI)) if k > 0)
        p_max = max(x for k in ks for x in T[k]["pi"])
        phi_ok = r_ok and J_max < CP2.SOGLIE["J"] and d_max < CP2.SOGLIE["delta"] and n_max < CP2.SOGLIE["norma"]
        chi_ok = a_ok and p_max < 1e-9
        esiti[modo] = (phi_ok, chi_ok)
        print("  CP2-chi-%-4s: phi: rho %s, max |J| %.2e, max delta %.2e, la norma %.2e -> %s; chi: l'ammaccatura max %.3e volte zero (%s), max |pi| %.2e -> %s" % (
            modo, "ok" if r_ok else "NO", J_max, d_max, n_max, "ok" if phi_ok else "NO", a_rap, "ok" if a_ok else "NO", p_max, "ok" if chi_ok else "NO"))
    esito("(CP2-chi-zero) il vuoto senza nascite passa le soglie di phi", esiti["zero"][0], "")
    print("### IL VERDETTO (CP2 di tick_GU: nessuna passa, ded5dd03; CP2-chi: phi %s, chi %s)" % ({m: e[0] for m, e in esiti.items()}, {m: e[1] for m, e in esiti.items()}))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


def lettura_lunga():
    """### [M1513] (alfa) sulle CP2-chi a 5000 tick: le pendenze di `q1` rho, `q2` J, `q3` delta, `q4` l'ammaccatura, `q5` |pi| su `[2500, 5000]`
    contro `[0, 500]` *(sotto 1/10: si assesta)*; il tempo *(la prima finestra `[k, k + 1000]` da cui tutte restano sotto 1/10)*; i valori a 5000."""
    import cp2_lungo as CL
    import _presidio
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1513] CP2-chi A 5000 TICK: (alfa) si assesta? (le pendenze su [2500, 5000] contro [0, 500], sotto 1/10)")
    print("=" * 134)
    for modo in ("zero", "a", "due"):
        f = os.path.join(D_OUT + "5000_" + modo, "letture.json")
        if not os.path.exists(f):
            print("### %s: la corsa non c'e'" % modo)
            continue
        S = {int(k): v for k, v in json.load(open(f, encoding="utf-8"))["serie"].items()}
        ks = sorted(S)
        q = {"q1 rho": [max(abs(S[k]["rho"][i] - S[0]["rho"][i]) for i in range(len(CP2.ANELLI))) for k in ks], "q2 J": [max(abs(x) for x in S[k]["J"]) for k in ks],
             "q3 delta": [S[k]["delta"] for k in ks], "q4 amm": [max(S[k]["amm"]) for k in ks], "q5 pi": [max(S[k]["pi"]) for k in ks]}
        ass = True
        print("  %s:" % modo)
        for nome, v in q.items():
            p0, p1 = CL.pendenza(ks, v, 0, 500), CL.pendenza(ks, v, 2500, 5000)
            ok = (p0 == 0 and p1 == 0) or (p0 > 0 and p1 / p0 < 0.1)
            ass = ass and ok
            print("    %-8s pendenza [0, 500] %.3e, [2500, 5000] %.3e (il rapporto %.3f, %s); a 500 %.3e, a 5000 %.3e" % (nome, p0, p1, p1 / p0 if p0 > 0 else float("nan"), "ok" if ok else "NO", v[ks.index(500)], v[-1]))
        t_ass = None
        for kk in ks:
            if kk + 1000 > ks[-1]:
                break
            if all(CL.pendenza(ks, v, j, j + 1000) <= 0.1 * CL.pendenza(ks, v, 0, 500) or CL.pendenza(ks, v, 0, 500) == 0 for v in q.values() for j in ks if kk <= j and j + 1000 <= ks[-1]):
                t_ass = kk
                break
        print("    (alfa) %s; il tempo %s; l'ammaccatura per anello a 5000: %s" % ("SI ASSESTA" if ass else "NON si assesta", t_ass, " ".join("%.2e" % x for x in S[ks[-1]]["amm"])))
    print("=" * 134)
    return 0


def main(argv):
    a = argparse.ArgumentParser()
    a.add_argument("modo", choices=("noto", "corsa", "lettura", "corsa_lunga", "lettura_lunga"))
    a.add_argument("quale", nargs="?", choices=CP2.MODI)
    x = a.parse_args(argv)
    return {"noto": noto, "lettura": lettura, "lettura_lunga": lettura_lunga}[x.modo]() if x.modo in ("noto", "lettura", "lettura_lunga") else corsa(x.quale, lunga=(x.modo == "corsa_lunga"))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
