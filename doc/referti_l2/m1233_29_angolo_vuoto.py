# -*- coding: utf-8 -*-
r"""**[M1233-29] V-A, LA PREMESSA: L'ANGOLO DEL GROVER DEL VUOTO DI OGGI** *(DECISIONE DI LUCA 2026-11-29 12:33; il task history `73d7cbf7`)*. [[PROGETTO-MITOSI]]

    E:\python\py3132\python.exe doc/referti_l2/m1233_29_angolo_vuoto.py > doc/referti_l2/m1233_29_angolo_vuoto.txt

Nessun tick. **Tick dichiarato** *(par.15)*: si legge quello di C *(`chi_tick_v2.tick_chi_v2`: `mot.cs = P.s N`)*; nessun pezzo si accende.
(1) `s`, `kappa` dai metadati di `M0026/C_R3/stato_018000` e `N = exp(-kappa chi)` a 18000; l'angolo per tick `pi s N (0.5 + 0.5)`.
(2) La scena di C e quella del fondo di `due_luci.py` *(`triangolo_chi_v4.scena`)*: `Z["s"]`, `mot.dtau`, `mot.cs`.
(3) **Il caso noto:** su un `phi` a caso, `motore.operatori["grover_scalare"]` = `flussi_parziali.grover` AL BIT; con `cs = s` contro `cs = 1`
*(theta = pi)* lo scarto; e a `cs = 1`, frazione 1, il confronto con `-i (2 P_u - I) phi` *(la scheda di `CAMM-GROVER-VUOTO`)*.
"""
import json
import math
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import corpo_fuso_mitosi as CFM  # noqa: E402  (### anche il percorso di csv/ e primo_ordine/)

F_18 = os.path.join("E:" + os.sep, "soliton_simulator", "controllo", "M0026", "C_R3", "stato_018000.npz")
OK = {}


def esito(che, ok, nota=""):
    OK[che] = bool(ok)
    print("  DEVE: %-100s %s %s" % (che, "PASSA" if ok else "### FALLISCE", nota))
    sys.stdout.flush()


def riflessione(mot, phi):
    """### `(2 P_u - I) phi`: `P_u` la media sulle estremita' del nodo."""
    nodo = np.asarray(mot.inc.nodo)
    S = np.bincount(nodo, weights=phi.real, minlength=mot.inc.n) + 1j * np.bincount(nodo, weights=phi.imag, minlength=mot.inc.n)
    g = np.asarray(mot.inc.grado, dtype=float)
    return 2.0 * (S / g)[nodo] - phi


def main():
    import _presidio
    _presidio.avvia(__file__)
    import flussi_parziali as FP
    print("=" * 134)
    print("[M1233-29] V-A, LA PREMESSA: l'angolo del Grover del vuoto (CAMM-GROVER-VUOTO) nel tick di C")
    print("=" * 134)
    with np.load(F_18) as z:
        meta = json.loads(str(z["meta"]))
        chi = np.asarray(z["chi"], dtype=float)
    p = meta["parametri"]
    N = np.exp(-p["kappa"] * chi)
    ang = p["s"] * N * (0.5 + 0.5)
    print("  (1) C a 18000: s %r, kappa %r; N = exp(-kappa chi): min %.6f, mediana %.6f, max %.6f" % (p["s"], p["kappa"], N.min(), np.median(N), N.max()))
    print("  (1) l'angolo del Grover del vuoto per tick, pi s N (due volte a frazione 0.5), in unita' di pi: min %.6f, mediana %.6f, max %.6f" % (ang.min(), np.median(ang), ang.max()))
    print("-" * 134)
    with CFM.V6.GD.TC.scena() as Z:
        mot, st = Z["mot"], Z["st"]
        d = np.asarray(mot.dtau, dtype=float)
        cs = None if mot.cs is None else np.asarray(mot.cs, dtype=float)
        print("  (2) la scena di C: Z['s'] %r; dtau min %.6f max %.6f; cs %s" % (Z.get("s"), d.min(), d.max(), "None" if cs is None else "min %.6f max %.6f" % (cs.min(), cs.max())))
        rng = np.random.default_rng(123329)
        m2 = st["phi_h"].shape[0]
        phi0 = (rng.standard_normal(m2) + 1j * rng.standard_normal(m2)).astype(st["phi_h"].dtype)
        salvo_phi, salvo_cs = st["phi_h"].copy(), mot.cs
        try:
            out = {}
            for nome, c, f in (("oggi", salvo_cs, 0.5), ("oggi_f1", salvo_cs, 1.0), ("pi", np.ones(mot.inc.n), 1.0)):
                mot.cs = None if c is None else np.array(c, dtype=float, copy=True)
                st["phi_h"][...] = phi0
                mot.operatori["grover_scalare"](st, {}, f)
                a = st["phi_h"].copy()
                v = phi0.reshape(-1, 1).copy()
                FP.grover(mot, v, f)
                out[nome] = (a, v.reshape(-1))
            ok1 = all(np.array_equal(a, b) for a, b in out.values())
            esito("(3) motore.operatori['grover_scalare'] = flussi_parziali.grover AL BIT (cs di oggi f 0.5 e 1; cs = 1 f 1)", ok1)
            nf = float(np.linalg.norm(phi0))
            dpi = float(np.linalg.norm(out["oggi_f1"][0] - out["pi"][0])) / nf
            print("  (3) lettura: ||G(cs di oggi, f 1) phi - G(cs 1, f 1) phi|| / ||phi|| = %.6f  (0 se l'angolo di oggi fosse pi)" % dpi)
            ref = -1j * riflessione(mot, phi0)
            dr = float(np.max(np.abs(out["pi"][0] - ref)))
            esito("(3) a cs = 1, frazione 1 (theta = pi): G phi = -i (2 P_u - I) phi entro 1e-12 (la scheda di CAMM-GROVER-VUOTO)", dr <= 1e-12, "max |scarto| %.3e" % dr)
            dI = float(np.linalg.norm(out["oggi_f1"][0] - phi0)) / nf
            dR = float(np.linalg.norm(out["oggi_f1"][0] - ref)) / nf
            print("  (3) lettura: a cs di oggi, f 1: distanza relativa dall'identita' %.6f, dalla riflessione -i(2P_u - I) %.6f" % (dI, dR))
        finally:
            st["phi_h"][...] = salvo_phi
            mot.cs = salvo_cs
        Z["metti"]()
    print("-" * 134)
    try:
        import triangolo_chi_v4 as TV4
        with TV4.scena() as Z2:
            m = Z2["mot"]
            cs2 = None if m.cs is None else np.asarray(m.cs, dtype=float)
            print("  (2) la scena del fondo di due_luci.py (triangolo_chi_v4.scena): Z['s'] %r; dtau %.6f-%.6f; cs %s" % (
                Z2.get("s"), float(np.min(m.dtau)), float(np.max(m.dtau)), "None" if cs2 is None else "min %.6f max %.6f" % (cs2.min(), cs2.max())))
    except Exception as ex:  # ### dichiarato: la lettura della s di due_luci non e' un DEVE
        print("  (2) la scena del fondo di due_luci.py: NON letta (%s: %s)" % (type(ex).__name__, ex))
    fall = [k for k, v in OK.items() if not v]
    print("### %d DEVE: %d PASSANO, %d FALLISCONO %s" % (len(OK), len(OK) - len(fall), len(fall), fall))
    print("=" * 134)
    return 0 if not fall else 1


if __name__ == "__main__":
    sys.exit(main())
