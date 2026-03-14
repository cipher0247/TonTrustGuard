"""
Advanced Risk Scoring Engine for TonTrustGuard
Multi-factor analysis combining blockchain data and behavioral analysis
"""


def calculate_wallet_risk(wallet_info: dict, behavior: dict, tx_count: int) -> tuple:
    """
    Calculate comprehensive wallet risk score (0-100)
    Uses multi-factor analysis combining:
    - Wallet maturity/age
    - Transaction patterns
    - Balance characteristics
    - Account status and flags
    - Behavioral anomalies
    
    Returns: (risk_score, risk_level)
    """
    risk_score = 0
    
    # Factor 1: Wallet Maturity (0-25 points)
    # Brand new wallets = highest risk
    if behavior["wallet_maturity"] == "brand_new":
        risk_score += 25
    elif behavior["wallet_maturity"] == "new":
        risk_score += 18
    elif behavior["wallet_maturity"] == "young":
        risk_score += 10
    else:  # established
        risk_score += 2
    
    # Factor 2: Transaction Count and Frequency (0-20 points)
    if tx_count == 0:
        risk_score += 20
    elif tx_count < 5:
        risk_score += 15
    elif tx_count < 20:
        risk_score += 8
    elif tx_count < 100:
        risk_score += 4
    
    # Factor 3: Transfer Frequency Risk (0-18 points)
    if behavior["transfer_frequency_risk"] == "very_high":
        risk_score += 18
    elif behavior["transfer_frequency_risk"] == "high":
        risk_score += 12
    elif behavior["transfer_frequency_risk"] == "medium":
        risk_score += 6
    
    # Factor 4: Balance Analysis (0-15 points)
    balance = float(wallet_info.get("balance", 0)) / 1e9
    
    if balance == 0:
        risk_score += 15  # Empty wallet = potential scam
    elif balance < 0.01:
        risk_score += 12  # Nearly empty
    elif balance > 500:
        risk_score += 8  # Unusually large balance
    elif balance > 100:
        risk_score += 3
    
    # Factor 5: Account Status (0-12 points)
    status = wallet_info.get("status", "").lower()
    if "uninit" in status:
        risk_score += 12
    elif "frozen" in status:
        risk_score += 12
    elif "nonexist" in status:
        risk_score += 10
    
    # Factor 6: Outflow Patterns (0-10 points)
    if behavior["outflow_pattern"] == "pump_and_dump":
        risk_score += 10
    elif behavior["outflow_pattern"] == "occasional_large":
        risk_score += 5
    
    # Factor 7: Activity Level (0-8 points)
    if behavior["activity_level"] == "high" and tx_count < 20:
        risk_score += 8  # High activity for new wallet = suspicious
    elif behavior["activity_level"] == "high":
        risk_score += 3
    
    # Cap at 100
    risk_score = min(risk_score, 100)
    
    # Determine risk level using improved thresholds
    if risk_score >= 80:
        risk_level = "CRITICAL"
    elif risk_score >= 65:
        risk_level = "HIGH"
    elif risk_score >= 45:
        risk_level = "MEDIUM"
    elif risk_score >= 25:
        risk_level = "LOW"
    else:
        risk_level = "MINIMAL"
    
    return risk_score, risk_level


def calculate_transaction_risk(destination_info: dict, amount: float, red_flag_count: int) -> tuple:
    """
    Calculate transaction-specific risk (0-100)
    Considers destination wallet characteristics and transfer parameters
    
    Returns: (risk_score, risk_level)
    """
    risk_score = 0
    
    # Factor 1: Destination Wallet Status (0-25 points)
    dest_status = destination_info.get("status", "").lower()
    
    if "uninit" in dest_status:
        risk_score += 20  # Uninitialized = suspicious
    elif "frozen" in dest_status:
        risk_score += 22
    elif "nonexist" in dest_status:
        risk_score += 25
    elif "active" in dest_status:
        risk_score += 2
    else:
        risk_score += 5
    
    # Factor 2: Destination Balance Indicator (0-20 points)
    dest_balance = float(destination_info.get("balance", 0)) / 1e9
    
    if dest_balance == 0:
        risk_score += 20  # Empty destination = common in scams
    elif dest_balance < 0.001:
        risk_score += 16  # Nearly empty
    elif dest_balance > 1000:
        risk_score += 12  # Unusually large (less suspicious)
    elif dest_balance > 100:
        risk_score += 6
    else:
        risk_score += 2
    
    # Factor 3: Amount Size Verification (0-18 points)
    if amount > 100:
        risk_score += 16  # Very large transfer without verification
    elif amount > 50:
        risk_score += 12
    elif amount > 20:
        risk_score += 8
    elif amount > 5:
        risk_score += 3
    
    # Factor 4: Red Flags from Behavior (0-22 points)
    # Each red flag = 7 points
    risk_score += min(red_flag_count * 7, 22)
    
    # Factor 5: Combined Risk Bonus (0-15 points)
    # Multiple factors increase risk exponentially
    if red_flag_count > 0 and amount > 20:
        risk_score += 8
    if dest_balance == 0 and amount > 10:
        risk_score += 7
    
    # Cap at 100
    risk_score = min(risk_score, 100)
    
    # Determine risk level
    if risk_score >= 85:
        risk_level = "CRITICAL"
    elif risk_score >= 70:
        risk_level = "HIGH"
    elif risk_score >= 50:
        risk_level = "MEDIUM"
    elif risk_score >= 30:
        risk_level = "LOW"
    else:
        risk_level = "MINIMAL"
    
    return risk_score, risk_level


def calculate_phishing_risk(phishing_score: int) -> tuple:
    """
    Convert AI phishing score to risk categorization
    Returns: (score, risk_level)
    """
    if phishing_score >= 85:
        return phishing_score, "CRITICAL"
    elif phishing_score >= 70:
        return phishing_score, "DANGEROUS"
    elif phishing_score >= 55:
        return phishing_score, "SUSPICIOUS"
    elif phishing_score >= 40:
        return phishing_score, "MODERATE"
    else:
        return phishing_score, "SAFE"


def generate_combined_risk_report(
    wallet_risk_score: int,
    phishing_score: int,
    transaction_risk_score: int
) -> dict:
    """
    Generate comprehensive risk report combining all analytical layers
    Uses weighted analysis for balanced assessment
    """
    # Weighted scoring (Phishing and Transaction = higher weight)
    combined_score = int(
        (wallet_risk_score * 0.30) +
        (phishing_score * 0.40) +
        (transaction_risk_score * 0.30)
    )
    
    combined_score = min(combined_score, 100)
    
    # Determine overall risk level
    if combined_score >= 85:
        overall_level = "CRITICAL"
        emoji = "🚨"
    elif combined_score >= 70:
        overall_level = "HIGH"
        emoji = "🔴"
    elif combined_score >= 55:
        overall_level = "MEDIUM"
        emoji = "🟡"
    elif combined_score >= 40:
        overall_level = "MODERATE"
        emoji = "🟠"
    else:
        overall_level = "LOW"
        emoji = "🟢"
    
    return {
        "combined_score": combined_score,
        "overall_risk_level": overall_level,
        "emoji": emoji,
        "wallet_risk": wallet_risk_score,
        "phishing_risk": phishing_score,
        "transaction_risk": transaction_risk_score,
        "weights": {
            "wallet": 0.30,
            "phishing": 0.40,
            "transaction": 0.30
        }
    }


def get_risk_advice(risk_level: str) -> str:
    """Get actionable advice based on risk level"""
    advice_map = {
        "CRITICAL": (
            "🚨 DO NOT PROCEED\n"
            "This action exhibits extreme risk factors.\n"
            "Contact official support before proceeding."
        ),
        "HIGH": (
            "🔴 EXERCISE EXTREME CAUTION\n"
            "Multiple warning signs detected.\n"
            "Verify through official channels before proceeding."
        ),
        "MEDIUM": (
            "🟡 PROCEED WITH CAUTION\n"
            "Verify all details independently.\n"
            "Use small test amounts if necessary."
        ),
        "MODERATE": (
            "🟠 USE STANDARD SECURITY PRACTICES\n"
            "Some minor concerns detected.\n"
            "Follow normal verification procedures."
        ),
        "LOW": (
            "🟢 APPEARS LEGITIMATE\n"
            "Low risk indicators.\n"
            "Use standard security practices."
        ),
        "MINIMAL": (
            "✅ HIGH CONFIDENCE LEGITIMATE\n"
            "Minimal risk detected.\n"
            "Proceed normally with standard precautions."
        )
    }
    
    return advice_map.get(risk_level, "⚠️ Unknown risk level. Exercise caution.")


def calculate_reputation_adjusted_risk(
    combined_risk_score: int,
    reputation_score: int
) -> dict:
    """
    Adjust combined risk score based on wallet reputation from TON Scam Intelligence Network
    
    Reputation automatically boosts or reduces confidence in the assessment
    
    Args:
        combined_risk_score: Initial combined risk score (0-100)
        reputation_score: Reputation score from database (0-100)
    
    Returns: Adjusted risk analysis dict
    """
    # Reputation factor: Low reputation increases risk
    reputation_impact = (100 - reputation_score) * 0.15  # Up to 15 points from reputation
    
    adjusted_score = int(combined_risk_score + reputation_impact)
    adjusted_score = min(adjusted_score, 100)
    
    # Determine adjusted level
    if adjusted_score >= 85:
        adjusted_level = "CRITICAL"
        emoji = "🚨"
    elif adjusted_score >= 70:
        adjusted_level = "HIGH"
        emoji = "⚠️"
    elif adjusted_score >= 55:
        adjusted_level = "SUSPICIOUS"
        emoji = "🔍"
    elif adjusted_score >= 40:
        adjusted_level = "MODERATE"
        emoji = "⚡"
    else:
        adjusted_level = "SAFE"
        emoji = "✅"
    
    return {
        "original_score": combined_risk_score,
        "reputation_score": reputation_score,
        "reputation_impact": int(reputation_impact),
        "adjusted_score": adjusted_score,
        "adjusted_level": adjusted_level,
        "emoji": emoji,
        "verdict": f"{emoji} {adjusted_level} - Reputation Factor: {reputation_score}/100"
    }

