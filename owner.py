import os
import discord
from discord import app_commands
from discord.ext import commands

EXPECTED_OWNER_ID = int(os.getenv("EXPECTED_OWNER_ID", "0") or 0)

class OwnerCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def is_registered_owner(self, interaction):
        return interaction.guild and interaction.user.id == interaction.guild.owner_id

    @app_commands.command(name="cadastrar_dono", description="Valida e cadastra o proprietário oficial do servidor.")
    @app_commands.guild_only()
    async def cadastrar_dono(self, interaction: discord.Interaction):
        if not interaction.guild:
            return await interaction.response.send_message("Use este comando dentro do servidor.", ephemeral=True)
        if interaction.user.id != interaction.guild.owner_id:
            return await interaction.response.send_message(
                "Somente o proprietário oficial do servidor pode fazer o primeiro cadastro.", ephemeral=True
            )
        if EXPECTED_OWNER_ID and interaction.user.id != EXPECTED_OWNER_ID:
            return await interaction.response.send_message(
                "O ID validado não corresponde ao ID de referência configurado. Confira o .env com o responsável pelo projeto.",
                ephemeral=True
            )
        await self.bot.db.set_setting(interaction.guild.id, "owner_id", interaction.user.id)
        await self.bot.db.audit(interaction.guild.id, interaction.user.id, "owner_registered", "Dono inicial validado pelo guild.owner_id")
        await interaction.response.send_message("Cadastro do dono concluído e validado pelo Discord.", ephemeral=True)

    async def cog_check(self, ctx):
        return True

async def setup(bot):
    await bot.add_cog(OwnerCog(bot))
