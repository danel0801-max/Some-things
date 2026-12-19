// Re-export a video for Instagram Reels: 1080x1920, 30 fps, H.264, AAC, moov atom at the start.
// Usage: swift tools/export_instagram.swift IN.mp4 OUT.mp4
import AVFoundation
let a = CommandLine.arguments
let asset = AVURLAsset(url: URL(fileURLWithPath: a[1]))
let v = asset.tracks(withMediaType: .video)[0]
let vc = AVMutableVideoComposition()
vc.renderSize = CGSize(width: 1080, height: 1920)
vc.frameDuration = CMTime(value: 1, timescale: 30)
let ins = AVMutableVideoCompositionInstruction()
ins.timeRange = CMTimeRange(start: .zero, duration: asset.duration)
let li = AVMutableVideoCompositionLayerInstruction(assetTrack: v)
let k = 1080 / v.naturalSize.width
li.setTransform(v.preferredTransform.concatenating(CGAffineTransform(scaleX: k, y: k)), at: .zero)
ins.layerInstructions = [li]
vc.instructions = [ins]
let out = URL(fileURLWithPath: a[2])
try? FileManager.default.removeItem(at: out)
let ex = AVAssetExportSession(asset: asset, presetName: AVAssetExportPreset1920x1080)!
ex.videoComposition = vc
ex.outputURL = out
ex.outputFileType = .mp4
ex.shouldOptimizeForNetworkUse = true
let s = DispatchSemaphore(value: 0)
ex.exportAsynchronously { s.signal() }
s.wait()
print(ex.status == .completed ? "ok" : "FAILED \(String(describing: ex.error))")
