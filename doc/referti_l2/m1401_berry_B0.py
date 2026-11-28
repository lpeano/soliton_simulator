# -*- coding: utf-8 -*-
r"""**[M1401] B-0, LA CONNESSIONE DI BERRY: C'E' TESSITURA DI SPIN?** *(DECISIONE DI LUCA 2026-11-28 14:01; il task history
`doc/TASK_HISTORY/2026-11-28_m1401_berry_B0.md`, scritto prima. Lettura: la connessione NON si accende)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1401_berry_B0.py > doc/referti_l2/m1401_berry_B0.txt

**Il Bloch per nodo:** `S = sum_h psi_h`, `n = S^dagger sigma S / |S|^2`; esclusi i nodi con `|S|^2 < 1e-6`. **Per arco:** `U_ij = cos(chi/2) I - i sin(chi/2) m.sigma`
*(porta n_j su n_i)*, `w = sin chi`. **Per triangolo orientato** `(a, b, c)`: `W = Tr(U_ab U_bc U_ca)`, `|Omega| = 2 arccos(W/2)`. **I casi noti B1-B5 prima dei numeri.**
"""
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402  (### anche il percorso di csv/)
import m1346_verifica_B as VB  # noqa: E402

CTRL = os.path.join("E:" + os.sep, "soliton_simulator", "controllo")
STATI = (("S1 a 18000 (corpo fuso)", os.path.join(CTRL, "M2034", "coppia", "d1L", "stato_018000.npz")),
         ("S1 a 54000 (corpo fuso)", os.path.join(CTRL, "M1519", "d1T_r", "stato_054000.npz")),
         ("2M (giro 3r, 6000)", os.path.join(CTRL, "M1519", "puntofisso_2M", "giro_3r", "stato_006000.npz")),
         ("C a 18000 (le nascite)", os.path.join(CTRL, "M0026", "C_R3", "stato_018000.npz")),
         ("M (accoppiato, giro 3, 6000)", os.path.join(CTRL, "M0414", "puntofisso_accoppiato", "giro_3", "stato_006000.npz")))
RHO_MIN, ANELLO, N_ANELLI = 1e-6, 4.0, 12
SX = np.array([[0, 1], [1, 0]], dtype=complex)
SY = np.array([[0, -1j], [1j, 0]], dtype=complex)
SZ = np.array([[1, 0], [0, -1]], dtype=complex)
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-100s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def bloch(S):
    """### `(n (k, 3), |S|^2)`."""
    a, b = S[:, 0], S[:, 1]
    r = np.abs(a) ** 2 + np.abs(b) ** 2
    ab = np.conj(a) * b
    with np.errstate(invalid="ignore", divide="ignore"):
        n = np.stack([2 * ab.real, 2 * ab.imag, np.abs(a) ** 2 - np.abs(b) ** 2], axis=1) / r[:, None]
    return n, r


def U_coppie(ni, nj):
    """### `(U (k, 2, 2), w (k,), antipodale (k,))`: la rotazione minima che porta `nj` su `ni`."""
    c = np.cross(nj, ni)
    s = np.linalg.norm(c, axis=1)
    d = np.clip(np.sum(ni * nj, axis=1), -1.0, 1.0)
    chi = np.arctan2(s, d)
    anti = (s == 0) & (d < 0)
    m = np.zeros_like(c)
    q = s > 0
    m[q] = c[q] / s[q, None]
    ms = m[:, 0, None, None] * SX + m[:, 1, None, None] * SY + m[:, 2, None, None] * SZ
    U = np.cos(chi / 2)[:, None, None] * np.eye(2)[None] - 1j * np.sin(chi / 2)[:, None, None] * ms
    return U, np.sin(chi), anti


def W_triangoli(n, tri):
    """### `(W reale, |Omega| da W, Omega con segno di Van Oosterom, triangoli con un arco antipodale, max |Im W|)`."""
    a, b, c = n[tri[:, 0]], n[tri[:, 1]], n[tri[:, 2]]
    Uab, _w1, x1 = U_coppie(a, b)
    Ubc, _w2, x2 = U_coppie(b, c)
    Uca, _w3, x3 = U_coppie(c, a)
    Wc = np.einsum("kij,kjl,kli->k", Uab, Ubc, Uca)
    W = Wc.real
    om = 2.0 * np.arccos(np.clip(W / 2.0, -1.0, 1.0))
    vo = 2.0 * np.arctan2(np.einsum("ki,ki->k", a, np.cross(b, c)), 1.0 + np.sum(a * b, 1) + np.sum(b * c, 1) + np.sum(c * a, 1))
    return W, om, vo, x1 | x2 | x3, float(np.max(np.abs(Wc.imag))) if len(Wc) else 0.0


def casi_noti():
    print("### i casi noti (B1-B5)")
    e = np.eye(3)
    W, om, vo, _x, _i = W_triangoli(np.array([[0.0, 0.6, 0.8]] * 3), np.array([[0, 1, 2]]))
    esito("(B1) tre Bloch uguali: W = 2 AL BIT", W[0] == 2.0, "W %r" % W[0])
    W, om, vo, _x, _i = W_triangoli(e, np.array([[0, 1, 2]]))
    esito("(B2) x, y, z: |Omega| = pi/2, W = 2 cos(pi/4), Van Oosterom pi/2, entro 1e-12", abs(om[0] - np.pi / 2) <= 1e-12 and abs(W[0] - 2 * np.cos(np.pi / 4)) <= 1e-12 and abs(abs(vo[0]) - np.pi / 2) <= 1e-12,
          "|Omega| %.15f, W %.15f, VO %.15f" % (om[0], W[0], vo[0]))
    W2, om2, vo2, _x, _i = W_triangoli(e, np.array([[0, 2, 1]]))
    esito("(B3) il verso opposto: W uguale, Omega col segno opposto, entro 1e-12", abs(W2[0] - W[0]) <= 1e-12 and abs(vo2[0] + vo[0]) <= 1e-12, "W %.15f / %.15f; VO %+.15f / %+.15f" % (W[0], W2[0], vo[0], vo2[0]))
    rng = np.random.default_rng(1401)
    n = rng.normal(size=(3000, 3))
    n /= np.linalg.norm(n, axis=1)[:, None]
    tri = np.arange(3000).reshape(1000, 3)
    W, om, vo, _x, _i = W_triangoli(n, tri)
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    w0, x, y, z = q
    Rm = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w0), 2 * (x * z + y * w0)], [2 * (x * y + z * w0), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w0)],
                   [2 * (x * z - y * w0), 2 * (y * z + x * w0), 1 - 2 * (x * x + y * y)]])
    Wr, omr, vor, _x, _i = W_triangoli(n @ Rm.T, tri)
    esito("(B4) tutti gli spin ruotati con la stessa SU(2): Omega invariato entro 1e-12 (1000 triangoli a caso)", float(np.max(np.abs(vor - vo))) <= 1e-12 and float(np.max(np.abs(omr - om))) <= 1e-12,
          "max %.2e (VO), %.2e (da W)" % (float(np.max(np.abs(vor - vo))), float(np.max(np.abs(omr - om)))))
    esito("(B4-bis) |Omega| da W = |Omega| di Van Oosterom entro 1e-9 (1000 triangoli a caso)", float(np.max(np.abs(om - np.abs(vo)))) <= 1e-9, "max %.2e" % float(np.max(np.abs(om - np.abs(vo)))))
    ni = np.array([[0.0, 0.0, 1.0]] * 2)
    nj = -ni + 1e-8 * rng.normal(size=(2, 3))
    nj /= np.linalg.norm(nj, axis=1)[:, None]
    c = np.cross(nj, ni)
    m = c / np.linalg.norm(c, axis=1)[:, None]
    _U, w, _a = U_coppie(ni, nj)
    esito("(B5 DEVE FALLIRE) un arco quasi antipodale: l'asse di due rumori diversi differisce di piu' di 0.5 (senza peso e' instabile), e w < 1e-7",
          float(np.linalg.norm(m[0] - m[1])) > 0.5 and float(np.max(w)) < 1e-7, "|m1 - m2| %.3f, w %.2e" % (float(np.linalg.norm(m[0] - m[1])), float(np.max(w))))


def main():
    import _presidio
    from solitone import toro as TO
    _presidio.avvia(__file__)
    _presidio.avvia(VB.__file__)
    print("=" * 134)
    print("[M1401] B-0, LA CONNESSIONE DI BERRY: |Omega| per triangolo dai Bloch dei nodi; la tessitura c'e' / non c'e' (la mediana entro R sopra 0.1 / sotto 0.02 sr)")
    print("=" * 134)
    casi_noti()
    noti = all(OK.values())
    print("-" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        nodo0 = np.asarray(Z["mot"].inc.nodo)
        n0 = int(Z["mot"].inc.n)
        L = int(Z["L"])
        m1s, m2s = np.asarray(Z["m1"], float), np.asarray(Z["m2"], float)
        Z["metti"]()
    tri0 = VB.triangoli(nodo0[0::2].astype(np.int64), nodo0[1::2].astype(np.int64), n0, m1s, m2s, L, TO)
    print("    il vuoto fresco: psi = 0 per costruzione (cp0_tick.vuoto): nessun Bloch, W NON definito (dichiarato, non letto)")
    righe = []
    for nome, f in STATI:
        with np.load(f) as z:
            psi = z["psi_h"]
            if "ii" in z.files:
                nodo = np.empty(2 * len(z["ii"]), dtype=np.int64)
                nodo[0::2], nodo[1::2] = z["ii"], z["jj"]
                m1, m2 = np.asarray(z["m1"], float), np.asarray(z["m2"], float)
                tri = np.asarray(z["ori_cicli"], dtype=np.int64)
            else:
                nodo, m1, m2, tri = nodo0, m1s, m2s, tri0
        nn = len(m1)
        S = np.zeros((nn, 2), dtype=complex)
        np.add.at(S, nodo, psi)
        rho = np.bincount(nodo, weights=np.sum(np.abs(psi) ** 2, axis=1), minlength=nn)
        sp = np.zeros((nn, 3))
        a_, b_ = psi[:, 0], psi[:, 1]
        ab = np.conj(a_) * b_
        for k, comp in enumerate((2 * ab.real, 2 * ab.imag, np.abs(a_) ** 2 - np.abs(b_) ** 2)):
            sp[:, k] = np.bincount(nodo, weights=comp, minlength=nn)
        with np.errstate(invalid="ignore", divide="ignore"):
            pol = np.linalg.norm(sp, axis=1) / rho
        n, s2 = bloch(S)
        vivo = s2 >= RHO_MIN
        c1, c2, _x, _y = TO.centro(rho, m1, m2, L)
        d = np.asarray(TO.scarti(m1, m2, c1, c2, L))[:, :2]
        r = np.hypot(d[:, 0], d[:, 1])
        R = float(np.sqrt(np.sum(rho * r ** 2) / rho.sum()))
        tv = vivo[tri].all(axis=1)
        W, om, vo, anti, imW = W_triangoli(n, tri[tv])
        ok = ~anti
        rt = r[tri[tv]].mean(axis=1)
        dentro = (rt <= R) & ok
        ii_, jj_ = nodo[0::2], nodo[1::2]
        av = vivo[ii_] & vivo[jj_]
        _U, w, _an = U_coppie(n[ii_[av]], n[jj_[av]])
        med = float(np.median(om[dentro])) if dentro.any() else float("nan")
        frase = "LA TESSITURA C'E'" if med > 0.1 else ("NON C'E'" if med < 0.02 else "INCERTA")
        righe.append((nome, med, frase))
        print("  %s: V %d; esclusi (|S|^2 < 1e-6) %d; R %.3f; triangoli letti %d (con un arco antipodale %d), max |Im W| %.1e" % (nome, nn, int((~vivo).sum()), R, int(tv.sum()), int(anti.sum()), imW))
        print("    entro R: la mediana di |Omega| %.4e sr, il 90 percentile %.4e; W < 1.9: %.4f (entro R), %.4f (tutti); archi con w < 0.1: %.4f; la polarizzazione p entro R: mediana %.4f; |S|^2/rho entro R: mediana %.4f%s" % (
            med, float(np.percentile(om[dentro], 90)) if dentro.any() else float("nan"), float(np.mean(W[dentro] < 1.9)) if dentro.any() else float("nan"), float(np.mean(W[ok] < 1.9)),
            float(np.mean(w < 0.1)), float(np.nanmedian(pol[(r <= R) & vivo])), float(np.median((s2 / rho)[(r <= R) & vivo])), "" if noti else "  ### i casi noti sono FALLITI: NON vale"))
        cel = []
        for q in range(N_ANELLI):
            sel = (rt >= q * ANELLO) & (rt < (q + 1) * ANELLO) & ok
            cel.append("%.2e" % float(np.median(om[sel])) if sel.any() else "  --  ")
        print("    |Omega| mediana per anello di 4 (da 0 a %d): %s" % (int(N_ANELLI * ANELLO), " ".join(cel)))
        print("    ### %s" % frase)
    print("-" * 134)
    for nome, med, frase in righe:
        print("    %-30s la mediana entro R %.4e sr: %s" % (nome, med, frase))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
