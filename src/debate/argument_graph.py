"""
Argument Graph — Formal argumentation framework based on Dung's theory.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class RelationType(Enum):
    ATTACKS = "attacks"
    SUPPORTS = "supports"
    UNDERCUTS = "undercuts"


@dataclass
class Argument:
    id: str
    agent: str
    claim: str
    evidence: str = ""
    strength: float = 0.5  # 0.0 - 1.0
    round_num: int = 0


@dataclass
class Relation:
    source_id: str
    target_id: str
    relation_type: RelationType
    strength: float = 0.5


class ArgumentGraph:
    """
    Implements Dung's Abstract Argumentation Framework.
    Tracks attack/support relations between arguments and computes extensions.
    """

    def __init__(self):
        self.arguments: dict[str, Argument] = {}
        self.relations: list[Relation] = []

    def add_argument(self, arg: Argument):
        self.arguments[arg.id] = arg

    def add_relation(self, source_id: str, target_id: str, 
                     relation_type: RelationType, strength: float = 0.5):
        self.relations.append(Relation(source_id, target_id, relation_type, strength))

    def get_attackers(self, arg_id: str) -> list[str]:
        return [r.source_id for r in self.relations 
                if r.target_id == arg_id and r.relation_type == RelationType.ATTACKS]

    def get_supporters(self, arg_id: str) -> list[str]:
        return [r.source_id for r in self.relations 
                if r.target_id == arg_id and r.relation_type == RelationType.SUPPORTS]

    def is_acceptable(self, arg_id: str, extension: set[str]) -> bool:
        """Check if argument is acceptable w.r.t. an extension (defended by the extension)."""
        attackers = self.get_attackers(arg_id)
        for attacker in attackers:
            # Each attacker must itself be attacked by something in the extension
            defender_found = any(
                r.source_id in extension
                for r in self.relations
                if r.target_id == attacker and r.relation_type == RelationType.ATTACKS
            )
            if not defender_found:
                return False
        return True

    def grounded_extension(self) -> set[str]:
        """Compute the grounded extension (most skeptical)."""
        extension: set[str] = set()
        changed = True

        while changed:
            changed = False
            for arg_id in self.arguments:
                if arg_id not in extension and self.is_acceptable(arg_id, extension):
                    extension.add(arg_id)
                    changed = True

        return extension

    def preferred_extensions(self) -> list[set[str]]:
        """Compute preferred extensions (maximal admissible sets)."""
        all_args = set(self.arguments.keys())
        admissible_sets = []

        def is_admissible(s: set[str]) -> bool:
            # Conflict-free
            for a in s:
                for b in s:
                    if a != b and any(
                        r.source_id == a and r.target_id == b and r.relation_type == RelationType.ATTACKS
                        for r in self.relations
                    ):
                        return False
            # Each member is acceptable
            return all(self.is_acceptable(a, s) for a in s)

        # Generate power set (limited for performance)
        args_list = list(all_args)
        n = min(len(args_list), 15)  # Cap for performance
        for i in range(1 << n):
            subset = {args_list[j] for j in range(n) if i & (1 << j)}
            if is_admissible(subset):
                admissible_sets.append(subset)

        # Filter maximal
        preferred = []
        for s in admissible_sets:
            if not any(s < other for other in admissible_sets):
                preferred.append(s)

        return preferred if preferred else [set()]

    def argument_strength_ranking(self) -> list[tuple[str, float]]:
        """Rank arguments by computed strength considering attacks and supports."""
        scores = {}
        for arg_id, arg in self.arguments.items():
            base_score = arg.strength
            attack_penalty = sum(
                r.strength * self.arguments.get(r.source_id, Argument(id="", agent="", claim="")).strength
                for r in self.relations
                if r.target_id == arg_id and r.relation_type == RelationType.ATTACKS
            )
            support_bonus = sum(
                r.strength * self.arguments.get(r.source_id, Argument(id="", agent="", claim="")).strength
                for r in self.relations
                if r.target_id == arg_id and r.relation_type == RelationType.SUPPORTS
            )
            scores[arg_id] = max(0, base_score - attack_penalty * 0.3 + support_bonus * 0.2)

        return sorted(scores.items(), key=lambda x: x[1], reverse=True)

    def to_dict(self) -> dict:
        return {
            "arguments": {k: {"agent": v.agent, "claim": v.claim, "strength": v.strength} 
                          for k, v in self.arguments.items()},
            "relations": [{"source": r.source_id, "target": r.target_id, 
                           "type": r.relation_type.value, "strength": r.strength}
                          for r in self.relations],
        }
