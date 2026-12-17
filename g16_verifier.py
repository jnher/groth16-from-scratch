from py_ecc.bn128 import pairing, bn128_curve as curve, curve_order as P

G1 = curve.G1
G2 = curve.G2
Z1 = curve.Z1
Z2 = curve.Z2

def verify(vk, proof, public):
    if len(public) != len(vk["Psi_public_G1"]) or public[0] != 1:
        return False
    for i in public:
        if i < 0 or i >= P:
            return False

    X_G1 = Z1
    for psi, i in zip(vk["Psi_public_G1"], public):
        X_G1 = curve.add(X_G1, curve.multiply(psi, i))

    return pairing(proof[1], proof[0]) == pairing(vk["beta_G2"], vk["alpha_G1"]) * pairing(vk["gamma_G2"], X_G1) * pairing(vk["delta_G2"], proof[2])
