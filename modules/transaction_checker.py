"""
Transaction Safety Checker Module
Advanced pre-transaction risk assessment and fraud detection
"""

import requests
import re
from config import TON_API
from modules.risk_score import calculate_transaction_risk, get_risk_advice


def validate_ton_address(address: str) -> bool:
    """Validate TON wallet address format"""
    if not address:
        return False
    address = address.strip()
    if len(address) < 44:
        return False
    return address.startswith("EQ") or address.startswith("UQ")


def get_destination_wallet_info(address: str) -> dict:
    """Fetch destination wallet information from TON API"""
    try:
        url = f"{TON_API}/accounts/{address}"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


def detect_destination_red_flags(address: str, wallet_info: dict) -> list:
    """Detect suspicious characteristics of destination wallet"""
    red_flags = []
    
    try:
        if not wallet_info:
            red_flags.append("Cannot verify destination wallet")
            return red_flags
        
        balance = float(wallet_info.get("balance", 0)) / 1e9
        status = wallet_info.get("status", "").lower()
        
        # Flag 1: Empty destination wallet
        if balance == 0:
            red_flags.append("Destination wallet is empty (⚠️ common in scams)")
        
        # Flag 2: Uninitialized wallet
        if "uninit" in status:
            red_flags.append("Destination wallet is uninitialized (⚠️ suspicious)")
        
        # Flag 3: Frozen wallet
        if "frozen" in status:
            red_flags.append("Destination wallet is frozen (⚠️ potentially stolen)")
        
        # Flag 4: Abnormally high balance
        if balance > 1000:
            red_flags.append("Destination has unusually large balance (⚠️ possible honeypot)")
        
        # Flag 5: Transaction count anomaly
        # (would need transaction history to properly flag this)
        
    except Exception as e:
        red_flags.append(f"Error analyzing destination: {str(e)}")
    
    return red_flags


def parse_transaction_request(text: str) -> dict:
    """
    Parse transaction request from user message
    Extracts wallet address and amount
    """
    text = text.strip()
    
    transaction = {
        "address": None,
        "amount": None,
        "raw_text": text
    }
    
    # Extract TON address (starts with EQ or UQ, ~44 chars)
    address_match = re.search(r'(EQ|UQ)[A-Za-z0-9_-]{44,}', text)
    if address_match:
        transaction["address"] = address_match.group(0)
    
    # Extract numeric amount
    amount_match = re.search(r'(\d+(?:\.\d{1,2})?)\s*(ton|usd|gram)?', text, re.IGNORECASE)
    if amount_match:
        try:
            amount = float(amount_match.group(1))
            if 0 < amount < 10000:  # Reasonable TON amount
                transaction["amount"] = amount
        except:
            pass
    
    return transaction


def check_transaction(destination: str, amount: float) -> str:
    """
    Advanced transaction safety check before execution
    Returns formatted security analysis
    """
    # Validate destination
    if not validate_ton_address(destination):
        return (
            "❌ Invalid destination wallet address.\n"
            "TON addresses must start with EQ or UQ.\n"
            "Example: EQA_bCWWNVvY6lLj6CksBADV4AiZ3QHXlNxMmvP0xKkXAwuX"
        )
    
    destination = destination.strip()
    
    # Validate amount
    if amount <= 0:
        return "❌ Invalid amount. Must be greater than 0 TON."
    
    if amount > 100000:
        return "❌ Amount exceeds reasonable transaction limit."
    
    # Get destination wallet info
    dest_info = get_destination_wallet_info(destination)
    
    # Detect red flags
    red_flags = detect_destination_red_flags(destination, dest_info)
    
    # Calculate risk score
    if dest_info:
        risk_score, risk_level = calculate_transaction_risk(
            dest_info,
            amount,
            len(red_flags)
        )
    else:
        # Cannot verify - higher default risk
        risk_score = 65
        risk_level = "MEDIUM"
        red_flags.append("⚠️ Cannot verify destination wallet on blockchain")
    
    # Build professional report
    response = "💸 Pre-Transaction Security Check\n"
    response += "=" * 50 + "\n\n"
    
    response += "TRANSACTION DETAILS\n"
    response += f"Recipient: {destination[:20]}...\n"
    response += f"Amount: {amount} TON\n\n"
    
    # Risk assessment
    response += "RISK ANALYSIS\n"
    response += "=" * 50 + "\n"
    response += f"Risk Score: {risk_score}/100\n"
    response += f"Risk Level: {risk_level}\n\n"
    
    # Risk level indicator
    if risk_level == "CRITICAL":
        response += "🚨 CRITICAL RISK\n"
    elif risk_level == "HIGH":
        response += "🔴 HIGH RISK\n"
    elif risk_level == "MEDIUM":
        response += "🟡 MEDIUM RISK\n"
    elif risk_level == "LOW":
        response += "🟢 LOW RISK\n"
    else:
        response += "🟢 MINIMAL RISK\n"
    
    # Show red flags if any
    if red_flags:
        response += "\nWarning Flags:\n"
        for i, flag in enumerate(red_flags[:5], 1):
            response += f"  {i}. {flag}\n"
        if len(red_flags) > 5:
            response += f"  ... and {len(red_flags) - 5} more flags\n"
        response += "\n"
    else:
        if dest_info:
            response += "\nNo major red flags detected.\n\n"
        else:
            response += "\n⚠️ Cannot determine red flags (wallet not verified).\n\n"
    
    # Amount check
    if amount > 50:
        response += "⚠️ Amount Alert: Large transfer detected.\n"
        response += "   Consider breaking into smaller transactions.\n\n"
    
    # Final recommendation
    response += "RECOMMENDATION:\n"
    response += "=" * 50 + "\n"
    
    if risk_level == "CRITICAL":
        response += "🛑 DO NOT SEND\n"
        response += "This transaction exhibits critical risk factors.\n"
        response += "Contact the recipient through independent channels.\n"
    elif risk_level == "HIGH":
        response += "⛔ EXTREME CAUTION\n"
        response += "Only proceed if you trust the recipient 100%.\n"
        response += "Verify recipient identity through official sources.\n"
        response += "Consider smaller test transaction first.\n"
    elif risk_level == "MEDIUM":
        response += "⚠️ VERIFY BEFORE SENDING\n"
        response += "Confirm recipient address with sender.\n"
        response += "Double-check amount and wallet address.\n"
        response += "Use small test amount if uncertain.\n"
    elif risk_level == "LOW":
        response += "✅ LOW RISK\n"
        response += "Transaction appears relatively safe.\n"
        response += "Use standard verification procedures.\n"
    else:
        response += "✅ MINIMAL RISK\n"
        response += "Transaction shows low risk indicators.\n"
        response += "Proceed with normal security practices.\n"
    
    return response

