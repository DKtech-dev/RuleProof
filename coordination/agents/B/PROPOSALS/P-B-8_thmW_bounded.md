# P-B-8 (for W4 of AI expert review 1; source `proof_audit/THEOREM_W_BOUNDED.md`)

Targets: the manuscript abstract (paragraph 3), §1 C2 (Theorem W bullet), §5.3 (new subsection
5.3.4) and §5.3.3, plus LIMITATIONS_REGISTER L15.

Status of the content: proofs by account B (an AI session).
- The quadratic **lower bound** is mechanised, for case-sensitive and case-insensitive matching, in `proof_audit/BoundedW.v`, which is axiom-free and stated over `NoLeast.v`'s definitions.
- The upper bound U_N (agreement and exact size) is mechanised too: `W_N` in the same file.
- W(b′) is a paper proof, checked on small instances only (`proof_audit/thmW_bounded_check.py`).

The text below marks which is which. If the paper proofs are mechanised later, drop their qualifiers.

## 1. Abstract, paragraph 3

Replace with:

> We prove a negative result, machine-checked: in the positive wildcard fragment of Sigma, even
> a one-modifier attacker can force a rule to have **no least and no minimal** robust repair,
> under Sigma's default case-insensitive matching. On a length-bounded domain a least wildcard
> repair exists, but it needs a number of pattern characters quadratic in the length bound
> (machine-checked; the lower bound also under case-insensitive matching).

Optional, only if W(b′) is accepted: "The unbounded result also holds when command-line atoms
may be negated (paper proof)."

## 2. §1 C2 Theorem W bullet

Add, after "case-insensitive matching, mechanised in Coq.":

> Relative to a length bound N the picture changes: a least W⁺ repair exists, and its minimal
> size is N²/8 + O(N) (§5.3.4; the lower bound is mechanised, for case-sensitive and case-insensitive
> matching).

## 3. New §5.3.4 "Bounded length and negated atoms (paper proofs)"

> Windows bounds the command line to N = 32,766 characters. Relative to Σ^{≤N}, the paper's own
> separating repair M_{N+1} agrees with ρ(L), since its last pattern needs length N + 3. A least
> W⁺ repair relative to N therefore exists. What survives is a size result.
>
> **Theorem W_N (Coq, `BoundedW.v`, no axioms; the lower bound also holds under case-insensitive matching).** Let K′ = ⌊(N−3)/2⌋. Every φ ∈ W⁺ with L(φ) ∩ Σ^{≤N} = ρ(L) ∩ Σ^{≤N} has
> size(φ) ≥ Σ_{k≤K′}(k+2). The formula
> ⋃_{k<⌊N/2⌋} "*x^ᵏy*" ∪ ("*x^⌊N/2⌋*" ∩ "*^⌊N/2⌋y*")
> attains N²/8 + O(N). For N = 32,766 the minimal size lies between 134,209,535 and
> 134,291,457 pattern characters.
>
> *Proof idea.* If w = x^ᵏy satisfies φ and no pattern of φ has a star-free segment of length
> k + 2, then every pattern leaves a gap of w under a star. Inserting ^{k−t}z^t at that gap
> yields the same word x^ᵏz^ᵏy for every pattern, so φ accepts a non-member of length 2k + 3.
> Different k need segments of different lengths.
>
> **Negated atoms (W(b′)).** Let BW be the Boolean closure of the wildcard languages. ρ(L) is not
> in BW, so parts (c) and (d) of Theorem W hold for BW too.
>
> *Proof idea.* Spread the words (xzy)ⁿxy and (xzy)ⁿ with caret runs of length n + 1. The two
> results have the same scattered subwords of length ≤ n. Therefore no pattern of size ≤ n
> separates them, yet only the first is in ρ(L).
>
> Relative to N, this argument gives only an Ω(√N) size bound for BW. Whether negation can
> shrink a bounded least repair below quadratic size is open.

## 4. §5.3.3

Replace the sentence "so a search for the best wildcard-only repair has no end point" with:

> so, on unbounded command lines, a search for the best wildcard-only repair has no end point.
> On command lines of bounded length it has one, but at quadratic size (§5.3.4).

## 5. L15 (limitations register)

Append:

> Theorem W is about unbounded words. Relative to the Windows length bound, a least W⁺ repair
> exists, of size about N²/8 (paper proof, §5.3.4). The extension to negated command-line atoms
> is a paper proof, not mechanised.
