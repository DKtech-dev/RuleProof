# P-B-7 (for CH-B-7). Targets: manuscript abstract and §8 (E1, E10, E1-ii bullets); EXPERIMENT_REGISTRY.md E1, E1-ii; LIMITATIONS_REGISTER.md (new row); REJECTION_RISK_REGISTER.md R33

Add to §8 after the E1-ii sentence:

> Of the 237 units certified under scope (ii), 232 come from 55 rules that have no
> `CommandLine` atom (they constrain the image, parent image, original file name or hashes). For
> such a rule the command-line language of every assignment is Σ*, so robustness against any
> command-line rewriting holds trivially, and the certificate checks a one-state automaton. The
> non-trivial certified cases are 5 units from 3 rules. EVADABLE, UNDETERMINED, TIMEOUT and ERROR
> verdicts all come from rules with a `CommandLine` atom.

Limitations row (suggested L29): "Most ROBUST verdicts (232 of 257 trimmed; 232 of 237 certified
under scope (ii)) are for rules that do not read the command line, and are trivially robust.
Certified robustness of rules that do constrain the command line rests on 5 units (3 rules)."

In counts tables, split ROBUST into "rule has a CommandLine atom" / "no CommandLine atom".
Source: coordination/agents/B/stats/SELECTION_BIAS_R33.md and r33_tables_output.md.
