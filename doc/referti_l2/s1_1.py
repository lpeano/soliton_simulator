# -*- coding: utf-8 -*-
r"""**[M1735-29] S1-1: C DA 11500 A 18000 CON LA CONNESSIONE DI SPIN, (i-a) R ACCESA, (i-b) R E `geo.n` INTRINSECO** *(DECISIONE DI LUCA 2026-11-29
17:35; [M1233-29] 12:33; il task history `64de8be3`; le soglie in `doc/CARTA_mitosi.md`, «S1-1»)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/s1_1.py noto > doc/referti_l2/s1_1_noto.txt     (il sigillo: 87 tick da 11500)
    E:\python\py3132\python.exe doc/referti_l2/s1_1.py corsa ia|ib                            (dalla coda: in M0026/C_S1_1_ia, C_S1_1_ib)

**TICK DICHIARATO** *(par.15)*: `corpo_fuso_mitosi.ciclo` *(`tick_chi_v2`: chi dinamico, U(1), lapse, F0)* con le nascite di C *(`NasciteChi`,
`MR2.regola_r3`, nessun `regola_lato`)*. La partenza e il ciclo sono quelli di `corse_h2` *(`carica`, `corsa`)* riga per riga. **Gli interruttori, a
k 11500:** `mot.R_spin` = I *(il regolare)*; in (i-b) anche `mot.geo.n` = `connessione_spin.n_intrinseco` e `mot.n_intrinseco = True`. Ogni nascita
li ricalcola *(S1-0b, S1-0c)*. **Spento:** niente.
"""
import contextlib
import hashlib
import json
import os
import sys
import time

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corse_h2 as CH  # noqa: E402
import connessione_spin as CS  # noqa: E402
import m1346_verifica_B as VB  # noqa: E402

NC, CFM, MR2, CT = CH.NC, CH.CFM, CH.MR2, CH.CT
VARIANTI = {"ia": ("C_S1_1_ia", True, False), "ib": ("C_S1_1_ib", True, True)}
N_NOTO = 87
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def avvia():
    CFM.avvia()
    import _presidio
    for f in ("corse_h2.py", "nascita_coppia.py", "mitosi_coppia.py", "connessione_spin.py", "m1346_verifica_B.py", "mitosi_regola_v2.py", "mitosi_regola.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    _presidio.avvia(__file__)


def accendi(Z, conR, conN):
    """### gli interruttori sul regolare: `R_spin` = I; in (i-b) `geo.n` intrinseco. Ritorna lo scarto max di `geo.n`."""
    from solitone import toro as TO
    mot = Z["mot"]
    dn = 0.0
    if conN:
        nodo = np.asarray(mot.inc.nodo)
        ii, jj, n = nodo[0::2].astype(np.int64), nodo[1::2].astype(np.int64), int(mot.inc.n)
        tri = VB.triangoli(ii, jj, n, np.asarray(Z["m1"], float), np.asarray(Z["m2"], float), int(Z["L"]), TO)
        gn = np.array(mot.geo.n, dtype=float, copy=True)
        ni = CS.n_intrinseco(ii, jj, n, tri, gn)
        dn = float(np.max(np.abs(ni - gn)))
        mot.geo.n[...] = ni
        mot.n_intrinseco = True
    if conR:
        mot.R_spin = np.array(np.broadcast_to(np.eye(2, dtype=complex), np.asarray(mot.geo.U).shape), copy=True)
    return dn


def noto():
    avvia()
    print("=" * 134)
    print("[M1735-29] S1-1, IL SIGILLO: %d tick da M0026/C/stato_011500 (prima della prima nascita, k 11588), spento contro (i-a) AL BIT e contro (i-b) entro 1e-12" % N_NOTO)
    print("=" * 134)
    fine = {}
    for nome, conR, conN in (("spento", False, False), ("ia", True, False), ("ib", True, True)):
        with CFM.V6.GD.TC.scena() as Z:
            C, P, X, meta0, gacc = CH.carica(Z, CH.F_DA)
            dn = accendi(Z, conR, conN)
            Lp = [CT.Laplaciano(Z["mot"])]
            scattati = []

            def dopo(kk, prima):
                sc = np.nonzero(np.abs(X["theta_a"]) >= CFM.QUANTO)[0]
                if sc.size:
                    scattati.append(CH.K_DA + kk)
            CFM.ciclo(Z, C, P, Lp, X, N_NOTO, dopo)
            fine[nome] = {"psi_h": np.array(Z["st"]["psi_h"], copy=True), "phi_h": np.array(Z["st"]["phi_h"], copy=True), "chi": X["chi"].copy(),
                          "A": np.array(C.campo.A, copy=True), "scattati": scattati, "dn": dn}
            print("  %s: %d tick, archi scattati prima di k %d: %s; |geo.n intrinseco - planare| max %.3e" % (nome, N_NOTO, CH.K_DA + N_NOTO + 1, scattati[:3], dn))
    a = fine["spento"]
    b, c = fine["ia"], fine["ib"]
    esito("(K-S1-1a) %d tick da 11500: (i-a) = spento AL BIT su psi_h, phi_h, chi, A" % N_NOTO,
          all(np.array_equal(a[x], b[x]) for x in ("psi_h", "phi_h", "chi", "A")) and not a["scattati"])
    rel = max(float(np.max(np.abs(a[x] - c[x]))) / max(float(np.max(np.abs(a[x]))), 1e-300) for x in ("psi_h", "phi_h", "chi", "A"))
    esito("(K-S1-1b) %d tick da 11500: (i-b) = spento entro 1e-12 relativo (NON al bit: K-N0a)" % N_NOTO, rel <= 1e-12 and not c["scattati"], "%.3e" % rel)
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


def corsa(var):
    import contatore as COn
    avvia()
    cartella, conR, conN = VARIANTI[var]
    d_out = os.path.join(CH.D26, cartella)
    assert not os.path.exists(d_out) or not os.listdir(d_out), "%s c'e' gia' e non e' vuota" % d_out
    os.makedirs(d_out, exist_ok=True)
    B_C = sorted(json.load(open(os.path.join(CFM.D_OUT, "nascite.json"), encoding="utf-8")), key=lambda b: b["k"])
    prima_C = (B_C[0]["k"], B_C[0]["a"])
    codice = [0]
    with CFM.V6.GD.TC.scena() as Z:
        C, P, X, meta0, gacc = CH.carica(Z, CH.F_DA)
        dn = accendi(Z, conR, conN)
        en = CFM.Energia(Z, P)
        centro = meta0["centro_coppia"]
        cont = COn.Contatore(X["theta_a"])
        cont.theta = X["theta_a"]
        NS = CFM.NasciteChi(cont, gacc, centro, en, X)
        NS.regola = MR2.regola_r3
        Lp = [CT.Laplaciano(Z["mot"])]
        meta = {x: v for x, v in meta0.items() if x not in ("k", "E_persa", "nascite", "n")}
        meta.update(corsa="M1735-29_S1_1_" + var, da=CH.F_DA, regola="regola_r3 (come C)", R_spin=conR, n_intrinseco=conN, geo_n_scarto_iniziale=dn)
        G = {}

        def geometria():
            G["nodo"] = np.asarray(Z["mot"].inc.nodo)
            G["n"] = Z["mot"].inc.n
            G["dxy"], M0 = CFM.D.corpi(Z, centro, 2)
            G["masch"] = [mm[G["nodo"]] for mm in M0]
            G["M0"] = M0
        geometria()
        serie, om, serie_H = [], [[], []], []
        t1 = time.time()
        convertito = [False]

        def controlla_interruttori():
            m = Z["mot"]
            assert (getattr(m, "R_spin", None) is not None) == conR, "R_spin perso o comparso"
            assert bool(getattr(m, "n_intrinseco", False)) == conN, "n_intrinseco perso o comparso"
            if conR:
                assert m.R_spin.shape == np.asarray(m.geo.U).shape, "R_spin di un altro grafo"

        def salva(k):
            fz = os.path.join(d_out, "stato_%06d.npz" % k)
            m = Z["mot"]
            dati = {x: Z["st"][x] for x in Z["chiavi"]}
            dati.update(campo_A=C.campo.A, campo_E=C.campo.E, **{q: NS.X[q] for q in CT.CHIAVI_CHI}, gauss_acc=NS.gacc)
            if NS.nascite:
                dati.update(ii=np.asarray(m.inc.nodo[0::2]), jj=np.asarray(m.inc.nodo[1::2]), geo_n=m.geo.n, campo_vec=C.campo.vec,
                            ori_cicli=C.campo.ori_cicli(), m1=np.asarray(Z["m1"], dtype=float), m2=np.asarray(Z["m2"], dtype=float))
            np.savez(fz, meta=np.array(json.dumps(dict(meta, k=k, E_persa=NS.e_persa, nascite=NS.nascite, n=int(m.inc.n), lati_scartati=NS.lati_scartati,
                                                       nascite_senza_flip=NS.senza_flip, nascite_rifiutate=NS.rifiutate))), **dati)
            open(fz + ".sha1", "w", encoding="utf-8").write(hashlib.sha1(open(fz, "rb").read()).hexdigest() + "\n")
            open(os.path.join(d_out, "nascite.json"), "w", encoding="utf-8").write(json.dumps(NS.bilanci))
            H, Hc = en.H(C, NS.X, Lp[0])
            serie_H.append([k, H, Hc, NS.e_persa, NS.nascite, int(m.inc.n)])

        def misura(k):
            rho = np.bincount(G["nodo"], weights=np.sum(np.abs(Z["st"]["psi_h"]) ** 2, axis=1), minlength=G["n"])
            riga = [k]
            for mm in G["M0"]:
                w = rho * mm
                c = (G["dxy"] * w[:, None]).sum(axis=0) / w.sum()
                riga += [float(c[0]), float(c[1]), float(w.sum())]
            riga.append(float(np.max(np.abs(NS.X["chi"]))))
            serie.append(riga)

        class Fermo(Exception):
            pass

        def dopo(kk, prima):
            k = CH.K_DA + kk
            for jx, ms in enumerate(G["masch"]):
                om[jx].append(float(-np.angle(np.vdot(prima[ms], Z["st"]["psi_h"][ms]))))
            sc = np.nonzero(np.abs(NS.X["theta_a"]) >= CFM.QUANTO)[0]
            if sc.size > CFM.ATTESA_MAX:
                print("### INGOLFAMENTO a k %d: %d archi in attesa (> %d): FERMO" % (k, sc.size, CFM.ATTESA_MAX))
                codice[0] = 2
                salva(k)
                raise Fermo()
            if sc.size:
                if not convertito[0]:
                    print("    [il campo] alla prima nascita (k %d): %s" % (k, CFM.converti(Z, C)))
                    convertito[0] = True
                    if (k, int(sc[0])) != prima_C:
                        print("### (K-R') FALLISCE: la prima nascita a k %d sull'arco %d, in C a k %d sull'arco %d: FERMO" % (k, int(sc[0]), prima_C[0], prima_C[1]))
                        codice[0] = 1
                        salva(k)
                        raise Fermo()
                    print("### (K-R') la prima nascita a k %d sull'arco %d = C" % (k, int(sc[0])))
                _b, Lp[0] = NS.nasci(Z, C, int(sc[0]), k, "scattato; %d in attesa" % (sc.size - 1), Lp[0])
                controlla_interruttori()
                geometria()
            if kk % CFM.OGNI_SERIE == 0:
                misura(k)
            if kk % CFM.OGNI_STATO == 0:
                salva(k)
                print("    k %d: %s; max|chi| %.4e; nascite %d, n %d; H %+.10e, E_persa %+.6e; lati scartati %d (%.0f s)" % (
                    k, " ".join("y%d %+.4f" % (q + 1, serie[-1][2 + 3 * q]) for q in range(2)), serie[-1][-1], NS.nascite, G["n"], serie_H[-1][1], NS.e_persa,
                    NS.lati_scartati, time.time() - t1))
                sys.stdout.flush()
        print("### [M1735-29] S1-1 %s: da %s (k %d) fino a %d, in %s; R_spin %s, n_intrinseco %s (geo.n scarto iniziale %.3e)" % (
            var, CH.F_DA, CH.K_DA, CH.K_FINE, d_out, conR, conN, dn))
        sys.stdout.flush()
        try:
            CFM.ciclo(Z, C, P, Lp, NS.X, CH.K_FINE - CH.K_DA, dopo)
        except Fermo:
            pass
        fs = os.path.join(d_out, "serie.json")
        open(fs, "w", encoding="utf-8").write(json.dumps({"meta": meta, "serie": serie, "omega": om, "H": serie_H}))
        CFM.PF.firma(fs)
    print("### S1-1 %s: il codice %d; nascite %d (%.0f s)" % (var, codice[0], NS.nascite, time.time() - t1))
    return codice[0]


def main(argv):
    if argv[0] == "noto":
        return noto()
    assert argv[0] == "corsa" and argv[1] in VARIANTI, argv
    return corsa(argv[1])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
