from __future__ import annotations

import logging

import discord
from discord.ext import commands

from src.commands.tldr import TLDRCommands
from src.config import Settings
from src.services.summarizer import create_provider

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


class TLDRBot(commands.Bot):
    def __init__(self, settings: Settings) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)
        self.settings = settings

    async def setup_hook(self) -> None:
        await self.add_cog(
            TLDRCommands(self.settings, create_provider(self.settings))
        )
        if self.settings.discord_guild_id:
            guild = discord.Object(id=self.settings.discord_guild_id)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()


def main() -> None:
    settings = Settings.from_env()
    TLDRBot(settings).run(settings.discord_bot_token, log_handler=None)


if __name__ == "__main__":
    main()
