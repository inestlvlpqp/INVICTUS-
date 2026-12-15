import discord
from discord import app_commands
from discord.ext import commands

class AnnouncementsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="anunciar", description="Publica um anúncio personalizado.")
    @app_commands.guild_only()
    @app_commands.describe(canal_id="ID do canal", titulo="Título do anúncio", mensagem="Texto do anúncio")
    async def anunciar(self, interaction: discord.Interaction, canal_id: str, titulo: str, mensagem: str):
        owner_id = await self.bot.db.get_setting(interaction.guild.id, "owner_id")
        if not owner_id or interaction.user.id != int(owner_id):
            return await interaction.response.send_message("Somente o dono cadastrado pode anunciar.", ephemeral=True)
        try:
            cid = int(canal_id)
        except ValueError:
            return await interaction.response.send_message("ID inválido.", ephemeral=True)
        channel = interaction.guild.get_channel(cid)
        if not isinstance(channel, discord.TextChannel):
            return await interaction.response.send_message("Canal de texto não encontrado.", ephemeral=True)
        embed = discord.Embed(title=titulo[:256], description=mensagem[:4000], color=discord.Color.dark_red())
        embed.set_footer(text="INVICTUS ESPORTS")
        await channel.send(embed=embed)
        await self.bot.db.audit(interaction.guild.id, interaction.user.id, "announcement", f"Publicado em {channel.id}")
        await interaction.response.send_message(f"Anúncio publicado em {channel.mention}.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(AnnouncementsCog(bot))
