from dataclasses import dataclass
from enum import Enum

class ErrorLevel(Enum):
    WARNING = "WARNING"
    ERROR   = "ERROR"
    FATAL   = "FATAL"

@dataclass
class Diagnostic:
    level: ErrorLevel
    stage: str
    message: str
    line: int = 0
    snippet: str = ""
    def __str__(self):
        loc = f"L{self.line}" if self.line else "?"
        sym = "⚠" if self.level == ErrorLevel.WARNING else "✗"
        s = f"  {sym} [{self.stage}] {loc}: {self.message}"
        if self.snippet:
            s += f"\n     ╰─ {self.snippet}"
        return s

class TranslatorError(Exception):
    pass

class ErrorHandler:
    def __init__(self, source_lines=None):
        self.source_lines = source_lines or []
        self.errors = []
        self.warnings = []
        self._diag = []

    def add_error(self, msg, line=0, col=0, stage="parser"):
        d = Diagnostic(ErrorLevel.ERROR, stage, msg, line, self._snip(line))
        self._diag.append(d)
        self.errors.append(str(d))

    def add_warning(self, msg, line=0, col=0, stage="semantic"):
        d = Diagnostic(ErrorLevel.WARNING, stage, msg, line, self._snip(line))
        self._diag.append(d)
        self.warnings.append(str(d))

    def lexer_warning(self, msg, line=0, col=0):
        self.add_warning(msg, line, col, stage="lexer")

    def runtime_error(self, msg):
        print(f"  ✗ [runtime]: {msg}")
        self.errors.append(msg)

    def fatal(self, msg, line=0):
        raise TranslatorError(f"[FATAL] {msg}")

    def has_errors(self):
        return bool(self.errors)

    def _snip(self, line):
        if line and self.source_lines and 0 < line <= len(self.source_lines):
            return self.source_lines[line - 1].strip()
        return ""
