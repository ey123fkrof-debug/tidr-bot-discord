from __future__ import annotations

import asyncio
import logging
import time

import discord
from discord import app_commands
from discord.ext import commands

from src.config import Settings
from src.models import SummaryResult
from src.services.fetcher import Conversation, fetch_conversation
from src.services.summarizer import LLMProvider, SummarizationError, summarize

logger = logging.getLogger(__name__)
NO_MENTIONS = discord.AllowedMentions.none()


def _trim(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def _bullet_list(items: list[str], empty: str) -> str:
    if not items:
        return empty
    return "\n".join(f"• {_trim(item, 240)}" for item in items[:8])


def build_embed(
    channel_name: str,
    result: SummaryResult,
    conversation: Conversation,
    model: str,
    elapsed_seconds: float,
) -> discord.Embed:
    title = _trim(f"TL;DR — #{channel_name}", 256)
    embed = discord.Embed(title=title, color=discord.Color.blurple())
    embed.description = _trim(result.summary, 2800)
    embed.add_field(
        name="Decisions",
        value=_trim(_bullet_list(result.decisions, "No explicit decisions made"), 800),
        inline=False,
    )
    embed.add_field(
        name="Links & Resources",
        value=_trim(_bullet_list(result.links, "No links or resources identified"), 800),
        inline=False,
    )
    embed.add_field(
        name="Open Questions",
        value=_trim(_bullet_list(result.open_questions, "No open questions identified"), 800),
        inline=False,
    )
    if conversation.start_time and conversation.end_time:
        time_range = (
            f"{conversation.start_time:%Y-%m-%d %H:%M}–"
            f"{conversation.end_time:%Y-%m-%d %H:%M} UTC"
        )
    else:
        time_range = "No messages"
    embed.add_field(
        name="Message range",
        value=f"{conversation.message_count} messages · {time_range}",
        inline=False,
    )
    embed.set_footer(
        text=f"Model: {_trim(model, 100)} · Processed in {elapsed_seconds:.1f}s"
    )
    return embed


class SummaryView(discord.ui.View):
    def __init__(
        self,
        cog: TLDRCommands,
        owner_id: int,
        channel: discord.TextChannel | discord.Thread,
        conversation: Conversation,
        model: str,
        anonymize: bool,
        is_public: bool,
    ) -> None:
        super().__init__(timeout=900)
        self.cog = cog
        self.owner_id = owner_id
        self.channel = channel
        self.conversation = conversation
        self.model = model
        self.anonymize = anonymize
        self.shared = is_public
        self.message: discord.InteractionMessage | None = None
        self._share_lock = asyncio.Lock()
        if is_public:
            self.remove_item(self.share_button)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id == self.owner_id:
            return True
        await interaction.response.send_message(
            "Only the person who requested this summary can use these buttons.",
            ephemeral=True,
        )
        return False

    @discord.ui.button(label="Share to Channel", style=discord.ButtonStyle.primary)
    async def share_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        async with self._share_lock:
            if self.shared:
                await interaction.response.send_message(
                    "This summary has already been shared.", ephemeral=True
                )
                return
            await interaction.response.defer(ephemeral=True)
            source_message = interaction.message
            if not source_message or not source_message.embeds:
                await interaction.followup.send(
                    "The summary is no longer available to share.", ephemeral=True
                )
                return
            try:
                await self.channel.send(
                    embed=source_message.embeds[0], allowed_mentions=NO_MENTIONS
                )
            except discord.HTTPException:
                logger.exception("Could not share summary to channel %s", self.channel.id)
                await interaction.followup.send(
                    "I couldn't post the summary. Please check channel permissions.",
                    ephemeral=True,
                )
                return
            self.shared = True
            button.disabled = True
            try:
                await source_message.edit(view=self)
            except discord.HTTPException:
                logger.exception("Could not update shared summary controls")
                await interaction.followup.send(
                    "Summary shared. I couldn't update the button, but it won't post duplicates.",
                    ephemeral=True,
                )
                return
            await interaction.followup.send(
                "Summary shared to the channel.", ephemeral=True
            )

    @discord.ui.button(label="Regenerate", style=discord.ButtonStyle.secondary)
    async def regenerate_button(
        self,
        interaction: discord.Interaction,
        _button: discord.ui.Button,
    ) -> None:
        await interaction.response.defer()
        try:
            started = time.perf_counter()
            result = await self.cog.summarize_lines(self.conversation.lines)
            embed = build_embed(
                self.channel.name,
                result,
                self.conversation,
                self.model,
                time.perf_counter() - started,
            )
            if interaction.message:
                await interaction.message.edit(embed=embed, view=self)
            else:
                await interaction.followup.send(
                    "The summary message is no longer available.", ephemeral=True
                )
        except SummarizationError:
            logger.exception("Could not regenerate summary")
            await interaction.followup.send(
                "The summary could not be regenerated. Please try again later.",
                ephemeral=True,
            )
        except discord.HTTPException:
            logger.exception("Could not update regenerated summary")
            await interaction.followup.send(
                "The summary was generated, but Discord couldn't update the message.",
                ephemeral=True,
            )

    async def on_timeout(self) -> None:
        for item in self.children:
            if isinstance(item, discord.ui.Button):
                item.disabled = True
        if self.message:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                logger.warning("Could not disable expired summary controls")


class TLDRCommands(commands.Cog):
    def __init__(self, settings: Settings, provider: LLMProvider) -> None:
        self.settings = settings
        self.provider = provider

    async def summarize_lines(self, lines: tuple[str, ...]) -> SummaryResult:
        return await summarize(
            self.provider, lines, self.settings.llm_max_input_chars
        )

    @app_commands.command(name="tldr", description="Summarize recent channel discussion")
    @app_commands.describe(
        count="Number of recent messages to scan (10-200)",
        public="Post the summary publicly instead of privately",
        anonymize="Replace usernames before sending messages to the AI",
    )
    @app_commands.checks.cooldown(
        1, 20.0, key=lambda interaction: interaction.channel_id
    )
    async def tldr(
        self,
        interaction: discord.Interaction,
        count: app_commands.Range[int, 10, 200] | None = None,
        public: bool = False,
        anonymize: bool | None = None,
    ) -> None:
        channel = interaction.channel
        if not isinstance(channel, (discord.TextChannel, discord.Thread)):
            await interaction.response.send_message(
                "Use `/tldr` in a server text channel or thread.", ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=not public)
        member = interaction.guild.me if interaction.guild else None
        permissions = channel.permissions_for(member) if member else None
        if not permissions or not permissions.view_channel or not permissions.read_message_history:
            await interaction.edit_original_response(
                content="I need permission to view this channel and read its message history.",
                embed=None,
                view=None,
            )
            return
        if public and (
            not permissions.embed_links
            or (
                isinstance(channel, discord.Thread)
                and not permissions.send_messages_in_threads
            )
            or (
                not isinstance(channel, discord.Thread)
                and not permissions.send_messages
            )
        ):
            await interaction.edit_original_response(
                content="I need permission to send messages and embeds here to post publicly.",
                embed=None,
                view=None,
            )
            return

        try:
            conversation = await fetch_conversation(
                channel,
                count or self.settings.default_message_count,
                self.settings.default_anonymize if anonymize is None else anonymize,
            )
        except discord.Forbidden:
            await interaction.edit_original_response(
                content="I can't read this channel's message history. Please check my permissions.",
                embed=None,
                view=None,
            )
            return
        except discord.HTTPException:
            await interaction.edit_original_response(
                content="Discord couldn't load the messages. Please try again.",
                embed=None,
                view=None,
            )
            return

        if conversation.message_count < 5:
            await interaction.edit_original_response(
                content="There aren't enough usable messages to summarize yet (at least 5 are needed).",
                embed=None,
                view=None,
            )
            return

        try:
            started = time.perf_counter()
            result = await self.summarize_lines(conversation.lines)
            embed = build_embed(
                channel.name,
                result,
                conversation,
                self.settings.llm_model,
                time.perf_counter() - started,
            )
        except SummarizationError:
            logger.exception("Could not summarize channel %s", channel.id)
            await interaction.edit_original_response(
                content="The AI summary failed. Please try again later.",
                embed=None,
                view=None,
            )
            return

        view = SummaryView(
            self,
            interaction.user.id,
            channel,
            conversation,
            self.settings.llm_model,
            self.settings.default_anonymize if anonymize is None else anonymize,
            public,
        )
        await interaction.edit_original_response(
            content=None,
            embed=embed,
            view=view,
            allowed_mentions=NO_MENTIONS,
        )
        view.message = await interaction.original_response()

    @tldr.error
    async def tldr_error(
        self, interaction: discord.Interaction, error: app_commands.AppCommandError
    ) -> None:
        if isinstance(error, app_commands.CommandOnCooldown):
            message = f"Please wait {error.retry_after:.0f} seconds before using `/tldr` here again."
        else:
            logger.error("Slash command failed: %s", error)
            message = "The command couldn't be completed. Please try again later."
        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)
