# -*- coding: utf-8 -*-
r"""**[M1346] LA CONNESSIONE DI SPIN GEOMETRICA, ISOLATA** *(DECISIONE DI LUCA 2026-11-28 13:46; la carta `doc/CARTA_mitosi.md`, «LA CONNESSIONE DI SPIN,
STRATO 0»; il task history `19ae8301`)*. [[PROGETTO-MITOSI]]

### ⛔ **NESSUNO LA CHIAMA:** fuori dal nucleo, fuori dalle corse. I collaudi sono in `connessione_spin_noto.py`; la verifica B in `m1346_verifica_B.py`.

**La definizione:**
- in ogni nodo `v` i vicini nell'ordine ANTIORARIO dei triangoli orientati *(`ori_cicli`: in `(a, b, c)`, attorno ad `a` il vicino `c` segue `b`)*, a partire dal
  RIFERIMENTO *(il vicino col versore `geo_n` d'angolo piu' vicino a 0)*, stanno a `phi_v(w_k) = 2 pi k / g_v`;
- `omega_ij = phi_i(j) - phi_j(i) - pi`, ridotto in `(-pi, pi]` IN ARITMETICA INTERA *(`omega / 2 pi = num / den`, `den = 2 g_i g_j`)*;
- **`R_ij = exp(-i omega_ij sigma_z / 2)`**, `R_ji = R_ij^dagger`.
- **L'olonomia** attorno al giro antiorario dei vicini di `v`: `hol(v) = - sum omega` *(la rotazione del vettore trasportato)*, modulo 2 pi.
"""
import math

import numpy as np


def stelle(ii, jj, n, tri):
    """### `succ[v]`: per ogni nodo il dizionario `vicino -> vicino seguente` (antiorario), dai triangoli orientati `tri` `(F, 3)`."""
    succ = [dict() for _ in range(n)]
    for a, b, c in np.asarray(tri, dtype=np.int64):
        for v, x, y in ((a, b, c), (b, c, a), (c, a, b)):
            assert x not in succ[v], "il nodo %d ha due triangoli con lo stesso lato uscente verso %d: la stella non e' un disco" % (v, x)
            succ[v][int(x)] = int(y)
    return succ


def estremita(ii, jj, v, w, arco):
    """### l'indice dell'estremita' del nodo `v` sull'arco `arco` *(verso `w`)*: `2 a` se `v = ii[a]`, `2 a + 1` se `v = jj[a]`."""
    a = arco[(v, w)]
    return 2 * a if int(ii[a]) == v else 2 * a + 1


def ordini(ii, jj, n, tri, geo_n, rif=None):
    """### `(ordine, posto, arco)`: per nodo la lista antioraria dei vicini dal riferimento; `posto[v][w] = k`; `arco[(v, w)]` l'indice dell'arco.
    `rif` *(facoltativo, per CS4)*: `{v: w}` un riferimento imposto."""
    ii, jj = np.asarray(ii, dtype=np.int64), np.asarray(jj, dtype=np.int64)
    arco = {}
    for a, (x, y) in enumerate(zip(ii.tolist(), jj.tolist())):
        arco[(x, y)] = a
        arco[(y, x)] = a
    succ = stelle(ii, jj, n, tri)
    gn = np.asarray(geo_n, dtype=float)
    ordine, posto = [None] * n, [None] * n
    for v in range(n):
        s = succ[v]
        if not s:
            ordine[v], posto[v] = [], {}
            continue
        if rif is not None and v in rif:
            w0 = rif[v]
        else:
            w0 = min(s, key=lambda w: (abs(math.atan2(gn[estremita(ii, jj, v, w, arco), 1], gn[estremita(ii, jj, v, w, arco), 0])), w))
        o, w = [w0], s[w0]
        while w != w0:
            o.append(w)
            w = s[w]
            assert len(o) <= len(s), "il nodo %d: la stella non si chiude" % v
        assert len(o) == len(s), "il nodo %d: la stella ha %d vicini nei triangoli e %d nel giro" % (v, len(s), len(o))
        ordine[v], posto[v] = o, {w: k for k, w in enumerate(o)}
    return ordine, posto, arco


def omega_razionale(ki, gi, kj, gj):
    """### `(num, den)` con `omega / 2 pi = num / den` in `(-1/2, 1/2]`: `phi_i(j) - phi_j(i) - pi` in aritmetica intera."""
    den = 2 * gi * gj
    num = (2 * (ki * gj - kj * gi) - gi * gj) % den
    if 2 * num > den:
        num -= den
    return num, den


def omega_archi(ii, jj, n, tri, geo_n, rif=None):
    """### `(omega (m,), num (m,), ordini)`: omega sull'arco `ii[a] -> jj[a]`."""
    ordine, posto, arco = ordini(ii, jj, n, tri, geo_n, rif)
    m = len(ii)
    om, nm = np.empty(m), np.empty(m, dtype=np.int64)
    for a, (i, j) in enumerate(zip(np.asarray(ii).tolist(), np.asarray(jj).tolist())):
        num, den = omega_razionale(posto[i][j], len(ordine[i]), posto[j][i], len(ordine[j]))
        nm[a] = num
        om[a] = 2.0 * math.pi * num / den
    return om, nm, (ordine, posto, arco)


def R_da_omega(om):
    """### `(m, 2, 2)`: `exp(-i omega sigma_z / 2)`, diagonale."""
    R = np.zeros((len(om), 2, 2), dtype=complex)
    R[:, 0, 0] = np.exp(-0.5j * om)
    R[:, 1, 1] = np.exp(0.5j * om)
    return R


def R_archi(ii, jj, n, tri, geo_n, rif=None):
    """### **LA FUNZIONE:** `R (m, 2, 2)` sugli archi `ii[a] -> jj[a]`."""
    return R_da_omega(omega_archi(ii, jj, n, tri, geo_n, rif)[0])


def avvolgi(x):
    """### in `(-pi, pi]`."""
    y = np.mod(np.asarray(x, dtype=float) + math.pi, 2.0 * math.pi) - math.pi
    return np.where(y == -math.pi, math.pi, y)


def olonomie(ii, om, ordine, arco, segno_inverso=-1.0):
    """### `(hol (n,), W (n, 2, 2))`: attorno al giro antiorario dei vicini di ogni nodo, `hol = - sum omega` *(modulo 2 pi)* e il prodotto SU(2)
    delle `R`. **`segno_inverso`**: il verso contrario all'arco usa `omega_ji = segno_inverso * omega_ij` *(-1 e' la definizione; +1 e' il CS6)*."""
    ii = np.asarray(ii)
    n = len(ordine)
    hol, W = np.full(n, np.nan), np.zeros((n, 2, 2), dtype=complex)
    for v in range(n):
        o = ordine[v]
        if not o:
            continue
        s = 0.0
        for k in range(len(o)):
            x, y = o[k], o[(k + 1) % len(o)]
            a = arco[(x, y)]
            s += om[a] if int(ii[a]) == x else segno_inverso * om[a]
        hol[v] = float(avvolgi(-s))
        W[v] = np.diag([np.exp(-0.5j * s), np.exp(0.5j * s)])
    return hol, W


def deficit(ordine):
    """### `delta = (6 - g) pi / 3` per nodo, in radianti."""
    return np.array([(6 - len(o)) * math.pi / 3.0 for o in ordine])


def olonomia_prevista(ordine):
    """### **il conto della carta:** `hol(v) = delta_v + sum_{w ~ v} (2 / g_w) delta_w` *(la curvatura sulle facce)*, NON avvolta."""
    d = deficit(ordine)
    g = np.array([len(o) for o in ordine], dtype=float)
    return np.array([d[v] + sum(2.0 * d[w] / g[w] for w in ordine[v]) for v in range(len(ordine))])


def curvatura_facce(tri, ordine):
    """### `K_t = sum_{u in t} delta_u / g_u` per triangolo."""
    d = deficit(ordine)
    g = np.array([max(len(o), 1) for o in ordine], dtype=float)
    t = np.asarray(tri, dtype=np.int64)
    return (d[t] / g[t]).sum(axis=1)


def n_intrinseco(ii, jj, n, tri, geo_n):
    """### **[M1233-29] S1-0c, `geo.n` INTRINSECO:** `(2m, 3)`, per ogni estremita' del nodo `v` verso il `k`-esimo vicino *(l'ordine antiorario dei
    triangoli dal riferimento di `ordini`)* `(cos, sin, 0)` di `theta_rif(v) + 2 pi k / g_v`, con `theta_rif` l'angolo di `geo_n` sul riferimento.
    Sul regolare = `geo_n` entro 1e-15 *(S0-3: 3.3e-16)*."""
    ii, jj = np.asarray(ii, dtype=np.int64), np.asarray(jj, dtype=np.int64)
    gn = np.asarray(geo_n, dtype=float)
    ordine, _posto, arco = ordini(ii, jj, n, tri, gn)
    out = gn.copy()
    for v in range(n):
        o = ordine[v]
        if not o:
            continue
        e0 = estremita(ii, jj, v, o[0], arco)
        t0 = math.atan2(gn[e0, 1], gn[e0, 0])
        g = len(o)
        for k, w in enumerate(o):
            e = estremita(ii, jj, v, w, arco)
            a = t0 + 2.0 * math.pi * k / g
            out[e, 0], out[e, 1], out[e, 2] = math.cos(a), math.sin(a), 0.0
    return out
