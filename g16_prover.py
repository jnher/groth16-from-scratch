from py_ecc.bn128 import bn128_curve as curve, curve_order as P
import secrets
from circuit import L_pols, R_pols, O_pols, constraints_len, mathscr_l, a_len, add, from_roots, scale, mul, div 


G1 = curve.G1
G2 = curve.G2
Z1 = curve.Z1
Z2 = curve.Z2



def prove(pk, a):
    u = []
    v = []
    w = []
    for i, j in zip(L_pols, a):
        u.append(scale(i, j))
    for i, j in zip(R_pols, a):
        v.append(scale(i, j))
    for i, j in zip(O_pols, a):
        w.append(scale(i, j))

    A1_result = Z1
    B1_result = Z1
    B2_result = Z2
    for u_column, v_column_1, v_column_2 in zip(u, v, v):
        for us, vs1, vs2, t1, t2 in zip(u_column, v_column_1, v_column_2, pk["powers_of_tau_G1"], pk["powers_of_tau_G2"]):
            A1_result = curve.add(A1_result, curve.multiply(t1, us))
            B1_result = curve.add(B1_result, curve.multiply(t1, vs1))
            B2_result = curve.add(B2_result, curve.multiply(t2, vs2))

    r = secrets.randbelow(P)
    s = secrets.randbelow(P)

    A1 = curve.add(curve.add(pk["alpha_G1"], curve.multiply(pk["delta_G1"], r)), A1_result)
    B1 = curve.add(curve.add(pk["beta_G1"], curve.multiply(pk["delta_G1"], s)), B1_result)
    B2 = curve.add(curve.add(pk["beta_G2"], curve.multiply(pk["delta_G2"], s)), B2_result)

    A1_s = curve.multiply(A1, s)
    B1_r = curve.multiply(B1, r)
    rs_delta_1 = curve.neg(curve.multiply(pk["delta_G1"], r*s))

    Psi_result = Z1
    for i in range(mathscr_l, a_len):
        Psi_result = curve.add(Psi_result, curve.multiply(pk["Psi_private_G1"][i-mathscr_l], a[i]))


    t = from_roots([i for i in range(constraints_len)])


    a_u_sum = []
    a_v_sum = []
    a_w_sum = []
    for us, vs, ws in zip(u, v, w):
        a_u_sum = add(a_u_sum, us)
        a_v_sum = add(a_v_sum, vs)
        a_w_sum = add(a_w_sum, ws)
    a_uv = [c % P for c in mul(a_u_sum, a_v_sum)]
    a_uv_minus_a_w = [c % P for c in add(a_uv, scale(a_w_sum, -1 % P))]

    a_uv_minus_a_w_divided_by_t, rest = div(a_uv_minus_a_w, t)

    if any(rest):
        raise ValueError("Witness does not satisfy the circuit")

    h_tau_t_at_tau = Z1
    for i, j in zip(pk["ht_srs_G1"], a_uv_minus_a_w_divided_by_t):
        h_tau_t_at_tau = curve.add(h_tau_t_at_tau, curve.multiply(i, j))

    C1 = curve.add(curve.add(curve.add(curve.add(Psi_result, h_tau_t_at_tau), A1_s), B1_r), rs_delta_1)

    public = a[:mathscr_l]

    return (A1, B2, C1), public
