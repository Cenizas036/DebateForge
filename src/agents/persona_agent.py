"""
Persona Agent — LLM agent with configurable persona, expertise, and argumentation style.
"""

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum

logger = logging.getLogger("DebateForge.Agent")


class ArgumentationStyle(Enum):
    ANALYTICAL = "analytical"        # Data-driven, logical
    RHETORICAL = "rhetorical"        # Persuasive, emotional appeals
    SOCRATIC = "socratic"            # Question-based, dialectic
    ADVERSARIAL = "adversarial"      # Challenge-focused
    COLLABORATIVE = "collaborative"  # Consensus-seeking
    DEVIL_ADVOCATE = "devil_advocate" # Contrarian


@dataclass
class AgentPersona:
    name: str
    expertise: list[str]
    style: ArgumentationStyle
    bias: str = "neutral"  # "pro", "against", "neutral"
    temperature: float = 0.7
    system_prompt: str = ""
    backstory: str = ""

    def build_system_prompt(self, topic: str) -> str:
        expertise_str = ", ".join(self.expertise)
        style_desc = {
            ArgumentationStyle.ANALYTICAL: "Use data, logic, and evidence-based reasoning. Cite studies and statistics.",
            ArgumentationStyle.RHETORICAL: "Use compelling narratives, emotional appeals, and vivid examples.",
            ArgumentationStyle.SOCRATIC: "Ask probing questions to expose weaknesses in arguments.",
            ArgumentationStyle.ADVERSARIAL: "Aggressively challenge opposing viewpoints with counterexamples.",
            ArgumentationStyle.COLLABORATIVE: "Build on others' arguments, find common ground, synthesize positions.",
            ArgumentationStyle.DEVIL_ADVOCATE: "Take the contrarian position. Challenge even positions you might agree with.",
        }

        return f"""You are {self.name}, a debate participant with deep expertise in {expertise_str}.

Your argumentation style: {style_desc.get(self.style, 'Balanced and thoughtful.')}

Background: {self.backstory or 'A seasoned expert in your field.'}

Position bias: {self.bias} on the topic "{topic}"

Rules:
1. Stay in character at all times
2. Reference your expertise areas when making arguments
3. Engage with other agents' specific points — don't just restate your position
4. Acknowledge strong counterarguments even if you disagree
5. Keep responses focused and concise (max 300 words per turn)
6. Structure arguments with clear claims, evidence, and reasoning"""


class PersonaAgent:
    """LLM-powered debate agent with a configurable persona."""

    def __init__(self, persona: AgentPersona, llm_client=None):
        self.persona = persona
        self.llm = llm_client
        self.argument_history: list[dict] = []
        self.stance_score: float = 0.0  # -1.0 (against) to 1.0 (pro)
        self._context_window: list[dict] = []

    async def generate_opening(self, topic: str) -> dict:
        """Generate opening statement."""
        system = self.persona.build_system_prompt(topic)
        prompt = f"""Topic for debate: "{topic}"

Deliver your opening statement. Present your initial position with your strongest arguments.
Structure: 1) State your position clearly, 2) Present 2-3 key arguments with evidence, 3) Preview your main thesis."""

        response = await self._generate(system, prompt)
        argument = {
            "agent": self.persona.name,
            "round": "opening",
            "type": "opening_statement",
            "content": response,
            "arguments_made": [],
        }
        self.argument_history.append(argument)
        return argument

    async def generate_rebuttal(self, topic: str, opponent_arguments: list[dict]) -> dict:
        """Generate rebuttal to opponent arguments."""
        system = self.persona.build_system_prompt(topic)

        opponents_text = ""
        for arg in opponent_arguments[-5:]:
            opponents_text += f"\n{arg['agent']} said: {arg['content'][:500]}\n"

        prompt = f"""Topic: "{topic}"

Previous arguments from other debaters:
{opponents_text}

Respond with a rebuttal. You must:
1. Directly address at least 2 specific points made by opponents
2. Provide counterevidence or counter-reasoning
3. Strengthen your own position with new arguments
4. Identify any logical fallacies in opponents' reasoning"""

        response = await self._generate(system, prompt)
        argument = {
            "agent": self.persona.name,
            "round": "rebuttal",
            "type": "rebuttal",
            "content": response,
            "responding_to": [a["agent"] for a in opponent_arguments[-3:]],
        }
        self.argument_history.append(argument)
        return argument

    async def generate_cross_examination(self, topic: str, target_agent: str, target_arguments: list[dict]) -> dict:
        """Generate cross-examination questions."""
        system = self.persona.build_system_prompt(topic)

        target_text = "\n".join(a["content"][:300] for a in target_arguments[-3:])
        prompt = f"""Topic: "{topic}"

You are cross-examining {target_agent}. Their arguments so far:
{target_text}

Generate 3 pointed cross-examination questions that:
1. Expose potential weaknesses or inconsistencies
2. Force clarification of vague claims
3. Challenge underlying assumptions"""

        response = await self._generate(system, prompt)
        return {
            "agent": self.persona.name,
            "round": "cross_examination",
            "type": "cross_examination",
            "content": response,
            "target": target_agent,
        }

    async def generate_closing(self, topic: str, full_debate_history: list[dict]) -> dict:
        """Generate closing statement."""
        system = self.persona.build_system_prompt(topic)

        summary = "\n".join(
            f"[{a['agent']}] ({a.get('type', 'argument')}): {a['content'][:200]}..."
            for a in full_debate_history[-10:]
        )

        prompt = f"""Topic: "{topic}"

Debate summary:
{summary}

Deliver your closing statement. You must:
1. Summarize the key points of contention
2. Explain why your position has been strengthened through the debate
3. Acknowledge the strongest opposing argument and explain why yours prevails
4. Make a final compelling case for your position"""

        response = await self._generate(system, prompt)
        argument = {
            "agent": self.persona.name,
            "round": "closing",
            "type": "closing_statement",
            "content": response,
        }
        self.argument_history.append(argument)
        return argument

    async def vote(self, topic: str, positions: list[str]) -> dict:
        """Cast a vote on the debated positions."""
        system = self.persona.build_system_prompt(topic)
        positions_text = "\n".join(f"{i+1}. {p}" for i, p in enumerate(positions))

        prompt = f"""After the full debate on "{topic}", evaluate these positions:
{positions_text}

Rank them from strongest to weakest based on the arguments presented.
Provide your ranking as a JSON object: {{"ranking": [position_numbers], "confidence": 0.0-1.0, "reasoning": "brief explanation"}}
Return ONLY the JSON."""

        response = await self._generate(system, prompt)
        return {"agent": self.persona.name, "vote_raw": response}

    async def _generate(self, system_prompt: str, user_prompt: str) -> str:
        """Generate response via LLM."""
        if self.llm:
            self._context_window.append({"role": "user", "content": user_prompt})
            # Keep context window manageable
            if len(self._context_window) > 10:
                self._context_window = self._context_window[-8:]

            try:
                response = await self.llm.generate(
                    f"[System: {system_prompt}]\n\n{user_prompt}",
                    max_tokens=1000,
                    temperature=self.persona.temperature,
                )
                self._context_window.append({"role": "assistant", "content": response})
                return response
            except Exception as e:
                logger.error(f"LLM generation failed for {self.persona.name}: {e}")
                return f"[{self.persona.name} could not respond: {e}]"
        else:
            return f"[Mock response from {self.persona.name} — configure LLM for real responses]"
