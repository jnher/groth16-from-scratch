# Groth16 from scratch

A Groth16 prover and verifier in Python. I wrote the polynomials, the trusted setup, the prover and the verifier. The curve and the pairing come from `py_ecc`.

The code proves that I know a $y$ that solves $x^3y + y^2 = 33$ for a public $x$, without showing $y$.

## The R1CS
The witness is $a = [1, x, y, v_{1}, v_{2}]$ and $a[0]$ and $a[1]$ are public.

$$(x) \cdot (x) = (v_{1})$$
$$(v_{1}) \cdot (x) = (v_{2})$$
$$(v_{2} + y) \cdot (y) = (33)$$

This can also be represented as:
$$(a[1]) \cdot (a[1]) = (a[3])$$
$$(a[3]) \cdot (a[1]) = (a[4])$$
$$(a[4] + a[2]) \cdot (a[2]) = 33 \cdot (a[0])$$

## To run it

```bash
pip install py_ecc
python main.py
```

When running this code, it should print back `True`. Tested only on Linux (WSL).

## How I broke my own verifier

Groth16 is tricky to implement because some flaws go unnoticed, just like any other protocol. Such as is the case with my first version, where even though it accepted every honest proof, and it looked finished, it also accepted proofs of things that weren't true. This is known as a soundness bug. The thing about these bugs is that they fail silently until somebody notices and begins to exploit them.

This can all be traced back to the first five lines of the `verify` function in `g16_verifier.py`, or rather the initial lack of them.

## The verifier's check
```python
    if len(public) != len(vk["Psi_public_G1"]) or public[0] != 1:
        return False
    for i in public:
        if i < 0 or i >= P:
            return False
```
Without this check, several things can go wrong for the verifier.

### 1. The constant
The first constant of every witness must be 1. Without this check, a prover could get a proof for any `x`, including ones where no `y` should exist.
### 2. The number of inputs
The length of the public portion of the witness must be equal to the length of the `Psi` values. Otherwise, an empty list passes with the all-zero witness, which would be a proof of nothing.
### 3. The range
Every value in the public portion of the witness must be within bounds set by the order of the curve. Otherwise, you're risking that a single proof passes for two, with `x` and `x + P`.
## NOT UP TO STANDARDS DO NOT USE
My code lacks many things, including a proper trusted setup. I made it with the objective of learning how to implement the protocol, and as such, it isn't a version that follows every standard set by the industry. There's also the fact that the curve used (BN254, called `bn_128` in `py_ecc`) was considered to be insecure by the Ethereum Foundation on December, 2026, and as such, a real version of the protocol would have to move to a better curve. Whoever runs the setup could forge proofs, and nobody has audited my code.