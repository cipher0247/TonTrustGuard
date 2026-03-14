"""
TON Scam Intelligence Network - Reputation Engine

Manages wallet reputation scores and flags using SQLite database.
Tracks suspicious activity patterns and user reports.
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import os

# Database path
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ton_reputation.db')


class ReputationEngine:
    """Manages wallet reputation scoring and flagging system."""
    
    # Reputation score constants
    INITIAL_SCORE = 100
    PHISHING_DEDUCTION = 30
    NEW_WALLET_DEDUCTION = 20
    SUSPICIOUS_TX_DEDUCTION = 25
    USER_FLAG_DEDUCTION = 10
    MIN_SCORE = 0
    MAX_SCORE = 100
    
    def __init__(self):
        """Initialize database connection and create tables if needed."""
        self.db_path = DB_PATH
        self._init_database()
    
    def _init_database(self):
        """Create database tables if they don't exist."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create wallet_reputation table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS wallet_reputation (
                    wallet_address TEXT PRIMARY KEY,
                    scan_count INTEGER DEFAULT 0,
                    phishing_flags INTEGER DEFAULT 0,
                    new_wallet_flags INTEGER DEFAULT 0,
                    suspicious_tx_flags INTEGER DEFAULT 0,
                    user_flags INTEGER DEFAULT 0,
                    reputation_score INTEGER DEFAULT 100,
                    threat_level TEXT DEFAULT 'UNKNOWN',
                    last_scanned TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create wallet_flags table for detailed incident tracking
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS wallet_flags (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    wallet_address TEXT NOT NULL,
                    flag_type TEXT NOT NULL,
                    description TEXT,
                    severity INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (wallet_address) REFERENCES wallet_reputation(wallet_address)
                )
            ''')
            
            # Create scan_history table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS scan_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    wallet_address TEXT NOT NULL,
                    risk_score INTEGER,
                    threat_level TEXT,
                    indicators TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (wallet_address) REFERENCES wallet_reputation(wallet_address)
                )
            ''')
            
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print(f"Database initialization error: {e}")
    
    def get_or_create_wallet(self, address: str) -> Dict:
        """Get wallet from database or create new record."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM wallet_reputation WHERE wallet_address = ?', (address,))
            row = cursor.fetchone()
            
            if row:
                conn.close()
                return dict(row)
            else:
                # Create new wallet record
                cursor.execute('''
                    INSERT INTO wallet_reputation (wallet_address, reputation_score)
                    VALUES (?, ?)
                ''', (address, self.INITIAL_SCORE))
                conn.commit()
                conn.close()
                return self.get_or_create_wallet(address)  # Recursive call to fetch created record
        
        except sqlite3.Error as e:
            print(f"Error accessing wallet: {e}")
            return {"wallet_address": address, "reputation_score": self.INITIAL_SCORE}
    
    def update_reputation_for_phishing(self, address: str, phishing_score: int) -> int:
        """Deduct reputation for phishing detection."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get current score
            wallet = self.get_or_create_wallet(address)
            current_score = wallet.get('reputation_score', self.INITIAL_SCORE)
            
            # Deduct based on phishing severity
            deduction = self.PHISHING_DEDUCTION
            if phishing_score > 80:  # Critical phishing
                deduction = 35
            elif phishing_score > 60:  # High phishing
                deduction = 30
            
            new_score = max(self.MIN_SCORE, current_score - deduction)
            
            cursor.execute('''
                UPDATE wallet_reputation 
                SET reputation_score = ?, phishing_flags = phishing_flags + 1
                WHERE wallet_address = ?
            ''', (new_score, address))
            
            # Record flag
            cursor.execute('''
                INSERT INTO wallet_flags (wallet_address, flag_type, description, severity)
                VALUES (?, ?, ?, ?)
            ''', (address, 'PHISHING', f'Phishing score: {phishing_score}/100', phishing_score // 20))
            
            conn.commit()
            conn.close()
            
            return new_score
        
        except sqlite3.Error as e:
            print(f"Error updating phishing reputation: {e}")
            return wallet.get('reputation_score', self.INITIAL_SCORE)
    
    def update_reputation_for_new_wallet(self, address: str, wallet_age_days: int) -> int:
        """Deduct reputation for brand new wallets."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            wallet = self.get_or_create_wallet(address)
            current_score = wallet.get('reputation_score', self.INITIAL_SCORE)
            
            # More aggressive deduction for very new wallets
            if wallet_age_days == 0:
                deduction = 25  # Brand new
            elif wallet_age_days <= 7:
                deduction = 20
            elif wallet_age_days <= 30:
                deduction = 10
            else:
                return current_score  # No deduction for wallets > 30 days old
            
            new_score = max(self.MIN_SCORE, current_score - deduction)
            
            cursor.execute('''
                UPDATE wallet_reputation 
                SET reputation_score = ?, new_wallet_flags = new_wallet_flags + 1
                WHERE wallet_address = ?
            ''', (new_score, address))
            
            cursor.execute('''
                INSERT INTO wallet_flags (wallet_address, flag_type, description, severity)
                VALUES (?, ?, ?, ?)
            ''', (address, 'NEW_WALLET', f'Wallet age: {wallet_age_days} days', 3))
            
            conn.commit()
            conn.close()
            
            return new_score
        
        except sqlite3.Error as e:
            print(f"Error updating new wallet reputation: {e}")
            return wallet.get('reputation_score', self.INITIAL_SCORE)
    
    def update_reputation_for_suspicious_activity(self, address: str, risk_type: str) -> int:
        """Deduct reputation for suspicious transaction patterns."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            wallet = self.get_or_create_wallet(address)
            current_score = wallet.get('reputation_score', self.INITIAL_SCORE)
            
            deduction = self.SUSPICIOUS_TX_DEDUCTION
            new_score = max(self.MIN_SCORE, current_score - deduction)
            
            cursor.execute('''
                UPDATE wallet_reputation 
                SET reputation_score = ?, suspicious_tx_flags = suspicious_tx_flags + 1
                WHERE wallet_address = ?
            ''', (new_score, address))
            
            cursor.execute('''
                INSERT INTO wallet_flags (wallet_address, flag_type, description, severity)
                VALUES (?, ?, ?, ?)
            ''', (address, 'SUSPICIOUS_TX', risk_type, 4))
            
            conn.commit()
            conn.close()
            
            return new_score
        
        except sqlite3.Error as e:
            print(f"Error updating suspicious activity reputation: {e}")
            return wallet.get('reputation_score', self.INITIAL_SCORE)
    
    def flag_wallet_by_user(self, address: str, reason: str = "Reported as scam") -> int:
        """Allow users to flag suspicious wallets."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            wallet = self.get_or_create_wallet(address)
            current_score = wallet.get('reputation_score', self.INITIAL_SCORE)
            
            new_score = max(self.MIN_SCORE, current_score - self.USER_FLAG_DEDUCTION)
            
            cursor.execute('''
                UPDATE wallet_reputation 
                SET reputation_score = ?, user_flags = user_flags + 1
                WHERE wallet_address = ?
            ''', (new_score, address))
            
            cursor.execute('''
                INSERT INTO wallet_flags (wallet_address, flag_type, description, severity)
                VALUES (?, ?, ?, ?)
            ''', (address, 'USER_REPORT', reason, 3))
            
            conn.commit()
            conn.close()
            
            return new_score
        
        except sqlite3.Error as e:
            print(f"Error flagging wallet: {e}")
            return wallet.get('reputation_score', self.INITIAL_SCORE)
    
    def get_threat_level(self, reputation_score: int) -> str:
        """Map reputation score to threat level."""
        if reputation_score >= 85:
            return "SAFE"
        elif reputation_score >= 70:
            return "LOW_RISK"
        elif reputation_score >= 50:
            return "MEDIUM_RISK"
        elif reputation_score >= 25:
            return "HIGH_RISK"
        else:
            return "CRITICAL_RISK"
    
    def get_reputation_report(self, address: str) -> str:
        """Generate a formatted reputation report for a wallet."""
        try:
            wallet = self.get_or_create_wallet(address)
            reputation_score = wallet.get('reputation_score', self.INITIAL_SCORE)
            threat_level = self.get_threat_level(reputation_score)
            
            # Get recent flags
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT flag_type, description, timestamp 
                FROM wallet_flags 
                WHERE wallet_address = ? 
                ORDER BY timestamp DESC 
                LIMIT 5
            ''', (address,))
            
            flags = cursor.fetchall()
            conn.close()
            
            # Build report
            report = f"🔍 Wallet Reputation Report\n"
            report += f"{'='*40}\n\n"
            report += f"Wallet: {address[:20]}...\n\n"
            report += f"Reputation Score: {reputation_score} / 100\n"
            report += f"Threat Level: {threat_level}\n\n"
            
            report += f"Network Signals:\n"
            report += f"• Scanned: {wallet.get('scan_count', 0)} times\n"
            report += f"• Phishing reports: {wallet.get('phishing_flags', 0)}\n"
            report += f"• User flags: {wallet.get('user_flags', 0)}\n"
            
            if flags:
                report += f"\nRecent Incidents:\n"
                for flag in flags:
                    report += f"• {flag['flag_type']}: {flag['description']}\n"
            
            report += f"\nRecommendation:\n"
            if reputation_score <= 30:
                report += "🚫 AVOID this wallet entirely.\n"
            elif reputation_score <= 50:
                report += "⚠️ Do NOT send large amounts.\n"
            elif reputation_score <= 70:
                report += "⚡ Proceed with caution.\n"
            else:
                report += "✅ Appears safe to interact with.\n"
            
            return report
        
        except Exception as e:
            return f"❌ Error generating reputation report: {str(e)}"
    
    def increment_scan_count(self, address: str):
        """Increment scan count for a wallet."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE wallet_reputation 
                SET scan_count = scan_count + 1, last_scanned = CURRENT_TIMESTAMP
                WHERE wallet_address = ?
            ''', (address,))
            
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print(f"Error incrementing scan count: {e}")
    
    def record_scan_history(self, address: str, risk_score: int, threat_level: str, indicators: List[str]):
        """Record scan history for analysis."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            indicators_json = json.dumps(indicators)
            
            cursor.execute('''
                INSERT INTO scan_history (wallet_address, risk_score, threat_level, indicators)
                VALUES (?, ?, ?, ?)
            ''', (address, risk_score, threat_level, indicators_json))
            
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print(f"Error recording scan history: {e}")
    
    def get_reputation_score(self, address: str) -> int:
        """Get reputation score for a wallet."""
        wallet = self.get_or_create_wallet(address)
        return wallet.get('reputation_score', self.INITIAL_SCORE)
    
    def get_wallet_stats(self, address: str) -> Dict:
        """Get comprehensive wallet statistics."""
        wallet = self.get_or_create_wallet(address)
        return {
            'reputation_score': wallet.get('reputation_score', self.INITIAL_SCORE),
            'threat_level': self.get_threat_level(wallet.get('reputation_score', self.INITIAL_SCORE)),
            'scan_count': wallet.get('scan_count', 0),
            'phishing_flags': wallet.get('phishing_flags', 0),
            'user_flags': wallet.get('user_flags', 0),
            'suspicious_tx_flags': wallet.get('suspicious_tx_flags', 0),
            'last_scanned': wallet.get('last_scanned')
        }


# Global reputation engine instance
reputation_engine = ReputationEngine()
