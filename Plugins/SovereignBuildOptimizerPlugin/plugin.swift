// ==============================================================================
// ⚡ SOVEREIGN XCODE BUILD OPTIMIZER: BUILD TOOL PLUGIN IMPLEMENTATION
// Runs natively within Xcode before every compilation pass (Cmd + B)
// ==============================================================================

import PackagePlugin
import Foundation

@main
struct SovereignBuildOptimizerPlugin: BuildToolPlugin {
    func createBuildCommands(context: PluginContext, target: Target) async throws -> [Command] {
        let packageDir = context.package.directory.string
        
        // Find installed universal sovereign optimizer binary or system fallback
        let binaryPath: String
        if FileManager.default.fileExists(atPath: "/usr/local/bin/sovereign-xcode-optimizer") {
            binaryPath = "/usr/local/bin/sovereign-xcode-optimizer"
        } else if FileManager.default.fileExists(atPath: "/opt/homebrew/bin/sovereign-xcode-optimizer") {
            binaryPath = "/opt/homebrew/bin/sovereign-xcode-optimizer"
        } else {
            // Self-contained fallback script
            binaryPath = "/usr/bin/python3"
        }

        return [
            .prebuildCommand(
                displayName: "⚡ Sovereign Xcode Build Optimizer (Smart Scoped Pre-Compile)",
                executable: Path(binaryPath),
                arguments: ["--dev", packageDir],
                outputFilesDirectory: context.pluginWorkDirectory
            )
        ]
    }
}
