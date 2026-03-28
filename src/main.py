"""
DebateForge — Multi-Agent LLM Debate System
Main entry point and CLI interface.
"""

import click
import asyncio
import yaml
from pathlib import Path
from typing import Optional

from .agents.agent_factory import AgentFactory
from .debate.orchestrator import DebateOrchestrator
from .output.transcript import TranscriptGenerator


@click.group()
def cli():
    """DebateForge — Multi-Agent LLM Debate System"""
    pass


@cli.command()
@click.option("--topic", "-t", required=True, help="Debate topic")
@click.option("--agents", "-a", default=4, help="Number of agents")
@click.option("--rounds", "-r", default=3, help="Number of debate rounds")
@click.option("--format", "fmt", type=click.Choice(["structured", "free", "socratic"]), default="structured")
@click.option("--agent-config", default=None, help="Custom agent config file")
@click.option("--output", "-o", default=None, help="Output file for transcript")
@click.option("--consensus-threshold", default=0.75, help="Consensus agreement threshold")
def debate(topic, agents, rounds, fmt, agent_config, output, consensus_threshold):
    """Start a structured multi-agent debate."""
    click.echo(f"🎭 DebateForge — Starting debate on: '{topic}'")
    click.echo(f"   Agents: {agents} | Rounds: {rounds} | Format: {fmt}")

    async def _run():
        factory = AgentFactory()

        if agent_config:
            with open(agent_config) as f:
                config = yaml.safe_load(f)
            debate_agents = factory.create_from_config(config)
        else:
            debate_agents = factory.create_diverse_panel(topic, count=agents)

        orchestrator = DebateOrchestrator(
            topic=topic,
            agents=debate_agents,
            rounds=rounds,
            debate_format=fmt,
            consensus_threshold=consensus_threshold,
        )

        transcript = await orchestrator.run()

        generator = TranscriptGenerator()
        report = generator.generate(transcript, format="markdown")

        if output:
            Path(output).write_text(report)
            click.echo(f"📝 Transcript saved to {output}")
        else:
            click.echo(report)

    asyncio.run(_run())


if __name__ == "__main__":
    cli()
