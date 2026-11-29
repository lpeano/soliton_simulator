# -*- coding: utf-8 -*-
r"""**[M1233-29] S1-0a, R DENTRO U: IL COLLAUDO K-R0 DI `_u1_prototipo.scrivi_U`** *(DECISIONE DI LUCA 2026-11-29 12:33; [M1420] 14:20; il task history
`6c644097`)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1233_29_S1_0a.py > doc/referti_l2/m1233_29_S1_0a.txt

**L'interruttore** e' la presenza di `mot.R_spin` *(assente = spento)*. **TICK DICHIARATO** *(par.15)*: in (K-R0d) `chi_tick_v2.tick_chi_v2` sulla scena di C
con la coppia `STATO_G3` *(materia accesa, chi da 0, U(1) col campo della scena, F0, lapse; nascite: nessuna)*, 3 tick, R = I sul regolare.
(K-R0a) spento = la riga di oggi *(riscritta qui, due righe)*, AL BIT, su U a caso; (K-R0b) acceso con R = I = spento, AL BIT; (K-R0c) acceso con R di
`M0026/C_R3/stato_018000`: `U = u R` al bit, unitaria, `det U = u^2`; (K-R0d) 3 tick di C, acceso con R = I contro spento, AL BIT.
"""
import os
import sys
from types import SimpleNamespace

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import cp0_tick as CP0  # noqa: E402
import connessione_spin as CS  # noqa: E402
import m1346_verifica_B as VB  # noqa: E402

CFM, CT, CV2, NVE = CP0.CFM, CP0.CT, CP0.CV2, CP0.NVE
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


class Campo:
    def __init__(self, u):
        self._u = u

    def u(self):
        return self._u


def U_a_caso(rng, m):
    """### U con fuori diagonale non nulla, per vedere che spento NON la tocca."""
    return rng.standard_normal((m, 2, 2)) + 1j * rng.standard_normal((m, 2, 2))


def oggi(U, u):
    V = U.copy()
    V[:, 0, 0] = u
    V[:, 1, 1] = u
    return V


def main():
    import _presidio
    _presidio.avvia(__file__)
    for f in ("cp0_tick.py", "connessione_spin.py", "m1346_verifica_B.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    CFM.avvia()
    import _u1_prototipo as U1
    _presidio.avvia(U1.__file__)
    from solitone import toro as TO
    print("=" * 134)
    print("[M1233-29] S1-0a, K-R0: scrivi_U con la connessione di spin (mot.R_spin); spento = oggi AL BIT")
    print("=" * 134)
    rng = np.random.default_rng(12330)
    with np.load(VB.F_18) as z:
        ii2, jj2 = z["ii"].astype(np.int64), z["jj"].astype(np.int64)
        gn2 = np.asarray(z["geo_n"], dtype=float)
        tri2 = np.asarray(z["ori_cicli"], dtype=np.int64)
        n2 = len(z["m1"])
    R2 = CS.R_archi(ii2, jj2, n2, tri2, gn2)
    m2 = len(ii2)
    with CFM.V6.GD.TC.scena() as Z:
        mot = Z["mot"]
        nodo = np.asarray(mot.inc.nodo)
        ii, jj, n = nodo[0::2].astype(np.int64), nodo[1::2].astype(np.int64), int(mot.inc.n)
        L = int(Z["L"])
        tri = VB.triangoli(ii, jj, n, np.asarray(Z["m1"], float), np.asarray(Z["m2"], float), L, TO)
        R1 = CS.R_archi(ii, jj, n, tri, np.asarray(mot.geo.n, dtype=float))
        m1 = len(ii)
        for nome, m, R in (("il regolare", m1, R1), ("18000", m2, R2)):
            u = np.exp(1j * rng.uniform(-np.pi, np.pi, m))
            U0 = U_a_caso(rng, m)
            f = SimpleNamespace(geo=SimpleNamespace(U=U0.copy()))
            U1.scrivi_U(f, Campo(u))
            esito("(K-R0a) %s, SPENTO (nessun R_spin): U = la riga di oggi AL BIT (anche il fuori diagonale, che non si tocca)" % nome, np.array_equal(f.geo.U, oggi(U0, u)))
            f2 = SimpleNamespace(geo=SimpleNamespace(U=U0.copy()), R_spin=R)
            U1.scrivi_U(f2, Campo(u))
            if nome == "il regolare":
                Ip = np.broadcast_to(np.eye(2, dtype=complex), R.shape)
                esito("(K-R0b) il regolare, ACCESO con R = I: R = I al bit, e U = quella di spento sulla diagonale AL BIT, il fuori diagonale 0",
                      np.array_equal(R, Ip) and np.array_equal(np.diagonal(f2.geo.U, axis1=1, axis2=2), np.diagonal(oggi(U0, u), axis1=1, axis2=2))
                      and not np.any(f2.geo.U[:, 0, 1]) and not np.any(f2.geo.U[:, 1, 0]))
            else:
                ok_c = np.array_equal(f2.geo.U, u[:, None, None] * R)
                un = float(np.max(np.abs(np.einsum("aji,ajk->aik", np.conj(f2.geo.U), f2.geo.U) - np.eye(2))))
                dt = float(np.max(np.abs(np.linalg.det(f2.geo.U) - u ** 2)))
                esito("(K-R0c) 18000, ACCESO: U = u R AL BIT, U^dagger U = I e det U = u^2 entro 1e-15", ok_c and un <= 1e-15 and dt <= 1e-15,
                      "unitarieta' %.2e, det %.2e; archi con R != I: %d su %d" % (un, dt, int(np.sum(np.any(R != np.eye(2), axis=(1, 2)))), m))
        # ### (K-R0d) 3 tick di C sul regolare, acceso con R = I contro spento
        C0, _info, _X0 = CFM.V6.costruisci(Z, 2, CFM.V6.STATO_G3)
        P, _Pon, _m0 = CFM.D.parametri(Z, C0, True)
        s0 = CP0.istantanea(Z, C0)
        Lp = CT.Laplaciano(mot)
        fine = []
        for acceso in (False, True):
            CP0.rimetti(Z, C0, s0)
            if acceso:
                mot.R_spin = R1
            elif hasattr(mot, "R_spin"):
                del mot.R_spin
            X = {"chi": np.zeros(n), "pi": np.zeros(n), "theta_a": np.zeros(m1)}
            with NVE.contesti():
                for _ in range(3):
                    CV2.tick_chi_v2(Z["z"], C0.campo, P, Lp, X)
            fine.append(CP0.istantanea(Z, C0))
        if hasattr(mot, "R_spin"):
            del mot.R_spin
        a_, b_ = fine
        diverse = [x for x in ("psi_h", "phi_h") if not np.array_equal(a_["st"][x], b_["st"][x])] + [x for x in ("A", "E", "U") if not np.array_equal(a_[x], b_[x])]
        print("  (K-R0d) la scena: max |psi_h| %.3e (la materia c'e'); dopo 3 tick max |chi| %.3e" % (float(np.max(np.abs(a_["st"]["psi_h"]))), float(np.max(np.abs(X["chi"])))))
        esito("(K-R0d) 3 tick di C (tick_chi_v2, la coppia G3), ACCESO con R = I contro SPENTO: psi_h, phi_h, A, E, U AL BIT", not diverse, "diverse: %s" % diverse)
        CP0.rimetti(Z, C0, s0)
        Z["metti"]()
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
