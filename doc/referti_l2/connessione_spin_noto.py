# -*- coding: utf-8 -*-
r"""**[M1346] S0-4, I CASI NOTI DELLA CONNESSIONE DI SPIN: CS1-CS6** *(DECISIONE DI LUCA 2026-11-28 13:46; il task history `19ae8301`, che fissa CS3 in tre
parti e prevede il fallimento del CS3 letterale; la carta «LA CONNESSIONE DI SPIN, STRATO 0»)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/connessione_spin_noto.py > doc/referti_l2/connessione_spin_noto.txt

`connessione_spin.R_archi` sul reticolo di base *(la scena di C, i triangoli di `m1346_verifica_B.triangoli`)* e su `M0026/C_R3/stato_018000` *(i suoi
`ori_cicli` e `geo_n`)*. **(CS1)** il regolare: R = I al bit, `u R = u I`. **(CS2)** 18000: gli archi con R != I e le facce con K != 0. **(CS3)** (a) i nodi
modello 5, 7, 6 coi vicini di grado 6; (b) tutti i nodi coi vicini di grado 6: `hol = delta`; (c) tutti: `hol = delta + sum (2/g_w) delta_w`, la somma 0;
il letterale stampato. **(CS4)** il riferimento di un nodo ruotato di un passo. **(CS5)** unitarieta' e det. **(CS6, DEVE FALLIRE)** `R_ji = R_ij`. Nessun tick.
"""
import math
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402  (### anche il percorso di csv/)
import connessione_spin as CS  # noqa: E402
import m1346_verifica_B as VB  # noqa: E402

F_18 = VB.F_18
TOL = 1e-12
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-100s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def unitarieta(R):
    I = np.eye(2)[None]
    return float(np.max(np.abs(np.einsum("aji,ajk->aik", np.conj(R), R) - I))), float(np.max(np.abs(np.linalg.det(R) - 1.0)))


def main():
    import _presidio
    from solitone import toro as TO
    _presidio.avvia(__file__)
    for f in (CS.__file__, VB.__file__):
        _presidio.avvia(f)
    print("=" * 134)
    print("[M1346] S0-4, I CASI NOTI DELLA CONNESSIONE DI SPIN (CS1-CS6): R = exp(-i omega sigma_z / 2), omega in aritmetica intera; hol = - sum omega sul giro antiorario")
    print("=" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        mot = Z["mot"]
        nodo = np.asarray(mot.inc.nodo)
        ii, jj, n = nodo[0::2].astype(np.int64), nodo[1::2].astype(np.int64), int(mot.inc.n)
        gn = np.asarray(mot.geo.n, dtype=float).copy()
        U_oggi = np.asarray(mot.geo.U).copy()
        L = int(Z["L"])
        m1, m2 = np.asarray(Z["m1"], float), np.asarray(Z["m2"], float)
        Z["metti"]()
    tri = VB.triangoli(ii, jj, n, m1, m2, L, TO)
    # ### (CS1)
    om, nm, (ordine, _p, arco) = CS.omega_archi(ii, jj, n, tri, gn)
    R = CS.R_da_omega(om)
    esito("(CS1) il regolare: omega = 0 ESATTO (num intero) su ogni arco, e R = I AL BIT", int(np.count_nonzero(nm)) == 0 and np.array_equal(R, np.broadcast_to(np.eye(2, dtype=complex), R.shape)),
          "archi con omega != 0: %d su %d" % (int(np.count_nonzero(nm)), len(nm)))
    u = np.exp(1j * np.random.default_rng(1346).uniform(-np.pi, np.pi, len(ii)))
    U_R = u[:, None, None] * R
    U_I = np.zeros_like(U_R)
    U_I[:, 0, 0] = U_I[:, 1, 1] = u
    esito("(CS1) il regolare: U = e^{ieA} R = e^{ieA} I (la U di scrivi_U) AL BIT; e la U della scena di oggi e' I", np.array_equal(U_R, U_I) and np.array_equal(U_oggi, np.broadcast_to(np.eye(2), U_oggi.shape)))
    e1, d1 = unitarieta(R)
    print("-" * 134)
    # ### IL CRESCIUTO
    with np.load(F_18) as z:
        ii2, jj2 = z["ii"].astype(np.int64), z["jj"].astype(np.int64)
        gn2 = np.asarray(z["geo_n"], dtype=float)
        tri2 = np.asarray(z["ori_cicli"], dtype=np.int64)
        n2 = len(z["m1"])
    om2, nm2, (ordine2, _p2, arco2) = CS.omega_archi(ii2, jj2, n2, tri2, gn2)
    R2 = CS.R_da_omega(om2)
    g = np.array([len(o) for o in ordine2])
    # ### (CS2)
    tocca = (g[ii2] != 6) | (g[jj2] != 6)
    nz = nm2 != 0
    print("    (CS2) 18000: archi %d; con R != I %d (%.4f); di questi toccano un nodo di grado != 6: %d; fra due nodi di grado 6: %d (la gauge: dichiarato nel task history)" % (
        len(nm2), int(nz.sum()), float(nz.mean()), int((nz & tocca).sum()), int((nz & ~tocca).sum())))
    print("    (CS2) gli archi che toccano un nodo di grado != 6: %d (%.4f del totale)" % (int(tocca.sum()), float(tocca.mean())))
    K = CS.curvatura_facce(tri2, ordine2)
    t_dif = np.any(g[tri2] != 6, axis=1)
    esito("(CS2) le facce con curvatura K != 0 sono SOLO quelle che toccano un nodo di grado != 6", not np.any(np.abs(K[~t_dif]) > TOL),
          "facce con K != 0: %d; che toccano un difetto: %d" % (int((np.abs(K) > TOL).sum()), int(t_dif.sum())))
    # ### (CS3)
    hol, W = CS.olonomie(ii2, om2, ordine2, arco2)
    dl = CS.deficit(ordine2)
    prev = CS.olonomia_prevista(ordine2)
    vic6 = np.array([all(g[w] == 6 for w in ordine2[v]) for v in range(n2)])
    for gg, att in ((5, 60.0), (7, -60.0), (6, 0.0)):
        cand = np.nonzero((g == gg) & vic6)[0]
        if not cand.size:
            print("    (CS3 a) grado %d coi vicini di grado 6: NESSUN nodo" % gg)
            continue
        v = int(cand[0])
        esito("(CS3 a) il nodo modello di grado %d coi vicini di grado 6 (il nodo %d): l'olonomia %+.0f gradi entro 1e-12" % (gg, v, att),
              abs(float(CS.avvolgi(hol[v] - math.radians(att)))) <= TOL, "hol %+.15f gradi (%d candidati)" % (math.degrees(hol[v]), cand.size))
    q = vic6
    errb = float(np.max(np.abs(CS.avvolgi(hol[q] - dl[q]))))
    esito("(CS3 b) TUTTI i nodi coi vicini di grado 6 (%d): hol = delta entro 1e-12" % int(q.sum()), errb <= TOL, "max |scarto| %.3e" % errb)
    errc = float(np.max(np.abs(CS.avvolgi(hol - prev))))
    esito("(CS3 c) TUTTI i nodi (%d): hol = delta_v + sum (2/g_w) delta_w entro 1e-12 (il conto della carta)" % n2, errc <= TOL, "max |scarto| %.3e" % errc)
    hol_svolta = prev + CS.avvolgi(hol - prev)
    esito("(CS3 c) la somma dell'olonomia su tutto il toro = 0 (entro 1e-9), e la somma di K sulle facce = 0", abs(float(hol_svolta.sum())) <= 1e-9 and abs(float(K.sum())) <= 1e-9,
          "sum hol %.3e, sum K %.3e, sum delta %.3e" % (float(hol_svolta.sum()), float(K.sum()), float(dl.sum())))
    lett = np.abs(CS.avvolgi(hol - dl)) > TOL
    print("    (CS3 letterale, PREVISTO FALLIRE nel task history) hol = delta su TUTTI i nodi: fallisce su %d nodi su %d; di questi con un vicino di grado != 6: %d" % (
        int(lett.sum()), n2, int((lett & ~vic6).sum())))
    segno = np.array([np.allclose(W[v], np.diag([np.exp(0.5j * prev[v]), np.exp(-0.5j * prev[v])]), atol=1e-9) for v in range(n2)])
    print("    (lettura) il segno SU(2): W = +exp(i hol_conto sigma_z / 2) su %d nodi, = - su %d" % (int(segno.sum()), int((~segno).sum())))
    # ### (CS4)
    for gg in (6, 5):
        v = int(np.nonzero((g == gg) & vic6)[0][0]) if np.any((g == gg) & vic6) else int(np.nonzero(g == gg)[0][0])
        o = ordine2[v]
        om4, nm4, (ordine4, _p4, arco4) = CS.omega_archi(ii2, jj2, n2, tri2, gn2, rif={v: o[1]})
        alfa = 2.0 * math.pi / len(o)
        suoi = (ii2 == v) | (jj2 == v)
        altri_uguali = np.array_equal(nm4[~suoi], nm2[~suoi])
        d_om = CS.avvolgi(om4 - om2)
        att = np.where(ii2 == v, -alfa, alfa)
        ok_estr = float(np.max(np.abs(CS.avvolgi(d_om[suoi] - att[suoi]))))
        hol4, _W4 = CS.olonomie(ii2, om4, ordine4, arco4)
        dh = float(np.max(np.abs(CS.avvolgi(hol4 - hol))))
        esito("(CS4) il riferimento del nodo %d (grado %d) ruotato di un passo (alfa %.4f): R cambia SOLO sui suoi archi, di exp(-+ i alfa sigma_z/2), l'olonomia no" % (v, gg, alfa),
              altri_uguali and ok_estr <= TOL and dh <= TOL, "gli altri archi al bit: %s; lo scarto sui suoi %.3e; l'olonomia %.3e" % (altri_uguali, ok_estr, dh))
    # ### (CS5)
    e2, d2 = unitarieta(R2)
    esito("(CS5) R^dagger R = I e det R = 1 su tutti gli archi (il regolare e 18000) entro 1e-15", max(e1, d1, e2, d2) <= 1e-15, "%.2e, %.2e, %.2e, %.2e" % (e1, d1, e2, d2))
    # ### (CS6, DEVE FALLIRE)
    hol6, _W6 = CS.olonomie(ii2, om2, ordine2, arco2, segno_inverso=+1.0)
    cand = np.nonzero((g == 5) & vic6)[0]
    if cand.size:
        v = int(cand[0])
        diff6 = abs(math.degrees(float(CS.avvolgi(hol6[v] - math.radians(60.0)))))
        esito("(CS6 DEVE FALLIRE) R_ji = R_ij (il segno sbagliato sul verso inverso): attorno al grado 5 modello l'olonomia NON e' 60 gradi (scarto > 1 grado)", diff6 > 1.0,
              "hol %+.6f gradi" % math.degrees(hol6[v]))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
