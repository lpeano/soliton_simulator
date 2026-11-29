# -*- coding: utf-8 -*-
r"""**[M2223] DUE FILMATI: «LA CURVATURA CHE NASCE» E «LO SPIN SENTE LA CURVATURA»** *(DECISIONE DI LUCA 2026-11-29 22:23 e 22:24; il task history
`18485a79`)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/anima_m2223.py curvatura > doc/referti_l2/anima_m2223_curvatura.txt
    E:\python\py3132\python.exe doc/referti_l2/anima_m2223.py spin > doc/referti_l2/anima_m2223_spin.txt

**FISICA ACCESA** *(par.15)*: il filmato 1 e' una LETTURA degli stati di C *(`M0026/C` fino a 16250, poi `M0026/C_R3`; il tick di C: chi dinamico, U(1),
lapse, F0, nascite accese)* e di S1 *(`M2034/coppia/d1L`, nascite spente)*; nessun tick. Il filmato 2 legge le corse `m1735_29_iii.py film`
*(chi dinamico, U(1), lapse, F0 su C a 18000; spento: le nascite, n_intrinseco; R accesa e spenta)*. **I video NON vanno in git** *(par.14: la release
`media`)*; i PNG dell'ultimo quadro si'.
"""
import json
import math
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402  (### anche il percorso di csv/)
import m1735_29_iii as III  # noqa: E402

CTRL = III.CTRL
D_C, D_R3, D_S1 = os.path.join(CTRL, "M0026", "C"), os.path.join(CTRL, "M0026", "C_R3"), os.path.join(CTRL, "M2034", "coppia", "d1L")
FPS, FERMO_S = 30, 3
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def fine():
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


def regolare():
    with CFM.V6.GD.TC.scena() as Z:
        nodo0 = np.array(Z["mot"].inc.nodo, copy=True)
        L = int(Z["L"])
        m1s, m2s = np.array(Z["m1"], dtype=float), np.array(Z["m2"], dtype=float)
        Z["metti"]()
    return nodo0, L, m1s, m2s


def leggi_stato(f, nodo0, m1s, m2s, L):
    from solitone import toro as TO
    with np.load(f) as z:
        psi, chi = z["psi_h"], np.asarray(z["chi"], float)
        meta = json.loads(str(z["meta"]))
        if "ii" in z.files:
            ii, jj, m1, m2 = z["ii"].astype(np.int64), z["jj"].astype(np.int64), z["m1"], z["m2"]
        else:
            ii, jj, m1, m2 = nodo0[0::2].astype(np.int64), nodo0[1::2].astype(np.int64), m1s, m2s
    nodo = np.empty(2 * len(ii), dtype=np.int64)
    nodo[0::2], nodo[1::2] = ii, jj
    n = len(m1)
    rho = np.bincount(nodo, weights=np.sum(np.abs(psi) ** 2, axis=1), minlength=n)
    c1, c2, _x, _y = TO.centro(rho, m1, m2, L)
    d = np.asarray(TO.scarti(m1, m2, c1, c2, L))[:, :2]
    r = np.hypot(d[:, 0], d[:, 1])
    g = np.bincount(ii, minlength=n) + np.bincount(jj, minlength=n)
    return {"rho": rho, "chi": chi, "d": d, "r": r, "ii": ii, "jj": jj, "n": n, "g": g, "meta": meta,
            "R": float(np.sqrt(np.sum(rho * r ** 2) / np.sum(rho))), "m10": float(rho[r < 10].sum() / rho.sum())}


BORDI = np.arange(0.0, 41.0, 1.0)


def profilo(q):
    """### la media di rho per anello di larghezza 1 *(r 0-40)*; e la somma di tutti gli anelli fino al massimo di r."""
    b = np.minimum(np.floor(q["r"]).astype(np.int64), int(q["r"].max()) + 1)
    somme = np.bincount(b, weights=q["rho"])
    conti = np.bincount(b)
    med = somme[:40] / np.maximum(conti[:40], 1)
    return med, somme


COL = {4: "#7f0000", 5: "#ff2020", 7: "#3070ff", 8: "#00108f"}


def curvatura():
    import _presidio
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.tri as mtri
    from matplotlib import animation
    from matplotlib.collections import LineCollection
    _presidio.avvia(__file__)
    _presidio.avvia(III.__file__)
    CFM.avvia()
    uscita = os.path.join(_QUI, "M0026_C_curvatura_che_nasce.mp4")
    png = os.path.join(_QUI, "anima_m2223_curvatura_ultimo.png")
    KS = list(range(9000, 18001, 250))
    print("=" * 134)
    print("[M2223] FILMATO 1, LA CURVATURA CHE NASCE: %d quadri da k %d a %d; 2 s a quadro, il fermo %d s" % (len(KS), KS[0], KS[-1], FERMO_S))
    print("=" * 134)
    nodo0, L, m1s, m2s = regolare()
    B = json.load(open(os.path.join(D_R3, "nascite.json"), encoding="utf-8"))
    kb = np.array([b["k"] for b in B])
    nb = np.array([b["nodi"]["n"] for b in B])
    Q, S1 = [], []
    for k in KS:
        d = D_R3 if k > 16250 else D_C
        Q.append(leggi_stato(os.path.join(d, "stato_%06d.npz" % k), nodo0, m1s, m2s, L))
        S1.append(leggi_stato(os.path.join(D_S1, "stato_%06d.npz" % k), nodo0, m1s, m2s, L))
    q = Q[-1]
    conta = {gg: int(np.sum(q["g"] == gg)) for gg in (4, 5, 7, 8)}
    esito("(F1-a) all'ultimo quadro i nodi per grado 4/5/7/8 = i difetti di L-C2 (51/658/397/129)", [conta[x] for x in (4, 5, 7, 8)] == [51, 658, 397, 129],
          "%s; i gradi >= 9: %d (colorati come l'8)" % (conta, int(np.sum(q["g"] >= 9))))
    dmax = 0.0
    bit = True
    for qq in Q:
        _m, somme = profilo(qq)
        tot = float(np.sum(somme))
        bit = bit and tot == float(np.sum(qq["rho"]))
        dmax = max(dmax, abs(tot / float(np.sum(qq["rho"])) - 1.0))
    esito("(F1-b) in ogni quadro il profilo radiale integrato = la norma di rho, entro 1e-12 (al bit: %s)" % bit, dmax <= 1e-12, "max relativo %.2e" % dmax)
    P0 = profilo(Q[0])[0]
    # ### la scala dai dati (come anima_corpo_fuso_nascite): il minimo nella finestra +-32 su tutti i quadri; il profilo resta da 1e-6
    lmin = math.log10(max(min(float(x["rho"][(np.abs(x["d"][:, 0]) <= 32) & (np.abs(x["d"][:, 1]) <= 32)].min()) for x in Q), 1e-12))
    lmax = math.log10(max(float(x["rho"].max()) for x in Q))
    print("  la scala fissa di log10 rho_psi: [%.3f, %.3f]" % (lmin, lmax))
    cmin = min(float(x["chi"][x["r"] <= 32].min()) for x in Q)
    cmax = max(float(x["chi"][x["r"] <= 32].max()) for x in Q)
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = [fig.add_axes([0.01 + 0.247 * i, 0.07, 0.235, 0.70]) for i in range(4)]
    fig.text(0.5, 0.95, "[M0026] C \u2014 il corpo fuso con le nascite accese: la ciambella e la curvatura che nasce", ha="center", fontsize=12)
    fig.text(0.5, 0.915, "Non \u00e8 un'immagine, \u00e8 lo stato della corsa", ha="center", fontsize=10, style="italic")
    testo = fig.text(0.5, 0.84, "", ha="center", fontsize=11, family="monospace")
    W = animation.FFMpegWriter(fps=FPS, codec="libx264", extra_args=["-pix_fmt", "yuv420p"])
    nf = 0
    r_ax = np.arange(40) + 0.5
    with W.saving(fig, uscita, dpi=100):
        for i, (k, q, s1) in enumerate(zip(KS, Q, S1)):
            for a_ in ax:
                a_.clear()
            v = (np.abs(q["d"][:, 0]) <= 32) & (np.abs(q["d"][:, 1]) <= 32)
            tri = mtri.Triangulation(q["d"][v, 0], q["d"][v, 1])
            ax[0].tripcolor(tri, np.log10(np.maximum(q["rho"][v], 10 ** lmin)), shading="gouraud", cmap="viridis", vmin=lmin, vmax=lmax)
            ax[0].set_title("log10 rho_psi (scala fissa)", fontsize=9)
            ax[1].semilogy(r_ax, np.maximum(P0, 1e-12), color="0.6", lw=1.2, label="C a k 9000")
            ax[1].semilogy(r_ax, np.maximum(profilo(s1)[0], 1e-12), "--", color="w", lw=1.0, label="S1 (senza nascite)")
            ax[1].semilogy(r_ax, np.maximum(profilo(q)[0], 1e-12), color="w", lw=2.0, label="C, questo k")
            ax[1].set_facecolor("0.12")
            ax[1].set_xlim(0, 40)
            ax[1].set_ylim(1e-6, 10 ** lmax * 2)
            ax[1].set_title("il profilo radiale di rho_psi (r 0-40)", fontsize=9)
            ax[1].legend(fontsize=7, loc="upper right", facecolor="0.2", labelcolor="w")
            dentro = q["r"] <= 30
            e = dentro[q["ii"]] & dentro[q["jj"]]
            seg = np.stack([q["d"][q["ii"][e]], q["d"][q["jj"][e]]], axis=1)
            seg = seg[np.hypot(seg[:, 1, 0] - seg[:, 0, 0], seg[:, 1, 1] - seg[:, 0, 1]) < 3.0]
            ax[2].add_collection(LineCollection(seg, colors="0.75", linewidths=0.25))
            sei = dentro & (q["g"] == 6)
            ax[2].plot(q["d"][sei, 0], q["d"][sei, 1], ".", color="0.6", ms=1.0)
            for gg, c in COL.items():
                sel = dentro & ((q["g"] == gg) if gg != 8 else (q["g"] >= 8))
                ax[2].plot(q["d"][sel, 0], q["d"][sel, 1], "o", color=c, ms=3.2, ls="none")
            nati = nb[(kb > k - 250) & (kb <= k)]
            nati = nati[nati < q["n"]]
            nati = nati[dentro[nati]]
            ax[2].plot(q["d"][nati, 0], q["d"][nati, 1], "o", mfc="none", mec="w", ms=6.0, mew=1.2, ls="none")
            ax[2].axvline(0.0, color="y", ls="--", lw=0.8)
            ax[2].set_facecolor("0.1")
            ax[2].set_title("entro r 30: rosso +60 (5), rosso scuro +120 (4), blu -60 (7), blu scuro -120 (8+)", fontsize=7)
            ax[3].tripcolor(tri, q["chi"][v], shading="gouraud", cmap="magma", vmin=cmin, vmax=cmax)
            ax[3].set_title("chi (scala fissa)", fontsize=9)
            for a_ in (ax[0], ax[2], ax[3]):
                a_.set_xlim(-32 if a_ is not ax[2] else -30, 32 if a_ is not ax[2] else 30)
                a_.set_ylim(-32 if a_ is not ax[2] else -30, 32 if a_ is not ax[2] else 30)
                a_.set_aspect("equal")
                a_.set_xticks([])
                a_.set_yticks([])
            testo.set_text("k %5d   R %6.2f   massa entro r 10 %.3f   max rho %.3e   nascite %3d" % (k, q["R"], q["m10"], float(q["rho"].max()), int(q["meta"].get("nascite", 0))))
            ripeti = 60 + (FERMO_S * FPS if i in (0, len(KS) - 1) else 0)
            for _ in range(ripeti):
                W.grab_frame()
                nf += 1
            if i == len(KS) - 1:
                fig.savefig(png, dpi=100)
    plt.close(fig)
    print("  %d fotogrammi (%.1f s); il video %s (%.2f MB); il png %s" % (nf, nf / FPS, uscita, os.path.getsize(uscita) / 1e6, png))
    print("  (lettura) R a 9000 %.3f, a 18000 %.3f; la massa entro r 10 a 9000 %.4f, a 18000 %.4f; S1 a 18000 %.4f; le nascite a 18000 %d" % (
        Q[0]["R"], Q[-1]["R"], Q[0]["m10"], Q[-1]["m10"], S1[-1]["m10"], int(Q[-1]["meta"]["nascite"])))
    return fine()


def spin():
    import _presidio
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.tri as mtri
    from matplotlib import animation
    from matplotlib.collections import LineCollection
    from solitone import toro as TO
    _presidio.avvia(__file__)
    _presidio.avvia(III.__file__)
    uscita = os.path.join(_QUI, "M1735_spin_sente_curvatura.mp4")
    png = os.path.join(_QUI, "anima_m2223_spin_ultimo.png")
    print("=" * 134)
    print("[M2223] FILMATO 2, LO SPIN SENTE LA CURVATURA: il pacchetto su b1 (grado 5) e b2 (grado 6), R accesa; 50 quadri ogni 10 tick")
    print("=" * 134)
    S, Sf, F = {}, {}, {}
    for q in ("b1", "b2"):
        for r in ("acceso", "spento"):
            S[(q, r)] = json.load(open(os.path.join(III.D_OUT, "iii_%s_%s" % (q, r), "letture.json"), encoding="utf-8"))["serie"]
            Sf[(q, r)] = json.load(open(os.path.join(III.D_OUT, "iii_film_%s_%s" % (q, r), "letture.json"), encoding="utf-8"))["serie"]
        with np.load(os.path.join(III.D_OUT, "iii_film_%s_acceso" % q, "film.npz")) as z:
            F[q] = z["rho"].copy()
    uguali = all(a["n"] == b["n"] and a["sha1"] == b["sha1"] for key in S for a, b in zip(S[key], Sf[key])) and all(len(S[k]) == len(Sf[k]) for k in S)
    esito("(F2-a) il rigiro col modo film = le corse (iii) di fd328a33: la direzione di Bloch e lo sha1 di psi_h a OGNI tick, AL BIT", uguali)
    th = {q: np.array([III.angolo(a["n"], b["n"]) for a, b in zip(Sf[(q, "acceso")], Sf[(q, "spento")])]) for q in ("b1", "b2")}
    th0 = {q: np.array([III.angolo(a["n"], b["n"]) for a, b in zip(S[(q, "acceso")], S[(q, "spento")])]) for q in ("b1", "b2")}
    esito("(F2-b) l'angolo all'ultimo quadro = quello del referto AL BIT", th["b1"][500] == th0["b1"][500] and th["b2"][500] == th0["b2"][500],
          "b1 %.6f gradi, b2 %.6e" % (th["b1"][500], th["b2"][500]))
    with np.load(III.F_18) as z:
        ii, jj, m1, m2 = z["ii"].astype(np.int64), z["jj"].astype(np.int64), z["m1"], z["m2"]
    L = 162
    n = len(m1)
    G = {}
    for q in ("b1", "b2"):
        c = int(json.load(open(os.path.join(III.D_OUT, "iii_film_%s_acceso" % q, "letture.json"), encoding="utf-8"))["info"]["centro"])
        d = np.asarray(TO.scarti(m1, m2, float(m1[c]), float(m2[c]), L))[:, :2]
        v = np.hypot(d[:, 0], d[:, 1]) <= 12.0
        e = v[ii] & v[jj]
        seg = np.stack([d[ii[e]], d[jj[e]]], axis=1)
        seg = seg[np.hypot(seg[:, 1, 0] - seg[:, 0, 0], seg[:, 1, 1] - seg[:, 0, 1]) < 3.0]
        suoi = (ii == c) | (jj == c)
        ss = np.stack([d[ii[suoi]], d[jj[suoi]]], axis=1)
        G[q] = {"c": c, "d": d, "v": v, "tri": mtri.Triangulation(d[v, 0], d[v, 1]), "seg": seg, "suoi": ss, "g": int(np.sum(suoi))}
    print("  b1 il nodo %d (grado %d), b2 il nodo %d (grado %d)" % (G["b1"]["c"], G["b1"]["g"], G["b2"]["c"], G["b2"]["g"]))
    lmax = math.log10(max(float(F[q][:, G[q]["v"]].max()) for q in G))
    lmin = lmax - 6.0
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    axs = {"b1": fig.add_axes([0.03, 0.36, 0.44, 0.50]), "b2": fig.add_axes([0.53, 0.36, 0.44, 0.50])}
    axg = fig.add_axes([0.08, 0.07, 0.86, 0.23])
    fig.text(0.5, 0.955, "[M1735-29] la connessione di spin accesa: lo stesso pacchetto su un nodo di grado 5 (curvatura +60\u00b0) e su uno di grado 6",
             ha="center", fontsize=11)
    fig.text(0.5, 0.925, "Non \u00e8 un'immagine, \u00e8 lo stato della corsa", ha="center", fontsize=10, style="italic")
    W = animation.FFMpegWriter(fps=FPS, codec="libx264", extra_args=["-pix_fmt", "yuv420p"])
    KF = list(range(10, 501, 10))
    nf = 0
    with W.saving(fig, uscita, dpi=100):
        for j, k in enumerate(KF):
            for q, a_ in axs.items():
                g = G[q]
                a_.clear()
                a_.tripcolor(g["tri"], np.log10(np.maximum(F[q][k // 10][g["v"]], 10 ** lmin)), shading="gouraud", cmap="viridis", vmin=lmin, vmax=lmax)
                a_.add_collection(LineCollection(g["seg"], colors="0.8", linewidths=0.3))
                a_.add_collection(LineCollection(g["suoi"], colors="r" if q == "b1" else "0.95", linewidths=1.8))
                a_.plot([0], [0], "o", color="r" if q == "b1" else "0.95", ms=6)
                nv = Sf[(q, "acceso")][k]["n"]
                nxy = math.hypot(nv[0], nv[1])
                a_.annotate("", xy=(10.0 * nv[0], 10.0 * nv[1]), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="orange", lw=2.5))
                a_.set_xlim(-12, 12)
                a_.set_ylim(-12, 12)
                a_.set_aspect("equal")
                a_.set_xticks([])
                a_.set_yticks([])
                a_.set_title("%s: il nodo %d (grado %d)   angolo %.3g gradi   |n_xy| %.3f, |n| %.3f   (la freccia: (n_x, n_y) x 10)" % (
                    q, g["c"], g["g"], th[q][k], nxy, float(np.linalg.norm(nv))), fontsize=8)
            axg.clear()
            axg.plot(np.arange(k + 1), th["b1"][:k + 1], color="r", lw=1.8, label="b1 (grado 5)")
            axg.plot(np.arange(k + 1), th["b2"][:k + 1], color="0.3", lw=1.8, label="b2 (grado 6)")
            axg.set_xlim(0, 500)
            axg.set_ylim(0, 1.05 * float(th["b1"].max()))
            axg.set_xlabel("k (tick)")
            axg.set_ylabel("angolo di Bloch, acceso contro spento (gradi)", fontsize=8)
            axg.legend(fontsize=8, loc="upper left")
            axg.text(0.99, 0.08, "k %d" % k, transform=axg.transAxes, ha="right", family="monospace")
            ripeti = 12 + (FERMO_S * FPS if j in (0, len(KF) - 1) else 0)
            for _ in range(ripeti):
                W.grab_frame()
                nf += 1
            if j == len(KF) - 1:
                fig.savefig(png, dpi=100)
    plt.close(fig)
    print("  %d fotogrammi (%.1f s); il video %s (%.2f MB); il png %s" % (nf, nf / FPS, uscita, os.path.getsize(uscita) / 1e6, png))
    return fine()


if __name__ == "__main__":
    sys.exit({"curvatura": curvatura, "spin": spin}[sys.argv[1]]())
