# -*- coding: utf-8 -*-
# ╔══════════════════════════════════════════════════════════════════════════════╗
# ⌬ RHEA-UCM Canonical Interpreter
# ⌬ File: rhea_ucm/language/rhea_interpreter.py
# ⌬ Tier: Sovereign · Canonical Execution Layer
# ⌬ Description: Stateful RUM execution engine with stable/experimental policy
# ╚══════════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import ast
import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Dict, List

from rhea_ucm.language.grammar import Grammar, GrammarState
from rhea_ucm.language.rum_grammar import (
    EXPERIMENTAL_GLYPHS,
    RUMNode,
    RUMParser,
    RUMSyntaxError,
    rum_ast_to_dict,
)

STATE_FILENAME = "rhea_state_canonical.json"
HISTORY_FILENAME = "rhea_history_canonical.log"


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class InterpreterState:
    Ψ: float = 0.0
    Φ: float = 0.0
    Δ: float = 0.0
    τ: float = 0.87       # bounded trust
    ε: float = 0.05       # entropy / instability proxy
    μ: float = 0.30       # Bayesian mean
    σ: float = 0.05       # Bayesian sigma
    Ω: List[float] = field(default_factory=list)   # memory trace
    γ: str = "unsealed"   # reseal state
    pmr: str = "open"     # PMR recursion mode
    signal: float = 1.0
    target: float = 1.0
    health: float = 1.0
    output: Any = None
    history: List[Any] = field(default_factory=list)


class SafeConditionEvaluator(ast.NodeVisitor):
    """
    Safe boolean condition evaluator.

    Allowed:
    - numeric constants
    - variable names from environment
    - comparison operators
    - boolean and/or/not
    - unary +/- on numerics
    """

    ALLOWED_COMPARE = (
        ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE
    )
    ALLOWED_BOOL = (ast.And, ast.Or)
    ALLOWED_UNARY = (ast.Not, ast.UAdd, ast.USub)

    def __init__(self, env: Dict[str, Any]) -> None:
        self.env = env

    def visit_Expression(self, node: ast.Expression) -> Any:
        return self.visit(node.body)

    def visit_Name(self, node: ast.Name) -> Any:
        if node.id not in self.env:
            raise ValueError(f"Unknown name in condition: {node.id}")
        return self.env[node.id]

    def visit_Constant(self, node: ast.Constant) -> Any:
        if isinstance(node.value, (int, float, bool)):
            return node.value
        raise ValueError(f"Unsupported constant in condition: {node.value!r}")

    def visit_UnaryOp(self, node: ast.UnaryOp) -> Any:
        if not isinstance(node.op, self.ALLOWED_UNARY):
            raise ValueError("Unsupported unary operator in condition")
        operand = self.visit(node.operand)
        if isinstance(node.op, ast.Not):
            return not bool(operand)
        if isinstance(node.op, ast.UAdd):
            return +operand
        if isinstance(node.op, ast.USub):
            return -operand
        raise ValueError("Invalid unary operator")

    def visit_BoolOp(self, node: ast.BoolOp) -> Any:
        if not isinstance(node.op, self.ALLOWED_BOOL):
            raise ValueError("Unsupported boolean operator in condition")
        values = [bool(self.visit(v)) for v in node.values]
        if isinstance(node.op, ast.And):
            return all(values)
        if isinstance(node.op, ast.Or):
            return any(values)
        raise ValueError("Invalid boolean operator")

    def visit_Compare(self, node: ast.Compare) -> Any:
        left = self.visit(node.left)

        for op, comparator in zip(node.ops, node.comparators):
            right = self.visit(comparator)

            if isinstance(op, ast.Eq):
                ok = left == right
            elif isinstance(op, ast.NotEq):
                ok = left != right
            elif isinstance(op, ast.Lt):
                ok = left < right
            elif isinstance(op, ast.LtE):
                ok = left <= right
            elif isinstance(op, ast.Gt):
                ok = left > right
            elif isinstance(op, ast.GtE):
                ok = left >= right
            else:
                raise ValueError("Unsupported comparison operator in condition")

            if not ok:
                return False
            left = right

        return True

    def generic_visit(self, node: ast.AST) -> Any:
        raise ValueError(f"Unsupported expression in condition: {type(node).__name__}")


class RHEAInterpreter:
    def __init__(
        self,
        log_dir: str = "logs",
        state_file: str | None = None,
        history_file: str | None = None,
        experimental_mode: bool = False,
    ) -> None:
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)

        self.state_file = state_file or os.path.join(self.log_dir, STATE_FILENAME)
        self.history_file = history_file or os.path.join(self.log_dir, HISTORY_FILENAME)
        self.experimental_mode = bool(experimental_mode)

        self._saved_operator_state = {}
        self.state = self._load_state()
        self.parser = RUMParser()
        self.grammar = Grammar(
            GrammarState(
                last_psi=self._saved_operator_state.get("last_psi", self.state.Ψ),
                last_delta=self._saved_operator_state.get("last_delta", self.state.Δ),
            ),
            experimental_mode=self.experimental_mode,
        )

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _load_state(self) -> InterpreterState:
        try:
            if os.path.isdir(self.state_file):
                raise ValueError(f"State file path is a directory: {self.state_file}")

            if os.path.exists(self.state_file):
                with open(self.state_file, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                saved = raw.pop("_grammar_state", {})
                state = InterpreterState(**raw)
                self._saved_operator_state = {key: float(saved[key]) for key in ("last_psi", "last_delta") if key in saved}
                return state

        except Exception as e:
            print(f"[RHEA] State load failed, initializing fresh state. Reason: {e}")

        return InterpreterState()

    def save_state(self) -> None:
        try:
            parent = os.path.dirname(self.state_file)
            if parent:
                os.makedirs(parent, exist_ok=True)

            with open(self.state_file, "w", encoding="utf-8") as f:
                payload = asdict(self.state)
                payload["_grammar_state"] = {
                    "last_psi": self.grammar.state.last_psi,
                    "last_delta": self.grammar.state.last_delta,
                }
                json.dump(payload, f, indent=2, ensure_ascii=False)

        except Exception as e:
            print(f"[RHEA] Failed to save state: {e}")

    def _append_history(self, entry: Any) -> None:
        self.state.history.append(entry)

        try:
            parent = os.path.dirname(self.history_file)
            if parent:
                os.makedirs(parent, exist_ok=True)

            if os.path.isdir(self.history_file):
                raise ValueError(f"History file path is a directory: {self.history_file}")

            with open(self.history_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")

        except Exception as e:
            print(f"[RHEA] Failed to append history: {e}")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def parse(self, expr: str) -> Any:
        return self.parser.parse(expr)

    def execute(self, expr_or_ast: Any) -> Any:
        ast_node = expr_or_ast if not isinstance(expr_or_ast, str) else self.parse(expr_or_ast)
        self._authority_check(ast_node)
        self._experimental_check(ast_node)

        result = self._eval(ast_node)
        self.state.output = result
        self.state.health = self.grammar.Health(self.state.τ, self.state.Δ)

        entry = {
            "time": _now(),
            "expr": expr_or_ast if isinstance(expr_or_ast, str) else rum_ast_to_dict(ast_node),
            "result": self._json_safe(result),
            "experimental_mode": self.experimental_mode,
            "state": {
                "Ψ": self.state.Ψ,
                "Φ": self.state.Φ,
                "Δ": self.state.Δ,
                "τ": self.state.τ,
                "ε": self.state.ε,
                "γ": self.state.γ,
                "pmr": self.state.pmr,
                "health": self.state.health,
            },
        }
        self._append_history(entry)
        return result

    def inspect_state(self) -> Dict[str, Any]:
        out = asdict(self.state)
        out["experimental_mode"] = self.experimental_mode
        out["log_dir"] = self.log_dir
        out["state_file"] = self.state_file
        out["history_file"] = self.history_file
        return out

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------

    def _eval(self, node: Any) -> Any:
        if node is None or isinstance(node, (int, float, bool, str)):
            return node

        if not isinstance(node, RUMNode):
            raise TypeError(f"Unsupported AST node type: {type(node)!r}")

        if node.glyph == "if":
            cond_expr, then_branch, else_branch = node.args
            condition = self._eval_condition(cond_expr)
            result = self._eval(then_branch if condition else else_branch)
            return self._eval_chain(node, result)

        if node.glyph == "Loop":
            count, body = node.args
            count = int(count)
            last_result: Any = None
            for _ in range(count):
                last_result = self._eval(body)
            return self._eval_chain(node, last_result)

        result = self._execute_glyph(node.glyph, node.args)
        return self._eval_chain(node, result)

    def _eval_chain(self, node: RUMNode, current_result: Any) -> Any:
        if node.chain is None:
            return current_result
        return self._eval(node.chain)

    def _eval_condition(self, expr: str) -> bool:
        env = {
            "Ψ": self.state.Ψ,
            "Φ": self.state.Φ,
            "Δ": self.state.Δ,
            "τ": self.state.τ,
            "ε": self.state.ε,
            "μ": self.state.μ,
            "σ": self.state.σ,
            "health": self.state.health,
        }

        try:
            tree = ast.parse(expr, mode="eval")
            evaluator = SafeConditionEvaluator(env)
            return bool(evaluator.visit(tree))
        except Exception as e:
            raise ValueError(f"Invalid conditional expression: {expr!r}") from e

    def _execute_glyph(self, glyph: str, args: List[Any]) -> Any:
        resolved = [self._eval(a) for a in args]

        # ---------------- Stable default path ----------------

        if glyph == "Ψ":
            value = float(resolved[0]) if resolved else float(self.state.signal)
            out = self.grammar.Psi(value)
            self.state.Ψ = out
            return out

        if glyph == "Φ":
            if len(resolved) == 0:
                out = self.grammar.Equilibrium(self.state.Ψ, self.state.Φ, 0.5)
            elif len(resolved) == 1:
                out = self.grammar.Equilibrium(self.state.Ψ, resolved[0], 0.5)
            else:
                out = self.grammar.Equilibrium(resolved[0], resolved[1], 0.5)
            if isinstance(out, (int, float)):
                self.state.Φ = float(out)
            return out

        if glyph == "Δ":
            if len(resolved) == 0:
                out = self.grammar.Delta(self.state.Ψ)
            elif len(resolved) == 1:
                out = self.grammar.Delta(resolved[0])
            else:
                out = self.grammar.Delta(resolved[0], prev=float(resolved[1]))

            self.state.Δ = float(out)
            self.state.ε = min(1.0, self.state.Δ)

            if self.grammar.EntropyClass(self.state.Δ) == "spike":
                self._reseal("entropy spike")
            return out

        if glyph == "⚖":
            amount = float(resolved[0]) if resolved else 0.01
            self.state.τ = self.grammar.TrustGain(self.state.τ, amount=amount)
            return self.state.τ

        if glyph == "⸸":
            amount = float(resolved[0]) if resolved else 0.02
            self.state.τ = self.grammar.TrustLoss(self.state.τ, amount=amount)
            if self.state.τ < self.grammar.state.trust_floor:
                self._reseal("trust collapse")
            return self.state.τ

        if glyph == "⧊":
            x_bar = float(resolved[0]) if resolved else self.state.Ψ
            sigma = float(resolved[1]) if len(resolved) > 1 else self.state.σ
            self.state.μ = self.grammar.Bayes(self.state.μ, self.state.σ, x_bar, sigma)
            return self.state.μ

        if glyph in {"♻", "⌬"}:
            pmr = self.grammar.PMR(
                self.state.Ψ,
                self.state.Φ,
                self.state.Δ,
                self.state.τ,
                self.state.μ,
                self.state.σ,
            )
            self.state.Ω.append(float(pmr))
            return pmr

        if glyph == "✫":
            return {
                "time": _now(),
                "Ψ": self.state.Ψ,
                "Φ": self.state.Φ,
                "Δ": self.state.Δ,
                "τ": self.state.τ,
                "ε": self.state.ε,
                "μ": self.state.μ,
                "σ": self.state.σ,
                "health": self.state.health,
            }

        if glyph == "☣":
            reason = str(resolved[0]) if resolved else "explicit entropy trigger"
            self._reseal(reason)
            return None

        if glyph == "⌘":
            mode = str(resolved[0]) if resolved else "locked"
            self.state.pmr = mode
            return mode

        if glyph == "🧠":
            self.state.health = self.grammar.Health(self.state.τ, self.state.Δ)
            if resolved and isinstance(resolved[0], (int, float)):
                self.state.Ω.append(float(resolved[0]))
            return self.state.health

        if glyph == "⭸":
            depth = int(resolved[0]) if resolved else 1
            return self.grammar.Recursion(self.state.Ψ, depth=depth)

        if glyph == "♇":
            if resolved:
                self.state.τ = self.grammar.TrustGain(self.state.τ, amount=float(resolved[0]))
            self.state.Φ = self.state.Ψ
            return {"trust": self.state.τ, "phase": self.state.Φ}

        if glyph == "⌁":
            return self.state.Ω[-1] if self.state.Ω else self.state.Ψ

        if glyph == "⧜":
            self.state.Φ = 0.0
            self.state.Δ = 0.0
            self.state.ε = 0.0
            return "reset"

        if glyph == "⎌":
            self._reseal(str(resolved[0]) if resolved else "reseal")
            return "sealed"

        # ---------------- Experimental / gated path ----------------

        if glyph == "⚙":
            value = float(resolved[0]) if resolved else self.state.Ψ
            gain = float(resolved[1]) if len(resolved) > 1 else 1.0
            out = self.grammar.Psi(value, gain=gain)
            self.state.Ψ = out
            return out

        if glyph == "⧖":
            balance = float(resolved[0]) if resolved else 0.5
            out = self.grammar.Equilibrium(self.state.Φ, self.state.Δ, balance=balance)
            if isinstance(out, (int, float)):
                self.state.Φ = float(out)
            return out

        if glyph == "∇":
            out = self.grammar.Delta(self.state.Φ, prev=self.state.Ψ, curvature=False)
            self.state.Δ = float(out)
            return out

        if glyph == "🜂":
            out = self.grammar.Lambda(resolved[0] if resolved else self.state.Ψ)
            self.state.Ψ = float(out)
            return out

        if glyph == "🪐":
            self.state.pmr = "macro_cycle"
            return self.state.pmr

        if glyph == "⧩":
            payload = resolved[0] if resolved else self.state.output
            if isinstance(payload, (int, float)):
                self.state.Ω.append(float(payload))
            else:
                self.state.Ω.append(float(len(self.state.Ω)))
            return payload

        if glyph == "🧩":
            self.state.pmr = "locked"
            return "locked"

        if glyph == "⭓":
            return resolved[0] if resolved else True

        if glyph == "✦":
            return {
                "entropy_class": self.grammar.EntropyClass(self.state.Δ),
                "health": self.state.health,
                "trust": self.state.τ,
            }

        if glyph.startswith("✪G"):
            idx = int(glyph.replace("✪G", ""))
            base = self.state.Ψ if not resolved else float(resolved[0])
            out = self.grammar.Equilibrium(base, idx / 11.0, balance=0.7)
            if isinstance(out, (int, float)):
                self.state.Φ = float(out)
            return out

        if glyph == "<VAULTKEY>":
            return {"vault": resolved[0] if resolved else None}

        raise ValueError(f"Unsupported glyph execution: {glyph}")

    # ------------------------------------------------------------------
    # Policy
    # ------------------------------------------------------------------

    def _authority_check(self, ast_node: Any) -> None:
        if ast_node is None or isinstance(ast_node, (int, float, bool, str)):
            return

        if isinstance(ast_node, RUMNode):
            if ast_node.glyph == "⭸" and self.state.τ < 0.50:
                raise PermissionError("Insufficient trust for ⭸ recursion command.")
            for arg in ast_node.args:
                self._authority_check(arg)
            if ast_node.chain is not None:
                self._authority_check(ast_node.chain)

    def _experimental_check(self, ast_node: Any) -> None:
        if ast_node is None or isinstance(ast_node, (int, float, bool, str)):
            return

        if isinstance(ast_node, RUMNode):
            if ast_node.glyph in EXPERIMENTAL_GLYPHS and not self.experimental_mode:
                raise PermissionError(
                    f"Glyph {ast_node.glyph} is disabled in stable binary mode."
                )
            for arg in ast_node.args:
                self._experimental_check(arg)
            if ast_node.chain is not None:
                self._experimental_check(ast_node.chain)

    def _reseal(self, reason: str) -> None:
        self.state.γ = "sealed"
        self.state.τ = self.grammar.TrustLoss(self.state.τ, amount=0.15)
        self.state.Φ = 0.0
        self.state.Δ = 0.0
        self.state.ε = 0.0
        self.state.Ω = []
        self._append_history(
            {
                "time": _now(),
                "event": "RESEAL",
                "reason": reason,
            }
        )

    def _json_safe(self, value: Any) -> Any:
        try:
            json.dumps(value, ensure_ascii=False)
            return value
        except Exception:
            return repr(value)

    # ------------------------------------------------------------------
    # REPL
    # ------------------------------------------------------------------

    def repl(self) -> None:
        mode = "EXPERIMENTAL" if self.experimental_mode else "STABLE"
        print(f"🧠 RHEA-UCM Canonical Interpreter [{mode}] — type 'exit' to quit")

        while True:
            try:
                expr = input("RUM > ").strip()

                if expr.lower() in {"exit", "quit"}:
                    self.save_state()
                    print("State saved.")
                    break

                if expr == "state":
                    print(json.dumps(self.inspect_state(), indent=2, ensure_ascii=False))
                    continue

                if expr == "history":
                    for item in self.state.history[-20:]:
                        print(item)
                    continue

                if expr.startswith("set "):
                    _, key, raw = expr.split(maxsplit=2)
                    setattr(self.state, key, self._coerce_value(raw))
                    print(f"{key} = {getattr(self.state, key)!r}")
                    continue

                if expr == "mode":
                    print("experimental_mode =", self.experimental_mode)
                    continue

                result = self.execute(expr)
                print("→", result)

            except RUMSyntaxError as e:
                print("Syntax error:", e)
            except Exception as e:
                print("Error:", e)

    def _coerce_value(self, raw: str) -> Any:
        try:
            if "." in raw or "e" in raw.lower():
                return float(raw)
            return int(raw)
        except ValueError:
            if raw.lower() == "true":
                return True
            if raw.lower() == "false":
                return False
            return raw


if __name__ == "__main__":
    RHEAInterpreter(log_dir="logs", experimental_mode=False).repl()
