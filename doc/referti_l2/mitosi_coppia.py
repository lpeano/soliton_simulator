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


def flip_lato(ii2, jj2, nodi, x_, y_, m_, z, s):
    """### N6 = (b6) ([M1333], Luca 13:33): `flip_array` per `phi` della nascita singola «per lato», SENZA medie. Sul grafo dopo la nascita
    *(`ii2`, `jj2`)* si toglie `x_ - y_` e si aggiunge `n -> m_` in coda. Il nodo del lato `s` *(`i` per (a), `j` per (a'))*: se sta nel lato girato
    `{x_, y_}` si usa lui; altrimenti il nodo del lato girato che e' suo vicino *(dichiarato in carta)*. ### [M1353] (b6'), Luca 13:53: **l'arco girato
    `n - m_` EREDITA L'ARCO TOLTO `t - u`** *(`u` l'altro capo)*: l'estremita' di `n` = `z[h(t -> u)]`, quella di `m_` = `z[h(u -> t)]`. *(La (b6) di
    [M1333], `z[h(n -> t)]` e `z[h(m_ -> t)]`, fallisce CP-flip: `3291329b`.)*"""
    ii2, jj2 = np.asarray(ii2), np.asarray(jj2)
    n = nodi["n"]
    if s in (x_, y_):
        t = s
    else:
        cand = [v for v in (x_, y_) if v in MR.vicini(ii2, jj2, s)]
        assert len(cand) == 1, "(b6): il lato girato %s non ha UN solo vicino di %d: %s" % ((x_, y_), s, cand)
        t = cand[0]
    e = MR.arco_fra(ii2, jj2, x_, y_)
    m2 = len(ii2)
    keep = np.ones(m2, dtype=bool)
    keep[e] = False
    y = np.zeros((2 * m2,) + z.shape[1:], dtype=z.dtype)
    y[:2 * (m2 - 1)] = z[np.repeat(keep, 2)]
    u = y_ if t == x_ else x_
    y[2 * (m2 - 1)] = z[MR.h_in(ii2, jj2, t, u)]
    y[2 * (m2 - 1) + 1] = z[MR.h_in(ii2, jj2, u, t)]
    return y
