"""
AI Phishing Detection Model for TonTrustGuard
Advanced pattern recognition for scam and phishing detection
"""

import re
from typing import Dict, List, Tuple


class PhishingDetectionModel:
    """Advanced AI-powered phishing and scam detection engine"""
    
    # High-confidence scam indicators (word-based matching)
    CRITICAL_PHRASES = [
        (r"\bsend\s+\w*\s*(ton|gram|usd|usdt|usdc)\b", 25, "Financial transfer request"),
        (r"\bclaim\s+\w*\s*reward", 25, "Reward claim bait"),
        (r"\bairdrop\s+\w*\s*claim", 24, "Airdrop claim scam"),
        (r"\bnft.*reward", 22, "NFT reward scam"),
        (r"\bdouble.*fund|double.*money", 28, "Fund doubling scheme"),
        (r"\bunlock.*fund|unlock.*crypto", 23, "Fund unlock scam"),
        (r"\bfree\s+\w*\s*(crypto|ton|nft)", 26, "Free crypto offer"),
        (r"\bgaranteed.*return|guaranteed.*profit", 27, "False guarantee"),
        (r"\binvest.*get\s+\w*\s*rich|get\s+rich\s+quick", 25, "Get rich quick"),
        (r"\blimited.*time.*offer|urgent.*action", 20, "Urgency/scarcity tactic"),
        (r"\bwon.*airdrop|won.*lottery|won.*prize", 26, "False win notification"),
        (r"\bverify.*account|confirm.*identity|update.*wallet", 22, "Account verification scam"),
    ]
    
    # Medium-confidence indicators
    SUSPICIOUS_PHRASES = [
        (r"\bwithdraw\s+\w*\s*bond\b", 16, "Withdrawal bond scam"),
        (r"\bincentive|bonus\b", 12, "Bonus offer"),
        (r"\breward\b", 14, "Generic reward"),
        (r"\bairdrop\b", 13, "Airdrop mention"),
        (r"\btoken\s+drop", 13, "Token drop"),
        (r"\bspecial.*offer|exclusive.*deal", 15, "Special offer"),
        (r"\bhurry|quick|rush\b", 11, "Urgency language"),
        (r"\bclick.*link|tap\s+link", 14, "Link clicking request"),
    ]
    
    # Red flags (security concerns)
    RED_FLAGS = [
        (r"\bdon't\s+tell|keep.*secret|don't\s+share", 24, "Secrecy demand"),
        (r"\buntraceable|anonymous\s+transfer", 23, "Untraceable transaction"),
        (r"\bbypass.*security|hack|exploit", 22, "Security bypass"),
        (r"\bconfirm\s+.{0,20}seed|seed\s+phrase", 27, "Seed phrase request"),
        (r"\bprivate\s+key|private\s+seed", 28, "Private key request"),
        (r"\bwhitelist.*address|whitelist.*wallet", 18, "Whitelist scheme"),
    ]
    
    # Networking indicators (suspicious communication patterns)
    NETWORK_INDICATORS = [
        (r"http[s]?://", 8, "External URL"),
        (r"\btg://|@\w{5,}\b|t\.me/", 12, "Telegram link"),
        (r"0x[a-fA-F0-9]{40}", 7, "Ethereum address"),
    ]
    
    def __init__(self):
        self.detected_patterns: List[Tuple[str, int]] = []
    
    def _check_patterns(self, text: str, patterns: List[Tuple[str, int, str]]) -> int:
        """Check text against regex patterns and accumulate score"""
        score = 0
        text_lower = text.lower()
        
        for pattern, weight, description in patterns:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                score += weight
                self.detected_patterns.append((description, weight))
        
        return score
    
    def analyze(self, text: str) -> Dict:
        """
        Advanced phishing analysis with multi-layer detection
        Returns comprehensive analysis dict
        """
        if not text or len(text.strip()) == 0:
            return {
                "score": 0,
                "level": "safe",
                "patterns": [],
                "confidence": 0,
                "reasoning": []
            }
        
        self.detected_patterns = []
        total_score = 0
        
        # Layer 1: Critical phrases (highest weight)
        critical_score = self._check_patterns(text, self.CRITICAL_PHRASES)
        total_score += critical_score
        
        # Layer 2: Suspicious phrases
        suspicious_score = self._check_patterns(text, self.SUSPICIOUS_PHRASES)
        total_score += suspicious_score
        
        # Layer 3: Red flags
        red_flag_score = self._check_patterns(text, self.RED_FLAGS)
        total_score += red_flag_score
        
        # Layer 4: Network indicators
        network_score = self._check_patterns(text, self.NETWORK_INDICATORS)
        total_score += network_score
        
        # Additional heuristics
        heuristic_score = self._check_heuristics(text)
        total_score += heuristic_score
        
        # Normalize and cap score
        final_score = min(total_score, 100)
        
        # Determine threat level
        if final_score >= 85:
            level = "CRITICAL"
        elif final_score >= 70:
            level = "DANGEROUS"
        elif final_score >= 55:
            level = "SUSPICIOUS"
        elif final_score >= 40:
            level = "MODERATE"
        else:
            level = "SAFE"
        
        # Calculate confidence (based on pattern matches)
        confidence = min(len(self.detected_patterns) * 15, 100)
        
        # Remove duplicates from patterns
        unique_patterns = list(dict.fromkeys([p[0] for p in self.detected_patterns]))
        
        return {
            "score": final_score,
            "level": level,
            "patterns": unique_patterns[:8],  # Top 8 patterns
            "confidence": confidence,
            "reasoning": self._generate_reasoning(level, unique_patterns)
        }
    
    def _check_heuristics(self, text: str) -> int:
        """Check stylistic heuristics indicative of scams"""
        score = 0
        text_lower = text.lower()
        
        # Excessive capitalization (common in scams)
        caps_words = len(re.findall(r'\b[A-Z]{3,}\b', text))
        if caps_words > 3:
            score += min(caps_words * 2, 15)
            self.detected_patterns.append((f"Excessive caps ({caps_words} words)", min(caps_words * 2, 15)))
        
        # Multiple exclamation marks
        exclamation_count = text.count('!')
        if exclamation_count > 2:
            score += min(exclamation_count * 3, 10)
            self.detected_patterns.append((f"Multiple exclamations ({exclamation_count})", min(exclamation_count * 3, 10)))
        
        # Emojis (often used in scams)
        emoji_count = len(re.findall(r'[😁-🙏🌀-🿿]', text))
        if emoji_count > 3:
            score += min(emoji_count * 2, 8)
        
        # Number sequences that look like prices or IDs
        if re.search(r'\$?\d{2,}(?:\.\d{2})?', text):
            if 'send' in text_lower or 'transfer' in text_lower:
                score += 5
                self.detected_patterns.append(("Amount with transfer verb", 5))
        
        return score
    
    def _generate_reasoning(self, level: str, patterns: List[str]) -> List[str]:
        """Generate human-readable reasoning for the score"""
        reasoning = []
        
        if level == "CRITICAL":
            reasoning.append("This message exhibits strong scam indicators")
            reasoning.append("Multiple critical red flags detected")
            reasoning.append("DO NOT engage with this sender")
        elif level == "DANGEROUS":
            reasoning.append("High probability of malicious intent")
            reasoning.append("Multiple warning signs present")
            reasoning.append("Exercise extreme caution")
        elif level == "SUSPICIOUS":
            reasoning.append("Several indicators suggest potential fraud")
            reasoning.append("Verify details through official channels")
        elif level == "MODERATE":
            reasoning.append("Some indicators present but inconclusive")
            reasoning.append("Use caution and verify independently")
        
        return reasoning


# Global model instance
phishing_model = PhishingDetectionModel()
