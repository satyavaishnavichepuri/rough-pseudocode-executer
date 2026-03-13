"""Lexer — converts normalized pseudocode text into a Token stream."""
import re
from typing import List, Optional
from .tokens import Token, TokenType, KEYWORD_MAP, OPERATOR_MAP, PUNCTUATION_MAP

class Lexer:
    def __init__(self, error_handler=None):
        self.error_handler = error_handler
        self.source = ""
        self.pos = self.line = self.col = 0
        self.tokens: List[Token] = []

    def tokenize(self, source: str) -> List[Token]:
        self.source = source
        self.pos = 0
        self.line = 1
        self.col  = 1
        self.tokens = []
        while self.pos < len(source):
            self._scan()
        self.tokens.append(Token(TokenType.EOF, "", self.line, self.col))
        return self.tokens

    def _scan(self):
        ch = self._cur()
        if ch in (' ', '\t'):
            self._adv(); return
        if ch == '\n':
            if self.tokens and self.tokens[-1].type not in (TokenType.NEWLINE, TokenType.EOF):
                self._add(TokenType.NEWLINE, "\\n")
            self._adv(); self.line += 1; self.col = 1; return
        if ch in ('"', "'"):
            self._scan_str(ch); return
        if ch.isdigit():
            self._scan_num(); return
        # Two-char operators first
        two = self.source[self.pos:self.pos+2]
        if two in OPERATOR_MAP:
            self._add(OPERATOR_MAP[two], two); self.pos += 2; self.col += 2; return
        if ch in OPERATOR_MAP:
            self._add(OPERATOR_MAP[ch], ch); self._adv(); return
        if ch in PUNCTUATION_MAP:
            self._add(PUNCTUATION_MAP[ch], ch); self._adv(); return
        if ch.isalpha() or ch == '_':
            self._scan_word(); return
        # Unknown
        if self.error_handler:
            self.error_handler.lexer_warning(f"Unknown char {ch!r}", self.line, self.col)
        self._add(TokenType.UNKNOWN, ch); self._adv()

    def _scan_word(self):
        start, sc = self.pos, self.col
        while self.pos < len(self.source) and (self.source[self.pos].isalnum() or self.source[self.pos] == '_'):
            self._adv()
        word  = self.source[start:self.pos]
        upper = word.upper()
        if upper in KEYWORD_MAP:
            self._add(KEYWORD_MAP[upper], upper, col=sc)
        elif upper == "TRUE":
            self._add(TokenType.BOOLEAN, "True",  col=sc)
        elif upper == "FALSE":
            self._add(TokenType.BOOLEAN, "False", col=sc)
        else:
            self._add(TokenType.IDENTIFIER, word, col=sc)

    def _scan_num(self):
        start, sc = self.pos, self.col
        while self.pos < len(self.source) and self.source[self.pos].isdigit():
            self._adv()
        if (self.pos < len(self.source) and self.source[self.pos] == '.'
                and self.pos+1 < len(self.source) and self.source[self.pos+1].isdigit()):
            self._adv()
            while self.pos < len(self.source) and self.source[self.pos].isdigit():
                self._adv()
        self._add(TokenType.NUMBER, self.source[start:self.pos], col=sc)

    def _scan_str(self, q):
        sc = self.col; self._adv(); start = self.pos
        while self.pos < len(self.source) and self.source[self.pos] != q:
            if self.source[self.pos] == '\n': break
            self._adv()
        content = self.source[start:self.pos]
        if self.pos < len(self.source): self._adv()
        self._add(TokenType.STRING, content, col=sc)

    def _cur(self):  return self.source[self.pos] if self.pos < len(self.source) else '\0'
    def _adv(self):
        ch = self.source[self.pos]; self.pos += 1; self.col += 1; return ch
    def _add(self, ttype, value, col=None):
        self.tokens.append(Token(ttype, value, self.line, col or self.col))
