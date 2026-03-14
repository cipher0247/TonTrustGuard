"""
TonTrustGuard - Advanced TON Blockchain Security Bot

Features:
- Real-time scam detection (automatic message analysis)
- Wallet reputation system (TON Scam Intelligence Network)
- Transaction safety simulation
- Advanced phishing detection
- Comprehensive risk scoring
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
import re

from config import BOT_TOKEN, TON_API
from modules.phishing_detection import detect_phishing
from modules.wallet_scan import scan_wallet_address, validate_wallet_address
from modules.transaction_checker import check_transaction
from modules.risk_score import generate_combined_risk_report, get_risk_advice
from modules.reputation_engine import reputation_engine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize bot and dispatcher
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Regex patterns
WALLET_PATTERN = r'\b[UQ][Q][\w\-]{44,}\b'
TON_AMOUNT_PATTERN = r'(?:send|transfer|pay|donate)\s+(\d+(?:\.\d+)?)\s*(?:ton|gram)?'

# Message handler states
LAST_PROCESSED = {}  # Track processed messages to avoid duplicates


def truncate_message(text: str, max_length: int = 3800) -> str:
    """Truncate message to Telegram limit."""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "\n\n[Message truncated - too long]"


def format_security_report(title: str, risk_score: int, threat_level: str, indicators: list, 
                          recommendations: str, details: str = "") -> str:
    """Format a professional security report."""
    
    # Threat level emoji mapping
    emoji_map = {
        'CRITICAL': '🚨',
        'HIGH': '⚠️',
        'MEDIUM': '⚡',
        'MODERATE': '⚠️',
        'LOW': 'ℹ️',
        'SUSPICIOUS': '🔍',
        'DANGEROUS': '⚠️',
        'SAFE': '✅',
        'MINIMAL': '✅',
        'UNKNOWN': '❓',
        'CRITICAL_RISK': '🚨',
        'HIGH_RISK': '⚠️',
        'MEDIUM_RISK': '⚡',
        'LOW_RISK': '✅'
    }
    
    emoji = emoji_map.get(threat_level, '❓')
    
    report = f"{emoji} {title}\n"
    report += "=" * 40 + "\n\n"
    
    report += f"Risk Score: {risk_score}/100\n"
    report += f"Status: {threat_level}\n"
    
    if details:
        report += f"\n{details}\n"
    
    if indicators:
        report += f"\nIndicators Detected:\n"
        for i, indicator in enumerate(indicators[:8], 1):
            report += f"{i}. {indicator}\n"
    
    report += f"\nRecommendation:\n{recommendations}\n"
    
    return truncate_message(report)


def extract_wallet_addresses(text: str) -> list:
    """Extract TON wallet addresses from text."""
    return re.findall(WALLET_PATTERN, text)


def extract_amount(text: str) -> float:
    """Extract transaction amount from text."""
    match = re.search(TON_AMOUNT_PATTERN, text, re.IGNORECASE)
    if match:
        try:
            return float(match.group(1))
        except (ValueError, IndexError):
            return 0
    return 0


# ==================== COMMAND HANDLERS ====================

@dp.message(CommandStart())
async def start_handler(message: Message):
    """Handle /start command."""
    welcome = """🛡️ TonTrustGuard - Advanced TON Security

Your personal AI security assistant for the TON blockchain.

Available Commands:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
/scan_message - Analyze text for phishing
/scan_wallet - Check wallet security
/check_transaction - Pre-transaction safety check
/simulate_transfer - Simulate a transaction
/reputation - View wallet reputation
/risk_report - Explain risk scoring
/help - Full command guide

🚀 Quick Start:
Just send a message or wallet address!
I'll automatically analyze it for scams.

Example:
Send UQDaxCLB00P7ymf6sCbaj... 
(I'll analyze the wallet)

Or send any suspicious text:
"Send 10 TON to claim your reward"
(I'll detect the scam)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Status: ✅ Online and monitoring
"""
    await message.answer(truncate_message(welcome))


@dp.message(Command("scan_message"))
async def scan_message_handler(message: Message):
    """Handle /scan_message command."""
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer("""📝 Usage: /scan_message <text>

Analyzes text for phishing patterns, scam indicators, and suspicious content.

Examples:
/scan_message Send 10 TON to claim your NFT reward
/scan_message Click here for free airdrop!
""")
        return
    
    text_to_scan = args[1]
    status_msg = await message.answer("🔍 Scanning message...")
    
    try:
        result = detect_phishing(text_to_scan)
        await status_msg.edit_text(truncate_message(result))
    except Exception as e:
        await status_msg.edit_text(f"❌ Error: {str(e)[:200]}")


@dp.message(Command("scan_wallet"))
async def scan_wallet_handler(message: Message):
    """Handle /scan_wallet command."""
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer("""💰 Usage: /scan_wallet <address>

Analyzes TON wallet for:
• Account status and age
• Transaction patterns
• Balance anomalies
• Network risk signals

Example:
/scan_wallet UQCD4V-Z5tb94X-KVzj_6YXW-QvxqaBOe-SwwqNvlvHMTTE1
""")
        return
    
    wallet_address = args[1].strip()
    
    if not validate_wallet_address(wallet_address):
        await message.answer("❌ Invalid wallet address format.\n\nExpected: UQ... or EQ... (44+ characters)")
        return
    
    status_msg = await message.answer("🔍 Scanning wallet...")
    
    try:
        result = scan_wallet_address(wallet_address)
        
        # Update reputation tracking
        reputation_engine.increment_scan_count(wallet_address)
        
        await status_msg.edit_text(truncate_message(result))
        
    except Exception as e:
        await status_msg.edit_text(f"❌ Error scanning wallet: {str(e)[:200]}")


@dp.message(Command("check_transaction"))
async def check_transaction_handler(message: Message):
    """Handle /check_transaction command."""
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer("""💸 Usage: /check_transaction <address> <amount>

Pre-transaction safety analysis.
Evaluates wallet reputation and transfer risk.

Examples:
/check_transaction UQCD4V-Z5tb94X-KVzj... 50
/check_transaction EQAz... 100.5

Analysis includes:
• Destination wallet status
• Transfer amount risk
• Network signals
• Personalized recommendation
""")
        return
    
    parts = args[1].split()
    if len(parts) < 2:
        await message.answer("❌ Please provide wallet address and amount.\n\n/check_transaction <address> <amount>")
        return
    
    destination = parts[0]
    try:
        amount = float(parts[1])
    except ValueError:
        await message.answer("❌ Invalid amount. Please provide a valid number.")
        return
    
    if not validate_wallet_address(destination):
        await message.answer("❌ Invalid destination wallet address.")
        return
    
    status_msg = await message.answer("🔍 Analyzing transaction...")
    
    try:
        result = check_transaction(destination, amount)
        await status_msg.edit_text(truncate_message(result))
    except Exception as e:
        await status_msg.edit_text(f"❌ Error: {str(e)[:200]}")


@dp.message(Command("simulate_transfer"))
async def simulate_transfer_handler(message: Message):
    """Handle /simulate_transfer command - Advanced transaction simulation."""
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer("""🔮 Usage: /simulate_transfer <wallet> <amount>

Predicts transaction safety BEFORE sending funds.

Advanced analysis includes:
• Wallet reputation score
• Transaction history patterns
• Balance anomalies
• Network integrity signals
• Estimated transfer success

Example:
/simulate_transfer UQCD4V-Z5tb... 50
""")
        return
    
    parts = args[1].split()
    if len(parts) < 2:
        await message.answer("❌ Please provide wallet address and amount.\nFormat: /simulate_transfer <address> <amount>")
        return
    
    destination = parts[0]
    try:
        amount = float(parts[1])
    except ValueError:
        await message.answer("❌ Invalid amount.")
        return
    
    if not validate_wallet_address(destination):
        await message.answer("❌ Invalid wallet address.")
        return
    
    status_msg = await message.answer("🔮 Simulating transaction...")
    
    try:
        # Get wallet reputation
        reputation_score = reputation_engine.get_reputation_score(destination)
        wallet_stats = reputation_engine.get_wallet_stats(destination)
        
        # Perform transaction check
        check_result = check_transaction(destination, amount)
        
        # Extract risk score from check result (parse the response)
        # The result contains text like "Risk Score: XX/100"
        risk_match = re.search(r'Risk Score: (\d+)/100', check_result)
        tx_risk_score = int(risk_match.group(1)) if risk_match else 50
        
        # Build simulation report
        simulation_report = "🔮 TonTrustGuard Transaction Simulator\n"
        simulation_report += "=" * 45 + "\n\n"
        simulation_report += f"Recipient: {destination[:30]}...\n"
        simulation_report += f"Amount: {amount} TON\n\n"
        
        # Risk calculation
        combined_risk = (tx_risk_score * 0.6) + (100 - reputation_score) * 0.4
        combined_risk = min(100, max(0, int(combined_risk)))
        
        if combined_risk <= 30:
            risk_level = "✅ SAFE"
        elif combined_risk <= 50:
            risk_level = "⚡ MODERATE"
        elif combined_risk <= 70:
            risk_level = "⚠️ HIGH"
        else:
            risk_level = "🚨 CRITICAL"
        
        simulation_report += f"Simulation Risk: {combined_risk}/100\n"
        simulation_report += f"Threat Level: {risk_level}\n\n"
        
        simulation_report += f"Reputation Analysis:\n"
        simulation_report += f"• Wallet Reputation: {reputation_score}/100\n"
        simulation_report += f"• Network Threat Level: {wallet_stats['threat_level']}\n"
        simulation_report += f"• Scans: {wallet_stats['scan_count']}\n"
        simulation_report += f"• User Flags: {wallet_stats['user_flags']}\n\n"
        
        simulation_report += f"Transfer Risk Factors:\n"
        simulation_report += f"• Transfer Risk Score: {tx_risk_score}/100\n\n"
        
        if combined_risk <= 30:
            simulation_report += "✅ VERDICT: Transaction appears SAFE.\n"
            simulation_report += "Proceed with confidence.\n"
        elif combined_risk <= 50:
            simulation_report += "⚡ VERDICT: Transaction is MODERATE risk.\n"
            simulation_report += "Verify recipient before sending.\n"
        elif combined_risk <= 70:
            simulation_report += "⚠️ VERDICT: Transaction is HIGH risk.\n"
            simulation_report += "Double-check recipient and amount.\n"
        else:
            simulation_report += "🚨 VERDICT: Transaction is CRITICAL risk.\n"
            simulation_report += "⛔ DO NOT PROCEED without review.\n"
        
        await status_msg.edit_text(truncate_message(simulation_report))
        
    except Exception as e:
        await status_msg.edit_text(f"❌ Simulation error: {str(e)[:200]}")


@dp.message(Command("reputation"))
async def reputation_handler(message: Message):
    """Handle /reputation command."""
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer("""📊 Usage: /reputation <wallet>

View TON Scam Intelligence Network reputation for a wallet.

Reputation Score: 0-100
• 70-100: Safe
• 50-69: Moderate Risk
• 25-49: High Risk
• 0-24: Critical Risk

Example:
/reputation UQCD4V-Z5tb94X-KVzj...
""")
        return
    
    wallet_address = args[1].strip()
    
    if not validate_wallet_address(wallet_address):
        await message.answer("❌ Invalid wallet address.")
        return
    
    status_msg = await message.answer("🔍 Checking reputation...")
    
    try:
        report = reputation_engine.get_reputation_report(wallet_address)
        await status_msg.edit_text(truncate_message(report))
    except Exception as e:
        await status_msg.edit_text(f"❌ Error: {str(e)[:200]}")


@dp.message(Command("risk_report"))
async def risk_report_handler(message: Message):
    """Handle /risk_report command."""
    report = """📊 TonTrustGuard Risk Scoring System

Risk scores combine three dimensions:

1️⃣ PHISHING DETECTION (40% weight)
   Analyzes text for scam phrases, suspicious patterns
   Examples: "Send TON to claim reward"
   Score: 0-100

2️⃣ WALLET BEHAVIOR (30% weight)
   Evaluates transaction history and patterns
   Examples: Brand new wallets, unusual activity
   Score: 0-100

3️⃣ TRANSACTION RISK (30% weight)
   Predicts transfer safety
   Examples: Large amount to suspicious wallet
   Score: 0-100

COMBINED SCORE (Final Risk)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
0-24:   ✅ MINIMAL - Safe to proceed
25-39:  ✅ LOW - Generally safe
40-54:  ⚡ MODERATE - Verify details
55-69:  ⚠️ SUSPICIOUS - Caution advised
70-84:  ⚠️ HIGH - Do not send large amounts
85-100: 🚨 CRITICAL - Avoid entirely

REPUTATION SYSTEM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Wallets tracked in TON Scam Intelligence Network:
Starting score: 100/100

Risk Factors Reduce Score:
• Phishing association: -30
• Brand new wallet: -20
• Suspicious transactions: -25
• User reports: -10

━━━━━━━━━━━━━━━━━
Every scan improves our network intelligence
and protects the TON ecosystem.
"""
    await message.answer(truncate_message(report))


@dp.message(Command("help"))
async def help_handler(message: Message):
    """Handle /help command."""
    help_text = """🆘 TonTrustGuard Help & Command Reference

MANUAL COMMANDS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
/scan_message <text>
  Analyze text for phishing and scam patterns

/scan_wallet <address>
  Deep analysis of wallet security and patterns

/check_transaction <address> <amount>
  Pre-transaction safety verification

/simulate_transfer <address> <amount>
  Full transaction safety prediction

/reputation <address>
  View wallet reputation in TON Scam Network

AUTOMATIC DETECTION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Send any text or wallet address and I'll auto-analyze:

Examples that trigger auto-detection:
✓ "Send 10 TON to claim your reward"
✓ "UQDaxCLB00P7ymf6sCbaj..."
✓ "Airdrop claiming now!"

QUICK EXAMPLES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔍 Scan message:
/scan_message Click here for free airdrop

💰 Scan wallet:
/scan_wallet UQCD4V-Z5tb94X-KVzj_6YXW...

💸 Check before sending:
/check_transaction UQCD4V... 50

🔮 Simulate transaction:
/simulate_transfer UQCD4V... 100

📊 View reputation:
/reputation UQCD4V...

THREAT LEVELS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 CRITICAL: Confirmed scam/fraud
⚠️ HIGH: Strong suspicious indicators
⚡ MEDIUM: Caution recommended
ℹ️ LOW: Minor concerns
✅ SAFE: No known issues

Need more help? Ask me anything about TON security!
"""
    await message.answer(truncate_message(help_text))


# ==================== AUTO-DETECTION HANDLER ====================

@dp.message(F.text)
async def auto_detect_handler(message: Message):
    """
    Automatically analyze incoming messages for scams and wallet addresses.
    
    Supports:
    - Phishing detection from text
    - Wallet address detection and analysis
    - Transaction patterns
    """
    
    text = message.text.strip()
    
    # Skip if it's a command
    if text.startswith('/'):
        return
    
    # Check for wallet addresses
    wallets = extract_wallet_addresses(text)
    
    if wallets:
        # Auto-scan wallet
        for wallet in wallets[:1]:  # Limit to first wallet to avoid spam
            status_msg = await message.answer(f"🔍 Detected wallet address...\nScanning {wallet[:30]}...")
            
            try:
                result = scan_wallet_address(wallet)
                
                # Update reputation
                reputation_engine.increment_scan_count(wallet)
                
                await status_msg.edit_text(truncate_message(result))
            except Exception as e:
                await status_msg.edit_text(f"❌ Error: {str(e)[:200]}")
    
    else:
        # Analyze text for phishing/scams
        if len(text) > 10:  # Minimum length to avoid noise
            # Check if text contains suspicious patterns
            phishing_result = detect_phishing(text)
            
            # Only respond if significant threat detected
            if "CRITICAL" in phishing_result or "DANGEROUS" in phishing_result or "SUSPICIOUS" in phishing_result:
                try:
                    await message.answer(truncate_message(f"🚨 Automatic Alert\n\n{phishing_result}"))
                except Exception as e:
                    logger.error(f"Error sending auto-detection alert: {e}")


# ==================== MAIN FUNCTION ====================

async def main():
    """Start the bot."""
    print("=" * 60)
    print("🛡️  TonTrustGuard - Advanced TON Security Assistant")
    print("=" * 60)
    print("Status: Starting bot...")
    print("Features:")
    print("✓ Real-time scam detection")
    print("✓ TON Scam Intelligence Network (Reputation)")
    print("✓ Transaction simulator")
    print("✓ Automatic message analysis")
    print("=" * 60)
    print("Press Ctrl+C to stop")
    print("=" * 60)
    print()
    
    try:
        logger.info("🚀 TonTrustGuard starting...")
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("⛔ Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
