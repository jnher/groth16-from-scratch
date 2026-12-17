from py_ecc.bn128 import bn128_curve as curve, curve_order as P
import secrets
from circuit import L_pols, R_pols, O_pols, constraints_len, mathscr_l, from_roots, evaluate, a
from g16_verifier import verify
from g16_prover import prove


G1 = curve.G1
G2 = curve.G2
Z1 = curve.Z1
Z2 = curve.Z2



def setup(r1cs):
    alpha = secrets.randbelow(P)
    beta = secrets.randbelow(P)

    alpha_G1 = curve.multiply(G1, alpha)
    beta_G1 = curve.multiply(G1, beta)
    beta_G2 = curve.multiply(G2, beta)


    gamma = secrets.randbelow(P)
    delta = secrets.randbelow(P)

    gamma_G2 = curve.multiply(G2, gamma)
    delta_G1 = curve.multiply(G1, delta)
    delta_G2 = curve.multiply(G2, delta)


    tau = secrets.randbelow(P)

    powers_of_tau_G1 = [curve.multiply(G1, pow(tau, i, P)) for i in range(constraints_len)]
    powers_of_tau_G2 = [curve.multiply(G2, pow(tau, i, P)) for i in range(constraints_len)]


    t = from_roots([i for i in range(constraints_len)])
    t_at_tau_G1_by_delta = curve.multiply(curve.multiply(G1, evaluate(t, tau) % P), pow(delta, -1, P))
    ht_srs_G1 = [curve.multiply(t_at_tau_G1_by_delta, pow(tau, i, P)) for i in range(constraints_len-1)]



    Psi_public_G1 = [curve.multiply(G1, ((alpha * evaluate(r1cs[1][i], tau) + beta * evaluate(r1cs[0][i], tau) + evaluate(r1cs[2][i], tau)) * pow(gamma, -1, P)) % P) for i in range(mathscr_l)]
    Psi_private_G1 = [curve.multiply(G1, ((alpha * evaluate(r1cs[1][i], tau) + beta * evaluate(r1cs[0][i], tau) + evaluate(r1cs[2][i], tau)) * pow(delta, -1, P)) % P) for i in range(mathscr_l, len(r1cs[0]))]



    pk = {"alpha_G1": alpha_G1, "beta_G1": beta_G1, "beta_G2": beta_G2, "delta_G1": delta_G1,
          "delta_G2": delta_G2, "powers_of_tau_G1": powers_of_tau_G1, "powers_of_tau_G2": powers_of_tau_G2, "Psi_private_G1": Psi_private_G1,
          "ht_srs_G1": ht_srs_G1}
    vk = {"alpha_G1": alpha_G1, "beta_G2": beta_G2, "gamma_G2": gamma_G2, "delta_G2": delta_G2, "Psi_public_G1": Psi_public_G1}
    return pk, vk

pk, vk = setup([L_pols, R_pols, O_pols])
proof, public = prove(pk, a)
print(verify(vk, proof, public))
