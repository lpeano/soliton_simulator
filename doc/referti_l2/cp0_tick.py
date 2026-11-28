# -*- coding: utf-8 -*-
r"""**[M1226] D7, CP0: IL TICK DI C CONTRO IL TICK DEL VUOTO DI [M0106], 10 TICK DALLO STESSO STATO** *(DECISIONE DI LUCA 2026-11-28 12:26; la carta
`doc/CARTA_mitosi.md`, «CP0 E CP2»; nessuna corsa)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/cp0_tick.py > doc/referti_l2/cp0_tick.txt

La scena del triangolo L 162 SENZA materia *(`MT.vuoto_fresco(Z, t0)`: `psi = 0`, `phi = c(t0) phi_v`; `PO.campi(Z, rho_c, e)`)*; `P` dalla scena della
coppia *(`V6.costruisci`, `D.parametri`: costanti)*. **(A)** `tick_chi_v2(Z["z"], C.campo, P, Lp, X)`, `chi = pi = 0`, dentro i contesti di `ciclo`;
**(B)** `MT.PBR.tick_GU(Z["z"], Z["s"], C.legge, C.e0, C.campo)` dentro `con_rampa(1.0)` *(`controllo_senza_bordo.corsa_senza_bordo().passo`)*. **DEVE**
*(la lettera)*: dopo 10 tick `phi_h`, `psi_h`, `A`, `E` uguali AL BIT; altrimenti si scrive DOVE e DI QUANTO, e CP2 si fa col tick (B).
"""
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import nascita_coppia as NC  # noqa: E402
import nato_vuoto_energia as NVE  # noqa: E402

CFM, CT, CV2 = NC.CFM, NC.CT, NC.CV2
N_TICK = 10
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def vuoto(Z):
    """### la scena senza materia e il suo campo; `(C, MT)`."""
    MT, _MTR, _T1, _TRU, _TV, PO = CFM.V6.GD.TC.moduli()
    rho_c, e, t0 = MT.rho_c_assoluto(), MT.PB.E_DECISO, MT.G2.T0
    Z["g_e"] = np.zeros_like(Z["g_e"])
    MT.vuoto_fresco(Z, t0)
    mot, st = Z["mot"], Z["st"]
    mot.densita_materia(st)
    mot.densita_vuoto(st)
    mot.elicita(st)
    m = mot.inc.m
    C = PO.campi(Z, rho_c, e, np.zeros(m), np.zeros(m))
    import _u1_prototipo as U1
    U1.scrivi_U(mot, C.campo)
    return C, MT


def istantanea(Z, C):
    return {"st": {x: np.array(Z["st"][x], copy=True) for x in Z["chiavi"]}, "A": C.campo.A.copy(), "E": C.campo.E.copy(), "U": Z["mot"].geo.U.copy(),
            "cs": None if Z["mot"].cs is None else np.array(Z["mot"].cs, copy=True)}


def rimetti(Z, C, s):
    for x in Z["chiavi"]:
        Z["st"][x][...] = s["st"][x]
    C.campo.A[...] = s["A"]
    C.campo.E[...] = s["E"]
    Z["mot"].geo.U[...] = s["U"]
    if s["cs"] is not None:
        Z["mot"].cs = s["cs"].copy()


def main():
    CFM.avvia()
    import _presidio
    for f in ("nascita_coppia.py", "nato_vuoto_energia.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1226] D7, CP0: tick_chi_v2 (chi = 0) CONTRO tick_GU (il vuoto di [M0106]), %d tick dallo STESSO stato senza materia (L 162)" % N_TICK)
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        C0, _info, _X0 = CFM.V6.costruisci(Z, 2, CFM.V6.STATO_G3)
        P, _Pon, _m0 = CFM.D.parametri(Z, C0, True)
        C, MT = vuoto(Z)
        print("  il vuoto: max |psi_h| %.1e; somma |phi_h|^2 %.12e; P: kappa %r, c0 %r, m2 %r, c2 %r, e0 %r, s %r, f %r" % (
            float(np.max(np.abs(Z["st"]["psi_h"]))), float(np.sum(np.abs(Z["st"]["phi_h"]) ** 2)), P.kappa, P.c0, P.m2, P.c2, P.e0, P.s, P.f))
        s0 = istantanea(Z, C)
        n, m = Z["mot"].inc.n, Z["mot"].inc.m
        X = {"chi": np.zeros(n), "pi": np.zeros(n), "theta_a": np.zeros(m)}
        Lp = CT.Laplaciano(Z["mot"])
        with NVE.contesti():
            for _ in range(N_TICK):
                CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, X)
        sA = istantanea(Z, C)
        print("  (A) dopo %d tick: max |chi| %.3e, max |pi| %.3e, max |theta_a| %.3e" % (N_TICK, float(np.max(np.abs(X["chi"]))), float(np.max(np.abs(X["pi"]))), float(np.max(np.abs(X["theta_a"])))))
        rimetti(Z, C, s0)
        C.e_prec = C.campo.e
        for _ in range(N_TICK):
            with MT.PBR.con_rampa(1.0):
                MT.PBR.tick_GU(Z["z"], Z["s"], C.legge, C.e0, C.campo)
        sB = istantanea(Z, C)
        print("  (B) dopo %d tick" % N_TICK)
        diverse = {}
        for nome, a_, b_ in (("phi_h", sA["st"]["phi_h"], sB["st"]["phi_h"]), ("psi_h", sA["st"]["psi_h"], sB["st"]["psi_h"]), ("A", sA["A"], sB["A"]), ("E", sA["E"], sB["E"])):
            d = float(np.max(np.abs(a_ - b_)))
            ref = float(np.max(np.abs(a_))) or 1.0
            print("    %-6s max |A - B| %.3e (max |A| %.3e; relativo %.3e); AL BIT %s" % (nome, d, float(np.max(np.abs(a_))), d / ref, np.array_equal(a_, b_)))
            if not np.array_equal(a_, b_):
                diverse[nome] = d
        d0 = {x: float(np.max(np.abs(sB["st"][x] - s0["st"][x]))) for x in ("phi_h",)}
        print("    quanto si muove phi_h in 10 tick (B contro lo stato iniziale): %.3e" % d0["phi_h"])
        esito("(CP0) 10 tick: phi_h, psi_h, A, E di tick_chi_v2 (chi = 0) = quelli di tick_GU AL BIT", not diverse, "diverse %s" % diverse)
        if diverse:
            print("### CP0 NON coincide: la differenza e' scritta sopra; CP2 si fa col tick (B), tick_GU di [M0106] (la lettera)")
        Z["metti"]()
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0


if __name__ == "__main__":
    sys.exit(main())
