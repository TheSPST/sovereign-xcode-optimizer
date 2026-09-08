#!/usr/bin/env bash
# ==============================================================================
# ⚡ SOVEREIGN XCODE BUILD OPTIMIZER: LOCAL UNIVERSAL RELEASE PACKAGER
# Compiles universal binaries (arm64 + x86_64) and packages tarball & zip
# (C) 2026 Sovereign Byte Technology · Project HANU Guarded (Zero Telemetry)
# ==============================================================================

set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$DIR"

VERSION="${1:-v1.0.0}"
PKG_NAME="sovereign-xcode-optimizer-${VERSION}-darwin-universal"
DIST_DIR="dist/${PKG_NAME}"

echo "======================================================================"
echo "⚡ PACKAGING SOVEREIGN XCODE OPTIMIZER RELEASE: $VERSION"
echo "======================================================================"

rm -rf dist/build "dist/${PKG_NAME}"
mkdir -p dist/build/arm64 dist/build/x86_64 "${DIST_DIR}/bin"

echo "[1/4] Compiling Native C++ Optimizer (arm64 + x86_64)..."
clang++ -O3 -std=c++17 -target arm64-apple-macos12 Sources/cpp/xcode_build_optimizer.cpp -o dist/build/arm64/sovereign-xcode-optimizer
clang++ -O3 -std=c++17 -target x86_64-apple-macos12 Sources/cpp/xcode_build_optimizer.cpp -o dist/build/x86_64/sovereign-xcode-optimizer
/usr/bin/lipo -create dist/build/arm64/sovereign-xcode-optimizer dist/build/x86_64/sovereign-xcode-optimizer -output "${DIST_DIR}/bin/sovereign-xcode-optimizer"

echo "[2/4] Compiling Sovereign Swiftc Proxy (arm64 + x86_64)..."
clang++ -O3 -std=c++17 -target arm64-apple-macos12 Sources/cpp/sovereign_swiftc.cpp -o dist/build/arm64/sovereign-swiftc
clang++ -O3 -std=c++17 -target x86_64-apple-macos12 Sources/cpp/sovereign_swiftc.cpp -o dist/build/x86_64/sovereign-swiftc
/usr/bin/lipo -create dist/build/arm64/sovereign-swiftc dist/build/x86_64/sovereign-swiftc -output "${DIST_DIR}/bin/sovereign-swiftc"

echo "[3/4] Assembling Release Files & Scripts..."
cp bin/sovereign-xcode-mcp "${DIST_DIR}/bin/"
cp bin/sovereign_xcode_patcher.py "${DIST_DIR}/bin/"
cp bin/sovereign_aot_precompiler.py "${DIST_DIR}/bin/"
cp bin/sovereign_license_engine.py "${DIST_DIR}/bin/"
cp bin/mcp_server.py "${DIST_DIR}/bin/"

cp activate_optimizer.sh "${DIST_DIR}/"
cp benchmark_project.sh "${DIST_DIR}/"
cp install.sh "${DIST_DIR}/"
cp README.md "${DIST_DIR}/"
cp LICENSE "${DIST_DIR}/"
cp Package.swift "${DIST_DIR}/"
cp -r Plugins "${DIST_DIR}/"
cp -r XcodeExtension "${DIST_DIR}/"

chmod +x "${DIST_DIR}/bin/"*
chmod +x "${DIST_DIR}/activate_optimizer.sh"
chmod +x "${DIST_DIR}/benchmark_project.sh"
chmod +x "${DIST_DIR}/install.sh"

echo "[4/4] Creating Tarball & Zip..."
cd dist
tar -czvf "${PKG_NAME}.tar.gz" "${PKG_NAME}"
zip -r "${PKG_NAME}.zip" "${PKG_NAME}"
shasum -a 256 "${PKG_NAME}.tar.gz" "${PKG_NAME}.zip" > SHA256SUMS.txt

echo "======================================================================"
echo "🎉 RELEASE PACKAGE READY!"
echo "• Tarball: dist/${PKG_NAME}.tar.gz"
echo "• Zip    : dist/${PKG_NAME}.zip"
echo "• Hashes : dist/SHA256SUMS.txt"
echo "======================================================================"
cat SHA256SUMS.txt
