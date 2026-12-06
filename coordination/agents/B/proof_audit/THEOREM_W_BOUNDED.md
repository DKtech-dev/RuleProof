# WS-B5: Theorem W relative to a length bound, and with negated atoms (W4 of AI review 1)

Account B, AI session; this is not independent human peer review.

**Status, updated 2026-12-06 17:19 UTC.** **Theorem W_N is mechanised** in `BoundedW.v` (Coq 8.18.0), both bounds and Proposition W_N(a):
- `W_N`: for every N, the formula U_{⌊N/2⌋} agrees with R on all words of length ≤ N and has size Σ_{j<⌊N/2⌋}(j+4) + 2(⌊N/2⌋+3). Every W⁺ formula that agrees with R on those words has size ≥ 2 + … + (K′+2) whenever 2K′ + 3 ≤ N.
- Ingredients: `U_agrees`, `size_U`, `bounded_lower_bound`, and the gap lemma `f_gap`.
- `bounded_lower_bound_ci` gives the lower bound under case-insensitive matching (`psemi`, `Rci`).

How it was built:
- Statements use `NoLeast.v`'s own `pb`, `psem`, `size`, `R`, `ors` and `pat_k`.
- `Print Assumptions` prints "Closed under the global context" for every theorem (`print_assumptions_BoundedW.txt`).
- Compiled as a single file with `coqc -R theories RuleProof` against an unmodified copy of `formal/theories` at FROZEN_START. `formal/build.sh` was not run, and the file is not part of `formal/`.

Still **paper proof sketches by B**:
- W(b′), negated atoms;
- the bounded BW remark;
- the upper bound under case-insensitive matching.

The finite checks in `thmW_bounded_check.py` (output `thmW_bounded_check_output.json`) predate the mechanisation and agree with it. No source on dot-depth theory was opened in this session, so no literature claim is made.

Notation as in manuscript §5.3 and `NoLeast.v`:
- Σ is finite and contains distinct x, y, ^, z.
- L = Σ*xyΣ*, and τ inserts carets.
- ρ(L) = Σ*x^*yΣ* (`rho_eq`).
- A pattern is a word over Σ ∪ {*, ?}.
- W⁺ is the closure of the pattern languages, ∅ and Σ* under finite ∪ and ∩.
- size(φ) is the total length of φ's patterns, with `*` and `?` counted (`NoLeast.v` `size`).
- A *segment* of a pattern p = s₀*s₁*⋯*s_k is one of the maximal star-free factors s_i.
- D_N = Σ^{≤N}. For Windows, N = 32,766 UTF-16 code units. That figure is from the review (CreateProcessW `lpCommandLine`); B did not re-verify it.

## 0. Repairs relative to D_N

Call S a *robust repair relative to N* if L ∩ D_N ⊆ S and S ∩ D_N is closed under every caret
insertion that stays in D_N. Insertion only lengthens words. If u ∈ ρ(L) ∩ D_N, deleting the
carets of one factor x^ᵏy gives a w ∈ L with |w| ≤ |u| ≤ N, and u is obtained from w by insertions
inside D_N. Hence ρ(L) ∩ D_N is the least repair relative to N, under both the closure and the
one-shot reading. A formula φ is a *least W⁺ repair relative to N* iff L(φ) ∩ D_N = ρ(L) ∩ D_N.

## 1. Existence relative to N (confirms review W4.1)

**Proposition W_N(a).** Each of the following formulas is a least W⁺ repair relative to N:
- M_{N+1} from the paper, since a match of its last pattern has length ≥ N + 3;
- U_N below.

So the "no end point" consequence in §5.3.3 does not hold on a length-bounded domain.

## 2. Size: the gap between the bounds is closed up to lower-order terms

**Theorem W_N(b) (size; lower bound mechanised, `BoundedW.bounded_lower_bound`).** Let K′ = ⌊(N−3)/2⌋ and K = ⌊N/2⌋. If φ ∈ W⁺ and
L(φ) ∩ D_N = ρ(L) ∩ D_N, then

    size(φ) ≥ LB(N) = Σ_{k=0}^{K′} (k+2) = (K′+1)(K′+4)/2,

and the formula

    U_N = ⋃_{k<K} L("*x^ᵏy*")  ∪  ( L("*x^K*") ∩ L("*^K y*") )

satisfies L(U_N) ∩ D_N = ρ(L) ∩ D_N with size(U_N) = UB(N) = Σ_{k<K}(k+4) + 2(K+3).

Both bounds are N²/8 + O(N). The least size of a W⁺ formula that agrees with ρ(L) on D_N is
therefore N²/8 + O(N). The review's linear lower bound (pb_free applied to x^{N−2}y) is valid but
not tight; the true order is quadratic.

| N | LB(N) | UB(N) | N²/8 |
|---|---:|---:|---:|
| 100 | 1,274 | 1,531 | 1,250 |
| 1,000 | 125,249 | 127,756 | 125,000 |
| 32,766 | 134,209,535 | 134,291,457 | 134,201,344.5 |

The lower bound also holds under Sigma's default case-insensitive matching. This is
`BoundedW.bounded_lower_bound_ci`, axiom-free. It is stated with `NoLeast.v`'s `psemi` and `Rci`,
and assumes only that the fold fixes x, y, ^ and z; `NoLeast.v`'s extra hypothesis `fc_only`
is not needed. The upper bound U_N is argued for case-sensitive matching only.
The exact minimum is not determined, only bracketed. On Windows-length command lines, a W⁺
formula that is a least repair has about 1.34 × 10⁸ pattern characters.

**Gap lemma.** Let w_k = x^ᵏy and w′_k = x^ᵏ z ^ᵏ y. For every φ ∈ W⁺: if w_k ∈ L(φ) and no
segment of any pattern of φ has length exactly k + 2, then w′_k ∈ L(φ).

*Proof.* By induction on φ.
- **∅, Σ\*.** Trivial.
- **Disjunction.** Apply the induction hypothesis to the disjunct that holds.
- **Conjunction.** Apply it to both conjuncts. The witness w′_k does not depend on the subformula, which is what makes conjunction go through.
- **A pattern p = s₀*⋯*s_k.**
  - *No star.* L(p) contains only words of length |p| = |w_k| = k + 2. Then p is itself a segment of length k + 2, which is excluded.
  - *At least one star.* Fix a match of p against w_k. The segments occupy disjoint intervals of the positions 0..k+1. Consider the k + 1 gaps g_t (0 ≤ t ≤ k) between positions t and t + 1.
    - If every g_t lay strictly inside one segment's interval, consecutive positions would share a segment, so one segment would cover all of 0..k+1 and have length k + 2. Excluded.
    - So some g_t lies inside a star's part of the match. Insert s_t = ^{k−t} z ^t at g_t. The star absorbs it: segments to the left stay where they are, and those to the right shift.
    - The result is x^t · ^{k−t} z ^t · ^{k−t} y = w′_k, so p matches w′_k. ∎

*Proof of the lower bound.* Fix k ≤ K′, so that 2k + 3 ≤ N.
- w_k ∈ ρ(L) and |w_k| = k + 2 ≤ N, so w_k ∈ L(φ).
- w′_k ∉ ρ(L): its only y is preceded by the run ^ᵏ and then z ≠ x. Also |w′_k| = 2k + 3 ≤ N, so w′_k ∉ L(φ).
- By the lemma, φ has a segment of length exactly k + 2.

Segments of different lengths are different occurrences. Every segment is part of a pattern, and size counts all pattern characters. So size(φ) ≥ Σ_{k ≤ K′}(k+2). ∎

*Proof of the upper bound.* Let I = L("*x^K*") ∩ L("*^K y*").
- **Soundness of I on D_N.** Take u ∈ I ∩ D_N. It has an x at position p followed by carets at p+1..p+K, and a y at position q preceded by carets at q−K..q−1. The two occurrences may differ.
  - If q < p, the word spans at least 2K + 2 > N positions.
  - If q > p and the two caret blocks neither touch nor overlap (q − K ≥ p + K + 2), it spans at least 2K + 3 > N positions.
  - Otherwise every position strictly between p and q is a caret, so u has the factor x^{q−p−1}y and u ∈ ρ(L).
- **The other patterns.** Each L("*x^ᵏy*") ⊆ ρ(L).
- **Completeness.** Every u ∈ ρ(L) ∩ D_N has a factor x^ᵏy with k ≤ N − 2. If k < K, a pattern of the union matches it; otherwise I does. ∎

K = ⌊N/2⌋ is the smallest K with 2K + 2 > N. For K − 1, the check script finds the counterexample (^^…y x^^…). Above N = 10 it is not checked.

**Checks** (`thmW_bounded_check_output.json`):
- U_N agrees with ρ(L) on every word of D_N over {x, y, ^, z}, for N = 2..10 (exhaustive).
- U_N with K − 1 in place of K fails, for each of these N.
- The gap lemma had 0 violations among 400,000 random W⁺ formulas (two settings, maximum segment length 4 and 7; the hypothesis held for 19,448 of them).

These checks test the statements on small instances. They are not proofs.

## 3. Boolean combinations with negated atoms (review W4.2)

Let BW be the closure of the pattern languages under ∪, ∩ and complement. BW is what one Sigma
field expresses without `|re` when command-line atoms may be negated (`selection and not
filter`).

**Theorem W(b′).** ρ(L) ∉ BW. Consequently, parts (c) and (d) of Theorem W hold with BW in place
of W⁺: no robust repair in BW is least, and none is minimal. This holds under both the closure
and the one-shot reading.

*Proof of (c) and (d) from (b′).* The proofs of manuscript §5.3.1 use only three facts:
- the separating repairs M_w lie in the class (M_w ∈ W⁺ ⊆ BW);
- the class is closed under finite ∩;
- ρ(L) is not in the class.

All three hold for BW. ∎

*Proof of (b′).*
- **Spreading.** For a word c = c₁⋯c_r over Γ = Σ∖{^} and m ≥ 1, let P_m(c) = ^m c₁ ^m c₂ ⋯ ^m c_r ^m.
- **Subword lemma.** Let m > n. Suppose c, d ∈ Γ⁺ have the same scattered subwords of length ≤ n. Then for every pattern p with |p| ≤ n: P_m(c) ∈ L(p) iff P_m(d) ∈ L(p).
  - *Proof.* Write p = s₀*⋯*s_k.
    - **k = 0.** L(p) contains only words of length ≤ n < |P_m(·)|, so neither word matches.
    - **k ≥ 1, structure of a match.** Every segment has length ≤ n < m. A segment's interval therefore contains at most one non-caret letter, because consecutive letters are m + 1 apart. Also s₀ and s_k lie inside the leading and trailing caret runs.
    - **Matching condition.** p matches P_m(c) iff all three hold:
      - s₀ and s_k are in {^, ?}*;
      - no segment has two literal letters of Γ;
      - the middle segments that contain one literal letter spell, in order, a scattered subword e of c.
    - **Direction ⇒.** Such segments hit distinct letter occurrences, in increasing order.
    - **Direction ⇐.** All segments together have length ≤ n < m, so caret-only segments and the overhangs of letter segments fit inside the runs without overlap.
    - **Conclusion.** |e| ≤ n, and the condition is the same for c and d. ∎
- **The witnesses.** For n ≥ 1, let α_n = (xzy)ⁿxy and β_n = (xzy)ⁿ. Both contain every word of length ≤ n over {x, y, z} as a scattered subword, and neither contains any other letter of Γ. So they have the same subwords of length ≤ n. Let u_n = P_{n+1}(α_n) and v_n = P_{n+1}(β_n).
  - u_n ∈ ρ(L), via the factor x^{n+1}y.
  - v_n ∉ ρ(L), because every y in it is preceded by ^{n+1} and then z.
- **Conclusion.** By the lemma, every pattern of size ≤ n gives the same truth value on u_n and v_n. So does every Boolean combination of such patterns. A BW formula has a largest pattern; take n at least that size. ∎

**Case-insensitive variant (remark, sketch).** Suppose ρ_ci = {w | f(w) ∈ ρ(L)} equalled
{w | f(w) ∈ B} for some B ∈ BW, where f fixes x, y, z and ^. Then u_n and v_n, which are fixed by
f, would separate B from ρ(L). So ρ_ci is not the f-preimage of any BW language. Parts (c) and
(d) for case-insensitive BW also need the least-repair statement under the hypotheses of
`NoLeast.v` §ci; B has not checked that transfer in detail.

**Checks.**
- For n = 1..6, all 55,987 patterns of size ≤ 6 over {x, y, ^, z, ?, *} were tested at n = 6, and correspondingly fewer at smaller n. In every case the number of patterns that distinguish u_n from v_n is 0.
- The pattern "*x^{n+1}y*", of size n + 4, does distinguish them.

**Bounded version for BW (gap open).** |u_n| = 3n² + 9n + 5. So when N ≥ 3n² + 9n + 5, every BW
formula that agrees with ρ(L) on D_N contains a pattern of size > n. This gives size = Ω(√N).
The best upper bound known to B is U_N ∈ W⁺ ⊆ BW, with size N²/8 + O(N). B does not know
whether negation can shrink a least repair relative to N below quadratic size. The question
is open here.

## 4. What this changes in the paper (proposal P-B-8)

1. **Bounded domain.** "No least / no minimal W⁺ repair" is a statement about unbounded words. Relative to the Windows length bound, a least W⁺ repair exists. What survives is the size result W_N(b): about N²/8 pattern characters, roughly 1.34 × 10⁸ for N = 32,766.
2. **Negated atoms.** The unbounded theorem extends from W⁺ to Boolean combinations with negated command-line atoms (W(b′)). So the phrase "the fragment Sigma offers without regular expressions" can be kept, provided W(b′) is accepted. Until it is mechanised or independently checked, write "positive wildcard fragment; the extension to negated atoms is a paper proof (§5.3.x)".
3. **Not shown.** That this matters on SigmaHQ. The bounded size result for BW has a gap of Ω(√N) against O(N²).

Mechanisation:
- **Done.** The gap lemma and LB(N) are in `BoundedW.v`, which is axiom-free, for both the case-sensitive and the case-insensitive semantics (`bounded_lower_bound`, `bounded_lower_bound_ci`). The Coq statement is:
  `forall f N K, (forall w, length w <= N -> (psem f w <-> R w)) -> 2K+3 <= N -> list_sum (seq 2 (S K)) <= size f`.
  `sum_seq_closed` gives the closed form 2·Σ = (K+1)(K+4).
- **Done.** U_N agreement (`U_agrees`), its exact size (`size_U`) and the combined theorem `W_N`.
- **Not done.** The subword lemma for W(b′). If the owner wants `BoundedW.v` in `formal/theories`, it compiles unchanged there; it needs only `Glob`, `CaseFold` and `NoLeast`.
