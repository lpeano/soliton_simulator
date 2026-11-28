# -*- coding: utf-8 -*-
r"""**[M1226]/[M1233]/[M1236]/[M1249]/[M1353] LE TRE CORSE DI H-2: C'' (IL NODO «PER LATO»), C' (LA COPPIA), C''' (IL NATO VUOTO)** *(DECISIONI DI
LUCA 2026-11-28; la carta `doc/CARTA_mitosi.md`)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/corse_h2.py nodo_lato      (dalla coda: da M0026/C/stato_011500 a 18000, in M0026/C_nodo_lato)
    E:\python\py3132\python.exe doc/referti_l2/corse_h2.py coppia         (in M0026/C_coppia)
    E:\python\py3132\python.exe doc/referti_l2/corse_h2.py vuoto          (in M0026/C_vuoto)

**La partenza:** `M0026/C/stato_011500` *(prima della prima nascita, k 11588)*: la scena di C *(`V6.costruisci`, `D.parametri`)*, poi le chiavi, `A`,
`E`, `chi`, `pi`, `theta_a` dal file, `scrivi_U` *(il caricatore di `nato_vuoto_energia`)*; `converti` alla PRIMA nascita, come la corsa di C. **Il ciclo**
e' `corpo_fuso_mitosi.ripresa` riga per riga *(`k` assoluto, gli stati ogni 250, il registro, la serie)*, con la regola:
- **C''** `nodo_lato`: `regola_r3` dentro `nascita_coppia.regola_lato(Z, "i")` *(N5 (a), N6 (b6'))*;
- **C'''** `vuoto`: lo stesso con `vuoto=True` *(psi = 0 sul nato)*;
- **C'** `coppia`: `nascita_coppia.NasciteCoppia` *(nessun flip)*.
**(K-R') dentro la corsa:** la prima nascita e' a `k 11588` sull'arco della prima nascita di C *(`M0026/C/nascite.json`)*; altrimenti FERMO *(uscita 1)*.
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
import nascita_coppia as NC  # noqa: E402

CFM, MR2, CT = NC.CFM, NC.MR2, NC.CT
D26 = os.path.join(CFM.PF.CTRL, "M0026")
F_DA = os.path.join(CFM.D_OUT, "stato_011500.npz")
K_DA, K_FINE = 11500, 18000
REGOLE = {"nodo_lato": "C_nodo_lato", "coppia": "C_coppia", "vuoto": "C_vuoto"}


def carica(Z, f):
    """### lo stato NON cresciuto: la scena, le chiavi, `A`, `E`, `chi`, `pi`, `theta_a`, `scrivi_U`. `(C, P, X, meta, gacc)`."""
    import _u1_prototipo as U1
    s_ = hashlib.sha1(open(f, "rb").read()).hexdigest()
    assert open(f + ".sha1", encoding="utf-8").read().split()[0] == s_, "lo sha1 di %s NON coincide" % f
    C, _info, _X0 = CFM.V6.costruisci(Z, 2, CFM.V6.STATO_G3)
    P, Pon, m0 = CFM.D.parametri(Z, C, True)
    with np.load(f) as z:
        assert "ii" not in z.files, "lo stato di partenza deve essere NON cresciuto"
        for x in Z["chiavi"]:
            Z["st"][x][...] = z[x]
        C.campo.A[...] = z["campo_A"]
        C.campo.E[...] = z["campo_E"]
        X = {q: z[q].copy() for q in CT.CHIAVI_CHI}
        gacc = z["gauss_acc"].copy()
        meta = json.loads(str(z["meta"]))
    par = {"kappa": P.kappa, "c0": P.c0, "m0": m0, "c2": P.c2, "m2": P.m2, "e0": P.e0, "s": P.s, "f": P.f, "kappa_on": Pon.kappa}
    assert par == meta["parametri"], "i parametri della scena NON sono quelli di C"
    U1.scrivi_U(Z["mot"], C.campo)
    return C, P, X, meta, gacc


def corsa(regola):
    import contatore as COn
    CFM.avvia()
    import _presidio
    for f in ("nascita_coppia.py", "mitosi_coppia.py"):
        _presidio.avvia(os.path.join(_QUI, f))
    _presidio.avvia(__file__)
    d_out = os.path.join(D26, REGOLE[regola])
    assert not os.path.exists(d_out) or not os.listdir(d_out), "%s c'e' gia' e non e' vuota" % d_out
    os.makedirs(d_out, exist_ok=True)
    B_C = sorted(json.load(open(os.path.join(CFM.D_OUT, "nascite.json"), encoding="utf-8")), key=lambda b: b["k"])
    prima_C = (B_C[0]["k"], B_C[0]["a"])
    codice = [0]
    with CFM.V6.GD.TC.scena() as Z:
        C, P, X, meta0, gacc = carica(Z, F_DA)
        en = CFM.Energia(Z, P)
        centro = meta0["centro_coppia"]
        cont = COn.Contatore(X["theta_a"])
        cont.theta = X["theta_a"]
        if regola == "coppia":
            NS = NC.NasciteCoppia(cont, gacc, centro, en, X)
        else:
            NS = CFM.NasciteChi(cont, gacc, centro, en, X)
            NS.regola = MR2.regola_r3
        Lp = [CT.Laplaciano(Z["mot"])]
        meta = {x: v for x, v in meta0.items() if x not in ("k", "E_persa", "nascite", "n")}
        meta.update(corsa="M0026_" + REGOLE[regola], da=F_DA, regola=regola)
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
            k = K_DA + kk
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
                with ctx_nascita():
                    _b, Lp[0] = NS.nasci(Z, C, int(sc[0]), k, "scattato; %d in attesa" % (sc.size - 1), Lp[0])
                geometria()
            if kk % CFM.OGNI_SERIE == 0:
                misura(k)
            if kk % CFM.OGNI_STATO == 0:
                salva(k)
                print("    k %d: %s; max|chi| %.4e; nascite %d, n %d; H %+.10e, E_persa %+.6e; lati scartati %d (%.0f s)" % (
                    k, " ".join("y%d %+.4f" % (q + 1, serie[-1][2 + 3 * q]) for q in range(2)), serie[-1][-1], NS.nascite, G["n"], serie_H[-1][1], NS.e_persa,
                    NS.lati_scartati, time.time() - t1))
                sys.stdout.flush()

        @contextlib.contextmanager
        def ctx_nascita():
            # ### un contextmanager si apre UNA volta: regola_lato si ricrea a ogni nascita
            with (NC.regola_lato(Z, "i", vuoto=(regola == "vuoto")) if regola != "coppia" else contextlib.nullcontext()):
                yield
        print("### [M1226] %s: da %s (k %d) fino a %d, in %s" % (regola, F_DA, K_DA, K_FINE, d_out))
        sys.stdout.flush()
        try:
            CFM.ciclo(Z, C, P, Lp, NS.X, K_FINE - K_DA, dopo)
        except Fermo:
            pass
        fs = os.path.join(d_out, "serie.json")
        open(fs, "w", encoding="utf-8").write(json.dumps({"meta": meta, "serie": serie, "omega": om, "H": serie_H}))
        CFM.PF.firma(fs)
    print("### %s: il codice %d; nascite %d (%.0f s)" % (regola, codice[0], NS.nascite, time.time() - t1))
    return codice[0]


if __name__ == "__main__":
    sys.exit(corsa(sys.argv[1]))
