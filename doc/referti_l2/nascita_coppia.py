# -*- coding: utf-8 -*-
r"""**[M1226]/[M1249]/[M1353] H-2, L'INNESTO NEL MOTORE: LA COPPIA A DUE NODI E IL NODO «PER LATO»** *(DECISIONI DI LUCA 2026-11-28 12:26, 12:33,
12:49, 13:53; la carta `doc/CARTA_mitosi.md`, «H-2, ...», «N1-N5 DECISE», «N6 = (b6')»)*. [[PROGETTO-MITOSI]]

Fuori dal nucleo; `mitosi_regola`, `mitosi_regola_v2`, `corpo_fuso_mitosi` NON si toccano *(si importano)*.
- **La coppia:** `candidato_coppia` *(`mitosi_regola_v2.candidato` riga per riga, coi pezzi di `mitosi_coppia`: il grafo, `psi`/`phi` per lato con
  `_fattore` sulla stella `i, j, k, l, n1, n2`, `A` (N1), `E = 0` poi Gauss (N3), `vec` e i versori dalle posizioni (N2), l'orientamento (N4); `H` con
  `energia_chi_v2`, `chi` e `pi` a 1/3 e 2/3 (D3))*; `applica_coppia` *(`mitosi_regola.applica` riga per riga, DUE nodi; le posizioni a 1/3 e 2/3)*;
  `NasciteCoppia` *(`corpo_fuso_mitosi.NasciteChi.nasci` riga per riga per la coppia: nessun flip, nessuna scelta, sempre accettata (D5, D6))*.
- **Il nodo «per lato»** *(C'', C''')*: `regola_lato(Z, lato, vuoto)` sostituisce, SOLO per `phi`, `nasci_array` con `mitosi_coppia.estremita_lato` e
  `flip_array` con `mitosi_coppia.flip_lato` (b6'); con `vuoto` le estremita' del nato di `psi` valgono 0 *(C''')*. Il resto *(`regola_r3`,
  `candidato`, `applica`, `NasciteChi`)* e' quello di C.
"""
import contextlib
import copy
import os
import sys
import time

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402
import mitosi_coppia as MC2  # noqa: E402

MR, MR2, CO, CT, CV2, ML = CFM.MR, CFM.MR2, CFM.CO, CFM.CT, CFM.CV2, CFM.ML


# ------------------------------------------------------------------------------------------ il nodo «per lato» (C'', C''')
@contextlib.contextmanager
def regola_lato(Z, lato, vuoto=False):
    """### N5 (a) `lato = "i"`, (a') `lato = "j"`; N6 (b6'); `vuoto`: `psi = 0` sulle estremita' del nato *(C''')*. Solo `phi` (e `psi` col vuoto)."""
    na0, fa0 = MR2.nasci_array, MR2.flip_array
    box = {"phi2": None}

    def na(ii, jj, a, nodi, x, modo):
        st = Z["st"]
        if x is st["phi_h"]:
            y = MC2.estremita_lato(ii, jj, a, nodi, x, lato)
            box["phi2"] = y
            return y
        y = na0(ii, jj, a, nodi, x, modo)
        if vuoto and x is st["psi_h"]:
            b = len(ii) - 1
            for r in range(4):
                y[2 * (b + r)] = 0.0
        return y

    def fa(ii2, jj2, nodi, x_, y_, m_, x, modo, regola):
        if x is box["phi2"]:
            return MC2.flip_lato(ii2, jj2, nodi, x_, y_, m_, x, nodi["i"] if lato == "i" else nodi["j"])
        return fa0(ii2, jj2, nodi, x_, y_, m_, x, modo, regola)
    MR2.nasci_array, MR2.flip_array = na, fa
    try:
        yield box
    finally:
        MR2.nasci_array, MR2.flip_array = na0, fa0


# ------------------------------------------------------------------------------------------ la coppia
def versori(vec):
    """### `geo.n` dai vettori d'arco *(come la scena: `(vec/|vec|, 0)` all'estremita' ii, l'opposto all'estremita' jj)*."""
    u = np.asarray(vec, float) / np.linalg.norm(vec, axis=1)[:, None]
    g = np.zeros((2 * len(u), 3))
    g[0::2, :2] = u
    g[1::2, :2] = -u
    return g


def candidato_coppia(Z, C, a, P, X):
    """### la coppia sull'arco `a` *(`mitosi_regola_v2.candidato` riga per riga)*; `H` con `energia_chi_v2`, `chi`, `pi` dei nati a 1/3 e 2/3."""
    import _u1_prototipo as U1
    import incidenza as IN
    import motore as MO
    import p6_u_breve as PB
    mot, st, g0 = Z["mot"], Z["st"], C.campo
    inc = mot.inc
    ii, jj, n = np.asarray(inc.nodo[0::2], dtype=np.int64), np.asarray(inc.nodo[1::2], dtype=np.int64), int(inc.n)
    assert np.array_equal(ii, g0.ii) and np.array_equal(jj, g0.jj), "il campo e il motore NON hanno lo stesso grafo"
    assert isinstance(g0, CO.CampoOrientato), "il campo NON ha l'orientamento"
    t0 = time.time()
    i, j, k, l = MC2.stella(ii, jj, g0.ori, a)
    n1, n2 = n, n + 1
    nodi = {"i": i, "j": j, "k": k, "l": l, "n1": n1, "n2": n2}
    ori = MC2.ori_coppia(g0.ori, nodi)
    ii3, jj3, keep = MC2.grafo_coppia(ii, jj, a, nodi)
    h_old = np.nonzero(np.isin(MR.nodo_h(ii, jj), [i, j, k, l]))[0]
    h_new = np.nonzero(np.isin(MR.nodo_h(ii3, jj3), [i, j, k, l, n1, n2]))[0]
    psi3 = MC2.estremita_coppia(ii, jj, a, nodi, st["psi_h"])
    phi3 = MC2.estremita_coppia(ii, jj, a, nodi, st["phi_h"])
    MR._fattore(st["psi_h"], h_old, psi3, h_new)
    MR._fattore(st["phi_h"], h_old, phi3, h_new)
    A3 = MC2.A_coppia(ii, jj, g0.A, a, nodi)
    vec3 = MC2.vec_coppia(ii, jj, g0.vec, a, nodi)
    mb = int(keep.sum())
    geo3 = np.concatenate([np.asarray(mot.geo.n)[np.repeat(keep, 2)], versori(vec3[mb:])])
    E3 = np.concatenate([g0.E[keep], np.zeros(7)])
    s0 = float(g0.s_a[0])
    assert np.all(g0.s_a == s0), "s_a NON e' uniforme"
    g = copy.deepcopy(g0)
    g.cresci(MR.dove_di(keep), ii3, jj3, n + 2, vec3[mb:], A3[mb:], E3[mb:], np.full(7, s0), np.full(7, U1.L_SU_LS), lambda *_: U1.AREA, ori=ori)
    assert np.array_equal(g.A, A3), "A del campo cresciuto NON e' quella di N1"
    coerenti = bool(np.all(g.asg[:, 0] == -g.asg[:, 1]))
    rho3 = np.zeros(n + 2)
    np.add.at(rho3, MR.nodo_h(ii3, jj3), np.sum(np.abs(psi3) ** 2, axis=1))
    b = g.e * (rho3 - rho3.mean()) - g.div()
    b = b - float(b.mean())
    Ec, _D = PB.gauss_sparso(g, b)
    g.E = g.E + Ec
    res = MR.residuo(g, rho3)
    U3 = np.zeros((len(ii3), 2, 2), dtype=complex)
    u = g.u()
    U3[:, 0, 0] = u
    U3[:, 1, 1] = u
    inc3 = IN.Incidenza(ii3.astype(IN.INDICE), jj3.astype(IN.INDICE), n + 2, capacita=len(ii3))
    st3 = {"psi_h": psi3, "phi_h": phi3, "rho": np.zeros(n + 2), "Lambda": np.zeros(n + 2), "h_int": np.zeros(n + 2), "psi": np.zeros((n + 2, 2), dtype=complex)}
    dtau = np.asarray(mot.dtau, dtype=float)
    assert np.all(dtau == dtau[0]), "dtau NON uniforme"
    mot3 = MO.Motore(inc3, MO.Geometria(geo3, U3), st3, np.full(n + 2, dtau[0]), mot.sommatoria)
    mot3.densita_materia(st3)
    mot3.densita_vuoto(st3)
    mot3.elicita(st3)
    c1, c2 = (2.0 * X["chi"][i] + X["chi"][j]) / 3.0, (X["chi"][i] + 2.0 * X["chi"][j]) / 3.0
    p1, p2 = (2.0 * X["pi"][i] + X["pi"][j]) / 3.0, (X["pi"][i] + 2.0 * X["pi"][j]) / 3.0
    X3 = {"chi": np.append(X["chi"], [c1, c2]), "pi": np.append(X["pi"], [p1, p2])}
    H, Hc = CV2.energia_chi_v2(mot3, st3, Z["par"], P, CT.Laplaciano(mot3), X3, g)
    return {"H": H, "H_chi": Hc, "nodi": nodi, "keep": keep, "mb": mb, "ii": ii3, "jj": jj3, "psi": psi3, "phi": phi3, "geo": geo3, "U": U3, "campo": g,
            "st": st3, "mot": mot3, "res": res, "coerenti": coerenti, "t": time.time() - t0, "chi_pi": (c1, c2, p1, p2), "Ec": Ec}


def applica_coppia(Z, C, cont, S):
    """### `mitosi_regola.applica` riga per riga, per DUE nodi; le posizioni a 1/3 e 2/3 *(N2)*. `(info)`."""
    import _u1_prototipo as U1
    from solitone import posizioni as PZ
    from solitone import tick_lapse as TL
    mot, st = Z["mot"], Z["st"]
    assert Z["z"]["inc"] is mot.inc, "la scena e il motore NON hanno la stessa incidenza"
    nd, keep, mb = S["nodi"], S["keep"], S["mb"]
    n1, n2 = nd["n1"], nd["n2"]
    assert float(np.max(np.abs(st["psi"]))) == 0.0, "st['psi'] per nodo NON e' tutto zero"
    st3 = S["st"]
    ini = {"psi_h": S["psi"][2 * mb:], "phi_h": S["phi"][2 * mb:], "geo_n": S["geo"][2 * mb:], "geo_U": S["U"][mb:], "dtau": [float(mot.dtau[0])] * 2,
           "nodo:rho": [st3["rho"][n1], st3["rho"][n2]], "nodo:Lambda": [st3["Lambda"][n1], st3["Lambda"][n2]], "nodo:h_int": [st3["h_int"][n1], st3["h_int"][n2]],
           "nodo:psi": np.zeros((2, 2), dtype=complex)}
    if mot.cs is not None:
        ini["cs"] = [float(Z["s"]) * float(TL.N_di(np.array([st3["rho"][q]]), C.legge)[0]) for q in (n1, n2)]
    mot.apri_tick()
    dove = mot.cresci(keep, S["ii"][mb:], S["jj"][mb:], 2, ini)
    mot.chiudi_tick()
    assert np.array_equal(np.asarray(mot.inc.nodo), MR.nodo_h(S["ii"], S["jj"])), "il grafo del motore NON e' quello del candidato"
    assert np.array_equal(dove, MR.dove_di(keep)), "la permutazione del motore NON e' quella della regola"
    st["psi_h"][...] = S["psi"]
    st["phi_h"][...] = S["phi"]
    ok_geo = bool(np.array_equal(mot.geo.n, S["geo"]))
    mot.densita_materia(st)
    mot.densita_vuoto(st)
    mot.elicita(st)
    C.campo = S["campo"]
    U1.scrivi_U(mot, C.campo)
    ok_U = bool(np.array_equal(mot.geo.U, S["U"]))
    cont.cresci(keep, 7)
    (p1, q1), (p2, q2) = MC2.posizioni_coppia(Z["m1"], Z["m2"], nd["i"], nd["j"], Z["L"])
    g = Z.get("g_e")
    if g is not None and not isinstance(g, PZ.Rifiutato):
        assert float(np.max(np.abs(g))) == 0.0, "il bordo NON e' tolto"
        Z["g_e"] = np.zeros(2 * mot.inc.m, dtype=np.asarray(g).dtype)
    Z["m1"] = np.concatenate([np.asarray(Z["m1"], dtype=float), [p1, p2]])
    Z["m2"] = np.concatenate([np.asarray(Z["m2"], dtype=float), [q1, q2]])
    Z["n"] = mot.inc.n
    Z["nodo"] = np.asarray(mot.inc.nodo)
    for x, perche in PZ.RIFIUTATI.items():
        if x in Z:
            Z[x] = PZ.Rifiutato(x, perche)
    Z["cresciuto"] = Z.get("cresciuto", 0) + 2
    return {"ok_geo": ok_geo, "ok_U": ok_U}


class NasciteCoppia(CFM.NasciteChi):
    """### `NasciteChi.nasci` riga per riga per la COPPIA: nessun flip, nessuna scelta, sempre accettata *(D5, D6)*; `chi`, `pi` a 1/3, 2/3 *(D3)*;
    `Theta` 0 sui sette archi *(D4: `Contatore.cresci`)*; P9 *(CP-cont)*: `H` riletto dal motore = quello del candidato entro `1e-12`."""

    def nasci(self, Z, C, a, k, perche, Lp):
        t1 = time.time()
        X = self.X
        H0, Hc0 = self.en.H(C, X, Lp)
        N0 = float(np.sum(np.abs(Z["st"]["psi_h"]) ** 2))
        S = candidato_coppia(Z, C, a, self.en.P, X)
        keep = S["keep"]
        c1, c2, p1, p2 = S["chi_pi"]
        Ec = S["campo"].E - np.concatenate([C.campo.E[keep], np.zeros(7)])
        inf = applica_coppia(Z, C, self.cont, S)
        X["chi"] = np.append(X["chi"], [c1, c2])
        X["pi"] = np.append(X["pi"], [p1, p2])
        X["theta_a"] = self.cont.theta
        Lp = CT.Laplaciano(Z["mot"])
        nd = S["nodi"]
        eu, dp, tri, _g = MR.grafo_ok(np.asarray(S["ii"]), np.asarray(S["jj"]), int(nd["n2"]) + 1)
        f3 = bool(eu and dp and tri and S["coerenti"] and bool(np.all(C.campo.asg[:, 0] == -C.campo.asg[:, 1])))
        self.gacc = np.concatenate([self.gacc[keep], np.zeros(7)]) + Ec
        H1, Hc1 = self.en.H(C, X, Lp)
        d9 = abs(H1 - S["H"]) / abs(S["H"])
        self.e_persa -= (H1 - H0)
        self.nascite += 1
        N1 = float(np.sum(np.abs(Z["st"]["psi_h"]) ** 2))
        r_n = ML.raggi(Z, self.centro)[[nd["n1"], nd["n2"]]]
        b = {"k": int(k), "a": int(a), "perche": perche, "nodi": {x: int(v) for x, v in nd.items()}, "scelto": -1, "coppia": True, "DH": float(H1 - H0),
             "DH_chi": float(Hc1 - Hc0), "P9": float(d9), "res": float(S["res"]), "E_persa": self.e_persa, "t": time.time() - t1,
             "ok": bool(inf["ok_geo"] and inf["ok_U"]), "F3": f3, "pos": [[float(Z["m1"][-2]), float(Z["m2"][-2])], [float(Z["m1"][-1]), float(Z["m2"][-1])]],
             "r": float(np.mean(r_n)), "chi_n": [float(c1), float(c2)], "pi_n": [float(p1), float(p2)], "Ec_norma": float(np.linalg.norm(Ec)),
             "dnorma": N1 - N0}
        self.bilanci.append(b)
        print("    [coppia %d] k %d, l'arco %d (%s): n1 %d, n2 %d a r %.2f; chi %+.4f %+.4f; DH %+.4e (H_chi %+.4e); P9 %.1e; |Ec| %.3e; la norma %+.1e; E_persa %+.6e (%.1f s)" % (
            self.nascite, k, a, perche, nd["n1"], nd["n2"], b["r"], c1, c2, b["DH"], b["DH_chi"], d9, b["Ec_norma"], b["dnorma"], self.e_persa, b["t"]))
        sys.stdout.flush()
        assert b["ok"] and d9 <= 1e-12 and f3, "la coppia NON e' entrata nel motore come il candidato (P9 %.1e) o F3 cade (%s): FERMO" % (d9, f3)
        return b, Lp
