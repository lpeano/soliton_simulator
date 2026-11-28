# -*- coding: utf-8 -*-
r"""**[M1513] I MASSIMI PER FINESTRA DI 1000 TICK SULLE CP2 LUNGHE E SULLE CP2-chi LUNGHE** *(la lettura dell'inviluppo, accanto al criterio delle
pendenze di `cp2_lungo.lettura` e `cp2_chi.lettura_lunga`, che un segnale oscillante inganna)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/finestre_m1513.py > doc/referti_l2/finestre_m1513.txt

Sola lettura dei `letture.json` in `M1226/CP2lungo_<modo>` e `M1226/CP2chi5000_<modo>`. Per ogni grandezza *(le stesse `q` delle due letture)* il
massimo su `[0, 1000)`, `[1000, 2000)`, ..., `[4000, 5000]`, e il rapporto dell'ultima finestra sulla prima *(sotto 1/10 l'inviluppo cala di un
ordine; vicino a 1 l'ampiezza e' costante)*. **Non e' un criterio deciso**: e' la lettura dichiarata in `bf5445bd`, proposta a Luca.
"""
import json
import os
import sys

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import cp2_vuoto as CP2  # noqa: E402

FIN = [(0, 1000), (1000, 2000), (2000, 3000), (3000, 4000), (4000, 5001)]


def q_di(S, ks, chi):
    q = {"q1 rho": [max(abs(S[k]["rho"][i] - S[0]["rho"][i]) for i in range(len(CP2.ANELLI))) for k in ks],
         "q2 J": [max(abs(x) for x in S[k]["J"]) for k in ks], "q3 delta": [S[k]["delta"] for k in ks]}
    if chi:
        q["q4 amm"] = [max(S[k]["amm"]) for k in ks]
        q["q5 pi"] = [max(S[k]["pi"]) for k in ks]
    return q


def main():
    import _presidio
    _presidio.avvia(__file__)
    print("=" * 134)
    print("[M1513] I MASSIMI PER FINESTRA DI 1000 TICK (k = 0 escluso: e' lo stato appena nato); l'ultima sulla prima")
    print("=" * 134)
    for serie, chi in (("CP2lungo", False), ("CP2chi5000", True)):
        for modo in ("zero", "a", "due"):
            f = os.path.join(CP2.D_CP2, "%s_%s" % (serie, modo), "letture.json")
            if not os.path.exists(f):
                print("### %s %s: non c'e'" % (serie, modo))
                continue
            S = {int(k): v for k, v in json.load(open(f, encoding="utf-8"))["serie"].items()}
            ks = sorted(S)
            print("  %s %s:" % (serie, modo))
            for nome, v in q_di(S, ks, chi).items():
                m = [max(x for k, x in zip(ks, v) if a <= k < b and k > 0) for a, b in FIN]
                print("    %-8s %s; l'ultima sulla prima %.3f" % (nome, " ".join("%.3e" % x for x in m), m[-1] / m[0] if m[0] > 0 else float("nan")))
    print("=" * 134)
    return 0


if __name__ == "__main__":
    sys.exit(main())
