"""
Phishing Detection Module
Advanced AI-powered scam and phishing message analysis
"""

from ai.model import phishing_model


def detect_phishing(text: str) -> str:
    """
    Advanced phishing detection with multi-layer analysis
    Returns formatted security report
    """
    if not text or len(text.strip()) == 0:
        return "Please send a message to analyze."
    
    # Analyze with advanced AI model
    result = phishing_model.analyze(text)
    
    score = result["score"]
    level = result["level"]
    patterns = result["patterns"]
    confidence = result["confidence"]
    reasoning = result["reasoning"]
    
    # Build comprehensive response
    response = ""
    
    # Header based on threat level
    if level == "CRITICAL":
        response += "🚨 CRITICAL SCAM ALERT\n"
        response += "=" * 40 + "\n\n"
    elif level == "DANGEROUS":
        response += "⚠️ DANGEROUS MESSAGE DETECTED\n"
        response += "=" * 40 + "\n\n"
    elif level == "SUSPICIOUS":
        response += "⚠️ SUSPICIOUS MESSAGE\n"
        response += "=" * 40 + "\n\n"
    elif level == "MODERATE":
        response += "⚠️ MODERATE RISK\n"
        response += "=" * 40 + "\n\n"
    else:
        response += "✅ SAFE MESSAGE\n"
        response += "=" * 40 + "\n\n"
    
    # Risk metrics
    response += f"Risk Score: {score}/100\n"
    response += f"Confidence: {confidence}%\n"
    response += f"Status: {level}\n\n"
    
    # Detected patterns with detailed explanation
    if patterns:
        response += "🔍 Detected Indicators:\n"
        for i, pattern in enumerate(patterns[:5], 1):
            response += f"  {i}. {pattern}\n"
        if len(patterns) > 5:
            response += f"  ... and {len(patterns) - 5} more\n"
        response += "\n"
    
    # Reasoning
    if reasoning:
        response += "Analysis:\n"
        for reason in reasoning:
            response += f"  • {reason}\n"
        response += "\n"
    
    # Clear recommendations
    response += "Recommendation:\n"
    if level == "CRITICAL":
        response += "  🛑 DO NOT ENGAGE\n"
        response += "  • Block this sender immediately\n"
        response += "  • Report the message to Telegram\n"
        response += "  • Never share personal/financial info\n"
    elif level == "DANGEROUS":
        response += "  ⛔ DO NOT SEND FUNDS\n"
        response += "  • This appears to be a scam\n"
        response += "  • Verify through official channels only\n"
    elif level == "SUSPICIOUS":
        response += "  ⚠️ PROCEED WITH EXTREME CAUTION\n"
        response += "  • Verify sender identity independently\n"
        response += "  • Check official website/social media\n"
        response += "  • Do not click links from unknown sources\n"
    elif level == "MODERATE":
        response += "  ⚠️ BE CAUTIOUS\n"
        response += "  • Verify all details before proceeding\n"
        response += "  • Ask for official confirmation\n"
    else:
        response += "  ✅ This message appears legitimate\n"
        response += "  • But always verify important information\n"
        response += "  • Use official channels for transactions\n"
    
    return response

