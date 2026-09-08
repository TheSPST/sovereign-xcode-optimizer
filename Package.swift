// swift-tools-version: 5.9
// ==============================================================================
// ⚡ SOVEREIGN XCODE BUILD OPTIMIZER: SPM BUILD TOOL PLUGIN
// Zero-Friction Native Xcode Integration via Swift Package Manager
// (C) 2026 Sovereign Byte Technology. All Rights Reserved.
// ==============================================================================

import PackageDescription

let package = Package(
    name: "SovereignXcodeOptimizerPlugin",
    platforms: [
        .macOS(.v12),
        .iOS(.v15)
    ],
    products: [
        .plugin(
            name: "SovereignBuildOptimizerPlugin",
            targets: ["SovereignBuildOptimizerPlugin"]
        )
    ],
    targets: [
        .plugin(
            name: "SovereignBuildOptimizerPlugin",
            capability: .buildTool(),
            path: "Plugins/SovereignBuildOptimizerPlugin"
        )
    ]
)
