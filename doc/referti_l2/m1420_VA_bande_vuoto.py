# -*- coding: utf-8 -*-
r"""**[M1420] V-A SULL'ASSE s_v: LE BANDE DEL VUOTO, IL FRESCO, LE INCRESPATURE** *(DECISIONE DI LUCA 2026-11-29 14:20; [M1233-29] V-A; il task
history `2d69261e`)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1420_VA_bande_vuoto.py > doc/referti_l2/m1420_VA_bande_vuoto.txt

**TICK DICHIARATO** *(par.15)*: la parte del vuoto del tick di C, `tick.percorri_tick` con l'ORDINE intero, `psi = 0`, `U = I`, `mot.cs = s_v` uniforme
*(N = 1, chi congelato)*, dentro `nato_vuoto_energia.contesti()`; prima di ogni applicazione lo stato fresco intero si rimette e si cambia solo phi_h.
**Spento, e perche':** la dinamica di chi *(le bande sono il cammino a chi fermo)*. s_v NON entra nel nucleo.

Sei risposte all'impulso all'origine -> `K(R)[d', d]` -> `M(k) = sum_R K(R) e^{-i k.R}` *(FFT sul toro L 162)*. DEVE V0-V4 *(il task history)*, poi per
s_v in {0.15, 0.3, 0.5, 0.75, 1.0}: c_phi *(Hellmann-Feynman)*, le bande piatte, il fresco `v0 = (+1, -1, +1, -1, +1, -1)/sqrt 6`, le increspature n 2, 4, 8, 16.
"""
import math
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import cp0_tick as CP0  # noqa: E402  (### il vuoto fresco e tick_chi_v2 come in CP0)

CFM, CT, CV2, NVE = CP0.CFM, CP0.CT, CP0.CV2, CP0.NVE
S_V = (0.15, 0.3, 0.5, 0.75, 1.0)
N_INCR = (2, 4, 8, 16)
TOL_PIATTA = 1e-9
TOL_DEG = 1e-6
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


class Vuoto:
    """### la W del vuoto sulla scena fresca: `w(phi, cs)`."""

    def __init__(self, Z, C):
        import composizione as CM
        import tick as TK
        self.Z, self.C, self.TK, self.nord = Z, C, TK, len(CM.ORDINE)
        self.mot, self.st, self.par = Z["mot"], Z["st"], Z["par"]
        self.s0 = CP0.istantanea(Z, C)

    def w(self, phi, cs):
        CP0.rimetti(self.Z, self.C, self.s0)
        mot, st = self.mot, self.st
        st["psi_h"][...] = 0.0
        st["phi_h"][...] = phi
        mot.cs = np.full(mot.inc.n, float(cs)) if np.ndim(cs) == 0 else np.array(cs, dtype=float, copy=True)
        mot.lambda_c = None
        with NVE.contesti():
            self.TK.percorri_tick(st, mot, self.par, (), None, self.nord)
        return st["phi_h"].copy()


def flusso(u):
    """### il flusso dei triangoli su e giu' di un vettore a k = 0: `theta(d) = arg(u[d+3] conj u[d])`; `(Phi_su, Phi_giu)` avvolti."""
    th = [float(np.angle(u[(d + 3) % 6] * np.conj(u[d]))) for d in range(6)]
    av = lambda x: (x + math.pi) % (2 * math.pi) - math.pi  # noqa: E731
    return av(th[0] + th[2] + th[4]), av(th[1] + th[3] + th[5])


def main():
    import _presidio
    _presidio.avvia(__file__)
    for f in ("cp0_tick.py", "nascita_coppia.py", "nato_vuoto_energia.py", "chi_tick_v2.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    CFM.avvia()
    print("=" * 134)
    print("[M1420] V-A SULL'ASSE s_v: le bande di Bloch del vuoto (psi = 0, chi congelato, cs = s_v) sul toro regolare L 162; il fresco; le increspature")
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        C0, _info, _X0 = CFM.V6.costruisci(Z, 2, CFM.V6.STATO_G3)
        P, _Pon, _m0 = CFM.D.parametri(Z, C0, True)
        C, _MT = CP0.vuoto(Z)
        mot = Z["mot"]
        L, n, m = int(Z["L"]), int(mot.inc.n), int(mot.inc.m)
        nodo = np.asarray(mot.inc.nodo)
        gn = np.asarray(mot.geo.n, dtype=float)
        dire = np.round(np.degrees(np.arctan2(gn[:, 1], gn[:, 0])) / 60.0).astype(int) % 6
        m1, m2 = nodo // L, nodo % L
        idx = np.full((6, L, L), -1, dtype=np.int64)
        idx[dire, m1, m2] = np.arange(2 * m)
        assert np.all(idx >= 0), "un'estremita' per nodo e direzione: non vale"
        phi_f = np.array(Z["st"]["phi_h"], copy=True)
        pv = np.asarray(Z["phi_v"])
        v0 = np.array([+1, -1, +1, -1, +1, -1], dtype=complex) / math.sqrt(6.0)
        dpat = max(float(np.max(np.abs(pv[dire == d] - np.sqrt(6.0) * v0[d]))) for d in range(6))
        esito("(F) il fresco di oggi phi_v: per direzione d'estremita' +1, -1, +1, -1, +1, -1 su TUTTI i nodi entro 1e-12 (invariante per traslazione)", dpat <= 1e-12,
              "max |scarto| %.3e; |phi_v| min %.15f max %.15f" % (dpat, float(np.abs(pv).min()), float(np.abs(pv).max())))
        print("  (lettura) l'omega del vuoto della scena (Z['omega'], dalla tabella della fase di accensione): %+.9f per tick" % float(Z["omega"]))
        V = Vuoto(Z, C)
        # ### (V0) il sigillo: tick_chi_v2 sul fresco contro la mia W al suo cs
        X = {"chi": np.zeros(n), "pi": np.zeros(n), "theta_a": np.zeros(m)}
        Lp = CT.Laplaciano(mot)
        with NVE.contesti():
            CV2.tick_chi_v2(Z["z"], C.campo, P, Lp, X)
        phiA = np.array(Z["st"]["phi_h"], copy=True)
        cs_usato = np.array(mot.cs, dtype=float, copy=True)
        phiB = V.w(phi_f, cs_usato)
        d0 = float(np.max(np.abs(phiA - phiB)))
        print("  (V0) tick_chi_v2 sul fresco: cs usato min %.12f max %.12f (P.s %r); max |chi| dopo %.3e" % (cs_usato.min(), cs_usato.max(), P.s, float(np.max(np.abs(X["chi"])))))
        esito("(V0) la parte del vuoto: W(phi_fresco; cs di tick_chi_v2) = phi_h di tick_chi_v2 entro 1e-12 (AL BIT: %s)" % np.array_equal(phiA, phiB), d0 <= 1e-12, "max |scarto| %.3e" % d0)
        rng = np.random.default_rng(1420)
        Rw1 = ((np.arange(L) + L // 2) % L) - L // 2
        Rx = Rw1[:, None] - 0.5 * Rw1[None, :]
        Ry = (math.sqrt(3.0) / 2.0) * np.broadcast_to(Rw1[None, :], (L, L))
        tab = []
        for sv in S_V:
            print("-" * 134)
            print("### s_v = %.2f  (l'angolo del Grover del vuoto per tick: %.4f pi)" % (sv, sv))
            x = rng.standard_normal(2 * m) + 1j * rng.standard_normal(2 * m)
            y = rng.standard_normal(2 * m) + 1j * rng.standard_normal(2 * m)
            a, b = complex(rng.standard_normal(), rng.standard_normal()), complex(rng.standard_normal(), rng.standard_normal())
            wx, wy, wxy = V.w(x, sv), V.w(y, sv), V.w(a * x + b * y, sv)
            dl = float(np.max(np.abs(wxy - (a * wx + b * wy)))) / float(np.max(np.abs(wxy)))
            esito("(V1) s_v %.2f: W lineare, W(a x + b y) = a W(x) + b W(y) entro 1e-12 (relativo)" % sv, dl <= 1e-12, "%.3e" % dl)
            K = np.zeros((L, L, 6, 6), dtype=complex)
            for d in range(6):
                ph = np.zeros(2 * m, dtype=complex)
                ph[idx[d, 0, 0]] = 1.0
                r = V.w(ph, sv)
                K[:, :, :, d] = np.moveaxis(r[idx], 0, -1)
            d, s1, s2 = 2, 40, 77
            ph = np.zeros(2 * m, dtype=complex)
            ph[idx[d, s1, s2]] = 1.0
            r = np.moveaxis(V.w(ph, sv)[idx], 0, -1)
            dt = float(np.max(np.abs(r - np.roll(K[:, :, :, d], (s1, s2), axis=(0, 1)))))
            esito("(V2) s_v %.2f: l'impulso al nodo (40, 77) = quello all'origine traslato, entro 1e-13" % sv, dt <= 1e-13, "%.3e" % dt)
            M = np.fft.fft2(K, axes=(0, 1))
            dMx = np.fft.fft2(K * (-1j * Rx)[:, :, None, None], axes=(0, 1))
            dMy = np.fft.fft2(K * (-1j * Ry)[:, :, None, None], axes=(0, 1))
            I6 = np.eye(6)
            du = float(np.max(np.abs(np.einsum("abji,abjk->abik", np.conj(M), M) - I6)))
            esito("(V3) s_v %.2f: M(k) unitaria su tutti i %d k, entro 1e-12" % (sv, L * L), du <= 1e-12, "%.3e" % du)
            lam = np.zeros((L, L, 6), dtype=complex)
            vec = np.zeros((L, L, 6, 6), dtype=complex)
            import scipy.linalg as SL
            for i in range(L):
                for j in range(L):
                    T, Zs = SL.schur(M[i, j], output="complex")
                    lam[i, j], vec[i, j] = np.diag(T), Zs
            dv = 0.0
            for (i, j) in ((0, 0), (5, 11), (81, 40)):
                u = vec[i, j][:, 0]
                onda = np.exp(2j * math.pi * (i * m1 + j * m2) / L) * u[dire]
                dv = max(dv, float(np.max(np.abs(V.w(onda, sv) - lam[i, j, 0] * onda))))
            esito("(V4) s_v %.2f: su 3 k, W sull'onda di Bloch = lambda per l'onda, entro 1e-12" % sv, dv <= 1e-12, "%.3e" % dv)
            om = -np.angle(lam)
            l0 = lam[0, 0]
            piatte = [p for p in range(6) if np.all(np.min(np.abs(lam - l0[p]), axis=2) < TOL_PIATTA)]
            vp = sorted(set(round(float(-np.angle(l0[p])), 9) for p in piatte))
            ispiatta = np.zeros((L, L, 6), dtype=bool)
            for p in piatte:
                ispiatta |= np.abs(lam - l0[p]) < TOL_PIATTA
            vel = np.zeros((L, L, 6))
            deg = np.zeros((L, L, 6), dtype=bool)
            for p in range(6):
                u = vec[:, :, :, p]
                gx = np.einsum("abi,abij,abj->ab", np.conj(u), dMx, u)
                gy = np.einsum("abi,abij,abj->ab", np.conj(u), dMy, u)
                vx, vy = np.real(1j * gx / lam[:, :, p]), np.real(1j * gy / lam[:, :, p])
                vel[:, :, p] = np.hypot(vx, vy)
                altri = np.delete(lam, p, axis=2)
                deg[:, :, p] = np.min(np.abs(altri - lam[:, :, p][:, :, None]), axis=2) < TOL_DEG
            buoni = ~deg & ~ispiatta
            c_phi = float(vel[buoni].max()) if buoni.any() else float("nan")
            gen = ispiatta[5, 11]
            molt = {x: int(np.sum(np.abs(om[5, 11][gen] - x) < 1e-6) + np.sum(np.abs(om[5, 11][gen] - x + 2 * math.pi) < 1e-6) + np.sum(np.abs(om[5, 11][gen] - x - 2 * math.pi) < 1e-6)) for x in vp}
            print("  le bande al k generico (5, 11): piatte %d, dispersive %d; la molteplicita' per omega piatto: %s" % (int(gen.sum()), 6 - int(gen.sum()), molt))
            print("  bande piatte (contate a k = 0, dove una dispersiva puo' toccarle): %d (omega %s); stati degeneri esclusi dalla velocita': %d su %d" % (len(piatte), ", ".join("%+.6f" % x for x in vp), int(deg.sum()), deg.size))
            print("  c_phi (la velocita' di gruppo massima della parte dispersiva, nodi per tick): %.6f; omega della parte dispersiva fra %+.4f e %+.4f" % (
                c_phi, float(om[~ispiatta].min()) if (~ispiatta).any() else float("nan"), float(om[~ispiatta].max()) if (~ispiatta).any() else float("nan")))
            M0 = M[0, 0]
            mu = complex(np.vdot(v0, M0 @ v0))
            res = float(np.linalg.norm(M0 @ v0 - mu * v0))
            staz = res <= 1e-12
            in_p = staz and any(abs(mu - l0[p]) < TOL_PIATTA for p in piatte)
            print("  il fresco v0: ||M(0) v0 - mu v0|| = %.3e (autovettore: %s); omega del fresco %+.9f; in una banda piatta: %s; flusso (su, giu') %+.6f %+.6f" % (
                res, "SI'" if staz else "NO", float(-np.angle(mu)), "SI'" if in_p else "NO", *flusso(v0)))
            if not staz:
                for p in range(6):
                    w0 = abs(np.vdot(vec[0, 0][:, p], v0)) ** 2
                    if w0 > 1e-12:
                        print("    v0 sull'autovettore %d di M(0): peso %.6f, omega %+.6f, piatta %s, flusso %+.4f %+.4f" % (
                            p, w0, float(om[0, 0, p]), bool(ispiatta[0, 0, p]), *flusso(vec[0, 0][:, p])))
            incr = []
            for nn in N_INCR:
                i, j = nn % L, (-nn // 2) % L
                w_p = sum(abs(np.vdot(vec[i, j][:, p], v0)) ** 2 for p in range(6) if ispiatta[i, j, p])
                w_d = 1.0 - w_p
                vmax = max([float(vel[i, j, p]) for p in range(6) if not ispiatta[i, j, p] and abs(np.vdot(vec[i, j][:, p], v0)) ** 2 > 1e-6] or [0.0])
                incr.append((nn, w_p, w_d, vmax))
                print("  l'increspatura n %2d lungo x (|q| %.4f): il peso di v0 sulle bande piatte %.6f, sulle dispersive %.6f; la velocita' max delle dispersive col peso > 1e-6: %.6f" % (
                    nn, 2 * math.pi * nn / L, w_p, w_d, vmax))
            tab.append((sv, c_phi, int(gen.sum()), staz, in_p, flusso(v0) if staz else None, incr[0][2]))
    print("=" * 134)
    print("### LA TABELLA V-A")
    print("  %-6s %-10s %-8s %-10s %-14s %-22s %s" % ("s_v", "c_phi", "piatte*", "fresco", "fresco piatto", "flusso del fresco", "increspatura n 2: peso dispersivo"))
    for sv, c, npi, st_, ip, fl, wd in tab:
        print("  %-6.2f %-10.6f %-8d %-10s %-14s %-22s %.6f" % (sv, c, npi, "SI'" if st_ else "NO", "SI'" if ip else "NO",
                                                            "-" if fl is None else "%+.4f %+.4f" % fl, wd))
    print("  (* le bande piatte contate al k generico (5, 11))")
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
