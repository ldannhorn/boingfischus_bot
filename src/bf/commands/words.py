import discord
from discord.ext import commands
from pathlib import Path
from typing import Mapping
from random import choice

class Words(commands.Cog):
    bot: commands.Bot
    words: tuple[str, ...]
    trans_map: Mapping[int, str]

    def __init__(self, bot: commands.Bot):
        self.bot = bot

        # Word list is assumed to be casefolded!
        words_path = Path(__file__).parent.parent / 'resources' / 'words_de.txt'
        try:
            self.words = tuple(
                words_path.read_text(encoding='utf-8').splitlines()
            )
        except FileNotFoundError:
            self.words = ()
            print(f'Word list not found: {words_path}')
        except OSError as e:
            self.words = ()
            print(f'Failed to load word list: {e}')

        self.trans_map = str.maketrans({
            'ä': 'ae',
            'ö': 'oe',
            'ü': 'ue'
        })


    def ex_zufallswort(self, n_words: str) -> tuple[str, ...]:
        n_words_i: int

        try:
            n_words_i = int(n_words)
        except (TypeError, ValueError):
            return ('Grrrrrr',)
        if n_words_i < 1:
            return ('grrrrrr òwó',)
        rand_words: list[str] = [choice(self.words) for _ in range(min(n_words_i, 10000))]
        
        messages: list[str] = []
        current = ''

        for word in rand_words:
            entry = word if not current else f', {word}'

            if len(current) + len(entry) > 2000:
                messages.append(current)
                current = word
            else:
                current += entry

        if current:
            messages.append(current)

        return tuple(messages)


    def ex_wortmit(self, substr: str) -> tuple[str, ...]:
        substr = substr.casefold().translate(self.trans_map)

        matches = [word for word in self.words if substr in word]

        if not matches:
            return ('Kein Wort gefunden.',)
        
        messages: list[str] = []
        current = ''

        for word in matches:
            entry = word if not current else f', {word}'

            if len(current) + len(entry) > 2000:
                messages.append(current)
                current = word
            else:
                current += entry

        if current:
            messages.append(current)
        
        messages.append(f'{len(matches)} Wörter mit \"{substr}\" gefunden.')

        return tuple(messages)


    @commands.command(name='wortmit', description='(1 Argument) Findet Wörter, die den angegebenen Substring enthalten.')
    async def wortmit(self, ctx: commands.Context[commands.Bot], substr: str) -> None:
        for msg in self.ex_wortmit(substr):
            await ctx.send(msg)
    
    @commands.command(name='zufallswörter', description='(1 Argument) Findet eine vom Nutzer bestimmte Anzahl an zufälligen Wörtern.')
    async def zufallswörter(self, ctx: commands.Context[commands.Bot], n_words: str) -> None:
        for msg in self.ex_zufallswort(n_words):
            await ctx.send(msg)

    @commands.command(name='zufallswort', description='Findet ein zufälliges Wort.')
    async def zufallswort(self, ctx: commands.Context[commands.Bot]) -> None:
        for msg in self.ex_zufallswort(1):
            await ctx.send(msg)

    @discord.app_commands.command(
        name='boing-wort-mit',
        description='Findet Wörter, die den angegebenen Substring enthalten.'
    )
    async def boingwortmit(self, interaction: discord.Interaction, substr: str) -> None:
        messages = self.ex_wortmit(substr)

        await interaction.response.send_message(messages[0])
        for msg in messages[1:]:
            await interaction.followup.send(msg)

    @discord.app_commands.command(
        name='boing-zufallswörter',
        description='Findet eine vom Nutzer bestimmte Anzahl an zufälligen Wörtern.'
    )
    async def boingzufallswörter(self, interaction: discord.Interaction, n_words: int)-> None:
        messages = self.ex_zufallswort(n_words)

        await interaction.response.send_message(messages[0])
        for msg in messages[1:]:
            await interaction.followup.send(msg)

    @discord.app_commands.command(
        name='boing-zufallswort',
        description='Findet ein zufälliges Wort.'
    )
    async def boingzufallswort(self, interaction: discord.Interaction)-> None:
        messages = self.ex_zufallswort(1)

        await interaction.response.send_message(messages[0])
        for msg in messages[1:]:
            await interaction.followup.send(msg)

async def setup(bot: commands.Bot):
    await bot.add_cog(Words(bot))