"""Exact semantics of ArgFuscator's validated command-line transformations, as regular closures.

Research extension (obfuscation-robustness); not part of the submitted system.

ArgFuscator (Beukema, https://argfuscator.net/, GPL-3.0) publishes per-executable models that
record which command-line transformations leave a tool's behaviour unchanged, validated by its
author against the real binaries, together with the generator that applies them. Its validation
therefore covers exactly the *support* of that generator: every string it can output for a
command under a tool's model. This module reconstructs that support, for the modifiers in the
regular fragment, as a regular language ``tau(c)`` -- the strings the generator can produce from
``c`` -- so that RuleProof can decide whether a rule misses any of them.

Nothing from ArgFuscator is copied or redistributed: this is an independent re-implementation of
the behaviour documented by its source (``src/Types/Modifier.ts`` tokeniser and typing,
``src/Modifiers/*.ts``, and the GUI's application order in ``src/Types/Json.ts``), read at the
pinned commit. Each construction below cites the behaviour it reproduces.

Faithfulness obligations, and how they are discharged (see tests/test_argfuscator.py):

* tokenisation and token typing -- compared with the token types each model declares for its own
  sample command;
* each modifier's closure -- compared in both directions with an exhaustive enumeration of a
  literal transliteration of the modifier's generator on small synthetic commands (every output
  the generator can produce is in the closure, and every closure string up to the bound is an
  output the generator can produce).

Modifiers outside the regular fragment handled here (Sed, Shorthands, Regex, FilePathTransformer,
UrlTransformer, ReorderArgs) are *not modelled*. Skipping a modifier is the same as that modifier
choosing to change nothing, an outcome its generator always allows, so ``tau(c)`` is a subset of
the generator's support: every evasion found is produced by the validated generator, and a
robustness verdict is stated relative to the modelled modifiers only.

Domain: commands of Basic-Multilingual-Plane characters with no surrogate code units (JavaScript
iterates UTF-16 code units; on that domain code units and code points coincide).
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Optional

from .charset import CharSet
from . import sfa
from .sfa import SFT, SNFA, ANY, cs_minus, cs_or

COMMON_OPTION_CHARS = "/-"           # Modifier.CommonOptionChars
VALUE_CHARS = "=:"                   # Modifier.ValueChars
QUOTE_CHARS = "\"'"                  # Modifier.QuoteChars
SEPARATION_CHAR = " "                # Modifier.SeparationChar
LINE_TERMINATORS = "\n\r  "   # characters JavaScript '.' does not match

MODELLED = ("CharacterInsertion", "QuoteInsertion", "OptionCharSubstitution", "RandomCase")
# Application order. ApplyObfuscation runs the checked options in document order; the options are
# generated from Modifier.Implementations, whose insertion order is the order the decorated classes
# are defined in the deployed bundle (``tsc --project src/ --outfile``): alphabetical by file.
CANONICAL_ORDER = ("CharacterInsertion", "FilePathTransformer", "OptionCharSubstitution",
                   "QuoteInsertion", "RandomCase", "Regex", "ReorderArgs", "Sed", "Shorthands",
                   "UrlTransformer")
# String.prototype.trim: WhiteSpace (incl. Zs and U+FEFF) and LineTerminator.
JS_TRIM = ("\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007"
           "\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff")
NOT_MODELLED = ("Sed", "Shorthands", "Regex", "FilePathTransformer", "UrlTransformer", "ReorderArgs")


class OutOfDomain(ValueError):
    """The command or model falls outside the domain on which the closure is exact."""


def _probability(params) -> float:
    try:
        return float(params.get("Probability", 0.1))     # ParseProbability: Number(Probability)
    except (TypeError, ValueError):
        return 0.0


def _offset(params) -> int:
    off = params.get("Offset", 0)                        # `Offset || 0`, coerced by slice()
    try:
        return max(0, int(float(off))) if off not in ("", None) else 0
    except (TypeError, ValueError):
        return 0


# -------------------------------------------------------------------------- argument list
@dataclass(frozen=True)
class Arg:
    aliases: tuple
    value_count: int
    redundant: bool = False


def arguments_roundtrip(arguments) -> list:
    """The accepted-arguments list as the GUI actually uses it.

    ApplyTemplate writes ``ArgumentsToTextarea(arguments)`` into a textarea and UpdateTokens reads
    it back with ``TextareaToJson``: each line ``aliases.join(',') + ' ' + ValueCount
    (+ ' r')`` must match ``^\\s*(\\S+)\\s+(\\d+)(\\s+r)?\\s*$`` or it is skipped (an absent
    ValueCount serialises as ``undefined`` and the line is dropped)."""
    out = []
    for a in arguments or []:
        vc = a.get("ValueCount")
        vc_text = "undefined" if vc is None else str(vc)
        line = ",".join(a.get("Arguments", [])) + " " + vc_text + (" r" if a.get("Redundant") else "")
        m = re.match(r"^\s*(\S+)\s+(\d+)(\s+r)?\s*$", line)
        if m:
            out.append(Arg(tuple(m.group(1).split(",")), int(m.group(2)), bool(m.group(3))))
    return out


def _arg_details(args, content: str) -> Optional[Arg]:
    for a in args:                   # Modifier.GetArgDetails: first entry listing the string
        if content in a.aliases:
            return a
    return None


# -------------------------------------------------------------------------- tokenisation
@dataclass
class Token:
    content: str
    type: str = "argument"           # Token constructor default
    has_value: bool = False


def tokenize(command: str, args=()) -> list:
    """Port of Modifier.CommandTokenise followed by its token-typing pass."""
    cmd = command.strip(JS_TRIM)     # GetInputCommand trims the input (JavaScript semantics)
    tokens, tc = [], []
    in_quote = None
    seen_vc = False
    n = len(cmd)
    for i in range(n):
        if not tc:
            seen_vc = False
        ch = cmd[i]
        nxt = cmd[i + 1] if i + 1 < n else None
        if in_quote is None and (ch == SEPARATION_CHAR or
                                 (not seen_vc and nxt not in ("\\", "/") and ch in VALUE_CHARS)):
            if ch != SEPARATION_CHAR:
                tc.append(ch)
            if tc:
                d = _arg_details(args, "".join(tc))
                tokens.append(Token("".join(tc), has_value=bool(d and d.value_count > 0)))
            tc = []
        else:
            if in_quote is not None and ch == in_quote:
                in_quote = None
            elif in_quote is None and ch in QUOTE_CHARS:
                in_quote = ch
            tc.append(ch)
            a = _arg_details(args, "".join(tc))
            if len(tc) == 2 and tc[0] == "-" and a is not None:
                tokens.append(Token("".join(tc), has_value=a.value_count > 0))
                tc = []
                if a.value_count == 0 and i + 1 < n and cmd[i + 1] != SEPARATION_CHAR:
                    tc.append(tokens[-1].content[0])
        seen_vc = seen_vc or ch in VALUE_CHARS
    if tc:
        d = _arg_details(args, "".join(tc))
        tokens.append(Token("".join(tc), has_value=bool(d and d.value_count > 0)))
    if not tokens:
        return tokens
    tokens[0].type = "command"
    _assign_types(tokens)
    return tokens


_NOT_LT = "[^" + LINE_TERMINATORS + "]"
_STRIP = re.compile(r"(['\"])(" + _NOT_LT + r"*?)\1")
_WINPATH1 = re.compile(r"\A(?:\\\\[^\\]+|[a-zA-Z]:|\.[\\/])((?:\\[^\\]+)+\\)?([^<>:]*)\Z")
_WINPATH2 = re.compile(r"\A[^<>:]+\.[a-zA-Z0-9]{2,4}\Z")
_LINPATH1 = re.compile(r"\A/[a-zA-Z0-9\-_ .]+/[a-zA-Z0-9\-_/ .]+\Z")
_LINPATH2 = re.compile(r"\A~/")
_REGISTRY = re.compile(r"\A(HKLM|HKCC|HKCR|HKCU|HKU|HKEY_(LOCAL_MACHINE|CURRENT_CONFIG|CLASSES_ROOT|"
                       r"CURRENT_USER|USERS))\\?", re.IGNORECASE | re.ASCII)
_IPV4ISH = re.compile(r"[12]?[0-9]?[0-9]\.[12]?[0-9]?[0-9]\.[12]?[0-9]?[0-9]\.[12]?[0-9]?[0-9]")
_WMIC = re.compile(r"wmic(\.exe)?", re.IGNORECASE | re.ASCII)


def _assign_types(tokens):
    """Port of the typing loop at the end of CommandTokenise (JS regex semantics: ``\\d`` is
    [0-9], ``.`` excludes line terminators, ``$`` is end of input, /i is ASCII-only)."""
    for i, x in enumerate(tokens[1:]):
        prev = tokens[i]
        t = _STRIP.sub(r"\2", x.content)
        if (prev.content[-1:] in VALUE_CHARS and prev.content) or not t.startswith(tuple(COMMON_OPTION_CHARS)):
            x.type = "value"
            if (_WMIC.search(tokens[0].content)
                    and not any(tok.type == "disabled" for tok in tokens[1:2 + i])
                    and not (prev.type == "argument" and prev.content[-1:] in VALUE_CHARS
                             and prev.content)):
                x.type = "disabled"
        if _WINPATH1.match(t) or _WINPATH2.match(t):
            x.type = "path"
        if _LINPATH1.match(t) or _LINPATH2.match(t) or t == "/tmp":
            x.type = "path"
        if t == "-":
            x.type = "path"
        if _REGISTRY.match(t):
            x.type = "disabled"
        if t.startswith("http:") or t.startswith("https:") or _IPV4ISH.search(t):
            x.type = "url"


def collapse_separators(command: str) -> str:
    """The trimmed command with every run of separators outside quotes replaced by one
    separator (quote state tracked exactly as the tokeniser does)."""
    cmd = command.strip(JS_TRIM)
    out = []
    quote = None
    prev_sep = False
    for ch in cmd:
        if quote is None and ch == SEPARATION_CHAR:
            if not prev_sep:
                out.append(ch)
            prev_sep = True
            continue
        prev_sep = False
        if quote is not None and ch == quote:
            quote = None
        elif quote is None and ch in QUOTE_CHARS:
            quote = ch
        out.append(ch)
    return "".join(out)


def faithful(command: str, tokens) -> bool:
    """True if the generator, changing nothing, spells the command as the command itself up to
    collapsing runs of separators. Tokenisation that re-spells a command -- splitting a known
    two-character option off a longer word (``-command`` -> ``-c ommand``), or dropping the
    separator after a token that ends with a value character (``/user: bob`` -> ``/user:bob``)
    -- yields outputs the generator produces but that are not execution-equivalent; such
    commands are outside the exact domain."""
    if not tokens:
        return False
    return assemble(tokens, [t.content for t in tokens]) == collapse_separators(command)


def assemble(tokens, contents) -> str:
    """UpdateUITokens: spans joined by a space, except after a token whose ORIGINAL content
    ends in a value character."""
    out = []
    for i, (tok, c) in enumerate(zip(tokens, contents)):
        out.append(c)
        if i < len(tokens) - 1 and tok.content[-1:] not in VALUE_CHARS:
            out.append(" ")
    return "".join(out)


# -------------------------------------------------------------------------- modifiers as SFTs
_LEAD = CharSet.of(COMMON_OPTION_CHARS)
_VC = CharSet.of(VALUE_CHARS)
_ACCEPT_Q = CharSet([(ord("a"), ord("z")), (ord("A"), ord("Z")), (ord("0"), ord("9")),
                     (ord("-"), ord("-")), (ord("/"), ord("/"))])   # /^[a-z0-9\-\/]$/i
_QUOTE = CharSet.of('"')
_SPACE = CharSet.of(" ")


def sft_character_insertion(chars: CharSet, offset: int, forced: bool = False) -> SFT:
    """CharacterInsertion.GenerateOutput on one token of an included type.

    The characters at indices ``Offset .. lastChar-1`` are *eligible*: after each, zero or more
    characters of ``chars`` may be added (the do/while loop; its continuation probability is
    always positive, so any count is possible). ``lastChar`` is the token length minus one when the
    token starts with an option character and ends with a value character, so the final character
    is then not eligible. With ``forced`` (Probability 1: ``Math.random() > 0`` holds with
    probability 1) at least one character is added after every eligible character.

    Tokens of length at most ``Offset`` that start with an option character and end with a value
    character trigger a generator artefact (the last character is emitted twice); see
    :func:`insertion_artefact`. This transducer leaves such tokens unchanged; callers exclude them.
    """
    T = SFT()
    init = T.new()
    T.start = {init}
    T.final.add(init)
    k = max(0, int(offset))
    P = {}            # P[(j, lead)]: the first j < = k characters copied, no insertion possible
    A, B = {}, {}     # A[(lead, vc)]: copied a char at index >= k (vc: it is a value char);
    for lead in (0, 1):                      # B[(lead, vc)]: added >= 1 character after it
        for vc in (0, 1):
            A[(lead, vc)] = T.new()
            B[(lead, vc)] = T.new()
            last_ineligible = bool(lead and vc)   # if this char is the last, it was not eligible
            if not forced or last_ineligible:
                T.final.add(A[(lead, vc)])
            if not last_ineligible:
                T.final.add(B[(lead, vc)])
        for j in range(1, k + 1):
            P[(j, lead)] = T.new()
            T.final.add(P[(j, lead)])

    def split(lead_fixed=None):
        out = []
        for lead in (0, 1):
            if lead_fixed is not None and lead != lead_fixed:
                continue
            base = ANY if lead_fixed is not None else (_LEAD if lead else cs_minus(ANY, _LEAD))
            for vc in (0, 1):
                g = sfa.cs_and(base, _VC) if vc else cs_minus(base, _VC)
                out.append((g, lead, vc))
        return out
    for g, lead, vc in split():                       # index 0
        T.add(init, g, ("copy",), A[(lead, vc)] if k == 0 else P[(1, lead)])
    for lead in (0, 1):
        for j in range(1, k + 1):
            for g, _, vc in split(lead):
                T.add(P[(j, lead)], g, ("copy",), P[(j + 1, lead)] if j < k else A[(lead, vc)])
        for vc in (0, 1):
            T.add(A[(lead, vc)], None, ("set", chars), B[(lead, vc)])
            T.add(B[(lead, vc)], None, ("set", chars), B[(lead, vc)])
            for g, _, vc2 in split(lead):
                T.add(B[(lead, vc)], g, ("copy",), A[(lead, vc2)])
                if not forced:
                    T.add(A[(lead, vc)], g, ("copy",), A[(lead, vc2)])
    return T


def insertion_artefact(content: str, offset: int) -> bool:
    """True if CharacterInsertion would corrupt this token: it starts with an option character,
    ends with a value character and is no longer than Offset, so ``slice(0, Offset)`` already
    holds the whole token and ``slice(lastChar)`` appends its last character a second time. This
    happens for every token, whatever its type, whenever the modifier is enabled."""
    k = max(0, int(offset))
    return (len(content) > 0 and content[0] in COMMON_OPTION_CHARS
            and content[-1] in VALUE_CHARS and len(content) <= k)


def sft_quote_insertion() -> SFT:
    """QuoteInsertion.AddQuotes on each space-separated part of the token: after a character in
    [a-z0-9-/] (case-insensitive) whose successor is in that class or is the end of the part, a
    '"' may be added. If an odd number were added, the LAST '"' of the part's result (inserted or
    original) is removed."""
    T = SFT()
    Q, X = {}, {}
    for p in (0, 1):
        for r in (0, 1):
            for need in (0, 1):
                Q[(p, r, need)] = T.new()
            X[(p, r)] = T.new()

    def ok(p, r):
        return (p == 0 and not r) or (p == 1 and r)
    for (p, r, need), s in Q.items():
        if ok(p, r):
            T.final.add(s)
    for (p, r), s in X.items():
        if ok(p, r):
            T.final.add(s)
    T.start = {Q[(0, 0, 0)]}
    other = cs_minus(ANY, cs_or(_ACCEPT_Q, _QUOTE, _SPACE))
    for (p, r, need), s in Q.items():
        if ok(p, r):                                     # end of part on a space
            T.add(s, _SPACE, ("copy",), Q[(0, 0, 0)])
        if not need and not r:                           # an original '"': keep or remove it
            T.add(s, _QUOTE, ("copy",), Q[(p, r, 0)])
            T.add(s, _QUOTE, ("str", ""), Q[(p, 1, 0)])
        T.add(s, _ACCEPT_Q, ("copy",), X[(p, r)])
        if not need:
            T.add(s, other, ("copy",), Q[(p, r, 0)])
    for (p, r), s in X.items():
        T.add(s, None, ("str", ""), Q[(p, r, 0)])        # no quote after this character
        if not r:
            T.add(s, None, ("str", '"'), Q[(1 - p, r, 1)])   # add a quote
            T.add(s, None, ("str", ""), Q[(1 - p, 1, 1)])    # add one that the parity fix removes
    return T


def sft_option_char_substitution(chars: str) -> SFT:
    """OptionCharSubstitution: if the first character is in OutputOptionChars and the second is
    not (or there is none), it may be replaced by another character of the set."""
    O = CharSet.of(chars)
    T = SFT()
    init, rest, chk = T.new(), T.new(), T.new()
    T.start = {init}
    T.final |= {init, rest, chk}
    T.add(init, cs_minus(ANY, O), ("copy",), rest)
    T.add(init, O, ("copy",), rest)
    T.add(init, O, ("set", O), chk)
    T.add(chk, cs_minus(ANY, O), ("copy",), rest)
    T.copy_loop(rest)
    return T


def sft_random_case() -> SFT:
    """RandomCase: each character independently kept or flipped (JS toLowerCase/toUpperCase)."""
    T = SFT()
    s = T.new()
    T.start = T.final = {s}
    T.add(s, ANY, ("copy",), s)
    T.add(s, ANY, ("flip",), s)
    return T


# -------------------------------------------------------------------------- models and closures
@dataclass
class ToolProfile:
    """One ArgFuscator profile (a model may hold several OS/version variants)."""
    tool: str
    index: int
    modifiers: list                     # [(name, params)] in the model's (= application) order
    args: list = field(default_factory=list)
    platform: str = ""

    @property
    def name(self) -> str:
        return f"argfuscator:{self.tool}#{self.index}"

    def ordered(self) -> list:
        """The enabled modifiers in the order the generator applies them."""
        return sorted(self.modifiers, key=lambda nm: CANONICAL_ORDER.index(nm[0])
                      if nm[0] in CANONICAL_ORDER else len(CANONICAL_ORDER))

    def modelled(self) -> list:
        return [n for n, _ in self.ordered() if n in MODELLED and _probability(_) > 0]

    def skipped(self) -> list:
        return [n for n, _ in self.ordered() if n not in MODELLED]

    def transducers(self):
        """[(name, applies_to, SFT)] for the modelled modifiers, in application order."""
        out = []
        for name, p in self.ordered():
            if name not in MODELLED or _probability(p) <= 0:
                continue
            applies = set(p.get("AppliesTo", []))
            forced = _probability(p) >= 1
            if name == "CharacterInsertion":
                cs = CharSet.of("".join(p.get("Characters", [])))   # split('') -> code units
                out.append((name, applies, sft_character_insertion(cs, _offset(p), forced)))
            elif name == "QuoteInsertion":
                if forced:
                    raise OutOfDomain("QuoteInsertion with Probability 1 is not modelled")
                out.append((name, applies, sft_quote_insertion()))
            elif name == "OptionCharSubstitution":
                # Probability 1 still allows the same character: the filter compares a primitive
                # with a String object (x !== NewTokenContent[0] is always true).
                out.append((name, applies, sft_option_char_substitution("".join(p["OutputOptionChars"]))))
            elif name == "RandomCase":
                if forced:
                    raise OutOfDomain("RandomCase with Probability 1 is not modelled")
                out.append((name, applies, sft_random_case()))
        return out

    def check_domain(self, command: str, tokens=None):
        """Raise OutOfDomain if the command is outside the domain on which closure() is exact."""
        if any(0xD800 <= ord(ch) <= 0xDFFF or ord(ch) > 0xFFFF for ch in command):
            raise OutOfDomain("command contains characters outside the BMP or surrogate code units")
        toks = tokens if tokens is not None else tokenize(command, self.args)
        if not faithful(command, toks):
            raise OutOfDomain("the generator's tokenisation re-spells the command (a known option "
                              "split inside a word, or a separator dropped after a value "
                              "character); its outputs are not validated equivalents")
        for name, p in self.ordered():
            if name in ("CharacterInsertion",) and _probability(p) > 0:
                if any(ord(ch) > 0xFFFF for ch in "".join(p.get("Characters", []))):
                    raise OutOfDomain("CharacterInsertion characters outside the BMP")
                toks = tokens if tokens is not None else tokenize(command, self.args)
                if any(insertion_artefact(t.content, _offset(p)) for t in toks):
                    raise OutOfDomain("CharacterInsertion would duplicate a token's value character "
                                      "(generator artefact)")

    def token_closures(self, command: str):
        """(tokens, [SNFA per token]) -- each token's set of reachable contents."""
        tokens = tokenize(command, self.args)
        self.check_domain(command, tokens)
        trs = self.transducers()
        langs = []
        for tok in tokens:
            L = sfa.literal(tok.content)
            for _, applies, T in trs:
                if tok.type in applies:
                    L = sfa.image(L, T)
            langs.append(L)
        return tokens, langs

    def closure(self, command: str) -> SNFA:
        """tau(command): the command itself, or any output the generator can assemble from it
        using the modelled modifiers."""
        tokens, langs = self.token_closures(command)
        parts = []
        for i, (tok, L) in enumerate(zip(tokens, langs)):
            parts.append(L)
            if i < len(tokens) - 1 and tok.content[-1:] not in VALUE_CHARS:
                parts.append(sfa.literal(" "))
        return sfa.union(sfa.literal(command), sfa.concat(*parts)) if parts else sfa.literal(command)

    def explain(self, command: str, x: str):
        """A generation trace for ``x`` in ``closure(command)``, or None if ``x`` is not in it.

        Returns ``{"identity": True}`` when ``x == command``, else
        ``{"tokens": [{"content", "type", "steps": [[modifier, before, after], ...],
        "output"}, ...]}`` where each step is one modelled modifier applied to one token. The
        trace is replayed by the independent checker against a transliteration of the
        generator, without using any automaton."""
        if x == command:
            return {"identity": True}
        tokens = tokenize(command, self.args)
        self.check_domain(command, tokens)
        trs = self.transducers()
        chains = []
        for tok in tokens:
            Ts = [(n, T) for n, applies, T in trs if tok.type in applies]
            langs = sfa.compose_images(sfa.literal(tok.content), [T for _, T in Ts])
            chains.append((tok, Ts, langs))
        n = len(x)
        # ends[i][p] = positions q such that token i can output x[p:q]
        memo = {}

        def ends(i, p):
            key = (i, p)
            if key not in memo:
                L = sfa.remove_eps(chains[i][2][-1])
                S = L.eclose(L.start)
                out = [p] if S & L.final else []
                q = p
                while q < n and S:
                    S = L.step(S, x[q])
                    q += 1
                    if S & L.final:
                        out.append(q)
                memo[key] = out
            return memo[key]
        seen = set()

        def split(i, p):
            if (i, p) in seen:
                return None
            seen.add((i, p))
            for q in ends(i, p):
                if i == len(tokens) - 1:
                    if q == n:
                        return [(p, q)]
                    continue
                r = q
                if tokens[i].content[-1:] not in VALUE_CHARS:
                    if q < n and x[q] == " ":
                        r = q + 1
                    else:
                        continue
                rest = split(i + 1, r)
                if rest is not None:
                    return [(p, q)] + rest
            return None
        spans = split(0, 0) if tokens else None
        if spans is None:
            return None
        out = []
        for (tok, Ts, langs), (p, q) in zip(chains, spans):
            piece = x[p:q]
            chain = sfa.chain_preimage(langs, [T for _, T in Ts], piece)
            if chain is None or chain[0] != tok.content:
                return None
            steps = [[name, chain[k], chain[k + 1]] for k, (name, _) in enumerate(Ts)]
            out.append({"content": tok.content, "type": tok.type, "steps": steps, "output": piece})
        return {"tokens": out}

    # interface used by ruleproof.robustness
    @property
    def classes(self):
        return [_Assume(self)]

    def closure_nfa(self, command: str):
        return sfa.to_rp_nfa(self.closure(command))

    def to_spec(self) -> dict:
        return {"name": self.name, "tool": self.tool, "profile": self.index,
                "modifiers": [[n, p] for n, p in self.modifiers],
                "arguments": [[list(a.aliases), a.value_count, a.redundant] for a in self.args],
                "semantics": "argfuscator-exact-v1"}

    @staticmethod
    def from_spec(spec: dict) -> "ToolProfile":
        return ToolProfile(spec["tool"], spec["profile"], [tuple(m) for m in spec["modifiers"]],
                           [Arg(tuple(a[0]), a[1], a[2]) for a in spec.get("arguments", [])])


@dataclass(frozen=True)
class _Assume:
    profile: ToolProfile

    @property
    def assumption(self) -> str:
        return (f"the outputs ArgFuscator's generator can produce for {self.profile.tool} under its "
                f"published, binary-validated model ({', '.join(self.profile.modelled())}) execute "
                f"as the original command")


def load_models(models_dir: str, platform: Optional[str] = "windows") -> dict:
    """{tool basename (lower, without .json): [ToolProfile, ...]}"""
    out = {}
    for fn in sorted(os.listdir(models_dir)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(models_dir, fn), encoding="utf-8") as fh:
            m = json.load(fh)
        tool = fn[:-5].lower()
        for idx, prof in enumerate(m.get("profiles", [])):
            if platform and prof.get("platform") != platform:
                continue
            params = prof.get("parameters", {})
            mods = list(params.get("modifiers", {}).items())
            out.setdefault(tool, []).append(ToolProfile(
                tool, idx, mods, arguments_roundtrip(params.get("arguments")), prof.get("platform", "")))
    return out


def declared_command(profile_json: dict) -> tuple:
    """(command string, [(text, declared type)]) of a model's sample command, assembled as
    ApplyTemplate does (no space after an 'argument' entry ending in a value character)."""
    entries = [list(e.items())[0] for e in profile_json["parameters"]["command"]]
    out = []
    for i, (typ, text) in enumerate(entries):
        if i > 0:
            ptyp, ptext = entries[i - 1]
            if not (ptyp == "argument" and ptext != "" and ptext[-1] in VALUE_CHARS):
                out.append(SEPARATION_CHAR)
        out.append(text)
    return "".join(out), entries
