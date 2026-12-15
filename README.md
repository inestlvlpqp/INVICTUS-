# INVICTUS MANAGER

Bot Discord em Python (`discord.py`) para a INVICTUS ESPORTS. Projeto separado do Munhuz Filas: não renomeia, apaga nem reorganiza canais existentes.

## O que já está implementado nesta base
- `/cadastrar_dono`: primeiro cadastro somente se o usuário for o proprietário oficial (`guild.owner_id`) e corresponder ao `EXPECTED_OWNER_ID`, se definido.
- `/paineldono`: painel privado, liberado somente ao dono cadastrado.
- `/sincronizar_cargos`: lista cargos existentes, exibindo primeiro os 12 nomes principais combinados.
- `/cadastrar_cargo`: associa um cargo existente a uma função e nível de acesso.
- `/cadastrar_canal`: associa um canal existente a uma finalidade.
- `/publicar_regra`: cria ou atualiza a publicação de cada categoria sem criar uma nova mensagem se a anterior ainda existir no mesmo canal.
- `/painel_recrutamento`: publica botões de candidatura ADM/Analista.
- `/anunciar`: publica embed em canal escolhido.
- Banco SQLite e trilha de auditoria.

## Preparação
1. Instale Python 3.11 ou superior.
2. Crie um bot no Discord Developer Portal e copie o token. Nunca envie o token para ninguém.
3. Em Bot > Privileged Gateway Intents, habilite **Server Members Intent**. Presence e Message Content não são necessários nesta base.
4. Copie `.env.example` para `.env` e preencha `DISCORD_TOKEN`, `GUILD_ID` e `EXPECTED_OWNER_ID`.
5. Convide o bot com os escopos `bot` e `applications.commands`. Dê somente permissões necessárias: Ver canais, Enviar mensagens, Incorporar links, Ler histórico, Gerenciar cargos (somente se for ativar atribuição de cargos futuramente). Não use Administrator.
6. Execute:
   ```bash
   python -m pip install -r requirements.txt
   python main.py
   ```

## Importante
- O ID `1090797688456482947` é apenas uma referência configurada. O bot só aceita o cadastro se o Discord confirmar que a pessoa é o proprietário atual do servidor.
- A lista de cargos sincronizada mostra os cargos; cada cargo ainda precisa ser vinculado manualmente a uma função. Não concede permissões automaticamente.
- O bot não cria, apaga ou renomeia canais/cargos.
- Configure os canais pelo ID usando `/cadastrar_canal`.
- O fluxo de candidatura nesta versão coleta nick e apresentação e encaminha para o canal cadastrado. A decisão/aprovação com matriz completa de permissões, painel de revisão, logs detalhados por candidatura, convites e boas-vindas ainda precisam ser implementados e testados antes de uso em produção.
- Não inclua chaves Pix, dados financeiros, tokens ou senhas em canais/logs.
- Faça backup periódico do arquivo `data/invictus.sqlite3`.
