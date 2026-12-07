import asyncio
import json
import subprocess
import sys
from pathlib import Path

import discord


@discord.app_commands.command()
async def profile(interaction: discord.Interaction):
    """Fetches the Endfield profile card."""
    await interaction.response.defer(thinking=True)

    project_dir = Path(__file__).resolve().parents[1]
    fetch_script = project_dir / "tools" / "fetch.py"

    result = await asyncio.to_thread(
        subprocess.run,
        [sys.executable, str(fetch_script)],
        cwd=project_dir,
        capture_output=True,
        text=True,
        timeout=60,
    )

    if result.returncode != 0:
        await interaction.followup.send(
            f"Failed to fetch profile:\n```text\n{result.stderr[-1900:]}\n```"
        )
        return

    card_path = project_dir / "card.json"
    with card_path.open("r", encoding="utf-8") as f:
        card_data = json.load(f)
    profile_embed = discord.Embed(title="Mystic's Endfield Profile picture")
    profile_embed.set_image(url=card_data["data"]["detail"]["base"]["avatarUrl"])
    await interaction.followup.send(embed=profile_embed)
