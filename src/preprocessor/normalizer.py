"""
normalizer.py — Natural Language Normalization Layer

Pipeline per line:
  1. Strip comments
  2. Extract + protect string literals
  3. Lowercase
  4. Multi-word operator replacement
  5. Structural phrase rewrite  (put X in Y → ASSIGN Y X)
  6. Word-level synonym lookup  (exact then fuzzy via difflib)
  7. Restore strings
  8. Collapse whitespace
"""
import re
from difflib import get_close_matches
from typing import List

from .synonym_dict import SYNONYM_MAP, MULTIWORD_OPERATORS

FUZZY_CUTOFF = 0.76
MIN_FUZZY    = 3


class Normalizer:
    def __init__(self, error_handler=None):
        self.error_handler = error_handler
        self._keys = list(SYNONYM_MAP.keys())
        # Sort longest-first so "not equal to" beats "not equal"
        self._mw_ops = sorted(MULTIWORD_OPERATORS, key=lambda x: -len(x[0]))

    # ── Public ─────────────────────────────────────────────────────
    def normalize(self, source: str) -> List[str]:
        return [self._norm_line(ln, i + 1)
                for i, ln in enumerate(source.split("\n"))]

    # ── Pipeline ───────────────────────────────────────────────────
    def _norm_line(self, line: str, lineno: int) -> str:
        line = self._strip_comments(line)
        strings, line = self._extract_strings(line)
        line = line.lower()
        line = self._mw_operator_replace(line)
        line = self._phrase_rewrite(line)
        line = self._word_synonyms(line, lineno)
        line = self._restore_strings(line, strings)
        return " ".join(line.split()).strip()

    # ── Stage helpers ───────────────────────────────────────────────
    def _strip_comments(self, line: str) -> str:
        for marker in ("//", "#"):
            idx = line.find(marker)
            if idx != -1 and not self._in_string(line, idx):
                line = line[:idx]
        return line

    def _in_string(self, line: str, pos: int) -> bool:
        before = line[:pos]
        return before.count('"') % 2 == 1 or before.count("'") % 2 == 1

    def _extract_strings(self, line: str):
        strs = []
        def repl(m):
            strs.append(m.group(0))
            return f"__S{len(strs)-1}__"
        return strs, re.sub(r'"[^"]*"|\'[^\']*\'', repl, line)

    def _restore_strings(self, line: str, strs: list) -> str:
        for i, s in enumerate(strs):
            line = line.replace(f"__s{i}__", s).replace(f"__S{i}__", s)
        return line

    def _mw_operator_replace(self, line: str) -> str:
        for phrase, sym in self._mw_ops:
            line = re.sub(r'\b' + re.escape(phrase) + r'\b', f" {sym} ", line)
        return line

    def _phrase_rewrite(self, line: str) -> str:
        """High-level structural rewrites before word-level mapping."""
        # put/store VAL in VAR
        m = re.match(r'(?:put|store|place)\s+(.+?)\s+(?:in|into|inside)\s+(\w+)$', line)
        if m:
            return f"ASSIGN {m.group(2)} {m.group(1)}"

        # set/let VAR to/be/= VAL
        m = re.match(r'(?:set|let)\s+(\w+)\s+(?:to|be|=|equal to|equal)\s+(.+)$', line)
        if m:
            return f"ASSIGN {m.group(1)} {m.group(2)}"

        # assign VAR [to] VAL
        m = re.match(r'assign\s+(\w+)\s+(?:to|=|as)?\s*(.+)$', line)
        if m:
            return f"ASSIGN {m.group(1)} {m.group(2)}"

        # bare  VAR = VAL
        m = re.match(r'^([a-z_]\w*)\s*=\s*(.+)$', line)
        if m and m.group(1) not in {"if","while","for","read","when","check","elif","else"}:
            return f"ASSIGN {m.group(1)} {m.group(2)}"

        tokens = line.split()
        if not tokens:
            return line
        first = tokens[0]

        # output/show/display/write/say → PRINT
        if first in ("display","show","output","write","say","echo","reveal","log","emit"):
            return "PRINT " + " ".join(tokens[1:])

        # read/get/input/scan → READ
        if first in ("read","get","input","scan","accept","ask","prompt","fetch","receive","take","collect"):
            rest = " ".join(tokens[1:])
            rest = re.sub(r'\bfrom\s+(?:user|keyboard|stdin|console)\b', '', rest).strip()
            return "READ " + rest

        # termination
        if re.match(
            r'^(?:stop|end|exit|quit|terminate|trminate|termnate|terminat|'
            r'halt|finish|fnish|finsih|close|done|bye)\s*(?:program|the\s+program)?$',
            line
        ):
            return "END"

        return line

    def _word_synonyms(self, line: str, lineno: int) -> str:
        """Word-level: exact lookup, then fuzzy difflib fallback."""
        parts = re.split(r'(\s+)', line)   # keep whitespace tokens
        result = []
        for tok in parts:
            word = tok.strip()
            if not word:
                result.append(tok)
                continue
            # Pass-through: numbers, operators, string placeholders
            if (re.match(r'^-?[\d.]+$', word) or
                    re.match(r'^[+\-*/=<>!%^&|(),:]+$', word) or
                    re.match(r'^__[Ss]\d+__$', word)):
                result.append(tok)
                continue
            lower = word.lower()
            # 1. Exact
            if lower in SYNONYM_MAP:
                rep = SYNONYM_MAP[lower]
                if rep:
                    result.append(rep)
                # else: noise word — drop (append nothing)
                continue
            # 2. Fuzzy
            if len(lower) >= MIN_FUZZY:
                matches = get_close_matches(lower, self._keys, n=1, cutoff=FUZZY_CUTOFF)
                if matches:
                    rep = SYNONYM_MAP[matches[0]]
                    if rep:
                        result.append(rep)
                    continue
            # 3. Keep as-is (identifier / literal)
            result.append(tok)
        return "".join(result)
