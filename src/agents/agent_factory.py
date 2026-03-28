"""
Agent Factory — Dynamic creation of debate agents with diverse perspectives.
"""

import random
from .persona_agent import PersonaAgent, AgentPersona, ArgumentationStyle


class AgentFactory:
    """Creates diverse panels of debate agents."""

    PERSONA_TEMPLATES = [
        {"name": "Dr. Evidence", "expertise": ["data science", "statistics", "empirical research"],
         "style": ArgumentationStyle.ANALYTICAL, "backstory": "A data scientist who believes every claim must be backed by evidence."},
        {"name": "Prof. Ethics", "expertise": ["philosophy", "ethics", "social impact"],
         "style": ArgumentationStyle.SOCRATIC, "backstory": "A moral philosopher who interrogates the ethical implications of every position."},
        {"name": "Judge Logic", "expertise": ["formal logic", "critical thinking", "law"],
         "style": ArgumentationStyle.ADVERSARIAL, "backstory": "A retired judge who demands logical rigor and identifies fallacies."},
        {"name": "Maya Consensus", "expertise": ["diplomacy", "mediation", "systems thinking"],
         "style": ArgumentationStyle.COLLABORATIVE, "backstory": "A mediator who finds common ground and synthesizes diverse views."},
        {"name": "Rex Contrarian", "expertise": ["history", "political science", "skepticism"],
         "style": ArgumentationStyle.DEVIL_ADVOCATE, "backstory": "A historian who challenges conventional wisdom with historical parallels."},
        {"name": "Dr. Narrative", "expertise": ["communications", "psychology", "storytelling"],
         "style": ArgumentationStyle.RHETORICAL, "backstory": "A communications expert who uses compelling narratives and human stories."},
        {"name": "Prof. Tech", "expertise": ["computer science", "AI", "engineering"],
         "style": ArgumentationStyle.ANALYTICAL, "backstory": "A technologist who evaluates feasibility and technical implications."},
        {"name": "Dr. Economy", "expertise": ["economics", "finance", "market dynamics"],
         "style": ArgumentationStyle.ANALYTICAL, "backstory": "An economist who analyzes cost-benefit and market implications."},
    ]

    def create_diverse_panel(self, topic: str, count: int = 4, llm_client=None) -> list[PersonaAgent]:
        """Create a diverse panel of agents for the given topic."""
        templates = random.sample(self.PERSONA_TEMPLATES, min(count, len(self.PERSONA_TEMPLATES)))
        biases = ["pro", "against", "neutral"]
        agents = []

        for i, template in enumerate(templates):
            bias = biases[i % len(biases)]
            persona = AgentPersona(
                name=template["name"],
                expertise=template["expertise"],
                style=template["style"],
                bias=bias,
                backstory=template["backstory"],
            )
            agents.append(PersonaAgent(persona=persona, llm_client=llm_client))

        return agents

    def create_from_config(self, config: dict, llm_client=None) -> list[PersonaAgent]:
        """Create agents from a YAML config."""
        agents = []
        for agent_cfg in config.get("agents", []):
            style = ArgumentationStyle(agent_cfg.get("style", "analytical"))
            persona = AgentPersona(
                name=agent_cfg["name"],
                expertise=agent_cfg.get("expertise", []),
                style=style,
                bias=agent_cfg.get("bias", "neutral"),
                backstory=agent_cfg.get("backstory", ""),
                temperature=agent_cfg.get("temperature", 0.7),
            )
            agents.append(PersonaAgent(persona=persona, llm_client=llm_client))
        return agents
