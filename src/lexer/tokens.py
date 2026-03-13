from dataclasses import dataclass
from enum import Enum, auto

class TokenType(Enum):
    # Literals
    NUMBER     = auto()
    STRING     = auto()
    BOOLEAN    = auto()
    # Identifier
    IDENTIFIER = auto()
    # Keywords
    ASSIGN     = auto()
    PRINT      = auto()
    READ       = auto()
    IF         = auto()
    THEN       = auto()
    ELSE       = auto()
    ELIF       = auto()
    ENDIF      = auto()
    WHILE      = auto()
    ENDWHILE   = auto()
    FOR        = auto()
    FROM       = auto()
    TO         = auto()
    STEP       = auto()
    ENDFOR     = auto()
    END        = auto()
    AND        = auto()
    OR         = auto()
    NOT        = auto()
    TRUE       = auto()
    FALSE      = auto()
    # Operators
    PLUS       = auto()
    MINUS      = auto()
    MULTIPLY   = auto()
    DIVIDE     = auto()
    MODULO     = auto()
    POWER      = auto()
    EQ         = auto()
    NEQ        = auto()
    LT         = auto()
    GT         = auto()
    LTE        = auto()
    GTE        = auto()
    EQUALS     = auto()   # bare =
    # Punctuation
    LPAREN     = auto()
    RPAREN     = auto()
    COMMA      = auto()
    COLON      = auto()
    # Control
    NEWLINE    = auto()
    EOF        = auto()
    UNKNOWN    = auto()

KEYWORD_MAP = {
    "ASSIGN":TokenType.ASSIGN, "PRINT":TokenType.PRINT, "READ":TokenType.READ,
    "IF":TokenType.IF, "THEN":TokenType.THEN, "ELSE":TokenType.ELSE,
    "ELIF":TokenType.ELIF, "ENDIF":TokenType.ENDIF,
    "WHILE":TokenType.WHILE, "ENDWHILE":TokenType.ENDWHILE,
    "FOR":TokenType.FOR, "FROM":TokenType.FROM, "TO":TokenType.TO,
    "STEP":TokenType.STEP, "ENDFOR":TokenType.ENDFOR,
    "END":TokenType.END,
    "AND":TokenType.AND, "OR":TokenType.OR, "NOT":TokenType.NOT,
    "TRUE":TokenType.TRUE, "FALSE":TokenType.FALSE,
}

OPERATOR_MAP = {
    "**":TokenType.POWER, "==":TokenType.EQ, "!=":TokenType.NEQ,
    "<=":TokenType.LTE,   ">=":TokenType.GTE,
    "+":TokenType.PLUS,   "-":TokenType.MINUS,
    "*":TokenType.MULTIPLY, "/":TokenType.DIVIDE, "%":TokenType.MODULO,
    "<":TokenType.LT,     ">":TokenType.GT,   "=":TokenType.EQUALS,
}

PUNCTUATION_MAP = {
    "(":TokenType.LPAREN, ")":TokenType.RPAREN,
    ",":TokenType.COMMA,  ":":TokenType.COLON,
}

@dataclass
class Token:
    type:   TokenType
    value:  str
    line:   int = 0
    column: int = 0

    def __repr__(self):
        return (f"Token({self.type.name:<12} │ {self.value!r:<18} │ "
                f"L{self.line}:C{self.column})")
