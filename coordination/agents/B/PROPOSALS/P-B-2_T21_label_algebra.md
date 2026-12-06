# P-B-2 (for CH-B-2). Target: manuscript §5.4 Theorem 2; FORMAL_CONTRACT §4 "Robustness" bullet; THEOREM_LEDGER T21

Proposed statement:

> **Theorem 2 (membership, T21).** Deciding τ(L ∩ D) ⊆ L, for L and D given by NFAs or regular
> expressions and τ a composition of SFTs whose label predicates can be evaluated (membership of
> a character, emptiness of a Boolean combination) in polynomial space — for example finite
> unions of code-point intervals, as in RuleProof — is in PSPACE. Some restriction of this kind
> is necessary: for a merely decidable label algebra the problem can be outside PSPACE.

Proof sketch addition: "We search the product nondeterministically (Savitch). A configuration
is a state of the automaton for L ∩ D, for each transducer a state and a position in the
output string of its current transition, and a subset of the states of L's automaton; it has
polynomial size."

Optional, for rules: "For a Sigma rule, robustness holds iff the condition holds for every
realisable assignment v (T1); the assignments can be enumerated in polynomial space and
complements of atom languages handled on the fly, so robustness of rules is also in PSPACE."
