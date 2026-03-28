# 🎭 DebateForge — Multi-Agent LLM Debate System

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![LLM](https://img.shields.io/badge/LLM-Multi--Agent-purple)
![Status](https://img.shields.io/badge/Status-Production--Ready-brightgreen)

> **Fusion: LLM + Game Theory + Argumentation Frameworks**

A sophisticated multi-agent debate system where multiple LLM agents with distinct personas, expertise domains, and argumentation styles engage in structured debates. The system uses formal argumentation theory (Dung's framework), voting mechanisms, and synthesis to reach well-reasoned conclusions.

---

## 🏗️ Architecture

```
┌────────────────────────────────────────────────────┐
│                   DebateForge                       │
├────────────────────────────────────────────────────┤
│                 Debate Orchestrator                 │
│  ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │ Moderator│ │Round Mgr │ │ Consensus Engine │   │
│  └──────────┘ └──────────┘ └──────────────────┘   │
├────────────────────────────────────────────────────┤
│                  Agent Pool                        │
│  ┌─────────┐ ┌──────────┐ ┌──────┐ ┌──────────┐  │
│  │ Advocate │ │ Skeptic  │ │Expert│ │Synthesizr│  │
│  └─────────┘ └──────────┘ └──────┘ └──────────┘  │
├────────────────────────────────────────────────────┤
│  Argumentation Framework │ Voting │ Transcript    │
└────────────────────────────────────────────────────┘
```

## ✨ Features

- **Dynamic Agent Personas** — Create agents with custom expertise, bias, argumentation style
- **Structured Debate Rounds** — Opening, rebuttal, cross-examination, closing
- **Argumentation Framework** — Dung's abstract argumentation with attack/support relations
- **Consensus Detection** — Automatic convergence detection using semantic similarity
- **Vote Aggregation** — Multiple voting mechanisms (majority, Borda count, approval)
- **Debate Transcripts** — Full markdown transcripts with argument graphs
- **Real-time WebSocket API** — Watch debates unfold in real-time

## 🚀 Quick Start

```bash
pip install -r requirements.txt
cp config/config.example.yaml config/config.yaml

# Run a debate
python -m src.main debate \
  --topic "Should AI systems be open-sourced?" \
  --agents 4 \
  --rounds 3 \
  --format structured

# Custom agents
python -m src.main debate \
  --topic "Is quantum computing overhyped?" \
  --agent-config config/agents.yaml
```

## 📦 Project Structure

```
DebateForge/
├── src/
│   ├── main.py                 # CLI entry point
│   ├── agents/
│   │   ├── base_agent.py       # Abstract agent class
│   │   ├── persona_agent.py    # LLM agent with persona
│   │   ├── moderator.py        # Debate moderator agent
│   │   └── agent_factory.py    # Dynamic agent creation
│   ├── debate/
│   │   ├── orchestrator.py     # Manages debate flow
│   │   ├── round_manager.py    # Round-by-round control
│   │   └── argument_graph.py   # Argumentation framework
│   ├── consensus/
│   │   ├── detector.py         # Convergence detection
│   │   └── voting.py           # Vote aggregation
│   └── output/
│       └── transcript.py       # Report generation
├── config/
├── tests/
├── requirements.txt
└── LICENSE
```

## 📄 License
MIT License
