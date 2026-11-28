# -*- coding: utf-8 -*-
r"""**[M1058]/[M1226]/[M1233]/[M1249] CP2: IL VUOTO CON UNA NASCITA FORZATA, 500 TICK DEL VUOTO DI [M0106]** *(DECISIONI DI LUCA 2026-11-28;
la carta `doc/CARTA_mitosi.md`, «CP0 E CP2»; CP0 `50171dc5`: il tick e' `tick_GU`)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/cp2_vuoto.py noto > doc/referti_l2/cp2_vuoto_noto.txt
    E:\python\py3132\python.exe doc/referti_l2/cp2_vuoto.py corsa zero|a|ap|due        (dalla coda: 500 tick)
    E:\python\py3132\python.exe doc/referti_l2/cp2_vuoto.py lettura > doc/referti_l2/cp2_vuoto.txt

La scena L 162 SENZA materia *(`cp0_tick.vuoto`)*, il campo convertito *(`corpo_fuso_mitosi.converti`)*, l'arco 39123. **zero:** nessuna nascita;
**a / ap:** il nodo singolo «per lato» dal lato di `i` / di `j` *(`nascita_coppia.regola_lato`)*, SENZA flip *(`nas`)*; **due:** la coppia
*(`NasciteCoppia`)*. Poi 500 tick di `MT.PBR.tick_GU` *(`con_rampa(1.0)`)*; ogni 50 le letture per anello di 2 attorno al punto medio dell'arco
*(fino a 20)*: `rho_phi` medio, `J_phi` radiale medio *(`theta = arg somma conj(phi_0) phi`, `J = (rho_i + rho_j)/2 wrap(theta_j - theta_i)/|vec|` per
arco, proiettata sul raggio)*, `max delta` *(`pi - |Phi|` su tutte le placchette)*, la norma di `phi`. **Le soglie** *(la carta)*: `|rho(k) - rho(0)| <=
1e-9 k`, `|J| < 1e-6`, `delta < 1e-9`, la norma entro `1e-12` relativo.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import cp0_tick as CP0  # noqa: E402
import flusso_nascite as FN  # noqa: E402
import nascita_coppia as NC  # noqa: E402
import nato_vuoto_energia as NVE  # noqa: E402

CFM, MR, MR2, CT = NC.CFM, NC.MR, NC.MR2, NC.CT
CTRL = os.path.join("E:" + os.sep, "soliton_simulator", "controllo")
D_CP2 = os.path.join(CTRL, "M1226")
ARCO, N_TICK, OGNI = 39123, 500, 50
ANELLI = [(a, a + 2.0) for a in np.arange(0.0, 20.0, 2.0)]
SOGLIE = {"rho_per_tick": 1e-9, "J": 1e-6, "delta": 1e-9, "norma": 1e-12}
MODI = ("zero", "a", "ap", "due")
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def residuo_assoluto(g, rho):
    """### [la cura di 871c7b2e] D2 per il CANDIDATO nel vuoto: `max |div E - e (rho - media)|`, senza la divisione per `e max rho` *(nel vuoto
    `max rho = 0`)*. Una diagnostica: non entra nella scelta ne' in `H`."""
    G = g.div() - g.e * (rho - rho.mean())
    return float(np.max(np.abs(G)))


def d2_cp2():
    """### SOLO in CP2: `MV2.d2()` *(`Campi.residuo` assoluto, come F)* e il residuo del candidato assoluto *(`mitosi_regola.residuo` e il nome
    importato in `mitosi_regola_v2`)*."""
    import mitosi_vuoto_v2 as MV2
    MV2.d2()
    MR.residuo = residuo_assoluto
    MR2.residuo = residuo_assoluto


def regola_nas(Z, C, a, giro="stella"):
    """### la nascita forzata SENZA flip: il candidato `nas` *(nessun lato)*; `R` con le chiavi che `NasciteChi.nasci` legge."""
    nas = MR2.candidato(Z, C, a, None, giro)
    return {"H": [], "H_nascita": nas["H"], "scelto": -1, "gap": float("nan"), "lati": (), "nodi": nas["nodi"], "t": [nas["t"]], "cand": [nas]}, nas


def scena_e_nascita(Z, modo):
    """### la scena senza materia, il campo convertito, la nascita del `modo`. `(C, MT, X, Lp, centro, nati)`."""
    C0, _info, _X0 = CFM.V6.costruisci(Z, 2, CFM.V6.STATO_G3)
    P, _Pon, _m0 = CFM.D.parametri(Z, C0, True)
    C, MT = CP0.vuoto(Z)
    CFM.converti(Z, C)
    mot = Z["mot"]
    n, m = int(mot.inc.n), int(mot.inc.m)
    ii, jj = np.asarray(mot.inc.nodo[0::2]), np.asarray(mot.inc.nodo[1::2])
    i, j = int(ii[ARCO]), int(jj[ARCO])
    from solitone import posizioni as PZ
    centro = PZ.nuova(Z["m1"], Z["m2"], i, j, Z["L"])
    X = {"chi": np.zeros(n), "pi": np.zeros(n), "theta_a": np.zeros(m)}
    Lp = CT.Laplaciano(mot)
    import contatore as COn
    cont = COn.Contatore(X["theta_a"])
    cont.theta = X["theta_a"]
    en = CFM.Energia(Z, P)
    nati = []
    with NVE.contesti():
        if modo in ("a", "ap"):
            NS = CFM.NasciteChi(cont, np.zeros(m), centro, en, X)
            NS.regola = regola_nas
            with NC.regola_lato(Z, "i" if modo == "a" else "j"):
                b, Lp = NS.nasci(Z, C, ARCO, 0, "forzata (CP2-uno %s)" % modo, Lp)
            nati = [n]
            X = NS.X
        elif modo == "due":
            NS = NC.NasciteCoppia(cont, np.zeros(m), centro, en, X)
            b, Lp = NS.nasci(Z, C, ARCO, 0, "forzata (CP2-due)", Lp)
            nati = [n, n + 1]
            X = NS.X
    C.e_prec = C.campo.e
    return C, MT, X, Lp, centro, nati


def letture(Z, C, phi0, centro, L):
    """### `rho_phi` e `J_phi` radiale per anello, `max delta`, la norma."""
    from solitone import toro as TO
    mot = Z["mot"]
    ii, jj = np.asarray(mot.inc.nodo[0::2]), np.asarray(mot.inc.nodo[1::2])
    nodo = MR.nodo_h(ii, jj)
    n = int(mot.inc.n)
    phi = Z["st"]["phi_h"]
    rho = np.bincount(nodo, weights=np.abs(phi) ** 2, minlength=n)
    Zn = np.bincount(nodo, weights=np.real(np.conj(phi0) * phi), minlength=n) + 1j * np.bincount(nodo, weights=np.imag(np.conj(phi0) * phi), minlength=n)
    th = np.angle(Zn)
    d = np.asarray(TO.scarti(np.asarray(Z["m1"], float), np.asarray(Z["m2"], float), centro[0], centro[1], L))[:, :2]
    r = np.hypot(d[:, 0], d[:, 1])
    vec = np.asarray(C.campo.vec)
    lv = np.linalg.norm(vec, axis=1)
    Ja = 0.5 * (rho[ii] + rho[jj]) * np.angle(np.exp(1j * (th[jj] - th[ii]))) / lv
    mid = 0.5 * (d[ii] + d[jj])
    rm = np.hypot(mid[:, 0], mid[:, 1])
    rhat = mid / np.maximum(rm, 1e-12)[:, None]
    Jr = Ja * np.sum(rhat * vec / lv[:, None], axis=1)
    out = {"rho": [float(rho[(r >= a) & (r < b)].mean()) for a, b in ANELLI], "J": [float(Jr[(rm >= a) & (rm < b)].mean()) for a, b in ANELLI],
           "norma": float(np.sum(np.abs(phi) ** 2))}
    T = FN.triangoli(FN.adiacenza(ii, jj))
    out["delta"] = float(np.nanmax(FN.delta_di(ii, jj, phi, T)))
    return out


def noto():
    CFM.avvia()
    import _presidio
    for f in ("cp0_tick.py", "nascita_coppia.py", "flusso_nascite.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    _presidio.avvia(__file__)
    d2_cp2()
    print("=" * 134)
    print("[M1226] CP2, I CASI NOTI DELLE LETTURE E DELLE TRE NASCITE FORZATE (nessun tick)")
    print("=" * 134)
    for modo in MODI:
        with CFM.V6.GD.TC.scena() as Z:
            C, MT, X, Lp, centro, nati = scena_e_nascita(Z, modo)
            phi0 = Z["st"]["phi_h"].copy()
            L0 = letture(Z, C, phi0, centro, Z["L"])
            # ### [la cura di fallito2] lo zero ESATTO era un criterio mio sbagliato: theta porta l'arrotondamento del prodotto complesso
            esito("(K-%s) a k 0: |J| <= 1e-15 in ogni anello (theta = 0 per costruzione, a meno dell'arrotondamento)" % modo, max(abs(x) for x in L0["J"]) <= 1e-15,
                  "max |J| %.1e" % max(abs(x) for x in L0["J"]))
            esito("(K-%s) a k 0: tutte le placchette a pi (delta < 1e-9) dopo la nascita forzata" % modo, L0["delta"] < SOGLIE["delta"], "max delta %.1e; nati %s" % (L0["delta"], nati))
            if modo == "zero":
                from solitone import toro as TO
                d = np.asarray(TO.scarti(np.asarray(Z["m1"], float), np.asarray(Z["m2"], float), centro[0], centro[1], Z["L"]))[:, :2]
                r = np.hypot(d[:, 0], d[:, 1])
                nodo = MR.nodo_h(np.asarray(Z["mot"].inc.nodo[0::2]), np.asarray(Z["mot"].inc.nodo[1::2]))
                Z["st"]["phi_h"][...] = phi0 * np.exp(1j * 0.01 * r[nodo])
                Lq = letture(Z, C, phi0, centro, Z["L"])
                esito("(K-Jneg) DEVE FALLIRE lo zero: una fase radiale exp(i 0.01 r) da' |J| >= 1e-6 in qualche anello", max(abs(x) for x in Lq["J"]) >= SOGLIE["J"],
                      "max |J| %.3e" % max(abs(x) for x in Lq["J"]))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


def corsa(modo):
    CFM.avvia()
    import _presidio
    for f in ("cp0_tick.py", "nascita_coppia.py", "flusso_nascite.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    _presidio.avvia(__file__)
    d2_cp2()
    d_out = os.path.join(D_CP2, "CP2_" + modo)
    os.makedirs(d_out, exist_ok=True)
    f_out = os.path.join(d_out, "letture.json")
    assert not os.path.exists(f_out), "%s c'e' gia': non si riscrive" % f_out
    with CFM.V6.GD.TC.scena() as Z:
        C, MT, X, Lp, centro, nati = scena_e_nascita(Z, modo)
        phi0 = Z["st"]["phi_h"].copy()
        serie = {0: letture(Z, C, phi0, centro, Z["L"])}
        print("### [M1226] CP2-%s: i nati %s; 500 tick di tick_GU; k 0: %s" % (modo, nati, json.dumps(serie[0])[:200]))
        sys.stdout.flush()
        for k in range(1, N_TICK + 1):
            with MT.PBR.con_rampa(1.0):
                MT.PBR.tick_GU(Z["z"], Z["s"], C.legge, C.e0, C.campo)
            if k % OGNI == 0:
                serie[k] = letture(Z, C, phi0, centro, Z["L"])
                print("    k %d: max |J| %.3e; max delta %.3e; la norma %.12e" % (k, max(abs(x) for x in serie[k]["J"]), serie[k]["delta"], serie[k]["norma"]))
                sys.stdout.flush()
        json.dump({"modo": modo, "nati": nati, "centro": list(centro), "anelli": ANELLI, "serie": serie}, open(f_out, "w", encoding="utf-8"))
    return 0


def lettura():
    import _presidio
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1226] CP2, LA LETTURA: le soglie %s, per anello di 2 fino a 20" % SOGLIE)
    print("=" * 134)
    esiti = {}
    for modo in MODI:
        f = os.path.join(D_CP2, "CP2_" + modo, "letture.json")
        if not os.path.exists(f):
            print("### CP2-%s: la corsa non c'e'" % modo)
            continue
        S = {int(k): v for k, v in json.load(open(f, encoding="utf-8"))["serie"].items()}
        ks = sorted(S)
        r_ok = all(abs(S[k]["rho"][q] - S[0]["rho"][q]) <= SOGLIE["rho_per_tick"] * k for k in ks for q in range(len(ANELLI)))
        r_max = max(abs(S[k]["rho"][q] - S[0]["rho"][q]) / max(k, 1) for k in ks for q in range(len(ANELLI)))
        J_max = max(abs(x) for k in ks for x in S[k]["J"])
        d_max = max(S[k]["delta"] for k in ks)
        n_max = max(abs(S[k]["norma"] / S[0]["norma"] - 1.0) for k in ks)
        ok = r_ok and J_max < SOGLIE["J"] and d_max < SOGLIE["delta"] and n_max < SOGLIE["norma"]
        esiti[modo] = ok
        print("  CP2-%-4s: rho per tick max %.2e (%s); max |J| %.2e (%s); max delta %.2e (%s); la norma %.2e (%s) -> %s" % (
            modo, r_max, "ok" if r_ok else "NO", J_max, "ok" if J_max < SOGLIE["J"] else "NO", d_max, "ok" if d_max < SOGLIE["delta"] else "NO",
            n_max, "ok" if n_max < SOGLIE["norma"] else "NO", "PASSA" if ok else "NON PASSA"))
        for q, (a, b) in enumerate(ANELLI):
            print("      [%4.1f, %4.1f): rho %.6e -> %.6e; J a k %d %+.3e" % (a, b, S[0]["rho"][q], S[ks[-1]]["rho"][q], ks[-1], S[ks[-1]]["J"][q]))
    if "zero" in esiti:
        esito("(CP2-zero) il vuoto senza nascite passa le soglie (altrimenti le soglie non sono quelle del vuoto: FERMO)", esiti["zero"], "")
    if all(m in esiti for m in MODI):
        uno, due = esiti["a"] and esiti["ap"], esiti["due"]
        ver = "la coppia NON e' necessaria all'invisibilita'" if uno and due else ("la coppia e' la regola" if due else ("FERMO: nessuna passa" if not esiti["a"] and not esiti["ap"] else "ALTRO (un solo lato passa)"))
        print("### IL VERDETTO DI H-2 ([M1233]): %s; (a) %s, (a') %s%s" % (ver, esiti["a"], esiti["ap"], "; CHIRALE: (a) e (a') diversi" if esiti["a"] != esiti["ap"] else ""))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


def main(argv):
    a = argparse.ArgumentParser()
    a.add_argument("modo", choices=("noto", "corsa", "lettura"))
    a.add_argument("quale", nargs="?", choices=MODI)
    x = a.parse_args(argv)
    if x.modo == "noto":
        return noto()
    if x.modo == "corsa":
        return corsa(x.quale)
    return lettura()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
