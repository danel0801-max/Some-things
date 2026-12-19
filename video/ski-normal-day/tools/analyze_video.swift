// Dump per-frame 16x16 luma grids and mono audio of a video for cut / beat analysis.
// Usage: swift tools/analyze_video.swift VIDEO OUT_PREFIX
// Writes OUT_PREFIX_frames.txt (time + 256 luma values per line) and OUT_PREFIX_audio.f32 (mono float32, 22050 Hz).
import AVFoundation
import CoreVideo

let args = CommandLine.arguments
let asset = AVURLAsset(url: URL(fileURLWithPath: args[1]))
let prefix = args[2]

// video
let vtrack = asset.tracks(withMediaType: .video).first!
let reader = try! AVAssetReader(asset: asset)
let vout = AVAssetReaderTrackOutput(track: vtrack, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
reader.add(vout)
var lines: [String] = []
reader.startReading()
while let sb = vout.copyNextSampleBuffer() {
    let t = CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(sb))
    guard let pb = CMSampleBufferGetImageBuffer(sb) else { continue }
    CVPixelBufferLockBaseAddress(pb, .readOnly)
    let w = CVPixelBufferGetWidth(pb), h = CVPixelBufferGetHeight(pb), bpr = CVPixelBufferGetBytesPerRow(pb)
    let base = CVPixelBufferGetBaseAddress(pb)!.assumingMemoryBound(to: UInt8.self)
    var vals: [String] = []
    for gy in 0..<16 {
        for gx in 0..<16 {
            var s = 0.0, n = 0.0
            let y0 = gy * h / 16, y1 = (gy + 1) * h / 16, x0 = gx * w / 16, x1 = (gx + 1) * w / 16
            var y = y0
            while y < y1 {
                var x = x0
                while x < x1 {
                    let p = base + y * bpr + x * 4
                    s += 0.11 * Double(p[0]) + 0.59 * Double(p[1]) + 0.3 * Double(p[2]); n += 1
                    x += 4
                }
                y += 4
            }
            vals.append(String(format: "%.1f", s / n))
        }
    }
    CVPixelBufferUnlockBaseAddress(pb, .readOnly)
    lines.append(String(format: "%.4f ", t) + vals.joined(separator: " "))
}
try! lines.joined(separator: "\n").write(toFile: prefix + "_frames.txt", atomically: true, encoding: .utf8)

// audio
if let atrack = asset.tracks(withMediaType: .audio).first {
    let r2 = try! AVAssetReader(asset: asset)
    let aout = AVAssetReaderTrackOutput(track: atrack, outputSettings: [
        AVFormatIDKey: kAudioFormatLinearPCM, AVLinearPCMBitDepthKey: 32, AVLinearPCMIsFloatKey: true,
        AVLinearPCMIsNonInterleaved: false, AVNumberOfChannelsKey: 1, AVSampleRateKey: 22050])
    r2.add(aout)
    r2.startReading()
    var data = Data()
    while let sb = aout.copyNextSampleBuffer() {
        if let bb = CMSampleBufferGetDataBuffer(sb) {
            let len = CMBlockBufferGetDataLength(bb)
            var chunk = Data(count: len)
            chunk.withUnsafeMutableBytes { CMBlockBufferCopyDataBytes(bb, atOffset: 0, dataLength: len, destination: $0.baseAddress!) }
            data.append(chunk)
        }
    }
    try! data.write(to: URL(fileURLWithPath: prefix + "_audio.f32"))
}
print("done", lines.count, "frames")
