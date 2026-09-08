#!/usr/bin/env bash
# ==============================================================================
# ⚡ SOVEREIGN XCODE BUILD OPTIMIZER: UNIVERSAL 1-LINE INSTALLER
# Works on ANY Mac (Apple Silicon M1/M2/M3/M4 & Intel Core i7/i9)
# macOS Ventura (13), Sonoma (14), Sequoia (15)
# (C) 2026 Sovereign Byte Technology · All Rights Reserved
# ==============================================================================

set -e

INSTALL_DIR="${PREFIX:-/usr/local/bin}"
if [ ! -w "$INSTALL_DIR" ] && [ -z "$PREFIX" ]; then
    INSTALL_DIR="$HOME/.local/bin"
    mkdir -p "$INSTALL_DIR" 2>/dev/null || true
fi

echo "======================================================================"
echo "⚡ SOVEREIGN XCODE BUILD OPTIMIZER: UNIVERSAL INSTALLER"
echo "======================================================================"

ARCH=$(uname -m)
OS=$(uname -s)

if [ "$OS" != "Darwin" ]; then
    echo "❌ ERROR: This optimizer is designed specifically for Apple macOS & Xcode."
    exit 1
fi

echo "[1/4] Detected macOS Architecture: ${ARCH} (Unified Universal Binary Support)"

# 2. Extract local hardware UUID for automatic trial self-enrollment
LOCAL_UUID=$(ioreg -rd1 -c IOPlatformExpertDevice 2>/dev/null | grep -E 'IOPlatformUUID' | awk -F'"' '{print $4}')
echo "[2/4] Hardware Binding: ${LOCAL_UUID}"

# 3. Copy Universal Binary to execution path
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_SOURCE="${SCRIPT_DIR}/sovereign_xcode_optimizer_universal"

if [ -f "$BIN_SOURCE" ]; then
    cp "$BIN_SOURCE" "${INSTALL_DIR}/sovereign-xcode-optimizer"
    chmod +x "${INSTALL_DIR}/sovereign-xcode-optimizer"
    echo "[3/4] Installed Universal Binary to: ${INSTALL_DIR}/sovereign-xcode-optimizer"
else
    echo "[!] Binary not in local folder, looking in build artifacts or bin..."
    if [ -f "${SCRIPT_DIR}/bin/sovereign-xcode-optimizer" ]; then
        cp "${SCRIPT_DIR}/bin/sovereign-xcode-optimizer" "${INSTALL_DIR}/sovereign-xcode-optimizer"
        chmod +x "${INSTALL_DIR}/sovereign-xcode-optimizer"
        echo "[3/4] Installed Universal Binary to: ${INSTALL_DIR}/sovereign-xcode-optimizer"
    fi
fi

if [ -f "${SCRIPT_DIR}/bin/sovereign-xcode-mcp" ]; then
    cp "${SCRIPT_DIR}/bin/sovereign-xcode-mcp" "${INSTALL_DIR}/sovereign-xcode-mcp"
    chmod +x "${INSTALL_DIR}/sovereign-xcode-mcp"
    echo "      Installed AI MCP Server to: ${INSTALL_DIR}/sovereign-xcode-mcp"
fi

if [ -f "${SCRIPT_DIR}/bin/sovereign-swiftc" ]; then
    cp "${SCRIPT_DIR}/bin/sovereign-swiftc" "${INSTALL_DIR}/sovereign-swiftc"
    chmod +x "${INSTALL_DIR}/sovereign-swiftc"
    echo "      Installed Sovereign Swiftc Proxy (SWIFT_EXEC) to: ${INSTALL_DIR}/sovereign-swiftc"
fi

if [ -f "${SCRIPT_DIR}/bin/sovereign-ipa-optimizer" ]; then
    cp "${SCRIPT_DIR}/bin/sovereign-ipa-optimizer" "${INSTALL_DIR}/sovereign-ipa-optimizer"
    cp "${SCRIPT_DIR}/bin/sovereign_ipa_optimizer.py" "${INSTALL_DIR}/sovereign_ipa_optimizer.py" 2>/dev/null || true
    chmod +x "${INSTALL_DIR}/sovereign-ipa-optimizer"
    echo "      Installed Universal IPA Optimizer to: ${INSTALL_DIR}/sovereign-ipa-optimizer"
fi

# 4. Initialize Automatic 7-Day Free Trial
echo "[4/4] Activating Automatic 7-Day Universal Free Trial..."
/usr/bin/python3 - <<EOF
import time, json, os, hashlib, hmac

SALT = b"SOVEREIGN_BYTE_XCODE_KEY_SIGNER_v1_SHUBHAM_TOMAR"
trial_store = os.path.expanduser("~/.sovereign_xcode_trial.dat")
uuid = "${LOCAL_UUID}"
now = int(time.time())
expiry = now + (7 * 86400)

if not os.path.exists(trial_store):
    payload = {
        "uuid": uuid,
        "installed_at": now,
        "expires_at": expiry,
        "last_seen_at": now,
        "tier": "tier_1_trial",
        "speed_qos": "smart_scoped_indexing",
        "features": ["smart_scoped_indexing", "dsym_eliminator", "active_arch_slicer"]
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode('utf-8')
    sig = hmac.new(SALT, canonical, hashlib.sha256).hexdigest()
    with open(trial_store, "w") as f:
        json.dump({"payload": payload, "signature": sig}, f, indent=2)
    print("  -> Initialized 7-Day Pro Trial on this Mac.")
else:
    print("  -> Existing trial/license detected.")
EOF

echo ""
echo "======================================================================"
echo "🎉 INSTALLATION COMPLETE! Universal Optimizer is Active."
echo "======================================================================"
echo "Usage in ANY Xcode Project:"
echo "  1. CLI in your project folder:"
echo "     sovereign-xcode-optimizer"
echo ""
echo "  2. AI Assistant (Claude Desktop / Cursor / Antigravity MCP Server):"
echo "     Command: sovereign-xcode-mcp"
echo ""
echo "  3. Xcode SPM Plugin (Zero Install for your team):"
echo "     Add: https://github.com/TheSPST/sovereign-xcode-optimizer"
echo ""
echo "  4. Xcode Menu Bar Extension:"
echo "     Editor -> Sovereign Xcode Optimizer -> ⚡ 1-Click Accelerate"
echo "======================================================================"
