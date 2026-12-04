"""Independent replay of ArgFuscator generation traces (research extension).

An evasion witness reported against an ArgFuscator model comes with a *generation trace*: for
every token of the original command, the sequence of modifier applications that turns the token
into its part of the witness. This program accepts the witness only if

1. its own tokenisation and typing of the command (re-implemented here from ArgFuscator's
   ``Modifier.CommandTokenise``, sharing no code with RuleProof) yields the trace's tokens and
   types, and the tokenisation is faithful: printing the unmodified tokens gives back the command
   (up to runs of separators), so the generator did not re-spell it;
2. each trace step is a modifier the model enables, for a token type the modifier applies to,
   applied in the generator's order (CharacterInsertion, OptionCharSubstitution, QuoteInsertion,
   RandomCase among the modelled ones), with nothing skipped out of order;
3. each step's output is one the modifier's ``GenerateOutput`` can produce from its input --
   decided by a direct recursive reading of that code, not by an automaton;
4. the outputs, joined the way the GUI joins tokens, spell the witness exactly.

It needs only the trace file (``{"command", "witness", "model": {"modifiers", "arguments"},
"trace"}``) and the ECMAScript case table shipped with RuleProof as data
(``src/ruleproof/data/js_case_tables.json``, generated from Node by
``scripts/gen_js_case_tables.js``).

Usage: python replay.py trace.json [more.json ...]   -> prints CONFIRMED / REFUTED per file
"""
from __future__ import annotations

import json
import os
import re
import sys

SEP, VALUE, OPTION, QUOTES = " ", "=:", "/-", "\"'"
ORDER = ["CharacterInsertion", "FilePathTransformer", "OptionCharSubstitution", "QuoteInsertion",
         "RandomCase", "Regex", "ReorderArgs", "Sed", "Shorthands", "UrlTransformer"]
TRIM = set("\t\n\v\f\r       　﻿") | {
    chr(c) for c in range(0x2000, 0x200B)}

_HERE = os.path.dirname(os.path.abspath(__file__))
_TABLE = os.path.join(_HERE, "..", "..", "src", "ruleproof", "data", "js_case_tables.json")
with open(_TABLE, encoding="utf-8") as _fh:
    _raw = json.load(_fh)
LOWER = {chr(int(k)): v for k, v in _raw["lower"].items()}
UPPER = {chr(int(k)): v for k, v in _raw["upper"].items()}


def js_lower(c):
    return LOWER.get(c, c)


def js_upper(c):
    return UPPER.get(c, c)


# ----------------------------------------------------------------------------- tokenisation
def known(args, text):
    for aliases, vc, _ in args:
        if text in aliases:
            return vc
    return None


def tokenise(command, args):
    i, j = 0, len(command)
    while i < j and command[i] in TRIM:
        i += 1
    while j > i and command[j - 1] in TRIM:
        j -= 1
    cmd = command[i:j]
    toks, cur, quote, seen = [], "", None, False
    for k, ch in enumerate(cmd):
        if cur == "":
            seen = False
        after = cmd[k + 1] if k + 1 < len(cmd) else None
        splits = quote is None and (ch == SEP or (not seen and ch in VALUE and after not in ("\\", "/")))
        if splits:
            if ch != SEP:
                cur += ch
            if cur:
                toks.append(cur)
            cur = ""
        else:
            if quote is not None and ch == quote:
                quote = None
            elif quote is None and ch in QUOTES:
                quote = ch
            cur += ch
            vc = known(args, cur)
            if len(cur) == 2 and cur[0] == "-" and vc is not None:
                toks.append(cur)
                cur = ""
                if vc == 0 and k + 1 < len(cmd) and cmd[k + 1] != SEP:
                    cur = toks[-1][0]
        seen = seen or ch in VALUE
    if cur:
        toks.append(cur)
    return toks


_LT = "\n\r  "


def typed(toks):
    types = ["command"] + ["argument"] * (len(toks) - 1)
    for i in range(1, len(toks)):
        prev, x = toks[i - 1], toks[i]
        t = re.sub(r"(['\"])([^" + _LT + r"]*?)\1", r"\2", x)
        if prev[-1] in VALUE or not (t[:1] in OPTION and t != ""):
            types[i] = "value"
            if (re.search(r"wmic(\.exe)?", toks[0], re.I | re.A)
                    and "disabled" not in types[1:i + 1]
                    and not (types[i - 1] == "argument" and prev[-1] in VALUE)):
                types[i] = "disabled"
        if (re.fullmatch(r"(?:\\\\[^\\]+|[a-zA-Z]:|\.[\\/])((?:\\[^\\]+)+\\)?([^<>:]*)", t, re.S)
                or re.fullmatch(r"[^<>:]+\.[a-zA-Z0-9]{2,4}", t, re.S)):
            types[i] = "path"
        if (re.fullmatch(r"/[a-zA-Z0-9\-_ .]+/[a-zA-Z0-9\-_/ .]+", t) or t.startswith("~/")
                or t == "/tmp"):
            types[i] = "path"
        if t == "-":
            types[i] = "path"
        if re.match(r"(HKLM|HKCC|HKCR|HKCU|HKU|HKEY_(LOCAL_MACHINE|CURRENT_CONFIG|CLASSES_ROOT|"
                    r"CURRENT_USER|USERS))", t, re.I | re.A):
            types[i] = "disabled"
        if (t.startswith("http:") or t.startswith("https:")
                or re.search(r"[12]?[0-9]?[0-9]\.[12]?[0-9]?[0-9]\.[12]?[0-9]?[0-9]\.[12]?[0-9]?[0-9]", t)):
            types[i] = "url"
    return types


# ----------------------------------------------------------------------------- modifier steps
def prob(p):
    try:
        return float(p.get("Probability"))
    except (TypeError, ValueError):
        return 0.0


def can_insert(before, after, params):
    """CharacterInsertion.GenerateOutput (included token): can it turn before into after?"""
    chars = set("".join(params["Characters"]))
    off = params.get("Offset") or 0
    off = int(float(off)) if off != "" else 0
    forced = prob(params) >= 1
    lead_vc = before[:1] in OPTION and before != "" and before[-1:] in VALUE
    last = len(before) - 1 if lead_vc else len(before)
    if lead_vc and last < off:                      # generator artefact: out of the domain
        return False
    if after[:off] != before[:off] or (last < len(before) and after[-1:] != before[-1:]):
        return False
    body = before[off:last]
    out = after[off:len(after) - (len(before) - last)]

    # forward simulation: positions j in `out` reachable after reading body[:i]
    reach = {0}
    for ch in body:
        nxt = set()
        for j in reach:
            if j < len(out) and out[j] == ch:
                k, n = j + 1, 0
                while True:
                    if n >= 1 or not forced:
                        nxt.add(k)
                    if k < len(out) and out[k] in chars:
                        k, n = k + 1, n + 1
                    else:
                        break
        reach = nxt
        if not reach:
            return False
    return len(out) in reach


def _q(ch):
    return ch.isascii() and (ch.isalnum() or ch in "-/")


def can_quote_part(before, after):
    """QuoteInsertion.AddQuotes on one space-free part: a '"' may follow any character of
    [a-zA-Z0-9-/] whose successor is in that class or is the end; if an odd number were added,
    the last '"' of the result (added or original) is deleted.

    go(i, j, odd, deleted): before[i:] still to read, after[j:] still to match, ``odd`` the
    parity of quotes added so far, ``deleted`` whether the deleted quote has been placed (after
    it no '"' of any origin may occur)."""
    reach = {(0, False, False)}                     # (j, odd, deleted)
    n = len(before)
    for i, ch in enumerate(before):
        nxt_ch = before[i + 1] if i + 1 < n else ""
        emitted = set()                              # states after handling before[i] itself
        for j, odd, deleted in reach:
            if ch == '"':
                if deleted:
                    continue
                if j < len(after) and after[j] == '"':
                    emitted.add((j + 1, odd, False))
                emitted.add((j, odd, True))          # this quote is the one the fix deletes
            elif j < len(after) and after[j] == ch:
                emitted.add((j + 1, odd, deleted))
        eligible = ch != '"' and _q(ch) and (nxt_ch == "" or _q(nxt_ch))
        reach = set(emitted)
        if eligible:
            for j, odd, deleted in emitted:
                if deleted:
                    continue
                if j < len(after) and after[j] == '"':
                    reach.add((j + 1, not odd, False))
                reach.add((j, not odd, True))        # added, then deleted by the fix
        if not reach:
            return False
    return any(j == len(after) and odd == deleted for j, odd, deleted in reach)


def can_quote(before, after):
    bp, ap = before.split(SEP), after.split(SEP)
    return len(bp) == len(ap) and all(can_quote_part(b, a) for b, a in zip(bp, ap))


def can_option(before, after, params):
    O = "".join(params["OutputOptionChars"])
    if after == before:
        return True
    ok = before != "" and before[0] in O and (len(before) == 1 or before[1] not in O)
    return ok and after != "" and after[0] in O and after[1:] == before[1:]


def can_case(before, after):
    reach = {0}
    for c in before:
        f = js_upper(c) if js_lower(c) == c else js_lower(c)
        nxt = set()
        for j in reach:
            if after.startswith(c, j):
                nxt.add(j + len(c))
            if after.startswith(f, j):
                nxt.add(j + len(f))
        reach = nxt
        if not reach:
            return False
    return len(after) in reach


def step_ok(name, params, before, after):
    if name == "CharacterInsertion":
        return can_insert(before, after, params)
    if name == "QuoteInsertion":
        return prob(params) < 1 and can_quote(before, after)
    if name == "OptionCharSubstitution":
        return can_option(before, after, params)
    if name == "RandomCase":
        return prob(params) < 1 and can_case(before, after)
    return False


def spell(toks, pieces):
    """How the GUI prints token outputs: a separator after each token except the last and those
    whose original text ends with a value character."""
    out = ""
    for i, (tok, piece) in enumerate(zip(toks, pieces)):
        out += piece
        if i < len(toks) - 1 and tok[-1] not in VALUE:
            out += SEP
    return out


def collapsed(command):
    """Trimmed command, runs of separators outside quotes collapsed to one."""
    i, j = 0, len(command)
    while i < j and command[i] in TRIM:
        i += 1
    while j > i and command[j - 1] in TRIM:
        j -= 1
    out, quote, last_sep = [], None, False
    for ch in command[i:j]:
        if quote is None and ch == SEP:
            if not last_sep:
                out.append(ch)
            last_sep = True
            continue
        last_sep = False
        if quote is not None and ch == quote:
            quote = None
        elif quote is None and ch in QUOTES:
            quote = ch
        out.append(ch)
    return "".join(out)


# ----------------------------------------------------------------------------- the check
def check(doc):
    cmd, wit = doc["command"], doc["witness"]
    trace = doc["trace"]
    if trace.get("identity"):
        return wit == cmd, "identity"
    mods = dict((n, p) for n, p in doc["model"]["modifiers"])
    args = [(tuple(a[0]), a[1], a[2]) for a in doc["model"].get("arguments", [])]
    toks = tokenise(cmd, args)
    if not toks or spell(toks, toks) != collapsed(cmd):
        return False, "the generator re-spells this command: outside the validated domain"
    types = typed(toks)
    tt = trace["tokens"]
    if [t["content"] for t in tt] != toks or [t["type"] for t in tt] != types:
        return False, "tokenisation or typing differs"
    if any(0xD800 <= ord(c) <= 0xDFFF or ord(c) > 0xFFFF for c in cmd):
        return False, "outside the BMP domain"
    expected_steps = [n for n in ORDER if n in mods and n in
                      ("CharacterInsertion", "OptionCharSubstitution", "QuoteInsertion", "RandomCase")
                      and prob(mods[n]) > 0]
    pieces = []
    for t, typ in zip(tt, types):
        applicable = [n for n in expected_steps if typ in mods[n].get("AppliesTo", [])]
        if [s[0] for s in t["steps"]] != applicable:
            return False, f"token {t['content']!r}: steps {[s[0] for s in t['steps']]} != {applicable}"
        cur = t["content"]
        for name, before, after in t["steps"]:
            if before != cur or not step_ok(name, mods[name], before, after):
                return False, f"token {t['content']!r}: {name} cannot produce {after!r} from {before!r}"
            cur = after
        if cur != t["output"]:
            return False, "trace output mismatch"
        pieces.append(cur)
    # CharacterInsertion artefact domain check on every token, whatever its type
    if "CharacterInsertion" in expected_steps:
        off = mods["CharacterInsertion"].get("Offset") or 0
        off = int(float(off)) if off != "" else 0
        for tok in toks:
            if tok[:1] in OPTION and tok[-1:] in VALUE and len(tok) <= off:
                return False, "generator artefact token: outside the domain"
    joined = spell(toks, pieces)
    return joined == wit, ("assembled" if joined == wit else "assembled output differs")


def main(argv):
    rc = 0
    for path in argv[1:]:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        docs = doc if isinstance(doc, list) else [doc]
        for d in docs:
            ok, why = check(d)
            print(("CONFIRMED" if ok else "REFUTED"), path, why)
            rc |= 0 if ok else 1
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
