import discord
from discord.ext import commands
from discord.ui import Button, View
import time

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True 

bot = commands.Bot(command_prefix="!", intents=intents)

class AbsoluteVerificationView(View):
    def __init__(self):
        super().__init__(timeout=None) 

    @discord.ui.button(label="Verify", style=discord.ButtonStyle.blurple, custom_id="btx_absolute_secure_v30")
    async def verify_button(self, interaction: discord.Interaction, button: Button):
        guild = interaction.guild
        member = interaction.user
        role = discord.utils.get(guild.roles, name="Member")
        
        if role is None:
            role = await guild.create_role(name="Member", color=discord.Color.blue())

        try:
            new_nickname = f"SEXY {member.display_name}"
            if len(new_nickname) > 32:
                new_nickname = new_nickname[:32]
            await member.edit(nick=new_nickname)
        except discord.Forbidden:
            print(f"Cannot change nickname for {member.name}.")

        if role in member.roles:
            await interaction.response.send_message("❌ You are already verified!", ephemeral=True)
        else:
            await member.add_roles(role)
            await interaction.response.send_message("✅ Verification Successful! Nickname updated and channels unlocked.", ephemeral=True)

@bot.event
async def on_ready():
    bot.add_view(AbsoluteVerificationView())
    print(f'{bot.user.name} এখন অনলাইন এবং ডাবল মেসেজ ফিক্সড সিস্টেম রেডি!')

@bot.event
async def on_member_join(member):
    guild = member.guild
    welcome_channel = None
    for ch in guild.text_channels:
        if "ᴡᴇʟᴄᴏᴍᴇ" in ch.name or "welcome" in ch.name.lower():
            welcome_channel = ch
            break
    if welcome_channel:
        embed = discord.Embed(
            title="📥 Welcome to the Server!",
            description=f"Hey {member.mention}, welcome to **{guild.name}**! 🎉\nPlease verify yourself and enjoy!",
            color=discord.Color.green()
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.set_footer(text=f"Total Members: {guild.member_count}")
        await welcome_channel.send(embed=embed)

# 📤 মেম্বার লিভ নিলে নাম মিলিয়ে আলাদা আলাদা চ্যানেলে মেসেজ যাবে
@bot.event
async def on_member_remove(member):
    guild = member.guild
    leave_channel = None
    log_channel = None
    
    # নাম খোঁজার লজিকটি কঠোরভাবে ফিক্স করা হলো যেন একটির মেসেজ অন্যটিতে না যায়
    for ch in guild.text_channels:
        channel_name_lower = ch.name.lower()
        
        # যদি নামের মধ্যে 'log' বা 'ʟᴏɢ' থাকে তবে সেটি নিশ্চিতভাবেই সিকিউরিটি লগ চ্যানেল
        if "log" in channel_name_lower or "ʟᴏɢ" in ch.name:
            log_channel = ch
        # যদি শুধু 'leave' বা 'ʟᴇᴀᴠᴇ' থাকে এবং 'log' শব্দটি না থাকে, তবেই সেটি পাবলিক চ্যানেল
        elif ("leave" in channel_name_lower or "ʟᴇᴀᴠᴇ" in ch.name) and ("log" not in channel_name_lower and "ʟᴏɢ" not in ch.name):
            leave_channel = ch

    # ১. সাধারণ মেম্বারদের জন্য শুধুমাত্র পাবলিক #┃ʟᴇᴀᴠᴇ চ্যানেলে বিদায় বার্তা যাবে
    if leave_channel:
        embed_public = discord.Embed(
            title="📤 Goodbye!",
            description=f"**{member.name}** just left the server. 😢\nWe hope to see you back again!",
            color=discord.Color.red()
        )
        embed_public.set_thumbnail(url=member.display_avatar.url)
        embed_public.set_footer(text=f"Total Members: {guild.member_count}")
        try:
            await leave_channel.send(embed=embed_public)
        except Exception as e:
            print(f"Error sending to leave channel: {e}")

    # ২. ওনার/অ্যাডমিনদের জন্য শুধুমাত্র গোপন #┃ʟᴇᴀᴠᴇ-ʟᴏɢ চ্যানেলে অফিশিয়াল রিপোর্ট যাবে
    if log_channel:
        current_unix_time = int(time.time())
        discord_time_format = f"<t:{current_unix_time}:F>" 

        embed_log = discord.Embed(
            title="🚨 MEMBER LEAVE REPORT",
            description=f"An user has officially left **{guild.name}**.\n\n**⏱️ Left At (BD Time):** {discord_time_format}",
            color=discord.Color.orange()
        )
        embed_log.add_field(name="👤 User Nickname/Name", value=f"{member.display_name} ({member.name})", inline=True)
        embed_log.add_field(name="🆔 Discord User ID", value=f"`{member.id}`", inline=True)
        embed_log.add_field(name="📅 Joined Discord At", value=member.created_at.strftime("%d %B %Y"), inline=False)
        embed_log.set_thumbnail(url=member.display_avatar.url)
        embed_log.set_footer(text=f"Remaining Live Members: {guild.member_count}")
        
        try:
            await log_channel.send(embed=embed_log)
        except Exception as e:
            print(f"Error sending to log channel: {e}")

@bot.command()
async def setup_security(ctx):
    guild = ctx.guild
    await ctx.send("⏳ Setting up verification panel and locking channels...")
    try:
        member_role = discord.utils.get(guild.roles, name="Member")
        if member_role is None:
            member_role = await guild.create_role(name="Member", color=discord.Color.blue())

        verify_channel = None
        for ch in guild.text_channels:
            if "verify" in ch.name.lower() or "ᴠᴇʀɪғɪᴄᴀᴛɪclassᴏɴ" in ch.name or "ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ" in ch.name or "verification" in ch.name.lower():
                verify_channel = ch
                break

        if verify_channel is None:
            await ctx.send("❌ Error: Verification channel not found!")
            return

        for category in guild.categories:
            if "verify" not in category.name.lower() and "verification" not in category.name.lower():
                await category.set_permissions(guild.default_role, view_channel=False)
                await category.set_permissions(member_role, view_channel=True, send_messages=True)

        embed = discord.Embed(
            title="Security 🛡️",
            description="This server requires you to verify yourself to get access to other channels. Click the button below to format your username and enter.",
            color=discord.Color.blue()
        )
        embed.set_image(url="https://imgur.com") 

        await verify_channel.send(embed=embed, view=AbsoluteVerificationView())
        await ctx.send(f"✅ Full System Setup complete in {verify_channel.mention}!")
    except discord.HTTPException as e:
        await ctx.send(f"❌ Error occurred: {e}")

bot.run('MTUyMDAxOTA5MjgxODYyNDY0Mg.GcIGus.-f8S4IO9QOuAMcRcI7DjIwiidfwbkGogyfuncM')
