import discord
from discord import app_commands
from discord.ext import commands

CATEGORIES = ["gerais", "adm", "analista", "mediador", "x1", "eventos"]

class RulesCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="publicar_regra", description="Cria ou atualiza uma publicação de regras.")
    @app_commands.guild_only()
    @app_commands.describe(categoria="Categoria da regra", titulo="Título", texto="Texto da regra", canal_id="ID do canal de destino")
    async def publicar_regra(self, interaction: discord.Interaction, categoria: str, titulo: str, texto: str, canal_id: str):
        owner_id = await self.bot.db.get_setting(interaction.guild.id, "owner_id")
        if not owner_id or interaction.user.id != int(owner_id):
            return await interaction.response.send_message("Somente o dono cadastrado pode publicar regras.", ephemeral=True)
        if categoria not in CATEGORIES:
            return await interaction.response.send_message("Categoria inválida: " + ", ".join(CATEGORIES), ephemeral=True)
        try:
            cid = int(canal_id)
        except ValueError:
            return await interaction.response.send_message("ID de canal inválido.", ephemeral=True)
        channel = interaction.guild.get_channel(cid)
        if not isinstance(channel, discord.TextChannel):
            return await interaction.response.send_message("Canal de texto não encontrado neste servidor.", ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        existing = await self.bot.db.fetchone(
            "SELECT message_id FROM published_rules WHERE guild_id=? AND category=?",
            (interaction.guild.id, categoria)
        )
        embed = discord.Embed(title=titulo[:256], description=texto[:4000], color=discord.Color.dark_red())
        embed.set_footer(text=f"INVICTUS ESPORTS • Regras {categoria}")
        message = None
        if existing:
            try:
                old = await channel.fetch_message(existing["message_id"])
                if old.channel.id == channel.id:
                    await old.edit(embed=embed)
                    message = old
            except discord.NotFound:
                pass
        if message is None:
            message = await channel.send(embed=embed)
        await self.bot.db.execute(
            "INSERT INTO published_rules(guild_id,category,channel_id,message_id,title,body) VALUES(?,?,?,?,?,?) "
            "ON CONFLICT(guild_id,category) DO UPDATE SET channel_id=excluded.channel_id,message_id=excluded.message_id,title=excluded.title,body=excluded.body",
            (interaction.guild.id, categoria, channel.id, message.id, titulo[:256], texto[:4000])
        )
        await self.bot.db.audit(interaction.guild.id, interaction.user.id, "rule_published", f"{categoria} em {channel.id}")
        await interaction.followup.send(f"Regra publicada/atualizada em {channel.mention}.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(RulesCog(bot))
