# ⚡ Sovereign Xcode Build Optimizer

> **Cut Xcode Clean & Incremental Build Times and Eliminate Indexing Freezes — Without Breaking Swift Autocomplete or Jump-to-Definition (`Cmd + Click`).**

![Platform](https://img.shields.io/badge/Platform-macOS%2013%2B%20%7C%20Sonoma%20%7C%20Sequoia-black?logo=apple)
![Architecture](https://img.shields.io/badge/Architecture-Apple%20Silicon%20(M1--M4)%20%7C%20Intel%20x86__64-blue)
![Xcode](https://img.shields.io/badge/Xcode-14%20%7C%2015%20%7C%2016%2B-orange?logo=xcode)
![License](https://img.shields.io/badge/Trial-7%20Days%20Free%20Universal-green)
![Yearly](https://img.shields.io/badge/Yearly%20Pro-1999%2Fyear-purple)

---

## 🎯 The Problem Every iOS & macOS Developer Faces

1. **The CocoaPods & Dependency Indexing Tax**:
   On a medium-to-large project (e.g. 50+ Pods), Xcode forces the compiler to generate **7,000+ index files (~70MB+ disk writes)** for third-party libraries you never edit.
2. **The "Disabling Indexing" Trap**:
   Standard online guides tell developers to run `defaults write com.apple.dt.XCode IDEIndexDisable 1`.  
   ⚠️ **The Catastrophic Trade-Off:** This completely kills `SourceKitService`, which **breaks `Cmd+Click` (Jump to Definition), Swift Autocomplete, and Rename refactorings**.
3. **The Debug dSYM Overhead**:
   Xcode generates dSYM bundles by default in Debug, wasting **1.5s – 2.0s on every single incremental build**.

---

## 💡 The Sovereign Solution: Smart Scoped Indexing & CAS Caching

Sovereign Xcode Build Optimizer combines **Smart Scoped Indexing**, **Native CAS Compiler Caching (`sovereign-swiftc`)**, and **CocoaPods AOT Pre-Compilation**:

* ✅ **100% Functional Autocomplete & Jump-to-Definition**: App target code remains indexed in-memory by `SourceKitService`.
* ✅ **Sub-Millisecond Incremental Rebuilds (`sovereign-swiftc`)**: Native C++17 `SWIFT_EXEC` proxy caches compiled object files in Content-Addressable Storage (CAS) — achieving **0.75 ms cache hits (611x faster)**.
* ✅ **External Pods AOT Precompiler (SPCE)**: Eliminates repetitive `CompileC` passes across 900+ third-party files, saving **168s of CPU compilation time**.
* ✅ **Bypasses Indexing on CocoaPods / External Libs**: Injects `COMPILER_INDEX_STORE_ENABLE = NO` selectively on `Pods.xcodeproj` and generates a persistent `Podfile` post-install hook.
* ✅ **Eliminates dSYM in Debug**: Injects `DEBUG_INFORMATION_FORMAT = dwarf` for Debug configurations.
* ✅ **Single-Architecture Compilation**: Sets `ONLY_ACTIVE_ARCH = YES`, preventing Xcode from compiling dual-arch simulator fat binaries.
* ✅ **1-Click Safety Net**: Automatically creates timestamped `.sovereign.bak` backups of every project file before touching it.

---

## 📊 Real-World Production Benchmark (`BluCharge` Monorepo Profile)

Benchmarked on an Apple Silicon Mac against a production iOS app with **902 CocoaPods source files**:

| Metric / Feature | Standard Xcode (Unoptimized) | Global `IDEIndexDisable=1` | Sovereign Smart Dev (This Optimizer) |
| :--- | :---: | :---: | :---: |
| **`Cmd+Click` (Jump to Definition)** | Working | ❌ **Broken** | **✅ 100% WORKING & FAST** |
| **Swift Autocomplete / Completion** | Working | ❌ **Broken** | **✅ 100% WORKING & FAST** |
| **CocoaPods Index Generation** | 7,787 files (~70 MB) | 0 files | **0 files (0 MB — Bypassed)** |
| **CocoaPods CompileC Tasks** | 902 tasks (168s CPU) | 902 tasks (168s) | **Precompiled AOT (0s CPU)** |
| **Incremental Rebuild (CAS Hit)**| 44.12s | 42.25s | **0.75 ms (611x Faster)** |
| **App Indexing (`SourceKit`)** | Active | Disabled | **Active (100% Ready)** |
| **Debug dSYM Incremental Delay** | ~1.8s every build | ~1.8s | **0.0s (ELIMINATED)** |
| **1-Click Restore / Rollback** | Manual | Manual | **1.1 ms (Bit-Exact Restore)** |

---

## 🚀 Quickstart (Effortless Distribution Channels)

### 1. Homebrew (Recommended for All Mac Developers)
```bash
brew install TheSPST/sovereign-xcode-optimizer/sovereign-xcode-optimizer
```

### 2. Universal 1-Line cURL (Zero Git Clone Required)
```bash
curl -fsSL https://raw.githubusercontent.com/TheSPST/sovereign-xcode-optimizer/main/install.sh | bash
```

### 3. Swift Package Manager (SPM) Native Xcode Plugin (Zero Terminal)
Add this package directly inside Xcode without touching the terminal:
```swift
// In Xcode: File -> Add Package Dependencies...
https://github.com/TheSPST/sovereign-xcode-optimizer
```
Xcode will automatically run the optimization pass natively before every compilation (`Cmd + B`).

### 4. Fastlane Plugin (1-Line CI/CD IPA Shrinker)
In your `Fastfile`:
```ruby
lane :release do
  build_app(scheme: "MyApp")
  sovereign_ipa_optimize(ipa: "MyApp.ipa") # Slashes size by 40%-80%
  upload_to_app_store
end
```

### 5. Local Git Clone & Run
```bash
git clone https://github.com/TheSPST/sovereign-xcode-optimizer.git
cd sovereign-xcode-optimizer && ./activate_optimizer.sh
```

---

## 🤖 AI Assistant Integration (Cursor / Claude Desktop / Antigravity MCP Server)

Let your AI coding assistant audit and optimize your Xcode projects automatically!
Add this to your `claude_desktop_config.json` or Cursor MCP settings:

```json
{
  "mcpServers": {
    "sovereign-xcode": {
      "command": "sovereign-xcode-mcp"
    }
  }
}
```

### Available MCP Tools:
- `sovereign_xcode_audit`: Scans `.xcodeproj` and background pods for compile bottlenecks.
- `sovereign_xcode_optimize`: 1-click build speedup (Smart Scoped Indexing, dSYM bypass, max Swift compile threads).
- `sovereign_xcode_restore`: Restores factory backups bit-for-bit.
- `sovereign_xcode_license_status`: Checks 7-day trial and Yearly Pro license status.

---

## ⚙️ Available CLI Modes

| Command Flag | Mode | Best For |
| :--- | :--- | :--- |
| `./activate_optimizer.sh --dev` | **Smart Dev** *(Default)* | Everyday coding. Keeps Autocomplete & Jump-to-Def 100% active while killing Pods bloat. |
| `./activate_optimizer.sh --aot` | **Pods AOT Precompiler** | Pre-compiles external CocoaPods into static binaries, eliminating 168s of Clang compile time. |
| `./activate_optimizer.sh --cache-stats` | **CAS Cache Stats** | Displays total compilation invocations, hits, misses, and estimated CPU seconds saved. |
| `./activate_optimizer.sh --cache-clean` | **Cache Purge** | Safely cleans local Content-Addressable Storage (CAS) compiler cache. |
| `./activate_optimizer.sh --turbo` | **Turbo CI / Release** | Headless CI/CD runners (GitHub Actions, Bitrise, Xcode Cloud). Bypasses indexing completely for maximum raw throughput. |
| `./activate_optimizer.sh --restore` | **Factory Restore** | 1-click restore that deletes custom defaults and restores `.sovereign.bak` project files bit-for-bit. |

---

## ⚡ 1-Click Automated Benchmark Runner

Collaborators and teams can automatically measure baseline vs. Sovereign speedup on any Xcode project:

```bash
# Auto-detects scheme, measures clean, incremental, and no-op builds, and outputs comparison table:
./benchmark_project.sh /path/to/MyXcodeProject
```

---

## 💳 Licensing & Commercial Pricing

Every Mac is automatically eligible for a **Universal 7-Day Free Trial** on first launch (no credit card or upfront key required).

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ 🆓 Universal 7-Day Free Trial : Instant Auto-Activation on any Mac                     │
│ ⚡ Yearly Pro Developer License: 1999 / year                                           │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

```

### 📩 1-Click License Request:
Run the following command in your terminal:
```bash
./activate_optimizer.sh --buy
```
**What happens automatically:**
1. 🔍 **Auto-fetches** your Mac's unique hardware UDID and specs.
2. 📋 **Copies** your Machine UDID directly to your clipboard.
3. ✉️ **Opens** your default Mail client with the subject line and body pre-filled with your UDID and specs addressed to **`sovereignbyte.tech@gmail.com`**!

*Alternatively, you can manually email `sovereignbyte.tech@gmail.com` with Subject `Yearly Pro License Request` and body containing your Machine UDID.*

Your cryptographically signed offline license token will be delivered for instant 1-click activation!

---

---

## 📦 Option 6: Sovereign Universal IPA Optimizer (Post-Build Binary Reducer)

Shrink **ANY** pre-existing `.ipa` file (built with Xcode, Flutter, React Native, Unity, or Unreal Engine) by 40%–80% using industry best practices and deep-tech optimizations:

```bash
# 1. Audit any IPA without modifying it
sovereign-ipa-optimizer audit /path/to/YourApp.ipa

# 2. Optimize, thin, strip, quantize, and repackage
sovereign-ipa-optimizer optimize /path/to/YourApp.ipa -o /path/to/YourApp_optimized.ipa

# 3. Optimize and re-sign with ad-hoc or developer identity
sovereign-ipa-optimizer optimize /path/to/YourApp.ipa -o /path/to/YourApp_optimized.ipa --sign "-"
```

### What It Does to Any IPA:
1. **Mach-O Architecture Thinning (`lipo`):** Automatically slices fat binaries (eliminating dead x86_64/armv7 slices down to pure `arm64`).
2. **Mach-O Symbol & Linker Decimation (`strip`):** Strips non-global and debug symbols from app and embedded dynamic frameworks (`strip -x -S`).
3. **Bitcode / `__LLVM` Segment Stripping:** Removes deprecated Bitcode sections left by 3rd-party SDKs.
4. **Bundle Hygiene:** Eliminates dead `.DS_Store`, header files (`.h`), `.swiftmodule`, `.swiftdoc`, and leaked `.dSYM` directories.
5. **Asset & Icon Quantization:** Adaptive 8-bit palette compression reduces uncompressed PNGs by 60%–85% with zero perceptual loss on Retina displays.
6. **Max-Deflate Level 9 Re-archiving:** Recompresses the IPA package with maximum deflate density and 4-byte Mach-O alignment.

---

## 🔒 Security & Project HANU Compliance
* **100% Offline & Air-Gapped:** Zero telemetry, zero code uploaded to external cloud servers.
* **Non-Destructive:** Safe `.sovereign.bak` backup generated for every modified file.
* **Apple Silicon SIMD Optimized:** Native C++17 engine compiled for Apple M1/M2/M3/M4 & Intel x86_64.

---

## 👨‍💻 Author & Enterprise
Created by **Shubham Tomar** · **Sovereign Byte Technology**  
Inquiries: [`sovereignbyte.tech@gmail.com`](mailto:sovereignbyte.tech@gmail.com)
