#!/usr/bin/env bash
# ==============================================================================
# ⚡ SOVEREIGN XCODE AUTOMATED BENCHMARK RUNNER
# Measures Clean, Incremental, and No-Op builds before & after Sovereign optimization
# (C) 2026 Sovereign Byte Technology · Project HANU Guarded (Zero Telemetry)
# ==============================================================================

set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${1:-.}"
SCHEME="${2}"
DESTINATION="generic/platform=iOS Simulator"

cd "$TARGET_DIR"

if [ -z "$SCHEME" ]; then
    SCHEME=$(xcodebuild -list -json 2>/dev/null | grep -A 5 '"schemes"' | head -n 2 | tail -n 1 | tr -d '", ' || true)
fi

if [ -z "$SCHEME" ]; then
    echo "❌ Error: Could not auto-detect Xcode scheme."
    echo "Usage: $0 /path/to/project <SchemeName>"
    exit 1
fi

echo "======================================================================"
echo "⚡ SOVEREIGN XCODE BENCHMARK RUNNER"
echo "   Target  : $(pwd)"
echo "   Scheme  : $SCHEME"
echo "   Hardware: $(uname -m) / $(sysctl -n machdep.cpu.brand_string 2>/dev/null || uname -p)"
echo "======================================================================"

timed_build() {
    local label="$1"
    echo -n "⏳ Testing $label... "
    local t0=$(python3 -c 'import time; print(time.time())')
    xcodebuild build -scheme "$SCHEME" -destination "$DESTINATION" -showBuildTimingSummary > /tmp/xcode_bench.log 2>&1 || true
    local t1=$(python3 -c 'import time; print(time.time())')
    local elapsed=$(python3 -c "print(round($t1 - $t0, 2))")
    echo "${elapsed}s"
    echo "$elapsed"
}

# 1. BASELINE (FACTORY XCODE)
echo ""
echo "----------------------------------------------------------------------"
echo "[PHASE 1] Measuring Factory Baseline (Unoptimized Xcode)..."
echo "----------------------------------------------------------------------"
"$DIR/activate_optimizer.sh" --restore . >/dev/null 2>&1 || true
rm -rf ~/Library/Developer/Xcode/DerivedData/*

BASE_CLEAN=$(timed_build "1. Baseline Clean Build")
SWIFT_FILE=$(find . -name "*.swift" -not -path "*/Pods/*" -not -path "*/.build/*" | head -n 1 || true)
if [ -n "$SWIFT_FILE" ]; then
    touch "$SWIFT_FILE"
    BASE_INC=$(timed_build "2. Baseline Incremental Rebuild (1-file touch)")
else
    BASE_INC="N/A"
fi
BASE_NOOP=$(timed_build "3. Baseline No-Op Rebuild (0 changes)")

# 2. ACTIVATE SOVEREIGN OPTIMIZER
echo ""
echo "----------------------------------------------------------------------"
echo "[PHASE 2] Activating Sovereign Xcode Build Optimizer..."
echo "----------------------------------------------------------------------"
"$DIR/activate_optimizer.sh" --dev .
if [ -f "Podfile" ]; then
    echo "[*] Triggering CocoaPods AOT Precompilation..."
    "$DIR/activate_optimizer.sh" --aot . || true
fi

# 3. SOVEREIGN OPTIMIZED BENCHMARK
echo ""
echo "----------------------------------------------------------------------"
echo "[PHASE 3] Measuring Sovereign-Accelerated Builds..."
echo "----------------------------------------------------------------------"
rm -rf ~/Library/Developer/Xcode/DerivedData/*
SOV_CLEAN=$(timed_build "1. Sovereign Clean Build")
if [ -n "$SWIFT_FILE" ]; then
    touch "$SWIFT_FILE"
    SOV_INC=$(timed_build "2. Sovereign Incremental Rebuild (1-file touch)")
else
    SOV_INC="N/A"
fi
SOV_NOOP=$(timed_build "3. Sovereign No-Op Rebuild (0 changes)")

# 4. REPORT TABLE
echo ""
echo "======================================================================"
echo "📊 BENCHMARK COMPARISON MATRIX FOR [$SCHEME]"
echo "======================================================================"
printf "| %-32s | %-16s | %-18s |\n" "Scenario" "Standard Xcode" "Sovereign Optimizer"
echo "|:---------------------------------|:-----------------|:-------------------|"
printf "| %-32s | %-16s | %-18s |\n" "Clean Build (Fresh DerivedData)" "${BASE_CLEAN}s" "${SOV_CLEAN}s"
printf "| %-32s | %-16s | %-18s |\n" "Incremental Rebuild (1 file)" "${BASE_INC}s" "${SOV_INC}s"
printf "| %-32s | %-16s | %-18s |\n" "No-Op Rebuild (0 changes)" "${BASE_NOOP}s" "${SOV_NOOP}s"
echo "======================================================================"

echo ""
echo "⚡ Compiler CAS Statistics:"
"$DIR/activate_optimizer.sh" --cache-stats
echo ""
echo "Tip: Run '$DIR/activate_optimizer.sh --restore .' anytime to revert to Apple defaults."
