"""B92 Quantum Key Distribution (Bennett, 1992) — one-round demonstration.

Mirrors the live bb84-qkd template: a fixed, documented bit/basis pattern
inlined as QASM (the platform sandbox forbids imports and has no random
module, so — like bb84 — the demo uses a fixed "random-looking" pattern
and the quantum measurement itself supplies the randomness).

B92 uses only TWO non-orthogonal states instead of BB84's four:

    Alice bit 0  ->  |0>   (Z basis state)
    Alice bit 1  ->  |+>   (X basis state)

Bob measures each qubit in a randomly chosen basis (here: fixed pattern):

    Bob measures Z:  outcome 1 is IMPOSSIBLE for |0>  -> Alice sent |+> -> bit 1
    Bob measures X:  outcome |-> is IMPOSSIBLE for |+> -> Alice sent |0> -> bit 0
    Any outcome 0 is inconclusive (both states can produce it) -> discarded.

Only "conclusive" outcomes become key bits. Ideally each transmission is
conclusive with probability 1/4 (vs 1/2 sifted in BB84) — simpler protocol,
lower key rate.

Fixed demo pattern (8 transmissions, one qubit each):

    position i     : 0  1  2  3  4  5  6  7
    Alice bit A[i] : 0  1  1  0  1  0  0  1
    Bob basis B[i] : Z  Z  X  X  Z  Z  X  X

    i=1,3,4,6 : Bob's basis is the "wrong" one for Alice's state
                -> 50% chance of a conclusive outcome each   (key positions)
    i=0,2,5,7 : Bob's basis matches Alice's state
                -> outcome deterministically 0, never conclusive

    Expected conclusive fraction = 4 * 0.5 / 8 = 0.25  (the ideal B92 rate).
"""

# Alice's bits and Bob's measurement bases for the fixed demo round.
_ALICE_BITS = [0, 1, 1, 0, 1, 0, 0, 1]
_BOB_BASES = ["Z", "Z", "X", "X", "Z", "Z", "X", "X"]

_QASM = (
    'OPENQASM 2.0;\n'
    'include "qelib1.inc";\n'
    '// B92 QKD: one-round demonstration, 8 transmissions\n'
    '// Alice bits  = 0,1,1,0,1,0,0,1  (0 -> |0>, 1 -> |+>)\n'
    '// Bob bases   = Z,Z,X,X,Z,Z,X,X\n'
    'qreg q[8];\n'
    'creg c[8];\n'
    "// Alice's encoding: h where bit=1 (prepare |+>)\n"
    'h q[1];\n'
    'h q[2];\n'
    'h q[4];\n'
    'h q[7];\n'
    "// Bob's measurements: h before measure where basis=X\n"
    'h q[2];\n'
    'h q[3];\n'
    'h q[6];\n'
    'h q[7];\n'
    'measure q[0] -> c[0];\n'
    'measure q[1] -> c[1];\n'
    'measure q[2] -> c[2];\n'
    'measure q[3] -> c[3];\n'
    'measure q[4] -> c[4];\n'
    'measure q[5] -> c[5];\n'
    'measure q[6] -> c[6];\n'
    'measure q[7] -> c[7];\n'
)

_N = 8


class AlgorithmTemplate:

    def build(self, input_data, ctx):
        return {
            "type": "circuit",
            "qasm_code": _QASM,
        }

    def interpret(self, raw_result, input_data):
        counts = raw_result.get("counts", {}) or {}
        total_shots = sum(counts.values()) or 1

        transmissions = 0
        conclusive = 0
        errors = 0
        malformed = 0
        # Per-position conclusive tally (for display).
        conclusive_by_position = [0 for _ in range(_N)]

        for bitstring, count in counts.items():
            key = str(bitstring).replace(" ", "")
            if len(key) < _N:
                key = ("0" * (_N - len(key))) + key
            ok = True
            for ch in key:
                if ch not in ("0", "1"):
                    ok = False
            if not ok or len(key) != _N:
                malformed += count
                continue
            transmissions += _N * count
            for i in range(_N):
                # Aer bit order: clbit i is the (len-1-i)-th character.
                bit = key[_N - 1 - i]
                if bit != "1":
                    continue  # outcome 0 is always inconclusive in B92
                conclusive += count
                conclusive_by_position[i] += count
                if _BOB_BASES[i] == "Z":
                    # Z outcome 1 is impossible for |0> -> Alice sent bit 1.
                    inferred = 1
                else:
                    # X outcome |-> is impossible for |+> -> Alice sent bit 0.
                    inferred = 0
                if inferred != _ALICE_BITS[i]:
                    errors += count

        # No decodable data -> say so instead of reporting 0.0 metrics that
        # could read as "perfect" (0 QBER) or "no signal" (0 sifted rate).
        sifted_fraction = (conclusive / transmissions) if transmissions else None
        qber = (errors / conclusive) if conclusive else (0.0 if transmissions else None)

        result = {
            "counts": counts,
            "total_shots": total_shots,
            "alice_bits": list(_ALICE_BITS),
            "bob_bases": list(_BOB_BASES),
            "transmissions": transmissions,
            "conclusive_count": conclusive,
            "sifted_key_fraction": sifted_fraction,
            "expected_ideal_fraction": 0.25,
            "conclusive_errors": errors,
            "qber_conclusive": qber,
            "conclusive_by_position": conclusive_by_position,
            "malformed_shots": malformed,
        }
        if transmissions == 0:
            result["caveat"] = (
                "Counts contained no decodable 8-bit outcomes, so the sifted "
                "fraction and QBER could not be estimated from this result."
            )
        elif conclusive == 0:
            result["caveat"] = (
                "No conclusive outcomes were observed in this run, so "
                "qber_conclusive is reported as 0.0 by convention but no key "
                "bits were actually sifted."
            )
        result["note"] = (
                "B92 keeps only conclusive outcomes: a '1' when Bob measures Z "
                "reveals Alice's bit was 1 (|+>); a '1' when Bob measures X "
                "(i.e. |->) reveals bit 0 (|0>). Ideal conclusive fraction is "
                "25% of transmissions (vs 50% sifted in BB84). On a noiseless "
                "simulator qber_conclusive should be 0; noise or an "
                "eavesdropper raises it."
        )
        return result
