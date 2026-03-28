"""
Debate Orchestrator — Manages the full debate lifecycle.
"""

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

logger = logging.getLogger("DebateForge.Orchestrator")


@dataclass
class DebateTranscript:
    topic: str
    format: str
    agents: list[str]
    rounds: list[dict] = field(default_factory=list)
    consensus: Optional[dict] = None
    votes: list[dict] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    started_at: str = ""
    ended_at: str = ""


class DebateOrchestrator:
    """Orchestrates multi-agent debates with structured rounds."""

    def __init__(self, topic: str, agents: list, rounds: int = 3,
                 debate_format: str = "structured", consensus_threshold: float = 0.75):
        self.topic = topic
        self.agents = agents
        self.num_rounds = rounds
        self.debate_format = debate_format
        self.consensus_threshold = consensus_threshold
        self.history: list[dict] = []

    async def run(self) -> DebateTranscript:
        """Execute the full debate."""
        transcript = DebateTranscript(
            topic=self.topic,
            format=self.debate_format,
            agents=[a.persona.name for a in self.agents],
            started_at=datetime.now().isoformat(),
        )

        logger.info(f"Starting debate: '{self.topic}' with {len(self.agents)} agents")

        # Phase 1: Opening Statements
        opening_round = {"phase": "opening", "arguments": []}
        for agent in self.agents:
            argument = await agent.generate_opening(self.topic)
            opening_round["arguments"].append(argument)
            self.history.append(argument)
            logger.info(f"[Opening] {agent.persona.name} delivered opening statement")
        transcript.rounds.append(opening_round)

        # Phase 2: Debate Rounds (rebuttals)
        for round_num in range(1, self.num_rounds + 1):
            round_data = {"phase": f"round_{round_num}", "arguments": []}

            if self.debate_format == "structured":
                # Each agent rebuts the others
                for agent in self.agents:
                    other_args = [a for a in self.history if a["agent"] != agent.persona.name]
                    rebuttal = await agent.generate_rebuttal(self.topic, other_args)
                    round_data["arguments"].append(rebuttal)
                    self.history.append(rebuttal)

            elif self.debate_format == "socratic":
                # Agents cross-examine each other
                import random
                shuffled = list(self.agents)
                random.shuffle(shuffled)
                for i, agent in enumerate(shuffled):
                    target = shuffled[(i + 1) % len(shuffled)]
                    target_args = [a for a in self.history if a["agent"] == target.persona.name]
                    cross_exam = await agent.generate_cross_examination(
                        self.topic, target.persona.name, target_args
                    )
                    round_data["arguments"].append(cross_exam)
                    self.history.append(cross_exam)

            else:  # free format
                for agent in self.agents:
                    rebuttal = await agent.generate_rebuttal(self.topic, self.history[-10:])
                    round_data["arguments"].append(rebuttal)
                    self.history.append(rebuttal)

            transcript.rounds.append(round_data)
            logger.info(f"Round {round_num} complete")

        # Phase 3: Closing Statements
        closing_round = {"phase": "closing", "arguments": []}
        for agent in self.agents:
            closing = await agent.generate_closing(self.topic, self.history)
            closing_round["arguments"].append(closing)
            self.history.append(closing)
        transcript.rounds.append(closing_round)

        # Phase 4: Voting
        positions = list(set(a.persona.bias for a in self.agents if a.persona.bias != "neutral"))
        if not positions:
            positions = ["for", "against"]
        for agent in self.agents:
            vote = await agent.vote(self.topic, positions)
            transcript.votes.append(vote)

        transcript.ended_at = datetime.now().isoformat()
        transcript.metadata = {
            "total_arguments": len(self.history),
            "rounds_completed": self.num_rounds,
        }

        return transcript
