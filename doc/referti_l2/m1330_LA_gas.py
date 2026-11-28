# -*- coding: utf-8 -*-
r"""**[M1330] L-A, IL GAS CHE SI ESPANDE: E_osc CONTRO R, gamma** *(DECISIONE DI LUCA 2026-11-28 13:30; il task history
`doc/TASK_HISTORY/2026-11-28_m1330_letture_LA_LB_LC2.md`, scritto prima)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1330_LA_gas.py > doc/referti_l2/m1330_LA_gas.txt

`R(k)` *(le righe di `lettura_c4.stato`: il raggio quadratico medio di `rho_psi` attorno a `toro.centro`)* per C e S1 a k 11500-18000 ogni 250.
**Il proxy** *(dichiarato)*: `E_osc` = la varianza di R attorno alla retta nella finestra *(la norma e' costante: per unita' di massa e' lo stesso)*.
Le finestre NON sovrapposte di 5 stati; `log E_osc = a - gamma log R_med`; l'errore dalla covarianza. **Il caso noto** *(prima dei numeri)*: il gas
sintetico `E_osc ~ R^-2` sugli stessi k, per P = 600, 830, 1300, 2100: gamma = 2 entro il 5% per TUTTI, altrimenti FERMO su L-A. Nessun tick.
"""
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402  (### anche il percorso di csv/)

CTRL = os.path.join("E:" + os.sep, "soliton_simulator", "controllo")
M26 = os.path.join(CTRL, "M0026")
D_S1 = os.path.join(CTRL, "M2034", "coppia", "d1L")
KS = list(range(11500, 18001, 250))
LUNGA = 5
PERIODI = (600, 830, 1300, 2100)
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-100s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def finestre(ks, R, lunga=LUNGA, passo=None):
    """### `(R_med, E_osc)` per finestra di `lunga` punti; `passo = lunga` NON sovrapposte, `passo = 1` scorrevoli."""
    ks, R = np.asarray(ks, float), np.asarray(R, float)
    out = []
    for a in range(0, len(ks) - lunga + 1, passo or lunga):
        x, y = ks[a:a + lunga], R[a:a + lunga]
        res = y - np.polyval(np.polyfit(x, y, 1), x)
        out.append((float(y.mean()), float(np.mean(res ** 2))))
    return out


def gamma(fin):
    """### il fit `log E = a - gamma log R`: `(gamma, errore, punti, intervallo di log R)`."""
    lr = np.log([f[0] for f in fin])
    le = np.log([f[1] for f in fin])
    c, cov = np.polyfit(lr, le, 1, cov=True) if len(fin) > 3 else (np.polyfit(lr, le, 1), np.full((2, 2), np.nan))
    return -float(c[0]), float(np.sqrt(cov[0, 0])), len(fin), float(lr.max() - lr.min())


def main():
    import _presidio
    from solitone import toro as TO
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1330] L-A, IL GAS: E_osc (la varianza di R attorno alla retta, finestre di %d stati) contro R; C e S1 a k %d-%d ogni 250" % (LUNGA, KS[0], KS[-1]))
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        nodo0 = np.asarray(Z["mot"].inc.nodo)
        L = int(Z["L"])
        m1s, m2s = np.asarray(Z["m1"], float), np.asarray(Z["m2"], float)
        Z["metti"]()

    def R_di(f):
        # ### le righe di `lettura_c4.stato` per R
        with np.load(f) as z:
            psi = z["psi_h"]
            if "ii" in z.files:
                nodo = np.empty(2 * len(z["ii"]), dtype=np.int64)
                nodo[0::2], nodo[1::2] = z["ii"], z["jj"]
                m1, m2 = z["m1"], z["m2"]
            else:
                nodo, m1, m2 = nodo0, m1s, m2s
        rho = np.bincount(nodo, weights=np.sum(np.abs(psi) ** 2, axis=1), minlength=len(m1))
        c1, c2, _x, _y = TO.centro(rho, m1, m2, L)
        d = np.asarray(TO.scarti(m1, m2, c1, c2, L))[:, :2]
        r2 = d[:, 0] ** 2 + d[:, 1] ** 2
        return float(np.sqrt(np.sum(rho * r2) / rho.sum())), float(rho.sum())

    # ### IL CASO NOTO, prima dei numeri
    print("### IL CASO NOTO: il gas sintetico E_osc ~ R^-2 sugli stessi k (la tendenza: la retta di R di C sulla corsa intera)")
    RC = [R_di(os.path.join(M26, "C" if k <= 16250 else "C_R3", "stato_%06d.npz" % k)) for k in KS]
    R_C = [x[0] for x in RC]
    tend = np.polyval(np.polyfit(KS, R_C, 1), KS)
    for P in PERIODI:
        Rs = tend + 0.5 * (tend / tend[0]) ** -1 * np.sin(2 * np.pi * np.asarray(KS, float) / P)
        g, eg, n, dl = gamma(finestre(KS, Rs))
        esito("(L-A noto) P %4d: gamma = 2 entro il 5%%" % P, abs(g - 2.0) <= 0.1, "gamma %.4f +- %.4f (%d finestre, log R su %.3f)" % (g, eg, n, dl))
    noto_ok = all(OK.values())
    print("-" * 134)
    RS = [R_di(os.path.join(D_S1, "stato_%06d.npz" % k)) for k in KS]
    R_S = [x[0] for x in RS]
    print("    la norma: C %.10e ... %.10e; S1 %.10e ... %.10e" % (RC[0][1], RC[-1][1], RS[0][1], RS[-1][1]))
    for nome, R in (("C", R_C), ("S1", R_S)):
        fin = finestre(KS, R)
        print("  %s: le finestre (R_med, E_osc): %s" % (nome, "; ".join("%.3f, %.4e" % f for f in fin)))
        g, eg, n, dl = gamma(fin)
        gs, egs, ns, _ = gamma(finestre(KS, R, passo=1))
        print("    gamma %.3f +- %.3f (%d finestre NON sovrapposte; log R su %.3f)%s" % (g, eg, n, dl, "" if noto_ok else "  ### il caso noto e' FALLITO: il numero NON vale"))
        print("    (lettura) scorrevoli: gamma %.3f +- %.3f su %d finestre (l'errore sottostimato: le finestre si sovrappongono)" % (gs, egs, ns))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
