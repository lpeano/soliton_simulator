# -*- coding: utf-8 -*-
r"""**[M1226]/[M1249] H-2: LA NASCITA A COPPIA E LA NASCITA A UN NODO «PER LATO», A LIVELLO DI ARRAY** *(DECISIONI DI LUCA 2026-11-28 12:26, 12:33,
12:49; la carta `doc/CARTA_mitosi.md`, «H-2, LE SCELTE DECISE E LA REGOLA ARCO PER ARCO» e «H-2, N1-N5 DECISE»)*. [[PROGETTO-MITOSI]]

Fuori dal nucleo; `mitosi_regola`, `mitosi_regola_v2` (`regola`, `regola_r3`) NON si toccano. **Il principio unico:** `n1` e' una copia del lato di
`i`, `n2` del lato di `j`, l'arco `n1 - n2` eredita l'arco tolto `i - j`. La stella `i, k, j, l` *(`indici_nascita_v2`: `i = ii[a]`, `k` il terzo
vertice del triangolo il cui ciclo contiene `i -> j`)*. **Gli archi nuovi in coda, in quest'ordine** *(`ii` = il nodo nato)*: `n1 - i`, `n1 - n2`,
`n2 - j`, `n1 - k`, `n1 - l`, `n2 - k`, `n2 - l`. `h(p -> q)` = l'estremita' di `p` sull'arco `p - q` del grafo VECCHIO.
"""
import os
import sys

import numpy as np

_QUI = os.path.dirname(os.path.abspath(__file__))
if _QUI not in sys.path:
    sys.path.insert(0, _QUI)
import mitosi_regola_v2 as MR2  # noqa: E402
import campo_orientato as CO  # noqa: E402

MR = MR2.MR


def stella(ii, jj, ori, a):
    """### `(i, j, k, l)` dall'orientamento *(come la nascita singola)*."""
    return MR2.indici_nascita_v2(np.asarray(ii), np.asarray(jj), ori, a)


def archi_coppia(i, j, k, l, n1, n2):
    """### i sette archi nuovi `(ii, jj)` nell'ordine della carta."""
    return ((n1, i), (n1, n2), (n2, j), (n1, k), (n1, l), (n2, k), (n2, l))


def grafo_coppia(ii, jj, a, nodi):
    """### il grafo dopo la coppia: gli archi vecchi tranne `a`, poi i sette. `(ii2, jj2, keep)`; `nodi` con `i, j, k, l, n1, n2`."""
    ii, jj = np.asarray(ii), np.asarray(jj)
    keep = np.ones(len(ii), dtype=bool)
    keep[a] = False
    nuovi = archi_coppia(nodi["i"], nodi["j"], nodi["k"], nodi["l"], nodi["n1"], nodi["n2"])
    return (np.concatenate([ii[keep], [p for p, _q in nuovi]]).astype(np.int64), np.concatenate([jj[keep], [q for _p, q in nuovi]]).astype(np.int64), keep)


def estremita_coppia(ii, jj, a, nodi, x):
    """### D1 / D2: `x` per estremita' sul grafo della coppia *(nessuna media)*. Le sette coppie di valori `(all'estremita' ii, all'estremita' jj)`:
    `n1 - i`: `(x[h(j->i)], x[h(i->j)])`; `n1 - n2`: `(x[h(i->j)], x[h(j->i)])`; `n2 - j`: `(x[h(i->j)], x[h(j->i)])`; `n1 - k`: `(x[h(i->k)], x[h(k->i)])`;
    `n1 - l`: `(x[h(i->l)], x[h(l->i)])`; `n2 - k`: `(x[h(j->k)], x[h(k->j)])`; `n2 - l`: `(x[h(j->l)], x[h(l->j)])`."""
    ii, jj = np.asarray(ii), np.asarray(jj)
    i, j, k, l = nodi["i"], nodi["j"], nodi["k"], nodi["l"]
    keep = np.ones(len(ii), dtype=bool)
    keep[a] = False

    def h(p, q):
        return MR.h_in(ii, jj, p, q)
    coppie = ((h(j, i), h(i, j)), (h(i, j), h(j, i)), (h(i, j), h(j, i)), (h(i, k), h(k, i)), (h(i, l), h(l, i)), (h(j, k), h(k, j)), (h(j, l), h(l, j)))
    y = np.zeros((2 * (int(keep.sum()) + 7),) + x.shape[1:], dtype=x.dtype)
    y[:2 * int(keep.sum())] = x[np.repeat(keep, 2)]
    b = int(keep.sum())
    for r, (p, q) in enumerate(coppie):
        y[2 * (b + r)] = x[p]
        y[2 * (b + r) + 1] = x[q]
    return y


def A_coppia(ii, jj, A, a, nodi):
    """### N1: `A` dei sette archi *(nel verso ii -> jj di ogni arco nuovo)*: `n1 -> i` 0, `n1 -> n2` `A(i->j)`, `n2 -> j` 0, `n1 -> k` `A(i->k)`,
    `n1 -> l` `A(i->l)`, `n2 -> k` `A(j->k)`, `n2 -> l` `A(j->l)`."""
    ii, jj, A = np.asarray(ii), np.asarray(jj), np.asarray(A)
    i, j, k, l = nodi["i"], nodi["j"], nodi["k"], nodi["l"]
    keep = np.ones(len(ii), dtype=bool)
    keep[a] = False
    da = MR.A_da
    nuovi = [0.0, da(ii, jj, A, i, j), 0.0, da(ii, jj, A, i, k), da(ii, jj, A, i, l), da(ii, jj, A, j, k), da(ii, jj, A, j, l)]
    return np.concatenate([A[keep], np.asarray(nuovi, dtype=A.dtype)])


def vec_coppia(ii, jj, vec, a, nodi):
    """### N2: i vettori d'arco dalle posizioni *(`n1 = i + v/3`, `n2 = i + 2 v/3`, `v` = il vettore di `i -> j`)*."""
    ii, jj, vec = np.asarray(ii), np.asarray(jj), np.asarray(vec)
    i, j, k, l = nodi["i"], nodi["j"], nodi["k"], nodi["l"]
    keep = np.ones(len(ii), dtype=bool)
    keep[a] = False
    v = MR._v(ii, jj, vec, i, j)
    vik, vil = MR._v(ii, jj, vec, i, k), MR._v(ii, jj, vec, i, l)
    nuovi = [-v / 3.0, v / 3.0, v / 3.0, vik - v / 3.0, vil - v / 3.0, vik - 2.0 * v / 3.0, vil - 2.0 * v / 3.0]
    return np.concatenate([vec[keep], np.array(nuovi)])


def ori_coppia(ori, nodi):
    """### N4 (derivato): nel ciclo di `T_k` *(che contiene `i -> j`)* il cammino `i -> n1 -> n2 -> j`; in quello di `T_l` *(che contiene `j -> i`)*
    `j -> n2 -> n1 -> i`. Tre triangoli per lato, ciascuno col verso del suo ciclo."""
    i, j, k, l, n1, n2 = (nodi[x] for x in ("i", "j", "k", "l", "n1", "n2"))
    out = dict(ori)
    Tk, Tl = ori[tuple(sorted((i, j, k)))], ori[tuple(sorted((i, j, l)))]
    assert CO.contiene(list(Tk), i, j) and CO.contiene(list(Tl), j, i), "la stella non e' orientata come la regola vuole"
    del out[tuple(sorted((i, j, k)))]
    del out[tuple(sorted((i, j, l)))]
    for c in ((i, n1, k), (n1, n2, k), (n2, j, k), (j, n2, l), (n2, n1, l), (n1, i, l)):
        out[tuple(sorted(c))] = CO.canonico(c)
    return out


def posizioni_coppia(m1, m2, i, j, L):
    """### N2: le posizioni di `n1` (1/3) e `n2` (2/3) lungo `i -> j`, con l'immagine piu' vicina, riportate in `[0, L)`."""
    d1 = ((float(m1[j]) - float(m1[i]) + 0.5 * L) % L) - 0.5 * L
    d2 = ((float(m2[j]) - float(m2[i]) + 0.5 * L) % L) - 0.5 * L
    return [((float(m1[i]) + t * d1) % L, (float(m2[i]) + t * d2) % L) for t in (1.0 / 3.0, 2.0 / 3.0)]


def estremita_lato(ii, jj, a, nodi, x, lato):
    """### N5 (a) / (a'): la nascita a UN nodo con l'eredita' PER LATO *(nessuna media)*. Il layout di `nasci_array` *(gli archi `n -> i, j, k, l` in
    coda)*; `n - i`, `n - j` come oggi; su `n - k`, `n - l` l'estremita' del nato = `x[h(s -> k)]` (`x[h(s -> l)]`) e quella di `k` (`l`) =
    `x[h(k -> s)]` (`x[h(l -> s)]`), con `s = i` per `lato = "i"` (a) e `s = j` per `lato = "j"` (a')."""
    y = MR.nasci_array(np.asarray(ii), np.asarray(jj), a, nodi, x, "ampiezza")
    s = nodi["i"] if lato == "i" else nodi["j"]
    b = len(ii) - 1
    for r, c in ((2, nodi["k"]), (3, nodi["l"])):
        y[2 * (b + r)] = x[MR.h_in(np.asarray(ii), np.asarray(jj), s, c)]
        y[2 * (b + r) + 1] = x[MR.h_in(np.asarray(ii), np.asarray(jj), c, s)]
    return y
