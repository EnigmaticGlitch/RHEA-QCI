# -*- coding: utf-8 -*-
# ╔═════════════════════════════════════════════════════════════════════════╗
# ⌬ RHEA-UCM Canonical RUM Grammar Parser
# ⌬ File: rhea_ucm/language/rum_grammar.py
# ⌬ Tier: Sovereign · Canonical Parser Layer
# ⌬ Description: Recursive Unicode Mapping (RUM) Grammar Engine + AST Builder
# ╚═════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Union

# -------------------------------------------------------------------------
# Glyph Registry
# -------------------------------------------------------------------------

GLYPH_TABLE: Dict[str, str] = {
    "Ψ": "signal",
    "Φ": "phase",
    "Δ": "delta",
    "⚖": "score",
    "⸸": "collapse",
    "♻": "feedback",
    "⌘": "action",
    "✫": "emergence",
    "☣": "entropy",
    "⧊": "entangle",
    "🧠": "memory",
    "⭸": "cycle",
    "♇": "trust",
    "⌬": "taxonomy",
    "⌁": "timeloop",
    "⧜": "reset",
    # Experimental / non-default glyph family
    "⚙": "operation",
    "⧖": "time_smoothing",
    "∇": "gradient",
    "🜂": "macro_signal",
    "🪐": "macro_cycle",
    "⧩": "symbolic_bind",
    "⎌": "reseal",
    "🧩": "lock",
    "⭓": "trigger",
    "✦": "insight",
    "<VAULTKEY>": "vault",
    # Emergent glyph family
    "✪G1": "emergent_glyph_1",
    "✪G2": "emergent_glyph_2",
    "✪G3": "emergent_glyph_3",
    "✪G4": "emergent_glyph_4",
    "✪G5": "emergent_glyph_5",
    "✪G6": "emergent_glyph_6",
    "✪G7": "emergent_glyph_7",
    "✪G8": "emergent_glyph_8",
    "✪G9": "emergent_glyph_9",
    "✪G10": "emergent_glyph_10",
    "✪G11": "emergent_glyph_11",
}

GLYPH_EXPECTED: Dict[str, Union[int, tuple[int, int]]] = {
    "Ψ": 1,
    "Φ": (0, 2),
    "Δ": (0, 2),
    "⚖": (0, 2),
    "⸸": (0, 2),
    "♻": (0, 2),
    "⌘": (0, 2),
    "✫": (0, 1),
    "☣": (0, 1),
    "⧊": (0, 2),
    "🧠": (0, 1),
    "⭸": (0, 1),
    "♇": (0, 1),
    "⌬": (0, 1),
    "⌁": (0, 1),
    "⧜": (0, 1),
    "⚙": (0, 2),
    "⧖": (0, 1),
    "∇": (0, 1),
    "🜂": (0, 1),
    "🪐": (0, 1),
    "⧩": (0, 2),
    "⎌": (0, 1),
    "🧩": (0, 1),
    "⭓": (0, 1),
    "✦": (0, 1),
    "<VAULTKEY>": 1,
    "✪G1": (0, 1),
    "✪G2": (0, 1),
    "✪G3": (0, 1),
    "✪G4": (0, 1),
    "✪G5": (0, 1),
    "✪G6": (0, 1),
    "✪G7": (0, 1),
    "✪G8": (0, 1),
    "✪G9": (0, 1),
    "✪G10": (0, 1),
    "✪G11": (0, 1),
}

# Recognized, but intended to be gated by the interpreter unless explicitly enabled.
EXPERIMENTAL_GLYPHS = {
    "⚙", "⧖", "∇", "🜂", "🪐", "⧩", "🧩", "⭓", "✦",
    "✪G1", "✪G2", "✪G3", "✪G4", "✪G5", "✪G6", "✪G7", "✪G8", "✪G9", "✪G10", "✪G11",
}

CONTROL_NODES = {"if", "Loop"}

# Longer glyph tokens must be checked first.
SORTED_GLYPHS: Sequence[str] = sorted(GLYPH_TABLE.keys(), key=len, reverse=True)


class RUMSyntaxError(Exception):
    """Raised when a RUM expression is malformed or semantically invalid."""


@dataclass
class RUMNode:
    glyph: str
    args: List[Any] = field(default_factory=list)
    chain: Optional["RUMNode"] = None
    meta: Optional[Dict[str, Any]] = None

    def __repr__(self) -> str:
        arg_text = ", ".join(map(str, self.args))
        base = f"{self.glyph}({arg_text})"
        return f"{base} → {self.chain}" if self.chain else base


def _validate_node(node: Any) -> None:
    """Recursively validate a parsed AST node."""
    if node is None or isinstance(node, (str, int, float, bool)):
        return

    if not isinstance(node, RUMNode):
        raise RUMSyntaxError(f"Unsupported AST node type: {type(node)!r}")

    if node.glyph in CONTROL_NODES:
        if node.glyph == "if" and len(node.args) != 3:
            raise RUMSyntaxError("Control node 'if' must have 3 args: condition, then, else")
        if node.glyph == "Loop" and len(node.args) != 2:
            raise RUMSyntaxError("Control node 'Loop' must have 2 args: count, body")
    else:
        expected = GLYPH_EXPECTED.get(node.glyph)
        if expected is None:
            raise RUMSyntaxError(f"Unknown glyph '{node.glyph}'")
        got = len(node.args)
        if isinstance(expected, int):
            if got != expected:
                raise RUMSyntaxError(f"Glyph '{node.glyph}' expects {expected} arg(s), got {got}")
        else:
            lo, hi = expected
            if not (lo <= got <= hi):
                raise RUMSyntaxError(f"Glyph '{node.glyph}' expects {lo}-{hi} arg(s), got {got}")

    for arg in node.args:
        _validate_node(arg)
    if node.chain is not None:
        _validate_node(node.chain)


class RUMParser:
    """
    Canonical RUM parser.

    Supported forms:
        Ψ(1.0) → Φ(0.8) → Δ
        if τ > 0.5: Ψ(1.0) else ☣
        Loop(3){ Ψ(0.1) → Φ }
        <VAULTKEY>secret payload</VAULTKEY>
    """

    def __init__(self) -> None:
        self.pattern_loop = re.compile(r"^Loop\((\d+)\)\{(.*)\}$", re.DOTALL)
        self.pattern_cond = re.compile(r"^if\s+(.+?):\s*(.+?)(?:\s+else\s+(.+))?$", re.DOTALL)
        self.pattern_vault = re.compile(r"^<VAULTKEY>(.*?)</VAULTKEY>$", re.DOTALL)

    def parse(self, expr: str) -> Any:
        expr = (expr or "").strip()
        if not expr:
            return None

        m = self.pattern_vault.match(expr)
        if m:
            node = RUMNode("<VAULTKEY>", [m.group(1)])
            _validate_node(node)
            return node

        m = self.pattern_cond.match(expr)
        if m:
            cond = m.group(1).strip()
            then_node = self.parse(m.group(2).strip())
            else_node = self.parse(m.group(3).strip()) if m.group(3) else None
            node = RUMNode("if", [cond, then_node, else_node])
            _validate_node(node)
            return node

        m = self.pattern_loop.match(expr)
        if m:
            count = int(m.group(1))
            body = self.parse(m.group(2).strip())
            node = RUMNode("Loop", [count, body])
            _validate_node(node)
            return node

        chain_parts = self._split_top_level(expr, "→")
        if len(chain_parts) > 1:
            left = self.parse(chain_parts[0])
            current = left

            for part in chain_parts[1:]:
                next_node = self.parse(part)
                if isinstance(current, RUMNode):
                    current.chain = next_node if isinstance(next_node, RUMNode) else RUMNode("⌘", [next_node])
                    current = current.chain
                else:
                    wrapped = RUMNode("⌘", [current])
                    wrapped.chain = next_node if isinstance(next_node, RUMNode) else RUMNode("⌘", [next_node])
                    left = wrapped
                    current = wrapped.chain

            _validate_node(left)
            return left

        glyph = self._match_leading_glyph(expr)
        if glyph:
            rest = expr[len(glyph):].lstrip()
            args: List[Any] = []

            if rest.startswith("("):
                end = self._find_matching_paren(rest)
                args_str = rest[1:end]
                args = self._parse_args(args_str)
                rest = rest[end + 1:].strip()
                if rest:
                    raise RUMSyntaxError(f"Unexpected trailing content after glyph call: {rest!r}")
            elif rest:
                raise RUMSyntaxError(f"Unexpected trailing content after glyph '{glyph}': {rest!r}")

            node = RUMNode(glyph, args)
            _validate_node(node)
            return node

        return self._parse_literal(expr)

    def _match_leading_glyph(self, expr: str) -> Optional[str]:
        for glyph in SORTED_GLYPHS:
            if expr.startswith(glyph):
                return glyph
        return None

    def _find_matching_paren(self, s: str) -> int:
        depth = 0
        in_quote = False
        quote_char = ""

        for i, c in enumerate(s):
            if c in ('"', "'"):
                if in_quote and c == quote_char:
                    in_quote = False
                    quote_char = ""
                elif not in_quote:
                    in_quote = True
                    quote_char = c
            elif not in_quote:
                if c == "(":
                    depth += 1
                elif c == ")":
                    depth -= 1
                    if depth == 0:
                        return i

        raise RUMSyntaxError(f"Unmatched parenthesis in: {s!r}")

    def _split_top_level(self, s: str, delim: str) -> List[str]:
        parts: List[str] = []
        depth = 0
        in_quote = False
        quote_char = ""
        start = 0
        i = 0

        while i < len(s):
            c = s[i]

            if c in ('"', "'"):
                if in_quote and c == quote_char:
                    in_quote = False
                    quote_char = ""
                elif not in_quote:
                    in_quote = True
                    quote_char = c
            elif not in_quote:
                if c in "({":
                    depth += 1
                elif c in ")}":
                    depth = max(0, depth - 1)
                elif depth == 0 and s.startswith(delim, i):
                    parts.append(s[start:i].strip())
                    i += len(delim)
                    start = i
                    continue
            i += 1

        parts.append(s[start:].strip())
        return [p for p in parts if p]

    def _parse_args(self, args_str: str) -> List[Any]:
        raw_args = self._split_top_level(args_str, ",")
        return [self.parse(arg) for arg in raw_args if arg.strip()]

    def _parse_literal(self, expr: str) -> Any:
        if expr.lower() == "none":
            return None
        if expr.lower() == "true":
            return True
        if expr.lower() == "false":
            return False
        if (expr.startswith('"') and expr.endswith('"')) or (expr.startswith("'") and expr.endswith("'")):
            return expr[1:-1]

        try:
            if "." in expr or "e" in expr.lower():
                return float(expr)
            return int(expr)
        except ValueError:
            return expr


def rum_ast_to_dict(node: Any) -> Any:
    """Serialize a RUM AST into a plain dict/list/primitive structure."""
    if node is None or isinstance(node, (str, int, float, bool)):
        return node

    if isinstance(node, RUMNode):
        out: Dict[str, Any] = {
            "glyph": node.glyph,
            "args": [rum_ast_to_dict(a) for a in node.args],
            "experimental": node.glyph in EXPERIMENTAL_GLYPHS,
        }
        if node.chain is not None:
            out["chain"] = rum_ast_to_dict(node.chain)
        if node.meta:
            out["meta"] = node.meta
        return out

    raise TypeError(f"Unsupported node type for serialization: {type(node)!r}")


if __name__ == "__main__":
    parser = RUMParser()
    sample = 'Ψ(1.0) → Φ(0.8) → Δ'
    ast = parser.parse(sample)
    print("[AST]", ast)
    print("[DICT]", rum_ast_to_dict(ast))