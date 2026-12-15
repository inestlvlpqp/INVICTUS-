import json
import discord
from discord import app_commands
from discord.ext import commands

class ApplicationModal(discord.ui.Modal):
    def __init__(self, bot, kind):
        super().__init__(title=f"Candidatura: {kind.upper()}")
        self.bot, self.kind = bot, kind
        self.nick = discord.ui.TextInput(label="Nick no jogo", max_length=80)
        self.experience = discord.ui.TextInput(label="Experiência / apresentação", style=discord.TextStyle.paragraph, max_length=700)
        self.nick.required = True
        self.experience.required = True
        self.add_item(self.nick)
        self.add_item(self.experience)

    async def on_submit(self, interaction):
        answers = json.dumps({"nick": str(self.nick), "experience": str(self.experience)}, ensure_ascii=False)
        await self.bot.db.execute(
            "INSERT INTO applications(guild_id,applicant_id,kind,answers) VALUES(?,?,?,?)",
            (interaction.guild.id, interaction.user.id, self.kind, answers)
        )
        purpose = "candidaturas_adm" if self.kind == "adm" else "candidaturas_analista"
        row = await self.bot.db.fetchone("SELECT channel_id FROM channel_links WHERE guild_id=? AND purpose=?", (interaction.guild.id, purpose))
        if not row:
            return await interaction.response.send_message("Sua candidatura foi registrada, mas o canal de análise ainda não foi configurado. Avise a administração.", ephemeral=True)
        channel = interaction.guild.get_channel(row["channel_id"])
        if not isinstance(channel, discord.TextChannel):
            return await interaction.response.send_message("Candidatura registrada, mas o canal configurado não está disponível.", ephemeral=True)
        embed = discord.Embed(title=f"Nova candidatura — {self.kind.upper()}", color=discord.Color.dark_red())
        embed.add_field(name="Candidato", value=f"{interaction.user.mention} (`{interaction.user.id}`)", inline=False)
        embed.add_field(name="Nick", value=str(self.nick), inline=True)
        embed.add_field(name="Apresentação", value=str(self.experience), inline=False)
        await channel.send(embed=embed)
        await interaction.response.send_message("Candidatura enviada para análise.", ephemeral=True)

class RecruitmentView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(label="Candidatar-se a ADM", style=discord.ButtonStyle.primary, custom_id="invictus:apply:adm")
    async def adm(self, interaction, button):
        await interaction.response.send_modal(ApplicationModal(self.bot, "adm"))

    @discord.ui.button(label="Candidatar-se a Analista", style=discord.ButtonStyle.secondary, custom_id="invictus:apply:analyst")
    async def analyst(self, interaction, button):
        await interaction.response.send_modal(ApplicationModal(self.bot, "analista"))

class RecruitmentCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.add_view(RecruitmentView(bot))

    @app_commands.command(name="painel_recrutamento", description="Publica os botões de candidatura no canal atual.")
    @app_commands.guild_only()
    async def painel_recrutamento(self, interaction: discord.Interaction):
        owner_id = await self.bot.db.get_setting(interaction.guild.id, "owner_id")
        if not owner_id or interaction.user.id != int(owner_id):
            return await interaction.response.send_message("Somente o dono cadastrado pode publicar o painel.", ephemeral=True)
        embed = discord.Embed(title="INVICTUS ESPORTS — RECRUTAMENTO", description="Escolha a área para enviar sua candidatura.", color=discord.Color.dark_red())
        await interaction.channel.send(embed=embed, view=RecruitmentView(self.bot))
        await interaction.response.send_message("Painel de recrutamento publicado.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(RecruitmentCog(bot))
