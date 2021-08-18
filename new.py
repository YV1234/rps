import components as components
import discord as d
from discord.ext import commands
import json
import os
import datetime
from discord_components import *
import asyncio
import random
from discord.ext.commands import has_permissions, CheckFailure
from discord.utils import get
import asyncpg

client = commands.Bot(command_prefix='!', intents=d.Intents.all())

ch1 = ["Rock", "Paper", "Scissors"]
TOKEN = 'ODcxODY3MDA2Njc1MjAyMDUw.YQhjbA.QtzBTq5qlMIc_kTmY2ov94Fvpzo'

default_prefix = "!"


async def get_prefix(client, message):
    if not message.guild:
        return commands.when_mentioned_or(default_prefix)(client, message)
    prefix = await client.db.fetch("SELECT prefix FROM guilds WHERE guild_id = $1", message.guild.id)
    if len(prefix) == 0:
        await client.db.execute('INSERT INTO guilds("guild_id", prefix) VALUES ($1, $2)', message.guild.id,
                                default_prefix)
        prefix = default_prefix
    else:
        prefix = prefix[0].get("prefix")
    return commands.when_mentioned_or(prefix)(client, message)


client = commands.Bot(command_prefix=get_prefix)


async def create_db_pool():
    client.db = await asyncpg.create_pool(database="prefixes", user="postgres", password="yv123#$#")
    print("Connected")


@client.event
async def on_ready():
    DiscordComponents(client)
    print(f'I am online as {client.user}')


@client.command()
async def get_server(ctx):
    if ctx.author.id != 726838684648865833:
        return
    await ctx.send(f"{client.guilds} {len(client.guilds)}")


@client.command(alaises=["setprefix", "prefixset"])
async def set(ctx, new_prefix=None):
    if ctx.author.guild_permissions.administrator is False:
        await ctx.send("noob")
        return
    if new_prefix is None:
        error = d.Embed(title=f"**`Error ❌`**",
                        description="**Please provide a `new_prefix`\n\nType In Chat:\n\n`[old_prefix]set ["
                                    "new_prefix]`**", colour=d.Colour.red(),
                        timestamp=datetime.datetime.utcnow())
        error.set_thumbnail(url=ctx.author.avatar_url)
        error.set_footer(icon_url=client.user.avatar_url, text=client.user.name)
        await ctx.send(embed=error)
        return
        return
    await client.db.execute('UPDATE guilds SET prefix = $1 WHERE "guild_id" = $2', new_prefix, ctx.guild.id)
    success = d.Embed(title=f"`{client.user.name}'s Prefix Was Updated`",
                      description=f"The prefix was successfully updated ✅\n\n"
                                  f"The new prefix is: `{new_prefix}`",
                      timestamp=datetime.datetime.utcnow(), colour=d.Colour.green())
    success.set_thumbnail(url=ctx.author.avatar_url)
    success.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    await ctx.send(embed=success)


@client.command(aliases=['Rps', 'RPS', "רפד"])
async def rps(ctx, member: d.Member = None, member_2: d.Member = None):
    if ctx.channel.type is d.ChannelType.private:
        await ctx.channel.send('●────────────────────────────●',
                               embed=d.Embed(title='**Error**', description=f"**{ctx.author.mention} You Can Use "
                                                                            f"Commands Only In a Server.**",
                                             colour=d.Colour.red()))
        return
    if member == member_2 and member != None:
        await ctx.send("**Please Enter 2 different members.**")
        return
    if member == ctx.author and member_2 is None:
        await ctx.send(f"**You can't play with yourself {ctx.author.mention}!**")
        return
    if member is not None:
        await client.db.execute('UPDATE last_rivals SET rival_id = $1 WHERE "user_id" = $2', member.id, ctx.author.id)
        latest_rival = await client.db.fetch("SELECT rival_id FROM last_rivals WHERE user_id = $1", ctx.author.id)
        print(latest_rival)
        if latest_rival == []:
            latest_rival = await client.db.execute('INSERT INTO last_rivals("user_id", rival_id) VALUES ($1, $2)',
                                                   ctx.author.id,
                                                   member.id)
    if member is None:
        await client.db.execute('UPDATE last_rivals SET rival_id = $1 WHERE "user_id" = $2', client.user.id,
                                ctx.author.id)
        latest_rival = await client.db.fetch("SELECT rival_id FROM last_rivals WHERE user_id = $1", ctx.author.id)
        print(latest_rival)
        if latest_rival == []:
            latest_rival = await client.db.execute('INSERT INTO last_rivals("user_id", rival_id) VALUES ($1, $2)',
                                                   ctx.author.id,
                                                   client.user.id)
            print(latest_rival)
    if member is None or member.name == '𝙍𝙥𝙎':
        comp = random.choice(ch1)
        yet = d.Embed(title=f"{ctx.author.display_name}'s Rock Paper Scissors Game!",
                      description=f"**You haven't clicked on any button yet!**", colour=d.Colour.blue(),
                      timestamp=datetime.datetime.utcnow())
        lost = d.Embed(title=f"**{ctx.author.display_name}, You Lost!**",
                       description=f"**You have Lost! {client.user.name} chose {comp}.**", colour=d.Colour.red(),
                       timestamp=datetime.datetime.utcnow())
        win = d.Embed(title=f"**{ctx.author.display_name}, You Won!**",
                      description=f"**You have Won! {client.user.name} chose {comp}.**", colour=d.Colour.green(),
                      timestamp=datetime.datetime.utcnow())
        tie = d.Embed(title=f"**{ctx.author.display_name}, You Are In a Tie With The bot!**",
                      description=f"**Tie! You and {client.user.name} chose {comp}**", colour=d.Colour.blue(),
                      timestamp=datetime.datetime.utcnow())
        too_late = d.Embed(title=f"**{ctx.author.display_name}, You didn't click on time!**",
                           description=f"**Timed Out!**",
                           colour=d.Colour.red(),
                           timestamp=datetime.datetime.utcnow())
        yet.set_thumbnail(url=client.user.avatar_url)
        lost.set_thumbnail(url=client.user.avatar_url)
        win.set_thumbnail(url=client.user.avatar_url)
        tie.set_thumbnail(url=client.user.avatar_url)
        too_late.set_thumbnail(url=client.user.avatar_url)
        yet.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        lost.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        win.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        tie.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        too_late.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        m = await ctx.send(embed=yet, components=[
            [Button(style=1, label='Rock'), Button(style=3, label='Paper'), Button(style=4, label='Scissors')]])

        def check(res):
            return ctx.author == res.user and res.channel == ctx.channel and res.message == m

        try:
            res = await client.wait_for("button_click", check=check, timeout=60)
        except asyncio.TimeoutError:
            await m.edit(embed=too_late, components=[])
            return
        try:
            player = res.component.label

            if player == comp:
                await m.edit(embed=tie, components=[])
                ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1",
                                             ctx.author.id)
                ties = ties[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_ties = $1 WHERE "user_id" = $2', ties,
                                        ctx.author.id)
            if player == 'Rock' and comp == 'Paper':
                await m.edit(embed=lost, components=[])
                loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1",
                                              ctx.author.id)
                loses = loses[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_loses = $1 WHERE "user_id" = $2', loses,
                                        ctx.author.id)
            if player == 'Rock' and comp == 'Scissors':
                await m.edit(embed=win, components=[])
                wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1",
                                             ctx.author.id)
                wins = wins[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_wins = $1 WHERE "user_id" = $2', wins,
                                        ctx.author.id)
            if player == 'Paper' and comp == 'Scissors':
                await m.edit(embed=lost, components=[])
                loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1",
                                              ctx.author.id)
                loses = loses[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_loses = $1 WHERE "user_id" = $2', loses,
                                        ctx.author.id)
            if player == 'Paper' and comp == 'Rock':
                await m.edit(embed=win, components=[])
                wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1",
                                             ctx.author.id)
                wins = wins[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_wins = $1 WHERE "user_id" = $2', wins,
                                        ctx.author.id)
            if player == 'Scissors' and comp == 'Rock':
                await m.edit(embed=lost, components=[])
                loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1",
                                              ctx.author.id)
                loses = loses[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_loses = $1 WHERE "user_id" = $2', loses,
                                        ctx.author.id)
            if player == 'Scissors' and comp == 'Paper':
                await m.edit(embed=win, components=[])
                wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1",
                                             ctx.author.id)
                wins = wins[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_wins = $1 WHERE "user_id" = $2', wins,
                                        ctx.author.id)

            loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1",
                                          ctx.author.id)
            ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1",
                                         ctx.author.id)
            wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1",
                                         ctx.author.id)
            total_games = loses[0][0] + ties[0][0] + wins[0][0]
            await client.db.execute('UPDATE last_rivals SET total_games = $1 WHERE "user_id" = $2', total_games,
                                    ctx.author.id)
            return
        except:
            pass

    elif member is not None and member_2 is None:
        confirm_embed = d.Embed(
            title=f'**{ctx.author.name} Invited you to a Rock Paper Scissors Game**',
            description='Accept or Reject?', colour=d.Colour.blue()
        )
        timed_out = d.Embed(
            title='**Request Expired!**', description=f'**{ctx.author.mention} Invited You To Play A Game But '
                                                      f'It Took You Too Long To Reply.**', colour=d.Colour.red(),
            timestamp=datetime.datetime.utcnow()
        )
        timed_out_pub = d.Embed(
            title=f"**{member.name} Didn't Reply In Time.**", colour=d.Colour.red()
        )

        yet_author = d.Embed(title=f"{ctx.author.name} And {member.name}'s Rock Paper Scissors Game!",
                             description=f"**You haven't clicked on any button yet!**", colour=d.Colour.gold(),
                             timestamp=datetime.datetime.utcnow())
        yet_member = d.Embed(title=f"{member.name} And {ctx.author.name}'s Rock Paper Scissors Game!",
                             description=f"**You haven't clicked on any button yet!**", colour=d.Colour.gold(),
                             timestamp=datetime.datetime.utcnow())
        yet_author.set_thumbnail(url=client.user.avatar_url)
        yet_member.set_thumbnail(url=client.user.avatar_url)
        timed_out.set_thumbnail(url=client.user.avatar_url)
        timed_out.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        yet_member.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        yet_author.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        m_2 = await member.send('●────────────────────────────●', embed=confirm_embed,
                                components=[[Button(style=4, label='✅'), Button(style=3, label='❌')]])
        await ctx.send(embed=d.Embed(title=f'{ctx.author.name} Your Request Was Sent to {member.display_name}',
                                     colour=d.Colour.gold()))

        def check(res):
            return res.message == m_2

        try:
            res = await client.wait_for('button_click', check=check, timeout=60)
            choice = res.component.label
            if choice == '✅':
                accept = d.Embed(
                    title=f"You Accepted {ctx.author.name}'s Match Offer",
                    description='**The Game Will Start Soon**', colour=d.Colour.green()
                )
                await m_2.edit(embed=accept, components=[])
                await ctx.send(embed=d.Embed(title=f"**{member.name} Accepted {ctx.author.name}'s Match Offer**",
                                             colour=d.Colour.green()))
            else:
                reject = d.Embed(title=f"**You Rejected {ctx.author.name} Match Offer**",
                                 colour=d.Colour.red())
                await m_2.edit(embed=reject, components=[])
                await ctx.send(embed=d.Embed(title=f"**{member.name} Rejected {ctx.author.name}'s Match Offer**",
                                             colour=d.Colour.red()))
                return
        except asyncio.TimeoutError:
            await m_2.edit(embed=timed_out, components=[])
            await ctx.send(embed=timed_out_pub)
            return

        await m_2.delete()
        m_2 = await member.send('●────────────────────────────●', embed=yet_member, components=[
            [Button(style=1, label='Rock'), Button(style=3, label='Paper'), Button(style=4, label='Scissors')]])
        m_3 = await ctx.author.send('●────────────────────────────●', embed=yet_author, components=[
            [Button(style=1, label='Rock'), Button(style=3, label='Paper'), Button(style=4, label='Scissors')]])

        author_pressed = d.Embed(title="**Button Pressed**", colour=d.Colour.gold(),
                                 description=f"**Waiting For {member.mention}'s Choice.**")
        member_pressed = d.Embed(title="**Button Pressed**", colour=d.Colour.gold(),
                                 description=f"**Waiting For {ctx.author.mention}'s Choice.**")
        a = 0
        author_choice = ''
        member_choice = ''
        while a != 2:
            def check(rep):
                return rep.message == m_2 or rep.message == m_3

            try:
                choice = await client.wait_for("button_click", check=check, timeout=30)

            except asyncio.TimeoutError:
                if author_choice == '' and member_choice == '':
                    timed_out = d.Embed(title=f"{ctx.author.name} And {member.name} Didn't Click In Time",
                                        colour=d.Colour.red())
                    timed_out_members = d.Embed(title="**You Both Didn't Click In Time.**", colour=d.Colour.red())
                    await m_2.edit(embed=timed_out_members, components=[])
                    await m_3.edit(embed=timed_out_members, components=[])
                    await ctx.send(embed=timed_out)
                    return
                elif author_choice == '' and member_choice != '':
                    timed_out = d.Embed(title=f"{ctx.author.name} Didn't Click In Time, {member.name} Wins The Match.",
                                        colour=d.Colour.dark_blue())
                    timed_out_member = d.Embed(title=f"**{ctx.author.name} Didn't Click In Time, You Won!**",
                                               colour=d.Colour.green())
                    timed_out_author = d.Embed(title="**You Lost On Time.**", colour=d.Colour.red())
                    await m_2.edit(embed=timed_out_member, components=[])
                    await m_3.edit(embed=timed_out_author, components=[])
                    await ctx.send(embed=timed_out)
                    return
                elif author_choice != '' and member_choice == '':
                    timed_out = d.Embed(title=f"{member.name} Didn't Click In Time, {ctx.author.name} Wins The Match.",
                                        colour=d.Colour.dark_blue())
                    timed_out_author = d.Embed(title=f"**{member.name} Didn't Click In Time, You Won!**",
                                               colour=d.Colour.green())
                    timed_out_member = d.Embed(title="**You Lost On Time.**", colour=d.Colour.red())
                    await m_2.edit(embed=timed_out_member, components=[])
                    await m_3.edit(embed=timed_out_author, components=[])
                    await ctx.send(embed=timed_out)
                    return
            if choice.user == ctx.author:
                author_choice = choice.component.label
                author_pressed.set_thumbnail(url=client.user.avatar_url)
                author_pressed.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
                await m_3.edit(embed=author_pressed, components=[])
                a += 1
            else:
                member_choice = choice.component.label
                member_pressed.set_thumbnail(url=client.user.avatar_url)
                member_pressed.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
                await m_2.edit(embed=member_pressed, components=[])
                a += 1
        tie_pub = d.Embed(title=f'**{ctx.author.name} and {member.name} Are In a Tie!**',
                          description=f'**They Both Chose {member_choice}.**', colour=d.Colour.gold(),
                          timestamp=datetime.datetime.utcnow())
        win_author_pub = d.Embed(title=f"**{ctx.author.name} Won!**",
                                 description=f"**{ctx.author.name} Chose {author_choice} and {member.name} Chose {member_choice}.**",
                                 colour=d.Colour.green(),
                                 timestamp=datetime.datetime.utcnow())
        win_member_pub = d.Embed(title=f"**{member.name} Won!**",
                                 description=f"**{member.name} Chose {member_choice} And {ctx.author.name} Chose {author_choice}.**",
                                 colour=d.Colour.green(),
                                 timestamp=datetime.datetime.utcnow())
        win_author = d.Embed(title='**You Won!**', description=f'**{member.name} Chose {member_choice}**',
                             colour=d.Colour.green(),
                             timestamp=datetime.datetime.utcnow())
        win_member = d.Embed(title='**You Won!**', description=f'**{ctx.author.name} Chose {author_choice}**',
                             colour=d.Colour.green(),
                             timestamp=datetime.datetime.utcnow())
        lost_author = d.Embed(title='**You Lost.**', description=f'**{member.name} Chose {member_choice}**',
                              colour=d.Colour.red(),
                              timestamp=datetime.datetime.utcnow())
        lost_member = d.Embed(title='**You Lost.**', description=f'**{ctx.author.name} Chose {author_choice}**',
                              colour=d.Colour.red(),
                              timestamp=datetime.datetime.utcnow())

        tie_member = d.Embed(title=f"**You And {ctx.author.name} Are In A Tie!**",
                             description=f'**You And {ctx.author.name} Chose {member_choice}.**',
                             colour=d.Colour.gold(),
                             timestamp=datetime.datetime.utcnow())
        tie_author = d.Embed(title=f"**You And {member.name} Are In A Tie!**",
                             description=f'**You And {member.name} Chose {member_choice}.**', colour=d.Colour.gold(),
                             timestamp=datetime.datetime.utcnow())

        tie_author.set_thumbnail(url=client.user.avatar_url)
        tie_member.set_thumbnail(url=client.user.avatar_url)
        tie_pub.set_thumbnail(url=client.user.avatar_url)
        win_member.set_thumbnail(url=client.user.avatar_url)
        win_author.set_thumbnail(url=client.user.avatar_url)
        win_member_pub.set_thumbnail(url=client.user.avatar_url)
        win_author_pub.set_thumbnail(url=client.user.avatar_url)
        lost_member.set_thumbnail(url=client.user.avatar_url)
        lost_author.set_thumbnail(url=client.user.avatar_url)
        win_member.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        win_author.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        win_author_pub.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        win_member_pub.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        tie_pub.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        tie_member.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        tie_author.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        lost_member.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        lost_author.set_footer(text=client.user.name, icon_url=client.user.avatar_url)

        author_wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1", ctx.author.id)
        author_loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1", ctx.author.id)
        author_ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1", ctx.author.id)

        member_wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1", member.id)
        member_loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1", member.id)
        member_ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1", member.id)

        if member_choice == author_choice:
            await ctx.send(embed=tie_pub)
            await m_2.edit(embed=tie_member, components=[])
            await m_3.edit(embed=tie_author, components=[])
            update_member = member_ties[0][0]+1
            update_author = author_ties[0][0] + 1
            await client.db.execute("UPDATE last_rivals SET total_ties = $1 WHERE user_id = $2", update_member, member.id)
            await client.db.execute("UPDATE last_rivals SET total_ties = $1 WHERE user_id = $2", update_author, ctx.author.id)
        if member_choice == 'Rock' and author_choice == 'Paper':
            await ctx.send(embed=win_author_pub)
            await m_2.edit(embed=lost_member, components=[])
            await m_3.edit(embed=win_author, components=[])
            update_member = member_loses[0][0] + 1
            update_author = author_wins[0][0] + 1
            await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_member,
                                    member.id)
            await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_author,
                                    ctx.author.id)
        if member_choice == 'Rock' and author_choice == 'Scissors':
            await ctx.send(embed=win_member_pub)
            await m_2.edit(embed=win_member, components=[])
            await m_3.edit(embed=lost_author, components=[])
            update_member = member_wins[0][0] + 1
            update_author = author_loses[0][0] + 1
            await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_member,
                                    member.id)
            await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_author,
                                    ctx.author.id)
        if member_choice == 'Paper' and author_choice == 'Rock':
            await ctx.send(embed=win_member_pub)
            await m_2.edit(embed=win_member, components=[])
            await m_3.edit(embed=lost_author, components=[])
            update_member = member_wins[0][0] + 1
            update_author = author_loses[0][0] + 1
            await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_member,
                                    member.id)
            await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_author,
                                    ctx.author.id)
        if member_choice == 'Paper' and author_choice == 'Scissors':
            await ctx.send(embed=win_author_pub)
            await m_2.edit(embed=lost_member, components=[])
            await m_3.edit(embed=win_author, components=[])
            update_member = member_loses[0][0] + 1
            update_author = author_wins[0][0] + 1
            await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_member,
                                    member.id)
            await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_author,
                                    ctx.author.id)
        if member_choice == "Scissors" and author_choice == "Rock":
            await ctx.send(embed=win_author_pub)
            await m_2.edit(embed=lost_member, components=[])
            await m_3.edit(embed=win_author, components=[])
            update_member = member_loses[0][0] + 1
            update_author = author_wins[0][0] + 1
            await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_member,
                                    member.id)
            await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_author,
                                    ctx.author.id)
        if member_choice == "Scissors" and author_choice == "Paper":
            await ctx.send(embed=win_member_pub)
            await m_2.edit(embed=win_member, components=[])
            await m_3.edit(embed=lost_author, components=[])
            update_member = member_wins[0][0] + 1
            update_author = author_loses[0][0] + 1
            await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_member,
                                    member.id)
            await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_author,
                                    ctx.author.id)
        author_wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1", ctx.author.id)
        author_loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1", ctx.author.id)
        author_ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1", ctx.author.id)
        total_author = author_wins[0][0]+author_loses[0][0]+author_ties[0][0]
        member_wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1", member.id)
        member_loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1", member.id)
        member_ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1", member.id)
        total_member = member_wins[0][0] + member_loses[0][0] + member_ties[0][0]

        await client.db.execute("UPDATE last_rivals SET total_games = $1 WHERE user_id = $2", total_member, member.id)
        await client.db.execute("UPDATE last_rivals SET total_games = $1 WHERE user_id = $2", total_author,
                                ctx.author.id)

    if member_2 is not None:
        confirm_embed = d.Embed(
            title=f'**{ctx.author.display_name} Invited you to a Rock Paper Scissors Game with {member.display_name}**',
            description='Accept or Reject?', colour=d.Colour.blue()
        )
        confirm_embed_2 = d.Embed(
            title=f'**{ctx.author.display_name} Invited you to a Rock Paper Scissors Game with {member_2.display_name}**',
            description='Accept or Reject?', colour=d.Colour.blue()
        )
        m = await member.send(embed=confirm_embed_2,
                              components=[[Button(style=4, label='✅'), Button(style=3, label='❌')]])
        m_2 = await member_2.send(embed=confirm_embed,
                                  components=[[Button(style=4, label='✅'), Button(style=3, label='❌')]])

        a = 0
        while a != 2:
            def check(rep):
                return rep.message == m or rep.message == m_2

            try:
                await client.wait_for("button_click", timeout=60, check=check)
            except asyncio.TimeoutError:
                no_reply = d.Embed(title="", description="", colour=d.Colour.red())


@rps.error
async def example_error(ctx, error: commands.CommandError):
    if isinstance(error, commands.UserInputError):
        try_again = d.Embed(title='**Try Again**',
                            description=f'**{ctx.author.mention} There Are Three Ways To Use This Command**\n●────────────────────────────●\n',
                            colour=d.Colour.red())
        try_again.add_field(name='1. `!rps`', value='**This Command Is Being Used For A Game With The Bot.**',
                            inline=False)
        try_again.add_field(name='2. `!rps <member>`',
                            value='**This Command Is Being Used To Invite Another Member To A Game.**', inline=False)
        try_again.add_field(name='3. `!rps <member> [member_2]`',
                            value='**This Command Is Being Used To Host A Game Between Two '
                                  'Members.\n**', inline=False)
        if ctx.channel.type is d.ChannelType.private:
            await ctx.send('●────────────────────────────●', embed=try_again)
        else:
            await ctx.send(embed=try_again)


@client.command()
async def again(ctx):
    if ctx.channel.type is d.ChannelType.private:
        await ctx.channel.send('●────────────────────────────●',
                               embed=d.Embed(title='**Error**', description=f"**{ctx.author.mention} You Can Use "
                                                                            f"Commands Only In a Server.**",
                                             colour=d.Colour.red()))
        return
    try:
        latest_rival = await client.db.fetch("SELECT rival_id FROM last_rivals WHERE user_id = $1", ctx.author.id)
        latest_rival = latest_rival[0][0]
        member = await client.fetch_user(latest_rival)
    except:
        await ctx.send("You didn't challange anyone yet")
        return
    if member.id == client.user.id:
        comp = random.choice(ch1)
        yet = d.Embed(title=f"{ctx.author.display_name}'s Rock Paper Scissors Game!",
                      description=f"**You haven't clicked on any button yet!**", colour=d.Colour.blue(),
                      timestamp=datetime.datetime.utcnow())
        lost = d.Embed(title=f"**{ctx.author.display_name}, You Lost!**",
                       description=f"**You have Lost! {client.user.name} chose {comp}.**", colour=d.Colour.red(),
                       timestamp=datetime.datetime.utcnow())
        win = d.Embed(title=f"**{ctx.author.display_name}, You Won!**",
                      description=f"**You have Won! {client.user.name} chose {comp}.**", colour=d.Colour.green(),
                      timestamp=datetime.datetime.utcnow())
        tie = d.Embed(title=f"**{ctx.author.display_name}, You Are In a Tie With The bot!**",
                      description=f"**Tie! You and {client.user.name} chose {comp}**", colour=d.Colour.blue(),
                      timestamp=datetime.datetime.utcnow())
        too_late = d.Embed(title=f"**{ctx.author.display_name}, You didn't click on time!**",
                           description=f"**Timed Out!**",
                           colour=d.Colour.red(),
                           timestamp=datetime.datetime.utcnow())
        yet.set_thumbnail(url=client.user.avatar_url)
        lost.set_thumbnail(url=client.user.avatar_url)
        win.set_thumbnail(url=client.user.avatar_url)
        tie.set_thumbnail(url=client.user.avatar_url)
        too_late.set_thumbnail(url=client.user.avatar_url)
        yet.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        lost.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        win.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        tie.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        too_late.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
        m = await ctx.send(embed=yet, components=[
            [Button(style=1, label='Rock'), Button(style=3, label='Paper'), Button(style=4, label='Scissors')]])

        def check(res):
            return ctx.author == res.user and res.channel == ctx.channel and res.message == m

        try:
            res = await client.wait_for("button_click", check=check, timeout=60)
        except asyncio.TimeoutError:
            await m.edit(embed=too_late, components=[])
            return
        try:
            player = res.component.label

            if player == comp:
                await m.edit(embed=tie, components=[])
                ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1",
                                             ctx.author.id)
                ties = ties[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_ties = $1 WHERE "user_id" = $2', ties,
                                        ctx.author.id)
            if player == 'Rock' and comp == 'Paper':
                await m.edit(embed=lost, components=[])
                loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1",
                                              ctx.author.id)
                loses = loses[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_loses = $1 WHERE "user_id" = $2', loses,
                                        ctx.author.id)
            if player == 'Rock' and comp == 'Scissors':
                await m.edit(embed=win, components=[])
                wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1",
                                             ctx.author.id)
                wins = wins[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_wins = $1 WHERE "user_id" = $2', wins,
                                        ctx.author.id)
            if player == 'Paper' and comp == 'Scissors':
                await m.edit(embed=lost, components=[])
                loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1",
                                              ctx.author.id)
                loses = loses[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_loses = $1 WHERE "user_id" = $2', loses,
                                        ctx.author.id)
            if player == 'Paper' and comp == 'Rock':
                await m.edit(embed=win, components=[])
                wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1",
                                             ctx.author.id)
                wins = wins[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_wins = $1 WHERE "user_id" = $2', wins,
                                        ctx.author.id)
            if player == 'Scissors' and comp == 'Rock':
                await m.edit(embed=lost, components=[])
                loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1",
                                              ctx.author.id)
                loses = loses[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_loses = $1 WHERE "user_id" = $2', loses,
                                        ctx.author.id)
            if player == 'Scissors' and comp == 'Paper':
                await m.edit(embed=win, components=[])
                wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1",
                                             ctx.author.id)
                wins = wins[0][0] + 1
                await client.db.execute('UPDATE last_rivals SET total_wins = $1 WHERE "user_id" = $2', wins,
                                        ctx.author.id)

            loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1",
                                          ctx.author.id)
            ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1",
                                         ctx.author.id)
            wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1",
                                         ctx.author.id)
            total_games = loses[0][0] + ties[0][0] + wins[0][0]
            await client.db.execute('UPDATE last_rivals SET total_games = $1 WHERE "user_id" = $2', total_games,
                                    ctx.author.id)
            return
        except:
            pass
    confirm_embed = d.Embed(
        title=f'**{ctx.author.name} Invited you to a Rock Paper Scissors Game**',
        description='Accept or Reject?', colour=d.Colour.blue()
    )
    timed_out = d.Embed(
        title='**Request Expired!**', description=f'**{ctx.author.mention} Invited You To Play A Game But '
                                                  f'It Took You Too Long To Reply.**', colour=d.Colour.red(),
        timestamp=datetime.datetime.utcnow()
    )
    timed_out_pub = d.Embed(
        title=f"**{member.name} Didn't Reply In Time.**", colour=d.Colour.red()
    )

    yet_author = d.Embed(title=f"{ctx.author.name} And {member.name}'s Rock Paper Scissors Game!",
                         description=f"**You haven't clicked on any button yet!**", colour=d.Colour.gold(),
                         timestamp=datetime.datetime.utcnow())
    yet_member = d.Embed(title=f"{member.name} And {ctx.author.name}'s Rock Paper Scissors Game!",
                         description=f"**You haven't clicked on any button yet!**", colour=d.Colour.gold(),
                         timestamp=datetime.datetime.utcnow())
    yet_author.set_thumbnail(url=client.user.avatar_url)
    yet_member.set_thumbnail(url=client.user.avatar_url)
    timed_out.set_thumbnail(url=client.user.avatar_url)
    timed_out.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    yet_member.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    yet_author.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    m_2 = await member.send('●────────────────────────────●', embed=confirm_embed,
                            components=[[Button(style=4, label='✅'), Button(style=3, label='❌')]])
    await ctx.send(embed=d.Embed(title=f'{ctx.author.name} Your Request Was Sent to {member.display_name}',
                                 colour=d.Colour.gold()))

    def check(res):
        return res.message == m_2

    try:
        res = await client.wait_for('button_click', check=check, timeout=60)
        choice = res.component.label
        if choice == '✅':
            accept = d.Embed(
                title=f"You Accepted {ctx.author.name}'s Match Offer",
                description='**The Game Will Start Soon**', colour=d.Colour.green()
            )
            await m_2.edit(embed=accept, components=[])
            await ctx.send(embed=d.Embed(title=f"**{member.name} Accepted {ctx.author.name}'s Match Offer**",
                                         colour=d.Colour.green()))
        else:
            reject = d.Embed(title=f"**You Rejected {ctx.author.name} Match Offer**",
                             colour=d.Colour.red())
            await m_2.edit(embed=reject, components=[])
            await ctx.send(embed=d.Embed(title=f"**{member.name} Rejected {ctx.author.name}'s Match Offer**",
                                         colour=d.Colour.red()))
            return
    except asyncio.TimeoutError:
        await m_2.edit(embed=timed_out, components=[])
        await ctx.send(embed=timed_out_pub)
        return

    await m_2.delete()
    m_2 = await member.send('●────────────────────────────●', embed=yet_member, components=[
        [Button(style=1, label='Rock'), Button(style=3, label='Paper'), Button(style=4, label='Scissors')]])
    m_3 = await ctx.author.send('●────────────────────────────●', embed=yet_author, components=[
        [Button(style=1, label='Rock'), Button(style=3, label='Paper'), Button(style=4, label='Scissors')]])

    author_pressed = d.Embed(title="**Button Pressed**", colour=d.Colour.gold(),
                             description=f"**Waiting For {member.mention}'s Choice.**")
    member_pressed = d.Embed(title="**Button Pressed**", colour=d.Colour.gold(),
                             description=f"**Waiting For {ctx.author.mention}'s Choice.**")
    a = 0
    author_choice = ''
    member_choice = ''
    while a != 2:
        def check(rep):
            return rep.message == m_2 or rep.message == m_3

        try:
            choice = await client.wait_for("button_click", check=check, timeout=30)

        except asyncio.TimeoutError:
            if author_choice == '' and member_choice == '':
                timed_out = d.Embed(title=f"{ctx.author.name} And {member.name} Didn't Click In Time",
                                    colour=d.Colour.red())
                timed_out_members = d.Embed(title="**You Both Didn't Click In Time.**", colour=d.Colour.red())
                await m_2.edit(embed=timed_out_members, components=[])
                await m_3.edit(embed=timed_out_members, components=[])
                await ctx.send(embed=timed_out)
                return
            elif author_choice == '' and member_choice != '':
                timed_out = d.Embed(title=f"{ctx.author.name} Didn't Click In Time, {member.name} Wins The Match.",
                                    colour=d.Colour.dark_blue())
                timed_out_member = d.Embed(title=f"**{ctx.author.name} Didn't Click In Time, You Won!**",
                                           colour=d.Colour.green())
                timed_out_author = d.Embed(title="**You Lost On Time.**", colour=d.Colour.red())
                await m_2.edit(embed=timed_out_member, components=[])
                await m_3.edit(embed=timed_out_author, components=[])
                await ctx.send(embed=timed_out)
                return
            elif author_choice != '' and member_choice == '':
                timed_out = d.Embed(title=f"{member.name} Didn't Click In Time, {ctx.author.name} Wins The Match.",
                                    colour=d.Colour.dark_blue())
                timed_out_author = d.Embed(title=f"**{member.name} Didn't Click In Time, You Won!**",
                                           colour=d.Colour.green())
                timed_out_member = d.Embed(title="**You Lost On Time.**", colour=d.Colour.red())
                await m_2.edit(embed=timed_out_member, components=[])
                await m_3.edit(embed=timed_out_author, components=[])
                await ctx.send(embed=timed_out)
                return
        if choice.user == ctx.author:
            author_choice = choice.component.label
            author_pressed.set_thumbnail(url=client.user.avatar_url)
            author_pressed.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
            await m_3.edit(embed=author_pressed, components=[])
            a += 1
        else:
            member_choice = choice.component.label
            member_pressed.set_thumbnail(url=client.user.avatar_url)
            member_pressed.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
            await m_2.edit(embed=member_pressed, components=[])
            a += 1
    tie_pub = d.Embed(title=f'**{ctx.author.name} and {member.name} Are In a Tie!**',
                      description=f'**They Both Chose {member_choice}.**', colour=d.Colour.gold(),
                      timestamp=datetime.datetime.utcnow())
    win_author_pub = d.Embed(title=f"**{ctx.author.name} Won!**",
                             description=f"**{ctx.author.name} Chose {author_choice} and {member.name} Chose {member_choice}.**",
                             colour=d.Colour.green(),
                             timestamp=datetime.datetime.utcnow())
    win_member_pub = d.Embed(title=f"**{member.name} Won!**",
                             description=f"**{member.name} Chose {member_choice} And {ctx.author.name} Chose {author_choice}.**",
                             colour=d.Colour.green(),
                             timestamp=datetime.datetime.utcnow())
    win_author = d.Embed(title='**You Won!**', description=f'**{member.name} Chose {member_choice}**',
                         colour=d.Colour.green(),
                         timestamp=datetime.datetime.utcnow())
    win_member = d.Embed(title='**You Won!**', description=f'**{ctx.author.name} Chose {author_choice}**',
                         colour=d.Colour.green(),
                         timestamp=datetime.datetime.utcnow())
    lost_author = d.Embed(title='**You Lost.**', description=f'**{member.name} Chose {member_choice}**',
                          colour=d.Colour.red(),
                          timestamp=datetime.datetime.utcnow())
    lost_member = d.Embed(title='**You Lost.**', description=f'**{ctx.author.name} Chose {author_choice}**',
                          colour=d.Colour.red(),
                          timestamp=datetime.datetime.utcnow())

    tie_member = d.Embed(title=f"**You And {ctx.author.name} Are In A Tie!**",
                         description=f'**You And {ctx.author.name} Chose {member_choice}.**',
                         colour=d.Colour.gold(),
                         timestamp=datetime.datetime.utcnow())
    tie_author = d.Embed(title=f"**You And {member.name} Are In A Tie!**",
                         description=f'**You And {member.name} Chose {member_choice}.**', colour=d.Colour.gold(),
                         timestamp=datetime.datetime.utcnow())

    tie_author.set_thumbnail(url=client.user.avatar_url)
    tie_member.set_thumbnail(url=client.user.avatar_url)
    tie_pub.set_thumbnail(url=client.user.avatar_url)
    win_member.set_thumbnail(url=client.user.avatar_url)
    win_author.set_thumbnail(url=client.user.avatar_url)
    win_member_pub.set_thumbnail(url=client.user.avatar_url)
    win_author_pub.set_thumbnail(url=client.user.avatar_url)
    lost_member.set_thumbnail(url=client.user.avatar_url)
    lost_author.set_thumbnail(url=client.user.avatar_url)
    win_member.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    win_author.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    win_author_pub.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    win_member_pub.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    tie_pub.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    tie_member.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    tie_author.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    lost_member.set_footer(text=client.user.name, icon_url=client.user.avatar_url)
    lost_author.set_footer(text=client.user.name, icon_url=client.user.avatar_url)

    author_wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1", ctx.author.id)
    author_loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1", ctx.author.id)
    author_ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1", ctx.author.id)

    member_wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1", member.id)
    member_loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1", member.id)
    member_ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1", member.id)

    if member_choice == author_choice:
        await ctx.send(embed=tie_pub)
        await m_2.edit(embed=tie_member, components=[])
        await m_3.edit(embed=tie_author, components=[])
        update_member = member_ties[0][0] + 1
        update_author = author_ties[0][0] + 1
        await client.db.execute("UPDATE last_rivals SET total_ties = $1 WHERE user_id = $2", update_member, member.id)
        await client.db.execute("UPDATE last_rivals SET total_ties = $1 WHERE user_id = $2", update_author,
                                ctx.author.id)
    if member_choice == 'Rock' and author_choice == 'Paper':
        await ctx.send(embed=win_author_pub)
        await m_2.edit(embed=lost_member, components=[])
        await m_3.edit(embed=win_author, components=[])
        update_member = member_loses[0][0] + 1
        update_author = author_wins[0][0] + 1
        await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_member,
                                member.id)
        await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_author,
                                ctx.author.id)
    if member_choice == 'Rock' and author_choice == 'Scissors':
        await ctx.send(embed=win_member_pub)
        await m_2.edit(embed=win_member, components=[])
        await m_3.edit(embed=lost_author, components=[])
        update_member = member_wins[0][0] + 1
        update_author = author_loses[0][0] + 1
        await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_member,
                                member.id)
        await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_author,
                                ctx.author.id)
    if member_choice == 'Paper' and author_choice == 'Rock':
        await ctx.send(embed=win_member_pub)
        await m_2.edit(embed=win_member, components=[])
        await m_3.edit(embed=lost_author, components=[])
        update_member = member_wins[0][0] + 1
        update_author = author_loses[0][0] + 1
        await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_member,
                                member.id)
        await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_author,
                                ctx.author.id)
    if member_choice == 'Paper' and author_choice == 'Scissors':
        await ctx.send(embed=win_author_pub)
        await m_2.edit(embed=lost_member, components=[])
        await m_3.edit(embed=win_author, components=[])
        update_member = member_loses[0][0] + 1
        update_author = author_wins[0][0] + 1
        await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_member,
                                member.id)
        await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_author,
                                ctx.author.id)
    if member_choice == "Scissors" and author_choice == "Rock":
        await ctx.send(embed=win_author_pub)
        await m_2.edit(embed=lost_member, components=[])
        await m_3.edit(embed=win_author, components=[])
        update_member = member_loses[0][0] + 1
        update_author = author_wins[0][0] + 1
        await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_member,
                                member.id)
        await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_author,
                                ctx.author.id)
    if member_choice == "Scissors" and author_choice == "Paper":
        await ctx.send(embed=win_member_pub)
        await m_2.edit(embed=win_member, components=[])
        await m_3.edit(embed=lost_author, components=[])
        update_member = member_wins[0][0] + 1
        update_author = author_loses[0][0] + 1
        await client.db.execute("UPDATE last_rivals SET total_wins = $1 WHERE user_id = $2", update_member,
                                member.id)
        await client.db.execute("UPDATE last_rivals SET total_loses = $1 WHERE user_id = $2", update_author,
                                ctx.author.id)
    author_wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1", ctx.author.id)
    author_loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1", ctx.author.id)
    author_ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1", ctx.author.id)
    total_author = author_wins[0][0] + author_loses[0][0] + author_ties[0][0]
    member_wins = await client.db.fetch("SELECT total_wins FROM last_rivals WHERE user_id = $1", member.id)
    member_loses = await client.db.fetch("SELECT total_loses FROM last_rivals WHERE user_id = $1", member.id)
    member_ties = await client.db.fetch("SELECT total_ties FROM last_rivals WHERE user_id = $1", member.id)
    total_member = member_wins[0][0] + member_loses[0][0] + member_ties[0][0]

    await client.db.execute("UPDATE last_rivals SET total_games = $1 WHERE user_id = $2", total_member, member.id)
    await client.db.execute("UPDATE last_rivals SET total_games = $1 WHERE user_id = $2", total_author,
                            ctx.author.id)


client.remove_command("help")


@client.command()
async def help(ctx):
    help_embed = d.Embed(title='**𝙍𝙥𝙎 | Commands**',
                         description=f'**[Invite me](https://discord.com/api/oauth2/authorize?client_id=871867006675202050&permissions=8&scope=bot) | [Donate](https://paypal.me/rpsyv?locale.x=he_IL) | [Vote me]'
                                     f'(https://top.gg/bot/871867006675202050)**\n\n'
                                     '**For More Info About The Commands Click One Of The Categories.**',
                         colour=d.Colour.dark_grey())
    help_embed.set_thumbnail(
        url=client.user.avatar_url)
    help_embed.set_footer(text="Saw a bug? Report it with !report-bug <bug_info>")
    await ctx.send(embed=help_embed, components=[Select(placeholder="Categories", options=
    [
        SelectOption(
            label="Offline Rps",
            value='hey',
            description="How To Play With The Bot", emoji="🤖"
        ),
        SelectOption(
            label="Invite A Friend",
            value='hey_2',
            description="How To Invite A Friend To A Game", emoji="👦🏻"
        ),
        SelectOption(
            label="Host A Match",
            value='hey_3',
            description="How To Host A Match Between 2 Members", emoji="🆚"
        ),
    ])])

    offline = d.Embed(title="**Offline Rps**", description="**In order to play an offline game against the bot, "
                                                           "you need to type:** `!rps`",
                      colour=d.Colour.dark_grey(), timestamp=datetime.datetime.utcnow())
    offline.set_thumbnail(
        url=client.user.avatar_url)

    while True:
        try:
            event = await client.wait_for("select_option")
            category = event.component[0].label
            if category == 'Offline Rps':
                await event.respond(
                    type=InteractionType.ChannelMessageWithSource,
                    ephemeral=True,
                    embed=offline
                )
        except:
            pass


client.loop.run_until_complete(create_db_pool())
client.run(TOKEN)
