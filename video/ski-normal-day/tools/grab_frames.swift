// Extract frames from a video at given times (seconds) as PNG.
// Usage: swift tools/grab_frames.swift VIDEO OUTDIR t1 t2 ...
import AVFoundation
import AppKit
let args = CommandLine.arguments
let asset = AVURLAsset(url: URL(fileURLWithPath: args[1]))
let outDir = args[2]
let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.requestedTimeToleranceBefore = .zero
gen.requestedTimeToleranceAfter = .zero
for t in args.dropFirst(3) {
  let time = CMTime(seconds: Double(t)!, preferredTimescale: 600)
  if let cg = try? gen.copyCGImage(at: time, actualTime: nil) {
    let data = NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])!
    try! data.write(to: URL(fileURLWithPath: "\(outDir)/f_\(t).png"))
    print("ok", t)
  } else { print("fail", t) }
}
