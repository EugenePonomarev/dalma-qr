// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "StyledQrSwiftChecks",
    platforms: [.iOS(.v13)],
    products: [
        .library(
            name: "StyledQrSwiftChecks",
            targets: ["StyledQrSwiftChecks"]
        )
    ],
    targets: [
        .binaryTarget(
            name: "DalmaQR",
            path: "Frameworks/DalmaQR.xcframework"
        ),
        .target(
            name: "StyledQrSwiftChecks",
            dependencies: ["DalmaQR"],
            linkerSettings: [
                .linkedLibrary("c++"),
                .unsafeFlags(["-Xlinker", "-ObjC"])
            ]
        ),
        .testTarget(
            name: "StyledQrSwiftChecksTests",
            dependencies: ["StyledQrSwiftChecks", "DalmaQR"]
        )
    ]
)
