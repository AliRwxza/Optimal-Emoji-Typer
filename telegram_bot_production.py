# Production-Ready Telegram Bot with Environment Variables
# Ready for Render, Railway, or any cloud platform

from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def min_energy_with_steps(n: int):
    """Calculate minimum energy to produce n emojis with optimal steps"""
    dp = [0] * (n + 1)
    parent = [None] * (n + 1)
    
    if n == 0:
        return 0, []
    
    dp[1] = 1
    parent[1] = ("type", 0)
    
    for i in range(2, n + 1):
        best = dp[i - 1] + 1
        parent[i] = ("type", i - 1)
        
        for j in range(1, int(i ** 0.5) + 1):
            if i % j == 0:
                d1 = j
                d2 = i // j
                
                if d1 < i:
                    m = i // d1
                    cost = dp[d1] + 2 + 2 * (m - 1)
                    if cost < best:
                        best = cost
                        parent[i] = ("copy", d1, m - 1)
                
                if d2 < i and d2 != d1:
                    m = i // d2
                    cost = dp[d2] + 2 + 2 * (m - 1)
                    if cost < best:
                        best = cost
                        parent[i] = ("copy", d2, m - 1)
        
        dp[i] = best
    
    ops = []
    cur = n
    
    while cur > 0:
        p = parent[cur]
        if p[0] == "type":
            _, prev = p
            ops.append(f"📝 Type → now {cur} emoji{'s' if cur > 1 else ''}")
            cur = prev
        else:
            _, prev, paste_count = p
            ops.append(f"📋 Copy from {prev}, then paste {paste_count} time{'s' if paste_count > 1 else ''} → now {cur} emojis")
            cur = prev
    
    ops.reverse()
    return dp[n], ops


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming messages and detect laughter emojis"""
    
    try:
        message_text = update.message.text
        
        # Laughter emoji patterns
        laughter_emojis = ['😂'] #, '😅', '🤣', '😆', '😁']
        
        emoji_counts = {}
        for emoji in laughter_emojis:
            count = message_text.count(emoji)
            if count > 0:
                emoji_counts[emoji] = count
        
        if emoji_counts:
            response_parts = []
            
            for emoji, count in emoji_counts.items():
                response_parts.append(f"\n🎯 *{emoji} × {count} emojis*\n")
                
                energy, steps = min_energy_with_steps(count)
                response_parts.append(f"⚡ Minimum energy required: *{energy}*\n")
                response_parts.append("📊 Optimal strategy:\n")
                
                for step in steps:
                    response_parts.append(f"  • {step}\n")
            
            response = "".join(response_parts)
            await update.message.reply_text(response, parse_mode='Markdown')
            logger.info(f"Processed {sum(emoji_counts.values())} emojis from {update.message.from_user.username}")
    
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        await update.message.reply_text("❌ Error processing your message. Please try again.")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued"""
    welcome_text = """
Hi! 👋 I'm your *Emoji Energy Calculator Bot*!

Just send me any message with laughter emojis (😂😅🤣😆😁), and I'll calculate:
✨ The *minimum energy* needed to type them
📋 The *optimal strategy* (type vs. copy+paste)

Try sending: `😂😂😂😂😂😂`

What's the trick? Copy-paste operations can be more efficient than typing one by one!
"""
    await update.message.reply_text(welcome_text, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /help is issued"""
    help_text = """
*How to use:*
1️⃣ Send any message with laughter emojis
2️⃣ I'll analyze them and calculate the minimum energy
3️⃣ I'll show you the optimal strategy to type them

*Supported emojis:*
😂 😅 🤣 😆 😁

*Commands:*
/start - Show welcome message
/help - Show this help message
"""
    await update.message.reply_text(help_text, parse_mode='Markdown')


def main():
    """Start the bot"""
    # Get token from environment variable
    TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    
    if not TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN environment variable not set!")
    
    logger.info("🤖 Starting Emoji Energy Calculator Bot...")
    
    # Create the Application
    application = Application.builder().token(TOKEN).build()
    
    # Add handlers
    application.add_handler(MessageHandler(filters.Command(), start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start the bot
    logger.info("✅ Bot is running! Press Ctrl+C to stop.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
