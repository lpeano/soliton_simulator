# -*- coding: utf-8 -*-
r"""**[M1735-29] V-B0 E V-B: IL PESO DEL DIFETTO SULLE BANDE DEL VUOTO, E IL DIFETTO A s_v 1 E 0.5** *(DECISIONE DI LUCA 2026-11-29 17:35; il task
history `7219ed70`)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/vb_sv.py v0 > doc/referti_l2/vb_sv_v0.txt          (V-B0, costo zero)
    E:\python\py3132\python.exe doc/referti_l2/vb_sv.py noto > doc/referti_l2/vb_sv_noto.txt      (il sigillo K-sv)
    E:\python\py3132\python.exe doc/referti_l2/vb_sv.py corsa 1 a                                 (dalla coda: 5000 tick)
    E:\python\py3132\python.exe doc/referti_l2/vb_sv.py lettura > doc/referti_l2/vb_sv.txt        (l'inviluppo di [M1229])

**TICK DICHIARATO** *(par.15)*: `chi_tick_v2.tick_chi_v2` *(chi dinamico, U(1), lapse, F0)* dentro `nato_vuoto_energia.contesti()`, sulla scena di
CP2-chi *(`cp2_chi.prepara`: il vuoto L 162, chi_eq, la nascita forzata a k 0 col tick di C a s 0.15)*. **s_v del solo vuoto:** dentro
`grover_scalare` e `spostamento_scalare` *(4 chiamate per tick)* `mot.cs = cs_C * s_v / P.s`, rimesso all'uscita; tutto il resto vede `P.s N`.
**Spento:** niente; `R_spin`, `n_intrinseco` spenti *(vuoto regolare, R = I)*. **Materia:** nessuna *(psi = 0, come CP2-chi)*. s_v NON entra nel nucleo.
"""
import contextlib
import json
import math
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import cp2_chi as CPC  # noqa: E402
import m1420_VA_bande_vuoto as VA  # noqa: E402

CP2, CFM, NVE, CV2, CT = CPC.CP2, CPC.CFM, CPC.NVE, CPC.CV2, CPC.CT
CP0 = VA.CP0
S_V0 = (0.15, 0.5, 1.0)
S_VB = ("1", "0.5")
MODI_VB = ("zero", "a")
N_TICK, OGNI = 5000, 250
OPS_VUOTO = ("grover_scalare", "spostamento_scalare")
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def d_out(sv, modo):
    return os.path.join(CP2.D_CP2, "VB_sv%s_%s" % (sv, modo))


@contextlib.contextmanager
def voce(mot, P, s_v, conta=None, spia=None):
    """### s_v del solo vuoto: `mot.cs * (s_v / P.s)` dentro i due operatori del vuoto; `conta[0]` le chiamate; `spia[nome]` i `cs` visti."""
    f = float(s_v) / float(P.s)
    vecchi = {k: mot.operatori[k] for k in OPS_VUOTO}

    def avvolgi(nome, op):
        def nuovo(st, par, fr):
            salvo = mot.cs
            mot.cs = salvo * f
            if conta is not None:
                conta[0] += 1
            if spia is not None:
                spia.setdefault(nome, []).append(np.array(mot.cs, copy=True))
            try:
                return op(st, par, fr)
            finally:
                mot.cs = salvo
        return nuovo
    for k, op in vecchi.items():
        mot.operatori[k] = avvolgi(k, op)
    try:
        yield
    finally:
        mot.operatori.update(vecchi)


@contextlib.contextmanager
def spia_materia(mot, spia):
    """### il `cs` che vede `CAMM-FASE-VUOTO` *(un pezzo che NON e' del vuoto)*."""
    vecchio = mot.operatori["CAMM-FASE-VUOTO"]

    def nuovo(st, par, fr):
        spia.setdefault("CAMM-FASE-VUOTO", []).append(np.array(mot.cs, copy=True))
        return vecchio(st, par, fr)
    mot.operatori["CAMM-FASE-VUOTO"] = nuovo
    try:
        yield
    finally:
        mot.operatori["CAMM-FASE-VUOTO"] = vecchio


def avvia():
    CFM.avvia()
    import _presidio
    for f in ("cp2_chi.py", "cp2_vuoto.py", "m1420_VA_bande_vuoto.py", "cp0_tick.py", "chi_tick_v2.py", "nato_vuoto_energia.py", "finestre_m1513.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    _presidio.avvia(__file__)
    CP2.d2_cp2()


# ====================================================================== V-B0
def bande(Z, C, cs):
    """### le bande di Bloch del vuoto fresco a `cs` uniforme *(come V-A)*: `(vec, ispiatta, idx, nodo)`."""
    import scipy.linalg as SL
    mot = Z["mot"]
    L, m = int(Z["L"]), int(mot.inc.m)
    nodo = np.asarray(mot.inc.nodo)
    gn = np.asarray(mot.geo.n, dtype=float)
    dire = np.round(np.degrees(np.arctan2(gn[:, 1], gn[:, 0])) / 60.0).astype(int) % 6
    idx = np.full((6, L, L), -1, dtype=np.int64)
    idx[dire, nodo // L, nodo % L] = np.arange(2 * m)
    assert np.all(idx >= 0)
    V = VA.Vuoto(Z, C)
    K = np.zeros((L, L, 6, 6), dtype=complex)
    for d in range(6):
        ph = np.zeros(2 * m, dtype=complex)
        ph[idx[d, 0, 0]] = 1.0
        K[:, :, :, d] = np.moveaxis(V.w(ph, cs)[idx], 0, -1)
    M = np.fft.fft2(K, axes=(0, 1))
    lam = np.zeros((L, L, 6), dtype=complex)
    vec = np.zeros((L, L, 6, 6), dtype=complex)
    for i in range(L):
        for j in range(L):
            T, Zs = SL.schur(M[i, j], output="complex")
            lam[i, j], vec[i, j] = np.diag(T), Zs
    l0 = lam[0, 0]
    piatte = [p for p in range(6) if np.all(np.min(np.abs(lam - l0[p]), axis=2) < VA.TOL_PIATTA)]
    ispiatta = np.zeros((L, L, 6), dtype=bool)
    for p in piatte:
        ispiatta |= np.abs(lam - l0[p]) < VA.TOL_PIATTA
    CP0.rimetti(Z, C, V.s0)
    return vec, ispiatta, idx, nodo


def pesi(x, idx, vec, ispiatta):
    """### `x` per estremita' del regolare -> `(peso piatto, peso dispersivo, totale nello spazio)`; Parseval: la somma = L^2 |x|^2."""
    L = idx.shape[1]
    xh = np.moveaxis(np.fft.fft2(x[idx], axes=(1, 2)), 0, -1)
    c = np.einsum("abip,abi->abp", np.conj(vec), xh)
    w = np.abs(c) ** 2
    wp, wd = float(np.sum(w[ispiatta])), float(np.sum(w[~ispiatta]))
    return wp / L ** 2, wd / L ** 2, float(np.sum(np.abs(x) ** 2))


def stato(modo):
    """### `cp2_chi.prepara(modo)`: `(phi per estremita', nodo, n0 vecchi, nati, chi_eq)` subito dopo la nascita."""
    with CFM.V6.GD.TC.scena() as Z:
        n0 = int(Z["mot"].inc.n)
        C, P, X, Lp, centro, nati, info = CPC.prepara(Z, modo)
        mot = Z["mot"]
        return np.array(Z["st"]["phi_h"], copy=True), np.array(mot.inc.nodo, copy=True), n0, nati, info["chi_eq"], P


def mappa(phi, nodo, n0, nodo0, x0):
    """### `x'`: `x0` dove la nascita ha tolto l'estremita', `phi` dove la coppia `(a, b)` e' un arco del regolare. `(x', non proiettata |phi|^2, scoperte)`."""
    BIG = np.int64(n0 + 10)
    e0 = np.arange(len(nodo0))
    k0 = nodo0.astype(np.int64) * BIG + nodo0[e0 ^ 1].astype(np.int64)
    o = np.argsort(k0)
    e = np.arange(len(nodo))
    a, b = nodo.astype(np.int64), nodo[e ^ 1].astype(np.int64)
    vecchi = (a < n0) & (b < n0)
    k = a * BIG + b
    pos = np.searchsorted(k0[o], k)
    pos = np.minimum(pos, len(k0) - 1)
    hit = vecchi & (k0[o][pos] == k)
    xp = np.array(x0, copy=True)
    dove = o[pos[hit]]
    xp[dove] = phi[hit]
    coperte = np.zeros(len(nodo0), dtype=bool)
    coperte[dove] = True
    return xp, float(np.sum(np.abs(phi[~hit]) ** 2)), int((~coperte).sum()), int((~hit).sum())


def v0():
    avvia()
    print("=" * 134)
    print("[M1735-29] V-B0: lo stato subito dopo la nascita forzata di CP2-chi (zero, a, due) sulle bande del vuoto a cs = s_v N_eq, s_v in %s" % (S_V0,))
    print("=" * 134)
    S = {}
    for modo in ("zero", "a", "due"):
        phi, nodo, n0, nati, chi_eq, P = stato(modo)
        S[modo] = (phi, nodo, n0, nati)
        print("  %s: i nati %s; n %d -> %d; le estremita' %d; chi_eq %.12f" % (modo, nati, n0, n0 + len(nati), len(nodo), chi_eq))
    N_eq = math.exp(-P.kappa * chi_eq)
    print("  N_eq = exp(-kappa chi_eq) = %.12f (kappa %.6e)" % (N_eq, P.kappa))
    x0 = S["zero"][0]
    with CFM.V6.GD.TC.scena() as Z:
        C0, _i, _x = CFM.V6.costruisci(Z, 2, CFM.V6.STATO_G3)
        C, _MT = CP0.vuoto(Z)
        nodo0 = np.asarray(Z["mot"].inc.nodo).copy()
        esito("(B0-mappa) il grafo di zero = il regolare delle bande (nodo AL BIT)", np.array_equal(nodo0, S["zero"][1]))
        tab = []
        for sv in S_V0:
            cs = sv * N_eq
            vec, isp, idx, _n = bande(Z, C, cs)
            print("-" * 134)
            print("### s_v %.2f (cs %.9f): bande piatte al k generico (5, 11) %d" % (sv, cs, int(isp[5, 11].sum())))
            for modo in ("zero", "a", "due"):
                phi, nodo, n0, nati = S[modo]
                xp, fuori, scoperte, non_pr = mappa(phi, nodo, n0, nodo0, x0)
                wp, wd, tot = pesi(xp, idx, vec, isp)
                ft = wd / (wp + wd)
                dl = xp - x0
                if modo == "zero":
                    esito("(B0-zero) s_v %.2f: zero, la frazione dispersiva del totale = 0 entro 1e-12" % sv, ft <= 1e-12 and float(np.max(np.abs(dl))) == 0.0,
                          "F-tot %.3e; Parseval %.2e" % (ft, abs((wp + wd) / tot - 1.0)))
                    continue
                dp, dd, dtot = pesi(dl, idx, vec, isp)
                esito("(B0-Parseval) s_v %.2f %s: la somma dei pesi = |delta|^2 entro 1e-10" % (sv, modo), abs((dp + dd) / dtot - 1.0) <= 1e-10, "%.2e" % abs((dp + dd) / dtot - 1.0))
                fd = dd / (dp + dd)
                print("  %s: F-tot %.6e; |delta|^2 proiettato %.6e, F-delta (la frazione dispersiva) %.15f; NON proiettata: |phi|^2 %.6e su %d estremita' (il nato e gli archi nuovi); estremita' del regolare tolte %d" % (
                    modo, ft, dtot, fd, fuori, non_pr, scoperte))
                print("    (lettura) delta != 0 su %d estremita' del regolare; la parte proiettata sul difetto intero |delta|^2 / (|delta|^2 + non proiettata) = %.4f" % (
                    int(np.sum(np.abs(dl) > 0)), dtot / (dtot + fuori)))
                tab.append((sv, modo, fd, ft, dtot, fuori))
    print("=" * 134)
    print("### LA TABELLA V-B0 (la previsione di cosa V-B puo' dare)")
    print("  %-6s %-5s %-12s %-12s %-14s %s" % ("s_v", "modo", "F-delta", "F-tot", "|delta|^2", "non proiettata |phi|^2"))
    for sv, modo, fd, ft, dt, fu in tab:
        print("  %-6.2f %-5s %-12.6f %-12.3e %-14.6e %.6e" % (sv, modo, fd, ft, dt, fu))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


# ====================================================================== il sigillo
def noto():
    avvia()
    print("=" * 134)
    print("[M1735-29] K-sv: il cambio di cs nei soli operatori del vuoto; s_v 0.15 = il tick di C AL BIT; s_v 1 tocca solo il vuoto")
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        C, P, X, Lp, centro, nati, info = CPC.prepara(Z, "a")
        mot = Z["z"]["mot"]
        assert mot is Z["mot"]
        s0 = CP0.istantanea(Z, C)
        X0 = {k: v.copy() for k, v in X.items()}
        fine = {}
        for nome, sv in (("spento", None), ("0.15", 0.15), ("1", 1.0)):
            CP0.rimetti(Z, C, s0)
            Xk = {k: v.copy() for k, v in X0.items()}
            conta, spia = [0], {}
            with NVE.contesti(), spia_materia(mot, spia):
                if sv is None:
                    for _ in range(3):
                        CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, Xk)
                else:
                    with voce(mot, P, sv, conta, spia):
                        for _ in range(3):
                            CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, Xk)
            fine[nome] = (np.array(Z["st"]["phi_h"], copy=True), Xk, conta[0], spia, np.array(mot.cs, copy=True))
        CP0.rimetti(Z, C, s0)
        a, b, c = fine["spento"], fine["0.15"], fine["1"]
        al_bit = np.array_equal(a[0], b[0]) and all(np.array_equal(a[1][k], b[1][k]) for k in ("chi", "pi", "theta_a")) and np.array_equal(a[4], b[4])
        esito("(K-sv0) 3 tick a s_v 0.15 col cambio = 3 tick di tick_chi_v2 senza: phi_h, chi, pi, theta_a, mot.cs AL BIT", al_bit)
        print("  (K-sv1) a s_v 1: chiamate col cambio %d (attese 12 in 3 tick)" % c[2])
        rap = max(float(np.max(np.abs(g / f_ - 1.0 / P.s))) for g, f_ in zip(c[3]["grover_scalare"][0::2], c[3]["CAMM-FASE-VUOTO"][0::2]))
        fase_ok = all(np.array_equal(x, y) for x, y in zip(a[3]["CAMM-FASE-VUOTO"][:2], c[3]["CAMM-FASE-VUOTO"][:2]))
        esito("(K-sv1) s_v 1: 4 chiamate per tick; il cs del vuoto / il cs di CAMM-FASE-VUOTO = 1/P.s entro 1e-12; il primo tick la fase vede il cs di C AL BIT",
              c[2] == 12 and rap <= 1e-12 and fase_ok, "max |rapporto - 1/P.s| %.2e" % rap)
        dphi = float(np.max(np.abs(c[0] - a[0])))
        esito("(K-sv1) il controllo positivo: a s_v 1 phi_h dopo 3 tick differisce da quella di C", dphi > 1e-6, "max |differenza| %.3e" % dphi)
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


# ====================================================================== le corse
def corsa(sv, modo):
    avvia()
    d = d_out(sv, modo)
    os.makedirs(d, exist_ok=True)
    f_out = os.path.join(d, "letture.json")
    assert not os.path.exists(f_out), "%s c'e' gia'" % f_out
    with CFM.V6.GD.TC.scena() as Z:
        C, P, X, Lp, centro, nati, info = CPC.prepara(Z, modo)
        mot = Z["z"]["mot"]
        phi0 = Z["st"]["phi_h"].copy()
        serie = {0: CPC.letture_chi(Z, C, phi0, centro, X, info["chi_eq"])}
        conta = [0]
        print("### [M1735-29] V-B s_v %s, %s: i nati %s; %s" % (sv, modo, nati, json.dumps(info)))
        sys.stdout.flush()
        with NVE.contesti(), voce(mot, P, float(sv), conta):
            for k in range(1, N_TICK + 1):
                CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, X)
                if k % OGNI == 0:
                    serie[k] = CPC.letture_chi(Z, C, phi0, centro, X, info["chi_eq"])
                    print("    k %d: max |J| %.3e; max delta %.3e; max ammaccatura %.3e; max |pi| %.3e; chiamate col cambio %d" % (
                        k, max(abs(x) for x in serie[k]["J"]), serie[k]["delta"], max(serie[k]["amm"]), max(serie[k]["pi"]), conta[0]))
                    sys.stdout.flush()
        assert conta[0] == 4 * N_TICK, "le chiamate col cambio sono %d, attese %d" % (conta[0], 4 * N_TICK)
        json.dump({"s_v": sv, "modo": modo, "nati": nati, "info": info, "anelli": CP2.ANELLI, "serie": serie}, open(f_out, "w", encoding="utf-8"))
    return 0


def lettura():
    import _presidio
    import finestre_m1513 as FM
    _presidio.avvia(__file__)
    _presidio.avvia(FM.__file__)
    print("=" * 134)
    print("[M1735-29] V-B, L'INVILUPPO ([M1229]): i massimi per finestra di 1000 tick, l'ultima sulla prima; < 0.5 si smorza, [0.8, 1.25] irradia, > 1.25 cresce")
    print("=" * 134)
    verd = {}
    for sv, f in [("0.15", os.path.join(CP2.D_CP2, "CP2chi5000_%s", "letture.json"))] + [(s, os.path.join(d_out(s, "%s"), "letture.json")) for s in S_VB]:
        for modo in MODI_VB:
            ff = f % modo
            if not os.path.exists(ff):
                print("### s_v %s %s: la corsa non c'e'" % (sv, modo))
                continue
            S = {int(k): v for k, v in json.load(open(ff, encoding="utf-8"))["serie"].items()}
            ks = sorted(S)
            rr = {}
            print("  s_v %s %s%s:" % (sv, modo, " (le CP2-chi 5000 di ieri)" if sv == "0.15" else ""))
            for nome, v in FM.q_di(S, ks, True).items():
                m = [max(x for k, x in zip(ks, v) if a <= k < b and k > 0) for a, b in FM.FIN]
                rr[nome] = m[-1] / m[0] if m[0] > 0 else float("nan")
                print("    %-8s %s; l'ultima sulla prima %.3f" % (nome, " ".join("%.3e" % x for x in m), rr[nome]))
            x = list(rr.values())
            v = ("SI SMORZA" if all(r < 0.5 for r in x) else "IRRADIA" if all(0.8 <= r <= 1.25 for r in x) else
                 "CRESCE (%s)" % [k for k, r in rr.items() if r > 1.25] if any(r > 1.25 for r in x) else "MISTO")
            verd[(sv, modo)] = v
            print("    -> %s" % v)
    print("-" * 134)
    for k, v in verd.items():
        print("  s_v %-5s %-5s %s" % (k[0], k[1], v))
    print("=" * 134)
    return 0


def main(argv):
    if argv[0] == "corsa":
        assert argv[1] in S_VB and argv[2] in MODI_VB, argv
        return corsa(argv[1], argv[2])
    return {"v0": v0, "noto": noto, "lettura": lettura}[argv[0]]()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
