# 🛡️ TonTrustGuard

**AI-Powered Security Assistant for the TON Blockchain**

TonTrustGuard is a Telegram bot that protects users in the TON ecosystem by analyzing wallets, messages, and transactions for potential scams and phishing attempts.

---

## 🎯 Features

### 1. **Wallet Security Analysis** 💰
- Analyzes TON wallet behavior and transaction patterns
- Detects suspicious wallet activities
- Evaluates wallet age and history
- Provides risk score (0-100)

### 2. **Phishing Detection** 🎣
- AI-powered scam message detection
- Analyzes text patterns for common scam indicators
- Detects phishing links and red flags
- Confidence scoring

### 3. **Transaction Safety Verification** 💸
- Pre-transaction risk assessment
- Destination wallet analysis
- Amount verification
- Smart contract interaction checks

### 4. **Dynamic Risk Scoring** 📊
- Multi-factor risk calculation
- Combines wallet, phishing, and transaction analysis
- Clear threat level indicators (Safe → Dangerous)
- Actionable recommendations

---

## 🚀 Quick Start

### Installation

```bash
# Clone or download the project
cd TonTrustGuard

# Install dependencies
pip install -r requirements.txt
```

### Configuration

1. **Get Telegram Bot Token**
   - Talk to [@BotFather](https://t.me/botfather) on Telegram
   - Create a new bot and copy its token

2. **Update config.py**
   ```python
   BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
   TON_API = "https://tonapi.io/v2"
   ```

### Run the Bot

```bash
python bot.py
```

You should see:
```
==================================================
🛡️  TonTrustGuard - Security Bot for TON
==================================================
Bot is starting...
Press Ctrl+C to stop
==================================================
```

---

## 📱 Bot Commands

### `/start`
Shows welcome message and command list

### `/scan_message <text>`
Analyzes a message for phishing/scam indicators

**Example:**
```
/scan_message You won a TON airdrop! Send 5 TON to claim
```

**Response:**
```
🚨 SCAM DETECTED

AI Confidence: 87%

Detected Scam Indicators:
• airdrop
• "send ton"
• Excessive caps: 3 words

🛑 Advice: DO NOT engage with this message. Block sender and report.
```

### `/scan_wallet <address>`
Scans a TON wallet for security risks

**Example:**
```
/scan_wallet EQB12345ABCDEFGH...
```

**Response:**
```
🛡️ TonTrustGuard Wallet Security Report

📍 Address: EQB12345ABCDEFGH...
💰 Balance: 5.8 TON
📊 Transaction Count: 132

🔐 Risk Score: 72/100
⚠️ Threat Level: MEDIUM

⚠️ Warnings:
  • High-frequency transfers detected
  • Uninitialized wallet (suspicious)

⚠️ Recommendation: Verify wallet owner before large transfers.
```

### `/check_transaction <address> <amount>`
Verifies transaction safety before execution

**Example:**
```
/check_transaction EQB12345ABCDEFGH... 50
```

**Response:**
```
💸 Transaction Risk Analysis

📍 Destination: EQB12345ABCDEFGH...
💰 Amount: 50 TON

🔐 Risk Score: 81/100
⚠️ Threat Level: HIGH

⚠️ Red Flags:
  • Empty wallet (may be fresh scam account)
  • Uninitialized wallet (suspicious)

🛑 RECOMMENDATION: DO NOT PROCEED
This transaction has critical warning signs.
```

### `/risk_report`
Shows detailed explanation of risk scoring system

### `/help`
Shows the command list again

---

## 🧠 AI Model Architecture

### Phishing Detection Engine (`ai/model.py`)

The AI model uses pattern recognition to detect scams:

**Scam Keywords** (weighted):
- "free crypto" (15 points)
- "claim reward" (18 points)
- "double your funds" (25 points)
- "send funds" (18 points)
- And 20+ more patterns

**Suspicious Patterns**:
- URLs (http/https/Telegram links)
- Ethereum addresses
- Token symbols
- Long random strings

**Red Flags**:
- "don't tell anyone"
- "keep secret"
- "untraceable"
- And more...

**Scoring**: Accumulates points from patterns, caps at 100

---

## 📊 Risk Score Formula

### Wallet Risk Score
```
Score = 0

+ Balance analysis (0-20)
+ Transaction history (0-25)
+ Wallet status (0-15)
+ Behavior patterns (0-25)
+ Suspicious patterns (0-15)

Total: 0-100
```

### Transaction Risk Score
```
Score = 0

+ Destination status (0-25)
+ Red flags (0-30)
+ Amount check (0-20)
+ Destination balance (0-15)

Total: 0-100
```

### Combined Risk
Weighted average:
- Wallet Risk: 35%
- Phishing Risk: 35%
- Transaction Risk: 30%

---

## 🔐 Security Levels

| Score | Level | Meaning |
|-------|-------|---------|
| 0-39 | ✅ **Safe** | Low risk, likely legitimate |
| 40-69 | ⚠️ **Suspicious** | Multiple warning signs, verify before proceeding |
| 70-89 | 🔴 **High Risk** | Critical warnings, likely scam |
| 90-100 | 🚨 **Dangerous** | Extremely high confidence scam, do not proceed |

---

## 🏗️ Project Structure

```
TonTrustGuard/
├── bot.py                      # Main bot application
├── config.py                   # Configuration (BOT_TOKEN, API)
├── requirements.txt            # Dependencies
│
├── ai/
│   └── model.py               # Phishing detection AI model
│
└── modules/
    ├── phishing_detection.py  # Phishing analysis
    ├── wallet_scan.py         # Wallet security scanner
    ├── transaction_checker.py # Transaction safety checker
    └── risk_score.py          # Risk scoring algorithms
```

---

## 🔧 Technical Stack

- **Framework**: Aiogram 3.x (Telegram Bot API)
- **Language**: Python 3.8+
- **APIs**: TON API (tonapi.io)
- **Data**: Requests library for API calls

---

## 📌 Environment Variables (Optional)

Create a `.env` file for local testing:

```env
BOT_TOKEN=8626516705:AAEr_HYxAQCfXxs7wz09FI36e0KLitwhQBs
TON_API=https://tonapi.io/v2
```

Then update `config.py` to load from `.env`:

```python
from dotenv import load_dotenv
import os

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
TON_API = os.getenv("TON_API")
```

---

## 🚨 Error Handling

The bot gracefully handles:
- Invalid wallet addresses
- Invalid transaction amounts
- API timeouts/failures
- Malformed messages
- Missing parameters

All errors are reported clearly to the user.

---

## 🎓 How It Works

### Message Flow

```
User Message
    ↓
Command Check
    ├── /scan_wallet → Wallet Scanner
    ├── /scan_message → Phishing Detector
    ├── /check_transaction → Transaction Checker
    └── /risk_report → Risk System Info
    ↓
Analysis Processing
    ├── Fetch blockchain data (TON API)
    ├── Run AI pattern detection
    ├── Calculate risk scores
    └── Generate recommendations
    ↓
User Response
    └── Formatted security report
```

---

## 🌐 TON API Integration

The bot uses:
- **GET** `/accounts/{address}` - Fetch wallet info
- **GET** `/accounts/{address}/transactions` - Fetch transaction history

All calls include:
- Timeout protection (5 seconds)
- Error handling
- Fallback responses

---

## 📈 Future Improvements

- [ ] Machine learning model training
- [ ] Malware detection integration
- [ ] Smart contract code analysis
- [ ] Multi-language support
- [ ] User history/watchlist
- [ ] Rate limiting and API caching
- [ ] Database for flagged wallets
- [ ] Web dashboard for analytics

---

## ⚖️ Disclaimer

TonTrustGuard provides security analysis but is not a complete protection solution. Always:
- Verify information through official channels
- Use hardware wallets for large amounts
- Never share your seed phrases
- Check URLs carefully before clicking
- Be cautious with unfamiliar wallets

**This bot is a security assistance tool, not financial advice.**

---

## 📞 Support

For issues or questions about TonTrustGuard:
1. Check the `/help` command in Telegram
2. Review `/risk_report` for scoring explanation
3. Ensure your BOT_TOKEN is valid
4. Verify TON API is accessible

---

## 📄 License

Created for the TON ecosystem security initiative.

---

**🛡️ Stay Safe in the TON Ecosystem!**
