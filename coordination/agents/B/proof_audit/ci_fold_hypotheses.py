"""Exhaustive check (account B) that RuleProof's per-code-point fold (src/ruleproof/charset.py,
_unicode_folds: casefold if it yields one code point, else lower if one code point, else
identity) meets the hypotheses of NoLeast.v's case-insensitive section for the instance of
NoLeastLetters.v (x='a', y='b', caret='^', z='0'): fold fixes a, b, ^, 0, and only '^' folds
to '^'. Re-implemented here from the definition; Unicode tables are those of the running
Python (recorded in the output). Over all 0x110000 code points this is an exhaustive check of a
finite fact."""
import json, sys, unicodedata
def fold(c):
    f = c.casefold()
    if len(f) != 1:
        f = c.lower()
    return f if len(f) == 1 else c
pre = [hex(p) for p in range(0x110000) if fold(chr(p)) == "^"]
print(json.dumps({"python": sys.version.split()[0], "unicode": unicodedata.unidata_version,
                  "fixed": {c: fold(c) == c for c in "ab^0"},
                  "code_points_folding_to_caret": pre,
                  "hypotheses_hold": all(fold(c) == c for c in "ab^0") and pre == ["0x5e"]}, indent=1))
