"""AST node definitions."""
from dataclasses import dataclass, field
from typing import Optional, Union, List, Any

class ASTNode:
    line: int = 0

# ── Expressions ────────────────────────────────────────────────────────────────
@dataclass
class NumberNode(ASTNode):
    value: Union[int, float]
    line: int = 0

@dataclass
class StringNode(ASTNode):
    value: str
    line: int = 0

@dataclass
class BooleanNode(ASTNode):
    value: bool
    line: int = 0

@dataclass
class IdentifierNode(ASTNode):
    name: str
    line: int = 0

@dataclass
class BinaryExpressionNode(ASTNode):
    operator: str
    left:     Any   # ASTNode
    right:    Any   # ASTNode
    line: int = 0

@dataclass
class UnaryExpressionNode(ASTNode):
    operator: str
    operand:  Any   # ASTNode
    line: int = 0

# ── Statements ─────────────────────────────────────────────────────────────────
@dataclass
class AssignmentNode(ASTNode):
    target: str
    value:  Any   # ASTNode
    line: int = 0

@dataclass
class PrintNode(ASTNode):
    expression: Any   # ASTNode
    line: int = 0

@dataclass
class InputNode(ASTNode):
    target: str
    prompt: Optional[str] = None
    line: int = 0

@dataclass
class IfNode(ASTNode):
    condition:    Any
    then_body:    List[Any] = field(default_factory=list)
    elif_clauses: List[tuple] = field(default_factory=list)
    else_body:    Optional[List[Any]] = None
    line: int = 0

@dataclass
class WhileNode(ASTNode):
    condition: Any
    body:      List[Any] = field(default_factory=list)
    line: int = 0

@dataclass
class ForNode(ASTNode):
    variable: str
    start:    Any
    end:      Any
    step:     Optional[Any] = None
    body:     List[Any] = field(default_factory=list)
    line: int = 0

@dataclass
class EndProgramNode(ASTNode):
    line: int = 0

# ── Root ───────────────────────────────────────────────────────────────────────
@dataclass
class ProgramNode(ASTNode):
    statements: List[Any] = field(default_factory=list)
    line: int = 0
