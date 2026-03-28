"""Transcript Generator — Formats debate output."""

from datetime import datetime


class TranscriptGenerator:
    def generate(self, transcript, format="markdown") -> str:
        if format == "markdown":
            return self._markdown(transcript)
        return str(transcript)

    def _markdown(self, t) -> str:
        lines = [
            f"# 🎭 DebateForge Transcript",
            f"## Topic: {t.topic}",
            f"**Format:** {t.format} | **Agents:** {', '.join(t.agents)}",
            f"**Started:** {t.started_at} | **Ended:** {t.ended_at}",
            "",
            "---",
        ]

        for round_data in t.rounds:
            phase = round_data["phase"].replace("_", " ").title()
            lines.append(f"\n## 📌 {phase}\n")
            for arg in round_data.get("arguments", []):
                lines.append(f"### 🗣️ {arg['agent']}")
                lines.append(f"*Type: {arg.get('type', 'argument')}*\n")
                lines.append(arg.get("content", ""))
                lines.append("")

        if t.votes:
            lines.append("\n## 🗳️ Votes\n")
            for vote in t.votes:
                lines.append(f"**{vote['agent']}:** {vote.get('vote_raw', 'N/A')}")
                lines.append("")

        if t.metadata:
            lines.append(f"\n---\n*Total arguments: {t.metadata.get('total_arguments', 0)}*")

        return "\n".join(lines)
