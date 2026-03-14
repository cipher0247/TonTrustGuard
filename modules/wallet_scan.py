"""
Wallet Scanning Module
Advanced TON wallet security analysis with blockchain integration
"""

import requests
from config import TON_API
from modules.risk_score import calculate_wallet_risk


def validate_wallet_address(address: str) -> bool:
    """Validate TON wallet address format"""
    if not address:
        return False
    address = address.strip()
    if len(address) < 44:
        return False
    if not (address.startswith("EQ") or address.startswith("UQ")):
        return False
    return True


def get_wallet_info(address: str) -> dict:
    """Fetch comprehensive wallet information from TON API"""
    try:
        url = f"{TON_API}/accounts/{address}"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        return None


def get_transaction_history(address: str, limit: int = 50) -> list:
    """Fetch recent transactions for detailed analysis"""
    try:
        url = f"{TON_API}/accounts/{address}/transactions"
        params = {"limit": limit}
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            return data.get("transactions", [])
        return []
    except Exception:
        return []


def analyze_wallet_behavior(transactions: list) -> dict:
    """Advanced behavioral analysis of wallet activity"""
    analysis = {
        "transaction_count": len(transactions),
        "average_transfer_size": 0,
        "transfer_frequency_risk": "low",
        "outflow_pattern": "normal",
        "suspicious_flags": [],
        "wallet_maturity": "new",
        "activity_level": "low"
    }
    
    if not transactions:
        analysis["suspicious_flags"].append("No transaction history - likely new wallet")
        return analysis
    
    # Analyze transaction frequency and patterns
    transfer_amounts = []
    recent_count = 0
    large_transfers = 0
    
    for i, tx in enumerate(transactions[:20]):
        try:
            if "in_msg" in tx and tx["in_msg"]:
                msg = tx["in_msg"]
                if "value" in msg:
                    value = float(msg.get("value", 0))
                    transfer_amounts.append(value)
                    
                    # Count recent transactions (first 5 are most recent)
                    if i < 5:
                        recent_count += 1
                    
                    # Detect large transfers
                    if value > 10e9:  # Greater than 10 TON
                        large_transfers += 1
        except:
            pass
    
    # Calculate average transfer size
    if transfer_amounts:
        analysis["average_transfer_size"] = sum(transfer_amounts) / len(transfer_amounts) / 1e9
    
    # Wallet maturity assessment
    if len(transactions) < 3:
        analysis["wallet_maturity"] = "brand_new"
        analysis["suspicious_flags"].append("⚠️ Brand new wallet (high risk)")
    elif len(transactions) < 10:
        analysis["wallet_maturity"] = "new"
        analysis["suspicious_flags"].append("⚠️ New wallet - limited history")
    elif len(transactions) < 50:
        analysis["wallet_maturity"] = "young"
    else:
        analysis["wallet_maturity"] = "established"
    
    # Activity level
    if recent_count >= 3:
        analysis["activity_level"] = "high"
        if len(transactions) > 50:
            analysis["transfer_frequency_risk"] = "very_high"
            analysis["suspicious_flags"].append("⚠️ Extremely high transaction frequency")
        else:
            analysis["transfer_frequency_risk"] = "high"
    elif recent_count > 0:
        analysis["activity_level"] = "moderate"
    
    # Outflow pattern analysis
    if large_transfers > (len(transactions) / 10):
        analysis["outflow_pattern"] = "pump_and_dump"
        analysis["suspicious_flags"].append("⚠️ Pattern: Frequent large transfers out")
    elif large_transfers > 0:
        analysis["outflow_pattern"] = "occasional_large"
    
    return analysis


def scan_wallet(address: str) -> str:
    """
    Complete advanced wallet security scan
    Returns formatted security report
    """
    # Validate address
    if not validate_wallet_address(address):
        return (
            "❌ Invalid TON wallet address format.\n"
            "TON addresses should start with EQ or UQ.\n"
            "Example: EQA_bCWWNVvY6lLj6CksBADV4AiZ3QHXlNxMmvP0xKkXAwuX"
        )
    
    address = address.strip()
    
    # Fetch wallet info
    wallet_info = get_wallet_info(address)
    if not wallet_info:
        return f"❌ Cannot fetch wallet data. Address may be invalid or not found."
    
    # Fetch transaction history
    transactions = get_transaction_history(address, 50)
    
    # Analyze behavior
    behavior = analyze_wallet_behavior(transactions)
    
    # Calculate comprehensive risk score
    risk_score, risk_level = calculate_wallet_risk(wallet_info, behavior, len(transactions))
    
    # Get balance
    balance = float(wallet_info.get("balance", 0)) / 1e9
    
    # Build professional report
    response = "🛡️ TonTrustGuard Wallet Security Report\n"
    response += "=" * 50 + "\n\n"
    
    response += f"📍 Address:\n   {address}\n\n"
    
    response += f"💰 Balance: {balance:.4f} TON\n"
    response += f"📊 Transactions: {behavior['transaction_count']}\n"
    response += f"📈 Avg Transfer: {behavior['average_transfer_size']:.4f} TON\n"
    response += f"📅 Wallet Age: {behavior['wallet_maturity'].replace('_', ' ').title()}\n\n"
    
    # Risk assessment
    response += "SECURITY ASSESSMENT\n"
    response += "=" * 50 + "\n"
    response += f"Risk Score: {risk_score}/100\n"
    response += f"Risk Level: {risk_level}\n\n"
    
    # Detailed status indicators
    response += "Status Indicators:\n"
    
    if risk_level == "CRITICAL":
        response += "  🔴 CRITICAL RISK - Do not send funds\n"
    elif risk_level == "HIGH":
        response += "  🔴 HIGH RISK - Exercise extreme caution\n"
    elif risk_level == "MEDIUM":
        response += "  🟡 MEDIUM RISK - Verify before proceeding\n"
    elif risk_level == "LOW":
        response += "  🟢 LOW RISK - Appears legitimate\n"
    
    # Add all flags
    if behavior["suspicious_flags"]:
        response += "\nWarnings:\n"
        for flag in behavior["suspicious_flags"]:
            response += f"  {flag}\n"
    
    # Detailed recommendations
    response += "\nRecommendation:\n"
    if risk_level == "CRITICAL":
        response += "  ❌ DO NOT SEND FUNDS TO THIS WALLET\n"
        response += "  • Multiple critical risk factors detected\n"
        response += "  • Wallet shows suspicious behavior patterns\n"
        response += "  • Report to TON ecosystem security team if fraud suspected\n"
    elif risk_level == "HIGH":
        response += "  ⛔ EXTREME CAUTION ADVISED\n"
        response += "  • Verify wallet owner through multiple channels\n"
        response += "  • Only send small test amounts if necessary\n"
        response += "  • Confirm recipient identity with official sources\n"
    elif risk_level == "MEDIUM":
        response += "  ⚠️ VERIFY BEFORE LARGE TRANSFERS\n"
        response += "  • Use multiple verification methods\n"
        response += "  • Contact recipient through official channels\n"
        response += "  • Keep transfer amounts reasonable\n"
    else:
        response += "  ✅ WALLET APPEARS LEGITIMATE\n"
        response += "  • Low risk indicators detected\n"
        response += "  • Use standard security practices\n"
    
    return response


def scan_wallet_address(address: str) -> str:
    """
    Alias function for compatibility with bot.py
    Performs complete wallet security scan
    """
    return scan_wallet(address)

