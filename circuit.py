from py_ecc.bn128 import curve_order as P

L = [[0,1,0,0,0],
     [0,0,0,1,0],
     [0,0,1,0,1]]

R = [[0,1,0,0,0],
     [0,1,0,0,0],
     [0,0,1,0,0]]

O = [[0,0,0,1,0],
     [0,0,0,0,1],
     [33,0,0,0,0]]

# a = [1, x, y, v1, v2]
a = [1,
     21888242871839275222246405745257275088548364400416034343698204186575808495615,
     11,
     4,
     21888242871839275222246405745257275088548364400416034343698204186575808495609
     ]

a_len = 5
constraints_len = 3
mathscr_l = 2 # the iteration at which the public portion of the witness stops



def add(p, q):
    p_copy = p.copy()
    q_copy = q.copy()
    if len(p) > len(q):
        q_copy = q + [0] * (len(p)-len(q))
    if len(q) > len(p):
        p_copy = p + [0] * (len(q)-len(p))
    return [(p_copy[i] + q_copy[i]) % P for i in range(len(p_copy))]

def from_roots(roots):
    result = [1]
    for i in roots:
        poly1 = [0] + result
        poly2 = [j * (i*-1) for j in result] + [0] * (len(poly1)-len(result))
        result = [(l+m) % P for l,m in zip(poly1,poly2)]
    return result

def scale(poly, c):
    return [(i*c) % P for i in poly]

def interpolate(values):
    poly = []
    iterations = []
    for i, point in enumerate(values):
        iteration = []
        num = []
        den = 1
        for j in range(len(values)):
            if j != i:
                num.append(j)
                den = (den * (i - j)) % P
        iteration = from_roots(num)
        iteration = scale(iteration, point)
        iteration = scale(iteration, pow(den, -1, P))
        iterations.append(iteration)
    for each in iterations:
        poly = add(poly, each)
    return [i % P for i in poly]

def evaluate(poly, x):
    total = 0
    for i, j in enumerate(poly):
        total = (total + j * pow(x, i, P)) % P
    return total % P

def mul(p, q):
    total = []
    for i, ps in enumerate(p):
        result = [0] * i + q
        result = scale(result, ps)
        total = add(total, result)
    return total

def div(p, d):
    rest = p.copy()
    quotient = [0] * (len(p)-len(d)+1)
    while len(rest) >= len(d):
        quotient[len(rest)-len(d)] = rest[-1]
        thing = [0] * (len(rest)-len(d)) + d
        thing = [i*(rest[-1]) for i in thing]
        thing = [i*(-1) for i in thing]
        rest = add(rest, thing)
        rest = rest[:-1]
    return quotient, rest



# Get the columns for the interpolation
L_list = []
R_list = []
O_list = []
for i in range(a_len):
    l = []
    r = []
    o = []
    for j in range(constraints_len):
        l.append(L[j][i])
        r.append(R[j][i])
        o.append(O[j][i])
    L_list.append(l)
    R_list.append(r)
    O_list.append(o)

# Interpolate
L_pols = []
R_pols = []
O_pols = []
for ls, rs, os in zip(L_list, R_list, O_list):
    L_pols.append(interpolate(ls))
    R_pols.append(interpolate(rs))
    O_pols.append(interpolate(os))
