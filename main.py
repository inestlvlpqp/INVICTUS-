import os
import logging
import discord
from discord.ext import commands
from dotenv import load_dotenv

from database.db import Database

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("invictus")

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", "0") or 0)

intents = discord.Intents.default()
intents.guilds = True
intents.members = True  # habilite Server Members Intent no Developer Portal

class InvictusBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.db = Database("data/invictus.sqlite3")

    async def setup_hook(self):
        await self.db.initialize()
        await self.load_extension("cogs.owner")
        await self.load_extension("cogs.admin_panel")
        await self.load_extension("cogs.configuration")
        await self.load_extension("cogs.rules")
        await self.load_extension("cogs.recruitment")
        await self.load_extension("cogs.announcements")
        if GUILD_ID:
            guild_obj = discord.Object(id=GUILD_ID)
            self.tree.copy_global_to(guild=guild_obj)
            await self.tree.sync(guild=guild_obj)
            log.info("Comandos sincronizados no servidor %s", GUILD_ID)
        else:
            await self.tree.sync()
            log.info("Comandos globais sincronizados; podem demorar para aparecer.")

    async def close(self):
        await self.db.close()
        await super().close()

bot = InvictusBot()

@bot.event
async def on_ready():
    log.info("Conectado como %s (%s)", bot.user, bot.user.id)
    if not bot.guilds:
        log.warning("O bot ainda não está em nenhum servidor.")

if __name__ == "__main__":
    if not TOKEN or TOKEN == "COLOQUE_SEU_TOKEN_AQUI":
        raise RuntimeError("Configure DISCORD_TOKEN no arquivo .env antes de iniciar.")
    bot.run(TOKEN)
