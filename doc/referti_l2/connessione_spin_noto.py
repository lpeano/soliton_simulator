# -*- coding: utf-8 -*-
r"""**[M1346] S0-4, I CASI NOTI DELLA CONNESSIONE DI SPIN: CS1-CS6** *(DECISIONE DI LUCA 2026-11-28 13:46; il task history `19ae8301`, che fissa CS3 in tre
parti e prevede il fallimento del CS3 letterale; la carta «LA CONNESSIONE DI SPIN, STRATO 0»)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/connessione_spin_noto.py > doc/referti_l2/connessione_spin_noto.txt

`connessione_spin.R_archi` sul reticolo di base *(la scena di C, i triangoli di `m1346_verifica_B.triangoli`)* e su `M0026/C_R3/stato_018000` *(i suoi
`ori_cicli` e `geo_n`)*. **(CS1)** il regolare: R = I al bit, `u R = u I`. **(CS2)** 18000: gli archi con R != I e le facce con K != 0. **(CS3)** (a) i nodi
modello 5, 7, 6 coi vicini di grado 6; (b) tutti i nodi coi vicini di grado 6: `hol = delta`; (c) tutti: `hol = delta + sum (2/g_w) delta_w`, la somma 0;
il letterale stampato. **(CS4)** il riferimento di un nodo ruotato di un passo. **(CS5)** unitarieta' e det. **(CS6, DEVE FALLIRE)** `R_ji = R_ij`. Nessun tick.

**[M1229]** *(DECISIONE DI LUCA 2026-11-29 12:29; il task history `665f8ca2`)*: **(CS6a, DEVE FALLIRE)** omega -> -omega su tutti gli archi: -60 attorno al grado 5;
**(CS6b)** la gauge RUOTATA a caso per nodo *(`rif`, seme 1229)*: col segno giusto +60 e l'olonomia invariata *(controllo positivo)*; con `R_ji = R_ij` lontana da +60.

**[M1420]** *(DECISIONE DI LUCA 2026-11-29 14:20; il task history `f6235d6e`)*: **CS6b si giudica sull'INSIEME dei nodi di grado 4, 5, 7, 8**
*(DEVE: la forma sbagliata sposta l'olonomia di piu' di 1 grado su piu' della meta')*; il nodo modello diventa lettura, e si ripete col seme 2029.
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
    # ### (CS6, DEVE FALLIRE) -- la forma di ieri, nella gauge di ieri: NON distingue (763a6200); resta stampata come lettura
    hol6, _W6 = CS.olonomie(ii2, om2, ordine2, arco2, segno_inverso=+1.0)
    cand = np.nonzero((g == 5) & vic6)[0]
    v = int(cand[0])
    print("    (CS6 di ieri, lettura) R_ji = R_ij nella gauge di ieri: attorno al grado 5 modello (il nodo %d) hol %+.6f gradi; nodi dove distingue (> 1 grado): %d su %d" % (
        v, math.degrees(hol6[v]), int((np.abs(np.degrees(CS.avvolgi(hol6 - hol))) > 1.0).sum()), n2))
    # ### (CS6a, DEVE FALLIRE) omega -> -omega su TUTTI gli archi
    hol6a, _W6a = CS.olonomie(ii2, -om2, ordine2, arco2)
    esito("(CS6a DEVE FALLIRE) omega -> -omega su tutti gli archi: attorno al grado 5 modello l'olonomia e' -60 gradi entro 1e-12 (NON +60)",
          abs(float(CS.avvolgi(hol6a[v] - math.radians(-60.0)))) <= TOL, "hol %+.12f gradi" % math.degrees(hol6a[v]))
    erra = float(np.max(np.abs(CS.avvolgi(hol6a + hol))))
    print("    (CS6a, lettura) su tutti i nodi hol(-omega) = -hol(omega): max |scarto| %.3e" % erra)
    # ### (CS6b) la gauge RUOTATA a caso per nodo (il rif di CS4, seme 1229)
    rng = np.random.default_rng(1229)
    rif = {u: ordine2[u][int(rng.integers(len(ordine2[u])))] for u in range(n2) if ordine2[u]}
    ruot = sum(1 for u in rif if rif[u] != ordine2[u][0])
    omb, nmb, (ordineb, _pb, arcob) = CS.omega_archi(ii2, jj2, n2, tri2, gn2, rif=rif)
    print("    (CS6b) la gauge ruotata: riferimenti cambiati %d su %d nodi; archi con omega != 0: %d (ieri %d)" % (ruot, len(rif), int(np.count_nonzero(nmb)), int(np.count_nonzero(nm2))))
    holb, _Wb = CS.olonomie(ii2, omb, ordineb, arcob)
    errg = float(np.max(np.abs(CS.avvolgi(holb - hol))))
    esito("(CS6b, controllo positivo) gauge ruotata, segno giusto: +60 gradi attorno al grado 5 modello e l'olonomia uguale a quella di ieri su tutti i nodi entro 1e-12",
          abs(float(CS.avvolgi(holb[v] - math.radians(60.0)))) <= TOL and errg <= TOL, "hol %+.12f gradi; max |scarto| su tutti %.3e" % (math.degrees(holb[v]), errg))
    o = ordineb[v]
    inv = [(o[k], o[(k + 1) % len(o)]) for k in range(len(o)) if int(ii2[arcob[(o[k], o[(k + 1) % len(o)])]]) != o[k]]
    print("    (CS6b) attorno al nodo %d: archi percorsi al contrario %d su %d; omega su di loro (gradi): %s" % (
        v, len(inv), len(o), ", ".join("%+.3f" % math.degrees(omb[arcob[e]]) for e in inv)))
    holbw, _Wbw = CS.olonomie(ii2, omb, ordineb, arcob, segno_inverso=+1.0)
    diffb = abs(math.degrees(float(CS.avvolgi(holbw[v] - math.radians(60.0)))))
    print("    (CS6b, lettura: il DEVE di 1025dac5 sul solo nodo modello, [M1420]) gauge ruotata 1229, R_ji = R_ij: hol %+.6f gradi (scarto da +60 %.6f)" % (
        math.degrees(holbw[v]), diffb))
    dist = np.abs(np.degrees(CS.avvolgi(holbw - holb))) > 1.0
    print("    (CS6b, lettura) su TUTTI i nodi R_ji = R_ij distingue (> 1 grado) nella gauge ruotata: %d su %d (%.4f)" % (int(dist.sum()), n2, float(dist.mean())))
    dif = np.isin(g, (4, 5, 7, 8))
    for gg in (4, 5, 7, 8):
        q = g == gg
        print("    (CS6b, lettura) i nodi di grado %d: %d; distingue su %d" % (gg, int(q.sum()), int((dist & q).sum())))
    esito("(CS6b DEVE FALLIRE, [M1420]) gauge ruotata 1229, R_ji = R_ij: sull'INSIEME dei nodi di grado 4, 5, 7, 8 l'olonomia si sposta di > 1 grado su piu' della meta'",
          bool(dif.any()) and float(dist[dif].mean()) > 0.5, "%d su %d (%.4f)" % (int((dist & dif).sum()), int(dif.sum()), float(dist[dif].mean()) if dif.any() else float("nan")))
    rng2 = np.random.default_rng(2029)
    rif2 = {u: ordine2[u][int(rng2.integers(len(ordine2[u])))] for u in range(n2) if ordine2[u]}
    om9, _nm9, (ordine9, _p9, arco9) = CS.omega_archi(ii2, jj2, n2, tri2, gn2, rif=rif2)
    hol9w, _W9 = CS.olonomie(ii2, om9, ordine9, arco9, segno_inverso=+1.0)
    o9 = ordine9[v]
    inv9 = [arco9[(o9[k], o9[(k + 1) % len(o9)])] for k in range(len(o9)) if int(ii2[arco9[(o9[k], o9[(k + 1) % len(o9)])]]) != o9[k]]
    print("    (CS6b, lettura, seme 2029) il nodo modello %d: archi inversi %d, somma omega su di loro %+.3f gradi; R_ji = R_ij: hol %+.6f gradi (scarto da +60 %.6f)" % (
        v, len(inv9), math.degrees(float(np.sum(om9[inv9]))) if inv9 else 0.0, math.degrees(hol9w[v]), abs(math.degrees(float(CS.avvolgi(hol9w[v] - math.radians(60.0)))))))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
