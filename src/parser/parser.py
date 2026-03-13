"""
Recursive Descent Parser.

Grammar (simplified):
  program     → statement* EOF
  statement   → assign | print | read | if | while | for | end | NEWLINE
  assign      → ASSIGN IDENTIFIER expression
  print       → PRINT expression
  read        → READ [STRING] IDENTIFIER
  if          → IF expr [THEN] NEWLINE block (ELIF expr [THEN] NEWLINE block)* [ELSE NEWLINE block] ENDIF
  while       → WHILE expr NEWLINE block ENDWHILE
  for         → FOR IDENTIFIER [FROM] expr [TO] expr [STEP expr] NEWLINE block ENDFOR
  end         → END
  expression  → or_expr
  or_expr     → and_expr (OR and_expr)*
  and_expr    → not_expr (AND not_expr)*
  not_expr    → NOT not_expr | comparison
  comparison  → add ((==|!=|<|>|<=|>=) add)*
  add         → mul ((+|-) mul)*
  mul         → unary ((*|/|%) unary)*
  unary       → - unary | power
  power       → primary (** primary)*
  primary     → NUMBER | STRING | BOOLEAN | IDENTIFIER | ( expr )
"""
from typing import List, Optional
from .ast_nodes import *
from src.lexer.tokens import Token, TokenType
from src.utils.error_handler import ErrorHandler, TranslatorError

class ParseError(TranslatorError): pass

STMT_STARTS = {TokenType.ASSIGN, TokenType.PRINT, TokenType.READ,
               TokenType.IF, TokenType.WHILE, TokenType.FOR, TokenType.END}
BLOCK_ENDS  = {TokenType.ENDIF, TokenType.ENDWHILE, TokenType.ENDFOR,
               TokenType.ELSE, TokenType.ELIF, TokenType.EOF}

class Parser:
    def __init__(self, tokens: List[Token], error_handler=None):
        self.tokens = tokens
        self.pos    = 0
        self.eh     = error_handler or ErrorHandler()

    def parse(self) -> ProgramNode:
        prog = ProgramNode(statements=[], line=1)
        self._skip_nl()
        while not self._end():
            try:
                s = self._statement()
                if s is not None:
                    prog.statements.append(s)
            except ParseError as e:
                self.eh.add_error(str(e))
                self._sync()
        return prog

    # ── Statements ────────────────────────────────────────────────
    def _statement(self):
        self._skip_nl()
        if self._end(): return None
        t = self._cur()
        if t.type == TokenType.ASSIGN:   return self._assign()
        if t.type == TokenType.PRINT:    return self._print()
        if t.type == TokenType.READ:     return self._read()
        if t.type == TokenType.IF:       return self._if()
        if t.type == TokenType.WHILE:    return self._while()
        if t.type == TokenType.FOR:      return self._for()
        if t.type == TokenType.END:      return self._end_stmt()
        if t.type == TokenType.NEWLINE:  self._adv(); return None
        if t.type == TokenType.EOF:      return None
        self.eh.add_error(f"Unexpected token {t.value!r} at line {t.line}")
        self._sync(); return None

    def _assign(self):
        tok = self._eat(TokenType.ASSIGN, "Expected ASSIGN")
        var = self._eat(TokenType.IDENTIFIER, "Expected variable name after ASSIGN")
        val = self._expr()
        self._eol()
        return AssignmentNode(target=var.value, value=val, line=tok.line)

    def _print(self):
        tok = self._eat(TokenType.PRINT, "Expected PRINT")
        expr = self._expr()
        self._eol()
        return PrintNode(expression=expr, line=tok.line)

    def _read(self):
        tok = self._eat(TokenType.READ, "Expected READ")
        prompt = None
        if self._is(TokenType.STRING):
            prompt = self._adv().value
        var = self._eat(TokenType.IDENTIFIER, "Expected variable name after READ")
        self._eol()
        return InputNode(target=var.value, prompt=prompt, line=tok.line)

    def _if(self):
        tok = self._eat(TokenType.IF, "Expected IF")
        cond = self._expr()
        self._opt(TokenType.THEN); self._opt(TokenType.COLON); self._eol()
        then = self._block(BLOCK_ENDS)
        elifs = []
        while self._is(TokenType.ELIF):
            self._adv()
            ec = self._expr()
            self._opt(TokenType.THEN); self._opt(TokenType.COLON); self._eol()
            eb = self._block(BLOCK_ENDS)
            elifs.append((ec, eb))
        else_body = None
        if self._is(TokenType.ELSE):
            self._adv(); self._opt(TokenType.COLON); self._eol()
            else_body = self._block({TokenType.ENDIF})
        if self._is(TokenType.ENDIF):
            self._adv()
        else:
            self.eh.add_error(f"Missing ENDIF for IF at line {tok.line}")
        self._eol()
        return IfNode(condition=cond, then_body=then, elif_clauses=elifs,
                      else_body=else_body, line=tok.line)

    def _while(self):
        tok = self._eat(TokenType.WHILE, "Expected WHILE")
        cond = self._expr()
        self._opt(TokenType.COLON); self._eol()
        body = self._block({TokenType.ENDWHILE})
        if self._is(TokenType.ENDWHILE):
            self._adv()
        else:
            self.eh.add_error(f"Missing ENDWHILE for WHILE at line {tok.line}")
        self._eol()
        return WhileNode(condition=cond, body=body, line=tok.line)

    def _for(self):
        tok = self._eat(TokenType.FOR, "Expected FOR")
        var = self._eat(TokenType.IDENTIFIER, "Expected loop variable")
        self._opt(TokenType.FROM)
        start = self._expr()
        self._opt(TokenType.TO)
        end = self._expr()
        step = None
        if self._is(TokenType.STEP):
            self._adv(); step = self._expr()
        self._opt(TokenType.COLON); self._eol()
        body = self._block({TokenType.ENDFOR})
        if self._is(TokenType.ENDFOR):
            self._adv()
        else:
            self.eh.add_error(f"Missing ENDFOR for FOR at line {tok.line}")
        self._eol()
        return ForNode(variable=var.value, start=start, end=end,
                       step=step, body=body, line=tok.line)

    def _end_stmt(self):
        tok = self._adv()
        return EndProgramNode(line=tok.line)

    # ── Expression grammar ────────────────────────────────────────
    def _expr(self):    return self._or()
    def _or(self):
        l = self._and()
        while self._is(TokenType.OR):
            op = self._adv().value; r = self._and()
            l = BinaryExpressionNode(op, l, r, line=l.line)
        return l
    def _and(self):
        l = self._not()
        while self._is(TokenType.AND):
            op = self._adv().value; r = self._not()
            l = BinaryExpressionNode(op, l, r, line=l.line)
        return l
    def _not(self):
        if self._is(TokenType.NOT):
            tok = self._adv(); return UnaryExpressionNode("not", self._not(), line=tok.line)
        return self._cmp()
    def _cmp(self):
        l = self._add()
        CMP = {TokenType.EQ, TokenType.NEQ, TokenType.LT, TokenType.GT,
               TokenType.LTE, TokenType.GTE, TokenType.EQUALS}
        while self._cur().type in CMP:
            tok = self._adv()
            op  = "==" if tok.type == TokenType.EQUALS else tok.value
            r   = self._add()
            l   = BinaryExpressionNode(op, l, r, line=l.line)
        return l
    def _add(self):
        l = self._mul()
        while self._cur().type in (TokenType.PLUS, TokenType.MINUS):
            op = self._adv().value; r = self._mul()
            l  = BinaryExpressionNode(op, l, r, line=l.line)
        return l
    def _mul(self):
        l = self._unary()
        while self._cur().type in (TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            op = self._adv().value; r = self._unary()
            l  = BinaryExpressionNode(op, l, r, line=l.line)
        return l
    def _unary(self):
        if self._is(TokenType.MINUS):
            tok = self._adv(); return UnaryExpressionNode("-", self._unary(), line=tok.line)
        return self._power()
    def _power(self):
        base = self._primary()
        if self._is(TokenType.POWER):
            self._adv(); exp = self._primary()
            return BinaryExpressionNode("**", base, exp, line=base.line)
        return base
    def _primary(self):
        tok = self._cur()
        if tok.type == TokenType.NUMBER:
            self._adv()
            v = float(tok.value) if '.' in tok.value else int(tok.value)
            return NumberNode(value=v, line=tok.line)
        if tok.type == TokenType.STRING:
            self._adv(); return StringNode(value=tok.value, line=tok.line)
        if tok.type in (TokenType.BOOLEAN, TokenType.TRUE, TokenType.FALSE):
            self._adv()
            return BooleanNode(value=(tok.value in ("True","TRUE")), line=tok.line)
        if tok.type == TokenType.IDENTIFIER:
            self._adv(); return IdentifierNode(name=tok.value, line=tok.line)
        if tok.type == TokenType.LPAREN:
            self._adv(); e = self._expr()
            self._eat(TokenType.RPAREN, "Expected ')'"); return e
        self.eh.add_error(f"Unexpected {tok.value!r} in expression at line {tok.line}")
        self._adv()
        return NumberNode(value=0, line=tok.line)

    # ── Block ─────────────────────────────────────────────────────
    def _block(self, stops):
        stmts = []; self._skip_nl()
        while not self._end() and self._cur().type not in stops:
            s = self._statement()
            if s is not None: stmts.append(s)
            self._skip_nl()
        return stmts

    # ── Utilities ─────────────────────────────────────────────────
    def _cur(self):  return self.tokens[self.pos] if self.pos < len(self.tokens) else Token(TokenType.EOF,"")
    def _adv(self):
        t = self.tokens[self.pos]
        if not self._end(): self.pos += 1
        return t
    def _is(self, tt):   return self._cur().type == tt
    def _end(self):      return self._cur().type == TokenType.EOF
    def _opt(self, tt):  return self._adv() if self._is(tt) else None
    def _eat(self, tt, msg):
        if self._is(tt): return self._adv()
        t = self._cur()
        raise ParseError(f"{msg} (got {t.value!r} at line {t.line})")
    def _eol(self):
        if self._is(TokenType.NEWLINE) or self._is(TokenType.EOF):
            if self._is(TokenType.NEWLINE): self._adv()
    def _skip_nl(self):
        while self._is(TokenType.NEWLINE): self._adv()
    def _sync(self):
        SAFE = STMT_STARTS | {TokenType.NEWLINE, TokenType.EOF} | BLOCK_ENDS
        while not self._end() and self._cur().type not in SAFE:
            self._adv()
