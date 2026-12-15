import discord
from discord import app_commands
from discord.ext import commands

IMPORTANT_ROLES = [
    "DONO", "CEO", "DIRETOR", "DIRETOR SS",
    "RESPONSÁVEIS POR ADMs", "RESPONSÁVEIS POR ANALISTAS",
    "DEV", "SUPORTE", "AUXILIAR", "MEDIADOR",
    "ANALISTA MOB", "ANALISTA EMU"
]
CHANNEL_PURPOSES = [
    "candidaturas_adm", "candidaturas_analista", "regras_gerais",
    "regras_analista", "regras_mediador", "anuncios", "boas_vindas",
    "convites", "campanhas", "logs_administrativos", "resgates_invites"
]

class ConfigurationCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="sincronizar_cargos", description="Mostra os cargos existentes para cadastro.")
    @app_commands.guild_only()
    async def sincronizar_cargos(self, interaction: discord.Interaction):
        owner_id = await self.bot.db.get_setting(interaction.guild.id, "owner_id")
        if not owner_id or interaction.user.id != int(owner_id):
            return await interaction.response.send_message("Somente o dono cadastrado pode sincronizar cargos.", ephemeral=True)
        roles = [r for r in interaction.guild.roles if not r.is_default() and not r.managed]
        roles.sort(key=lambda r: (0 if r.name.upper() in IMPORTANT_ROLES else 1, IMPORTANT_ROLES.index(r.name.upper()) if r.name.upper() in IMPORTANT_ROLES else r.position * -1))
        lines = []
        for role in roles[:45]:
            status = "⭐ Principal" if role.name.upper() in IMPORTANT_ROLES else "Outro cargo"
            lines.append(f"**{role.name}** — `{role.id}` — {status}")
        await interaction.response.send_message(
            "Cargos encontrados (os principais aparecem primeiro):\\n" + "\\n".join(lines),
            ephemeral=True
        )

    @app_commands.command(name="cadastrar_cargo", description="Vincula um cargo existente a uma função do bot.")
    @app_commands.guild_only()
    @app_commands.describe(cargo_id="ID do cargo", funcao="Função que esse cargo representa", nivel="Permissão dentro do bot")
    @app_commands.choices(nivel=[
        app_commands.Choice(name="Sem acesso administrativo", value="none"),
        app_commands.Choice(name="Revisar candidaturas ADM", value="review_adm"),
        app_commands.Choice(name="Revisar candidaturas Analista", value="review_analyst"),
        app_commands.Choice(name="Gerenciar equipe", value="team_manage"),
    ])
    async def cadastrar_cargo(self, interaction: discord.Interaction, cargo_id: str, funcao: str, nivel: app_commands.Choice[str]):
        owner_id = await self.bot.db.get_setting(interaction.guild.id, "owner_id")
        if not owner_id or interaction.user.id != int(owner_id):
            return await interaction.response.send_message("Somente o dono cadastrado pode configurar cargos.", ephemeral=True)
        try:
            rid = int(cargo_id)
        except ValueError:
            return await interaction.response.send_message("ID inválido.", ephemeral=True)
        role = interaction.guild.get_role(rid)
        if not role or role.is_default() or role.managed:
            return await interaction.response.send_message("Cargo não encontrado ou não pode ser atribuído pelo bot.", ephemeral=True)
        await self.bot.db.execute(
            "INSERT INTO role_links(guild_id,role_id,function,access_level) VALUES(?,?,?,?) "
            "ON CONFLICT(guild_id,role_id) DO UPDATE SET function=excluded.function, access_level=excluded.access_level",
            (interaction.guild.id, role.id, funcao[:80], nivel.value)
        )
        await self.bot.db.audit(interaction.guild.id, interaction.user.id, "role_linked", f"{role.name}: {funcao} / {nivel.value}")
        await interaction.response.send_message(f"Cargo **{role.name}** vinculado à função **{funcao}**.", ephemeral=True)

    @app_commands.command(name="cadastrar_canal", description="Vincula um canal existente a uma finalidade.")
    @app_commands.guild_only()
    @app_commands.describe(finalidade="Finalidade do canal", canal_id="ID do canal")
    async def cadastrar_canal(self, interaction: discord.Interaction, finalidade: str, canal_id: str):
        owner_id = await self.bot.db.get_setting(interaction.guild.id, "owner_id")
        if not owner_id or interaction.user.id != int(owner_id):
            return await interaction.response.send_message("Somente o dono cadastrado pode configurar canais.", ephemeral=True)
        if finalidade not in CHANNEL_PURPOSES:
            return await interaction.response.send_message("Finalidade inválida. Use: " + ", ".join(CHANNEL_PURPOSES), ephemeral=True)
        try:
            cid = int(canal_id)
        except ValueError:
            return await interaction.response.send_message("ID inválido.", ephemeral=True)
        channel = interaction.guild.get_channel(cid)
        if not isinstance(channel, (discord.TextChannel, discord.ForumChannel)):
            return await interaction.response.send_message("Canal não encontrado neste servidor ou tipo incompatível.", ephemeral=True)
        me = interaction.guild.me
        perms = channel.permissions_for(me)
        if not perms.view_channel or not perms.send_messages:
            return await interaction.response.send_message("O bot precisa de Ver canal e Enviar mensagens nesse canal.", ephemeral=True)
        await self.bot.db.execute(
            "INSERT INTO channel_links(guild_id,purpose,channel_id) VALUES(?,?,?) "
            "ON CONFLICT(guild_id,purpose) DO UPDATE SET channel_id=excluded.channel_id",
            (interaction.guild.id, finalidade, channel.id)
        )
        await self.bot.db.audit(interaction.guild.id, interaction.user.id, "channel_linked", f"{finalidade}: {channel.id}")
        await interaction.response.send_message(f"Canal {channel.mention} cadastrado para **{finalidade}**.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(ConfigurationCog(bot))
