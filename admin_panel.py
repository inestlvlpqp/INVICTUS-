import discord
from discord import app_commands
from discord.ext import commands

class AdminPanelView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=180)
        self.bot = bot

    async def interaction_check(self, interaction):
        owner_id = await self.bot.db.get_setting(interaction.guild.id, "owner_id")
        if not owner_id or interaction.user.id != int(owner_id):
            await interaction.response.send_message("Apenas o dono cadastrado pode usar este painel.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Gerenciar cargos", emoji="👥", style=discord.ButtonStyle.primary)
    async def roles(self, interaction, button):
        await interaction.response.send_message(
            "Use `/sincronizar_cargos` para atualizar a lista de cargos. Depois cadastre a função de cada cargo.",
            ephemeral=True
        )

    @discord.ui.button(label="Cadastrar canais", emoji="🔧", style=discord.ButtonStyle.secondary)
    async def channels(self, interaction, button):
        await interaction.response.send_message(
            "Use `/cadastrar_canal` e escolha a finalidade. O bot valida servidor, canal e permissões.",
            ephemeral=True
        )

    @discord.ui.button(label="Gerenciar regras", emoji="📋", style=discord.ButtonStyle.secondary)
    async def rules(self, interaction, button):
        await interaction.response.send_message("Use `/publicar_regra` para criar ou atualizar uma regra.", ephemeral=True)

    @discord.ui.button(label="Ver registros", emoji="🧾", style=discord.ButtonStyle.secondary)
    async def logs(self, interaction, button):
        rows = await self.bot.db.fetchall(
            "SELECT actor_id, action, details, created_at FROM audit_log WHERE guild_id=? ORDER BY id DESC LIMIT 10",
            (interaction.guild.id,)
        )
        if not rows:
            return await interaction.response.send_message("Ainda não há registros.", ephemeral=True)
        body = "\\n".join(f"<@{r['actor_id']}> — **{r['action']}**: {r['details']} ({r['created_at']})" for r in rows)
        await interaction.response.send_message(body[:1900], ephemeral=True)

class AdminPanelCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="paineldono", description="Abre o painel administrativo da INVICTUS.")
    @app_commands.guild_only()
    async def paineldono(self, interaction: discord.Interaction):
        owner_id = await self.bot.db.get_setting(interaction.guild.id, "owner_id")
        if not owner_id:
            return await interaction.response.send_message(
                "O dono ainda não foi cadastrado. O proprietário oficial deve executar `/cadastrar_dono`.",
                ephemeral=True
            )
        if interaction.user.id != int(owner_id):
            return await interaction.response.send_message("Você não tem autorização para abrir este painel.", ephemeral=True)
        embed = discord.Embed(
            title="👑 INVICTUS MANAGER",
            description="Central de gerenciamento da organização. Escolha uma área abaixo.",
            color=discord.Color.dark_red()
        )
        embed.add_field(name="Cargos", value="Sincronização e permissões", inline=True)
        embed.add_field(name="Canais", value="Cadastro de canais por finalidade", inline=True)
        embed.add_field(name="Regras", value="Criação e publicação", inline=True)
        await interaction.response.send_message(embed=embed, view=AdminPanelView(self.bot), ephemeral=True)

async def setup(bot):
    await bot.add_cog(AdminPanelCog(bot))
