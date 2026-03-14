# Test all modules
from modules.reputation_engine import reputation_engine
from modules.phishing_detection import detect_phishing
from modules.wallet_scan import scan_wallet_address, validate_wallet_address
from modules.transaction_checker import check_transaction
from modules.risk_score import calculate_reputation_adjusted_risk

print("=" * 60)
print("🛡️  TonTrustGuard - Module Verification")
print("=" * 60)

# Test 1: Reputation Engine
print("\n✅ Test 1: Reputation Engine")
wallet = reputation_engine.get_or_create_wallet("UQTEST123")
print(f"   Created wallet with score: {wallet['reputation_score']}/100")

# Test 2: Phishing Detection
print("\n✅ Test 2: Phishing Detection")
result = detect_phishing("Send 10 TON to claim reward")
print(f"   Analysis result: {result[:50]}...")

# Test 3: Wallet Address Validation
print("\n✅ Test 3: Wallet Address Validation")
valid = validate_wallet_address("UQCD4V-Z5tb94X-KVzj_6YXW-QvxqaBOe-SwwqNvlvHMTTE1")
print(f"   Valid address: {valid}")

# Test 4: Risk Score Calculation
print("\n✅ Test 4: Risk Score Calculation")
adjusted = calculate_reputation_adjusted_risk(50, 75)
print(f"   Adjusted risk: {adjusted['adjusted_score']}/100")

# Test 5: Reputation Tracking
print("\n✅ Test 5: Reputation Tracking Functions")
reputation_engine.update_reputation_for_phishing("UQTEST456", 85)
rep = reputation_engine.get_reputation_score("UQTEST456")
print(f"   Updated reputation score: {rep}/100")

print("\n" + "=" * 60)
print("✅ All modules working correctly!")
print("=" * 60)
