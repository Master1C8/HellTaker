// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "HelltakerInstaller",
    platforms: [.macOS(.v14)],
    products: [.executable(name: "HelltakerInstaller", targets: ["HelltakerInstaller"])],
    targets: [
        .target(name: "InstallerCore"),
        .executableTarget(name: "HelltakerInstaller", dependencies: ["InstallerCore"]),
        .testTarget(name: "InstallerCoreTests", dependencies: ["InstallerCore"]),
    ]
)
