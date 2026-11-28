# -*- coding: utf-8 -*-
r"""**[M1236] IL PALETTO DELL'ENERGIA DEL NATO VUOTO** *(DECISIONE DI LUCA, 2026-11-28 12:36 e 12:37; la carta `doc/CARTA_mitosi.md`, «C''', IL NATO
VUOTO: LA REGOLA DI psi DI OGGI, LA CONTABILITA', E IL PALETTO DELL'ENERGIA»; nessun tick)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/nato_vuoto_energia.py > doc/referti_l2/nato_vuoto_energia.txt

Le prime `20` nascite di `M0026/C/nascite.json`, ognuna rigiocata SOLA sullo stato salvato prima, col lato registrato, con la MEDIA *(la regola di
C)* e col nato VUOTO *(`psi = 0` sulle estremita' del nato dopo `nasci_array`; `_fattore` resta)*; `phi` come in C. DH con `energia_chi_v2`
*(`corpo_fuso_mitosi.Energia`)*, la norma di `psi` prima e dopo. **Casi noti:** K-H, K-norma, K-zero, K-norma-media. **Il verdetto:** DH > 0 col
nato vuoto in piu' della meta' -> FERMO.
"""
import json
import os
import re
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402

MR, MR2, CT, V6, D = CFM.MR, CFM.MR2, CFM.CT, CFM.V6, CFM.D
D_C = CFM.D_OUT
N_NASCITE = 20
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-104s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def H_del_log():
    out = {}
    for r in open(CFM.LOG_C, encoding="utf-8", errors="replace"):
        m = re.match(r"^    k (\d+): .*; H ([+\-\d.e]+), E_persa", r)
        if m:
            out[int(m.group(1))] = float(m.group(2))
    return out


import contextlib  # noqa: E402


@contextlib.contextmanager
def contesti():
    """### [la cura di 98025851] i contesti di `corpo_fuso_mitosi.ciclo`: `col_nucleo(MV, P0)` e `forma_esplicita(FORMA_OGG)`. Nella corsa l'`H`
    del log *(`salva`)* e le nascite *(`NS.nasci`)* stanno DENTRO `dopo`, cioe' dentro questi due."""
    import ripresa_F0_v2 as RF
    V2D = CFM.V2D
    MV, P0 = V2D.NUC
    with RF.col_nucleo(MV, P0), MV.forma_esplicita(V2D.F1.FORMA_OGG):
        yield


def carica(Z, f):
    """### lo stato `f` in memoria: cresciuto con `riprendi`; non cresciuto con `costruisci`, le chiavi, `A`, `E`, `chi` dal file, poi `converti`.
    `(C, P, X, Lp, H_prima_di_converti)`."""
    with np.load(f) as z:
        chiavi = set(z.files)
    if "ii" in chiavi:
        C, P, NS, Lp, _meta = CFM.riprendi(Z, f)
        with contesti():
            H = CFM.Energia(Z, P).H(C, NS.X, Lp)[0]
        return C, P, NS.X, Lp, H
    C, _info, _X0 = V6.costruisci(Z, 2, V6.STATO_G3)
    P, _Pon, _m0 = D.parametri(Z, C, True)
    with np.load(f) as z:
        for x in Z["chiavi"]:
            Z["st"][x][...] = z[x]
        C.campo.A[...] = z["campo_A"]
        C.campo.E[...] = z["campo_E"]
        X = {q: z[q].copy() for q in CT.CHIAVI_CHI}
    Lp = CT.Laplaciano(Z["mot"])
    import _u1_prototipo as U1
    U1.scrivi_U(Z["mot"], C.campo)                # ### [la cura di fallito2] geo.U dall'A caricato (nella corsa lo scrive il tick)
    with contesti():
        H = CFM.Energia(Z, P).H(C, X, Lp)[0]
        CFM.converti(Z, C)                       # ### come la corsa: alla prima nascita, dentro ciclo
    return C, P, X, Lp, H


def main():
    CFM.avvia()
    import _presidio
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1236] IL PALETTO DELL'ENERGIA: le prime %d nascite di C rigiocate SOLE, con la MEDIA e col nato VUOTO (phi come in C); nessun tick" % N_NASCITE)
    print("=" * 134)
    B = sorted(json.load(open(os.path.join(D_C, "nascite.json"), encoding="utf-8")), key=lambda b: b["k"])[:N_NASCITE]
    HL = H_del_log()
    per_stato = {}
    for q, b in enumerate(B):
        per_stato.setdefault(((b["k"] - 1) // 250) * 250, []).append((q + 1, b))
    righe = []
    orig_na = MR2.nasci_array
    for ks in sorted(per_stato):
        f = os.path.join(D_C, "stato_%06d.npz" % ks)
        with V6.GD.TC.scena() as Z:
            C, P, X, Lp, Hc = carica(Z, f)
            en = CFM.Energia(Z, P)
            ctx = contesti()
            ctx.__enter__()                          # ### le nascite rigiocate dentro i contesti di ciclo (la cura)
            H0 = en.H(C, X, Lp)[0]
            esito("(K-H) lo stato %d caricato: H = quello del log entro 1e-10 relativo" % ks, abs(Hc - HL[ks]) <= 1e-10 * abs(HL[ks]), "%+.10e contro %+.10e (dopo converti %+.10e)" % (Hc, HL[ks], H0))
            mot = Z["mot"]
            ii, jj, n = np.asarray(mot.inc.nodo[0::2]), np.asarray(mot.inc.nodo[1::2]), int(mot.inc.n)
            norma0 = float(np.sum(np.abs(Z["st"]["psi_h"]) ** 2))
            for qn, b in per_stato[ks]:
                nd = b["nodi"]
                i, j = nd["i"], nd["j"]
                if j not in MR.vicini(ii, jj, i) or (MR.vicini(ii, jj, i) & MR.vicini(ii, jj, j)) != {nd["k"], nd["l"]}:
                    print("    [nascita %d] k %d: l'arco %d - %d o la stella non c'e' nello stato %d: saltata" % (qn, b["k"], i, j, ks))
                    continue
                a = MR.arco_fra(ii, jj, i, j)
                lato = ((i, nd["k"]), (j, nd["k"]), (j, nd["l"]), (i, nd["l"]))[b["scelto"]] if b["scelto"] >= 0 else None
                ris = {}
                for modo in ("media", "vuoto"):
                    def na(ii_, jj_, a_, nodi_, x_, modo_, _psi=Z["st"]["psi_h"], _vuoto=(modo == "vuoto")):
                        y = orig_na(ii_, jj_, a_, nodi_, x_, modo_)
                        if _vuoto and x_ is _psi:
                            b_ = len(ii_) - 1
                            for r_ in range(4):
                                y[2 * (b_ + r_)] = 0.0                 # ### le estremita' del nato (ii = n) dei quattro archi nuovi
                        return y
                    MR2.nasci_array = na
                    orig_c, cand = en.candidato(X, i, j)
                    MR2.candidato = cand
                    try:
                        S = cand(Z, C, a, lato, "stella")
                    finally:
                        MR2.candidato, MR2.nasci_array = orig_c, orig_na
                    nodo3 = MR.nodo_h(S["ii"], S["jj"])
                    psi3 = S["psi"]
                    ris[modo] = (float(S["H"]) - H0, float(np.sum(np.abs(psi3) ** 2)), float(np.max(np.abs(psi3[nodo3 == n]))), float(np.sum(np.abs(psi3[nodo3 == n]) ** 2)))
                righe.append((qn, b["k"], ks, b["DH"], ris["media"], ris["vuoto"], norma0))
                print("    [nascita %2d] k %d (dallo stato %d, il lato %s): DH registrato %+.4e; rigiocata con la MEDIA %+.4e (la norma sul nato %.4e); col VUOTO %+.4e (max |psi| sul nato %.1e); la norma: prima %.12e, media %.12e, vuoto %.12e" % (
                    qn, b["k"], ks, b["scelto"], b["DH"], ris["media"][0], ris["media"][3], ris["vuoto"][0], ris["vuoto"][2], norma0, ris["media"][1], ris["vuoto"][1]))
                sys.stdout.flush()
            ctx.__exit__(None, None, None)
    print("-" * 134)
    R = righe
    dn_m = max(abs(r[4][1] / r[6] - 1) for r in R)
    dn_v = max(abs(r[5][1] / r[6] - 1) for r in R)
    esito("(K-norma) col nato VUOTO la norma di psi dopo = prima, entro 1e-12 relativo", dn_v < 1e-12, "max %.2e" % dn_v)
    esito("(K-norma-media) con la MEDIA (la regola di C) la norma dopo = prima, entro 1e-12 relativo", dn_m < 1e-12, "max %.2e" % dn_m)
    esito("(K-zero) col nato VUOTO le estremita' del nato valgono 0 (anche dopo il flip)", all(r[5][2] == 0.0 for r in R), "max %.1e" % max(r[5][2] for r in R))
    pos = sum(1 for r in R if r[5][0] > 0)
    pos_m = sum(1 for r in R if r[4][0] > 0)
    print("### %d nascite rigiocate su %d; DH > 0: col VUOTO %d, con la MEDIA %d; DH medio: vuoto %+.4e, media %+.4e, registrato %+.4e" % (
        len(R), N_NASCITE, pos, pos_m, float(np.mean([r[5][0] for r in R])), float(np.mean([r[4][0] for r in R])), float(np.mean([r[3] for r in R]))))
    ver = "FERMO: C''' NON parte, la scelta (i)/(ii)/(iii) torna a Luca coi numeri" if pos > len(R) / 2 else "DH <= 0 nella maggioranza: C''' puo' partire (quando N5 e' deciso)"
    print("### IL PALETTO (la lettera: DH > 0 in piu' della meta' -> FERMO): %s" % ver)
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
