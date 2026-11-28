# -*- coding: utf-8 -*-
r"""**[M1330] L-B, IL CALORE COME GRILLETTO DI THETA: (B1) S1 CALDO CONTRO S2 FREDDO, (B2) DENTRO S1 LA MEDIA CONTRO LA FLUTTUAZIONE**
*(DECISIONE DI LUCA 2026-11-28 13:30; il task history `doc/TASK_HISTORY/2026-11-28_m1330_letture_LA_LB_LC2.md`, scritto prima)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1330_LB_calore.py > doc/referti_l2/m1330_LB_calore.txt

**(B1)** S1 = `M1519/d1T` *(18250-31000)*, S2 = `M1519/puntofisso_2M/giro_3r` *(0-6000)*: per coppia di stati consecutivi `|DTheta| / 250` per arco, il
raggio dell'arco *(la media dei due capi dal centro di `rho_psi` dello stato di prima)*, anelli di 4; per anello la mediana e il 90 percentile, la media sulle
coppie e il suo errore; il rapporto caldo/freddo. **(B2)** S1 = `M2034/coppia/d1L` *(6250-18000)*: il bersaglio `|Theta(18000)| > 2 pi` *(DEVE 1596)*; la
MEDIA `|mean DTheta| / (250 pi)` e la FLUTTUANTE `std DTheta / (250 pi)` su `[6250, 12000]` *(predittiva)* e su `[6250, 18000]` *(letterale, circolare
per la media)*; AUC e Spearman. **I casi noti prima dei numeri** *(il task history)*. Nessun tick.
"""
import glob
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402  (### anche il percorso di csv/)

CTRL = os.path.join("E:" + os.sep, "soliton_simulator", "controllo")
D_CALDO = os.path.join(CTRL, "M1519", "d1T")
D_FREDDO = os.path.join(CTRL, "M1519", "puntofisso_2M", "giro_3r")
D_B2 = os.path.join(CTRL, "M2034", "coppia", "d1L")
ANELLO, DK = 4.0, 250
K_B2 = (6250, 12000, 18000)
N_BERSAGLIO = 1596
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-100s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def ranghi(x):
    """### i ranghi medi (i pari meritano lo stesso rango)."""
    x = np.asarray(x, float)
    o = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    xs = x[o]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and xs[j + 1] == xs[i]:
            j += 1
        r[o[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return r


def auc(punteggio, bersaglio):
    """### Mann-Whitney: la probabilita' che un arco del bersaglio abbia il punteggio piu' alto di uno fuori."""
    b = np.asarray(bersaglio, bool)
    r = ranghi(punteggio)
    n1, n0 = int(b.sum()), int((~b).sum())
    return float((r[b].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def spearman(x, y):
    rx, ry = ranghi(x), ranghi(y)
    rx, ry = rx - rx.mean(), ry - ry.mean()
    return float((rx * ry).sum() / np.sqrt((rx ** 2).sum() * (ry ** 2).sum()))


def parti(D):
    """### `D` (incrementi x archi): la MEDIA `|mean| / (250 pi)` e la FLUTTUANTE `std / (250 pi)`."""
    return np.abs(D.mean(axis=0)) / (DK * np.pi), D.std(axis=0) / (DK * np.pi)


def per_anello(tassi, r_archi, bordi):
    """### per anello: `(mediana, p90)` dei tassi."""
    out = []
    for a, b in zip(bordi[:-1], bordi[1:]):
        q = (r_archi >= a) & (r_archi < b)
        out.append((float(np.median(tassi[q])), float(np.percentile(tassi[q], 90))) if q.any() else (np.nan, np.nan))
    return out


def media_err(v):
    v = np.asarray(v, float)
    return float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v)))


def main():
    import _presidio
    from solitone import toro as TO
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1330] L-B, IL CALORE COME GRILLETTO DI THETA: (B1) caldo d1T contro freddo giro_3r per anello di %.0f; (B2) dentro d1L, media contro fluttuazione" % ANELLO)
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        nodo = np.asarray(Z["mot"].inc.nodo)
        L = int(Z["L"])
        m1, m2 = np.asarray(Z["m1"], float), np.asarray(Z["m2"], float)
        Z["metti"]()
    ii, jj = nodo[0::2], nodo[1::2]

    def leggi(f):
        with np.load(f) as z:
            assert "ii" not in z.files, "%s: uno stato CRESCIUTO (le corse di L-B non hanno nascite)" % f
            psi, th = z["psi_h"], z["theta_a"].copy()
        rho = np.bincount(nodo, weights=np.sum(np.abs(psi) ** 2, axis=1), minlength=len(m1))
        c1, c2, _x, _y = TO.centro(rho, m1, m2, L)
        d = np.asarray(TO.scarti(m1, m2, c1, c2, L))[:, :2]
        r = np.hypot(d[:, 0], d[:, 1])
        return {"theta": th, "r_arco": 0.5 * (r[ii] + r[jj]), "R": float(np.sqrt(np.sum(rho * r ** 2) / rho.sum())), "M": float(rho.sum())}

    def stati(d):
        fs = sorted(glob.glob(os.path.join(d, "stato_*.npz")))
        return [(int(os.path.basename(f)[6:12]), f) for f in fs]

    def b1(serie, bordi):
        """### per anello: le liste (sulle coppie di stati) di mediana e p90 di |DTheta| / 250."""
        med, p90 = [[] for _ in bordi[:-1]], [[] for _ in bordi[:-1]]
        for (k0, s0), (k1, s1) in zip(serie[:-1], serie[1:]):
            assert k1 - k0 == DK, "gli stati non sono a 250: %d, %d" % (k0, k1)
            for q, (a, b) in enumerate(per_anello(np.abs(s1["theta"] - s0["theta"]) / DK, s0["r_arco"], bordi)):
                med[q].append(a)
                p90[q].append(b)
        return med, p90

    # ### (B1) IL CASO NOTO DELLO STRUMENTO: Theta sintetica con DTheta noto per anello, il caldo il doppio del freddo
    bordi = np.arange(0.0, 0.5 * L * np.sqrt(2.0) + ANELLO, ANELLO)
    print("### (B1) i casi noti")
    s_f = leggi(stati(D_FREDDO)[0][1])
    g = 1.0 + np.floor(s_f["r_arco"] / ANELLO)
    sin_f = [(k * DK, dict(s_f, theta=g * k * DK)) for k in range(4)]
    sin_c = [(k * DK, dict(s_f, theta=2.0 * g * k * DK)) for k in range(4)]
    (mf, _pf), (mc, _pc) = b1(sin_f, bordi), b1(sin_c, bordi)
    rr = [np.mean(c) / np.mean(f) for c, f in zip(mc, mf) if np.all(np.isfinite(f))]
    esito("(B1 noto) lo strumento: DTheta per anello noto, il caldo il doppio: il rapporto 2 su ogni anello", np.allclose(rr, 2.0, rtol=1e-12, atol=0), "%d anelli, il rapporto da %.15f a %.15f" % (len(rr), min(rr), max(rr)))
    # ### (B1) I NUMERI
    caldo = [(k, leggi(f)) for k, f in stati(D_CALDO)]
    freddo = [(k, leggi(f)) for k, f in stati(D_FREDDO)]
    R1 = caldo[0][1]["R"]
    print("    S1 caldo: %d stati (%d-%d), R %.3f, norma %.10e; S2 freddo: %d stati (%d-%d), R %.3f, norma %.10e" % (
        len(caldo), caldo[0][0], caldo[-1][0], R1, caldo[0][1]["M"], len(freddo), freddo[0][0], freddo[-1][0], freddo[0][1]["R"], freddo[0][1]["M"]))
    (mc, pc), (mf, pf) = b1(caldo, bordi), b1(freddo, bordi)
    lontani = []
    print("    %-10s %-34s %-34s %-22s %-22s" % ("anello", "caldo: mediana, p90", "freddo: mediana, p90", "il rapporto mediana", "il rapporto p90"))
    for q, (a, b) in enumerate(zip(bordi[:-1], bordi[1:])):
        if not (np.all(np.isfinite(mc[q])) and np.all(np.isfinite(mf[q]))):
            continue
        (hm, hme), (hp, hpe), (fm, fme), (fp, fpe) = media_err(mc[q]), media_err(pc[q]), media_err(mf[q]), media_err(pf[q])
        rm = hm / fm if fm > 0 else np.nan
        rme = rm * np.hypot(hme / hm, fme / fm) if fm > 0 and hm > 0 else np.nan
        rp = hp / fp if fp > 0 else np.nan
        rpe = rp * np.hypot(hpe / hp, fpe / fp) if fp > 0 and hp > 0 else np.nan
        print("    [%4.0f,%4.0f) %.3e, %.3e                 %.3e, %.3e                 %8.3f +- %-8.3f       %8.3f +- %-8.3f" % (a, b, hm, hp, fm, fp, rm, rme, rp, rpe))
        if a >= 3.0 * R1:
            lontani.append((a, rm, rme))
    fuori = [(a, rm, rme) for a, rm, rme in lontani if not (abs(rm - 1.0) <= 2.0 * rme)]
    esito("(B1 noto) il vuoto lontano (r > 3 R = %.1f): il rapporto della mediana 1 entro 2 sigma, su ogni anello" % (3 * R1), not fuori,
          "%d anelli; fuori: %s" % (len(lontani), ", ".join("r %.0f: %.3f +- %.3f" % x for x in fuori[:6]) or "nessuno"))
    print("-" * 134)
    # ### (B2) I CASI NOTI SINTETICI, sulle stesse forme
    print("### (B2) i casi noti sintetici (78732 archi, 47 incrementi, le parti sui primi 23; il bersaglio: il 2% piu' alto di |Theta| finale)")
    rng = np.random.default_rng(0)
    na, ni, np_ = len(ii), 47, 23
    dr = rng.normal(0.0, 1.0, na) * 1e-3
    Dd = DK * dr[None, :] + 0.1 * DK * 1e-3 * rng.normal(0.0, 1.0, (ni, na))
    sg = np.exp(rng.normal(0.0, 0.5, na))
    Dn = sg[None, :] * rng.normal(0.0, 1.0, (ni, na))
    for nome, D in (("solo deriva", Dd), ("solo rumore", Dn)):
        Tf = np.abs(D.sum(axis=0))
        bers = Tf >= np.quantile(Tf, 1.0 - N_BERSAGLIO / float(na))
        me, fl = parti(D[:np_])
        a_m, a_f = auc(me, bers), auc(fl, bers)
        if nome == "solo deriva":
            esito("(B2 noto) solo deriva: AUC media >= 0.95, AUC fluttuante in [0.45, 0.55]", a_m >= 0.95 and 0.45 <= a_f <= 0.55, "media %.4f, fluttuante %.4f" % (a_m, a_f))
        else:
            esito("(B2 noto) solo rumore: AUC fluttuante >= 0.70 e almeno 0.10 sopra la media", a_f >= 0.70 and a_f >= a_m + 0.10, "media %.4f, fluttuante %.4f" % (a_m, a_f))
    noti_b2 = all(v for k, v in OK.items() if k.startswith("(B2"))
    # ### (B2) I NUMERI
    serie = [(k, f) for k, f in stati(D_B2) if K_B2[0] <= k <= K_B2[2]]
    ks = [k for k, _ in serie]
    assert ks == list(range(K_B2[0], K_B2[2] + 1, DK)), "gli stati di d1L non sono tutti: %s" % ks[:3]
    T = np.array([np.load(f)["theta_a"] for _k, f in serie])
    bers = np.abs(T[-1]) > 2.0 * np.pi
    esito("(B2) il bersaglio: gli archi con |Theta(18000)| > 2 pi sono %d" % N_BERSAGLIO, int(bers.sum()) == N_BERSAGLIO, "%d" % int(bers.sum()))
    D = np.diff(T, axis=0)
    i_p = ks.index(K_B2[1])
    for nome, Dx in (("(B2-p) predittiva [6250, 12000]", D[:i_p]), ("(B2-c) letterale [6250, 18000], circolare per la media", D)):
        me, fl = parti(Dx)
        print("  %s (%d incrementi): AUC media %.4f, fluttuante %.4f; Spearman contro |Theta(18000)|: media %.4f, fluttuante %.4f%s" % (
            nome, len(Dx), auc(me, bers), auc(fl, bers), spearman(me, np.abs(T[-1])), spearman(fl, np.abs(T[-1])),
            "" if noti_b2 else "  ### i casi noti di B2 sono FALLITI: NON vale"))
    print("    (lettura) Theta(6250): max |Theta| %.3f, archi gia' sopra 2 pi %d" % (float(np.abs(T[0]).max()), int((np.abs(T[0]) > 2 * np.pi).sum())))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
