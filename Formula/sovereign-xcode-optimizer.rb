class SovereignXcodeOptimizer < Formula
  desc "Hardware-saturating Xcode build accelerator & universal IPA binary size reducer"
  homepage "https://github.com/TheSPST/sovereign-xcode-optimizer"
  url "https://github.com/TheSPST/sovereign-xcode-optimizer/archive/refs/heads/main.tar.gz"
  version "1.0.0"
  license "Commercial"

  depends_on :macos

  def install
    bin.install "bin/sovereign-xcode-optimizer"
    bin.install "bin/sovereign-ipa-optimizer"
    bin.install "bin/sovereign_ipa_optimizer.py"
    bin.install "bin/sovereign-xcode-mcp"
    bin.install "bin/sovereign_xcode_patcher.py"
    bin.install "bin/sovereign_license_engine.py"
  end

  def caveats
    <<~EOS
      ⚡ Sovereign Xcode Optimizer & Universal IPA Reducer is now active!
      
      Quick Start:
        1. Fast Dev Build Acceleration:
           sovereign-xcode-optimizer

        2. Universal IPA Size Reducer:
           sovereign-ipa-optimizer audit /path/to/MyApp.ipa
           sovereign-ipa-optimizer optimize /path/to/MyApp.ipa

        3. AI Assistant MCP Server:
           sovereign-xcode-mcp

      A Universal 7-Day Free Trial activates automatically upon your first run.
    EOS
  end

  test do
    system "#{bin}/sovereign-xcode-optimizer", "--help"
    system "#{bin}/sovereign-ipa-optimizer", "--help"
  end
end
