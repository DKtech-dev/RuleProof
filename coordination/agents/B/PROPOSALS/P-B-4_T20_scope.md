# P-B-4 (for N-B-1). Target: docs/infinity/FORMAL_CONTRACT.md §3.4 "Completeness of the certificate formats (paper)"

Append after "So for these chains, every true robustness or least-repair statement has a
certificate.":

> This is a statement over the class alphabet. A PCC 2 (`*_c`) certificate exists for a true
> claim only when the character-level stages satisfy Proposition A's conditions (`kind_wf`,
> `cstage_wf`). Completeness says nothing about size: certificates can be exponentially large
> (and must be superpolynomial in the worst case unless NP = PSPACE), and the driver rejects
> numbers of 2⁴⁰ or more.
