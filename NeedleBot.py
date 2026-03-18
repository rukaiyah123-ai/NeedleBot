import discord
import random
import asyncio
from discord.ext import commands

# Create a bot instance with a command prefix and intents
intents = discord.Intents.all()
intents.messages = True
intents.guilds = True
bot = commands.Bot(command_prefix='!', intents=intents, case_insensitive=True)
bot.remove_command('help')

# Help command
@bot.command()
async def help(ctx):
    embed = discord.Embed(
        title="Help",
        description="!help - Shows a list of commands.\n!needy - Please don't call me Needy!\n!ban - Ban a user who broke your server rules\n!kick - Kick a user who you warned.\n!purge - Specify a number to clear the number of messages.\n!giveaway - Start a giveaway to give a prize!\n!reactionrole - Create Reaction roles for your server.",
        color=discord.Color.blue()
    )
    await ctx.channel.send(embed=embed)

# Define a command that responds when the user mentions "Needy"
@bot.command()
async def needy(ctx):
    await ctx.reply("*slaps* Don't call me Needy!")

#Moderation commands
#Kick user
@bot.command()
@commands.has_any_role('Admin', 'Moderator', 'Owner') 
@commands.has_permissions(manage_messages=True)
async def kick(ctx, member: discord.Member, *, reason=None):
    await member.kick(reason=reason)
    if reason is None:
        reason = "This user was kicked by " + ctx.message.author.name
    await ctx.send(f'{member.display_name} has been kicked. Reason: {reason}')

#Ban user 
@bot.command()
@commands.has_any_role('Admin', 'Moderator', 'Owner') 
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason=None):
    await member.ban(reason=reason)
    await ctx.send(f'{member.display_name} has been banned. Reason: {reason}')

#Purge messages
@bot.command()
@commands.has_any_role('Admin', 'Moderator', 'Owner') 
@commands.has_permissions(manage_messages=True)
async def purge(ctx, limit: int):
    await ctx.channel.purge(limit=limit+1)

# Verification command
class Verification(discord.ui.View):
    def __init__(self):
        super().__init__()
    @discord.ui.button(label="Verify", style=discord.ButtonStyle.green)
    async def verify(self, interaction, button):
        role = 1163547694573289622
        user = interaction.user
        if role not in user.roles:
            await user.add_roles(user.guild.get_role(role))
            await user.send("You have been verified!")

@bot.command()
async def verify(ctx):
    embed = discord.Embed(title="Verification", description="Click the button below to verify.", color=discord.Color.blue())
    await ctx.send(embed=embed, view=Verification())

# Giveaway command
@bot.command()
@commands.has_any_role('Admin', 'Moderator', 'Owner')
@commands.has_permissions(manage_messages=True)
async def giveaway(ctx, duration: int, *, prize: str):
    """
    Starts a giveaway.
    :param duration: The duration of the giveaway in seconds.
    :param prize: The prize for the giveaway.
    """
    embed = discord.Embed(
        title="🎉 **GIVEAWAY** 🎉",
        description=f"Prize: **{prize}**\nReact with 🎉 to enter!\nTime: {duration} seconds",
        color=discord.Color.green()
    )
    giveaway_message = await ctx.send(embed=embed)
    await giveaway_message.add_reaction("🎉")

    await asyncio.sleep(duration)

    giveaway_message = await ctx.channel.fetch_message(giveaway_message.id)
    users = await giveaway_message.reactions[0].users().flatten()
    users.remove(bot.user)

    if not users:
        await ctx.send("No one participated in the giveaway.")
    else:
        winner = random.choice(users)
        await ctx.send(f"🎉 Congratulations {winner.mention}! You won **{prize}**!")

# Telling non-admins or non-moderators that they can't moderate
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingAnyRole):
        await ctx.send("You do not have permission to use this command.")

# Event to welcome a new member
@bot.event
async def on_member_join(member):
    welcome_channel = member.guild.system_channel
    if welcome_channel is not None:
        welcome_message = f"Welcome to {member.guild.name}, {member.mention}. We're glad to have you here! Make sure to follow server rules before getting started."
        await welcome_channel.send(welcome_message)

# Event to send a leaving message when a member leaves
@bot.event
async def on_member_remove(member):
    leave_channel = member.guild.system_channel
    if leave_channel is not None:
        leave_message = f"{member.display_name} has left the server. Goodbye, we'll miss you!"
        await leave_channel.send(leave_message)

# Event to print a message when the bot is ready
@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name} ({bot.user.id})')
    await bot.change_presence(activity=discord.Game(name='Being Awesome and Adorable'))

bot.run('MTE2MTQ2NzA2MTE2NDMxNDY2NQ.GJbjr-.mMUR40EiMFuO6rQpujI-UyzKavbBoeCBuW6Uc8')
