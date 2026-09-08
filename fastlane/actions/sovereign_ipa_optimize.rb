# ==============================================================================
# ⚡ SOVEREIGN XCODE OPTIMIZER · FASTLANE ACTION
# Drop into your fastlane/actions/ folder for 1-line CI/CD IPA size reduction
# ==============================================================================

module Fastlane
  module Actions
    class SovereignIpaOptimizeAction < Action
      def self.run(params)
        ipa_path = params[:ipa]
        output_path = params[:output] || ipa_path.sub(/\.ipa$/, "_optimized.ipa")
        sign = params[:sign]
        flags = params[:flags] || []

        UI.header "⚡ Sovereign Universal IPA Optimizer"
        UI.message "Optimizing IPA: #{ipa_path}"

        cmd = ["sovereign-ipa-optimizer", "optimize", Shellwords.escape(ipa_path), "-o", Shellwords.escape(output_path)]
        cmd += ["--sign", Shellwords.escape(sign)] if sign
        flags.each { |f| cmd << f }

        sh(cmd.join(" "))

        UI.success "🎉 Compact IPA generated at: #{output_path}"
        output_path
      end

      def self.description
        "Automated Mach-O symbol stripping, architecture thinning, and asset quantization for iOS IPAs."
      end

      def self.available_options
        [
          FastlaneCore::ConfigItem.new(key: :ipa, description: "Path to input .ipa file", type: String),
          FastlaneCore::ConfigItem.new(key: :output, description: "Path to output .ipa file", type: String, optional: true),
          FastlaneCore::ConfigItem.new(key: :sign, description: "Codesign identity for re-signing", type: String, optional: true),
          FastlaneCore::ConfigItem.new(key: :flags, description: "Additional flags array", type: Array, optional: true)
        ]
      end

      def self.is_supported?(platform)
        [:ios, :mac].include?(platform)
      end

      def self.author
        "Shubham Tomar · Sovereign Byte Technology"
      end
    end
  end
end
