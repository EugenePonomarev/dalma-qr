Pod::Spec.new do |spec|
  spec.name                  = "DalmaQR"
  spec.version               = "0.6.0"
  spec.summary               = "Create QR codes with custom shapes, gradients and logos on iOS."
  spec.description           = <<-DESC
Dalma QR creates QR codes without ZXing or another QR-generation library.
The prebuilt framework includes the shared encoder and UIKit image renderer.
  DESC
  spec.homepage              = "https://github.com/EugenePonomarev/styled-qr-kmp"
  spec.license               = { :type => "MIT", :file => "LICENSE" }
  spec.author                = { "Evgenii Ponomarev" => "eugeneponomarevdev@gmail.com" }
  spec.platform              = :ios, "13.0"
  spec.swift_version         = "5.0"
  spec.static_framework      = true
  spec.source                = {
    :http => "https://github.com/EugenePonomarev/styled-qr-kmp/releases/download/#{spec.version}/DalmaQR.xcframework.zip"
  }
  spec.vendored_frameworks   = "DalmaQR.xcframework"
end