// Assemble the final video from edit/timeline.json.
// Pass 1: composition of all segments (time-scaled, scaled to 720x1280) -> per-frame color gain/saturation
//         and white flashes -> H.264 video without sound.
// Pass 2: add the music (original.mp4 audio) -> final mp4.
// Usage (from the project folder): swift tools/assemble.swift edit/timeline.json edit/ski_normal_day.mp4
import AVFoundation
import CoreImage
import Foundation

struct Seg: Decodable {
    let plan: String; let clip: String; let src: [Double]; let start: Double; let end: Double
    let gain: [Double]?; let sat: Double?; let flash_in: Double?; let flash_out: Double?
}
struct Music: Decodable { let file: String; let from: Double?; let to: Double?; let parts: [[Double]]?; let fade_out: Double? }
struct TL: Decodable { let segments: [Seg]; let music: Music }

let args = CommandLine.arguments
let tl = try! JSONDecoder().decode(TL.self, from: Data(contentsOf: URL(fileURLWithPath: args[1])))
let outURL = URL(fileURLWithPath: args[2])
let tmpURL = outURL.deletingPathExtension().appendingPathExtension("silent.mp4")
let W = 720, H = 1280
let fps: Int32 = 30
func ct(_ s: Double) -> CMTime { CMTime(seconds: s, preferredTimescale: 6000) }

// ---------- composition ----------
let comp = AVMutableComposition()
let vtrack = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!
var instructions: [AVMutableVideoCompositionInstruction] = []
for s in tl.segments {
    let asset = AVURLAsset(url: URL(fileURLWithPath: s.clip))
    let src = asset.tracks(withMediaType: .video).first!
    let srcRange = CMTimeRange(start: ct(s.src[0]), end: ct(s.src[1]))
    let at = ct(s.start)
    try! vtrack.insertTimeRange(srcRange, of: src, at: at)
    vtrack.scaleTimeRange(CMTimeRange(start: at, duration: srcRange.duration), toDuration: ct(s.end - s.start))
    // fill 720x1280
    let t = src.preferredTransform
    let r = CGRect(origin: .zero, size: src.naturalSize).applying(t)
    let sz = CGSize(width: abs(r.width), height: abs(r.height))
    let k = max(CGFloat(W) / sz.width, CGFloat(H) / sz.height)
    let tx = (CGFloat(W) - sz.width * k) / 2, ty = (CGFloat(H) - sz.height * k) / 2
    let xf = t.concatenating(CGAffineTransform(translationX: -r.minX, y: -r.minY))
        .concatenating(CGAffineTransform(scaleX: k, y: k))
        .concatenating(CGAffineTransform(translationX: tx, y: ty))
    let ins = AVMutableVideoCompositionInstruction()
    ins.timeRange = CMTimeRange(start: ct(s.start), end: ct(s.end))
    let li = AVMutableVideoCompositionLayerInstruction(assetTrack: vtrack)
    li.setTransform(xf, at: ct(s.start))
    ins.layerInstructions = [li]
    instructions.append(ins)
}
// make instruction ranges contiguous on the composition timeline
let total = ct(tl.segments.last!.end)
for i in 0..<instructions.count {
    let st = i == 0 ? CMTime.zero : instructions[i - 1].timeRange.end
    let en = i == instructions.count - 1 ? total : instructions[i].timeRange.end
    instructions[i].timeRange = CMTimeRange(start: st, end: en)
}
let vc = AVMutableVideoComposition()
vc.renderSize = CGSize(width: W, height: H)
vc.frameDuration = CMTime(value: 1, timescale: fps)
vc.instructions = instructions

// ---------- pass 1: read composition, grade, write ----------
try? FileManager.default.removeItem(at: tmpURL)
let reader = try! AVAssetReader(asset: comp)
reader.timeRange = CMTimeRange(start: .zero, duration: total)
let rout = AVAssetReaderVideoCompositionOutput(videoTracks: [vtrack], videoSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
rout.videoComposition = vc
reader.add(rout)
let writer = try! AVAssetWriter(outputURL: tmpURL, fileType: .mp4)
let win = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: W, AVVideoHeightKey: H,
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 10_000_000, AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel]])
win.expectsMediaDataInRealTime = false
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: win, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: W, kCVPixelBufferHeightKey as String: H])
writer.add(win)
reader.startReading()
writer.startWriting()
writer.startSession(atSourceTime: .zero)
let ctx = CIContext(options: [.workingColorSpace: CGColorSpace(name: CGColorSpace.sRGB)!])
let white = CIImage(color: CIColor(red: 1, green: 1, blue: 1)).cropped(to: CGRect(x: 0, y: 0, width: W, height: H))
var n = 0
while let sb = rout.copyNextSampleBuffer() {
    let pts = CMSampleBufferGetPresentationTimeStamp(sb)
    let t = CMTimeGetSeconds(pts)
    guard let pb = CMSampleBufferGetImageBuffer(sb) else { continue }
    let seg = tl.segments.first(where: { t >= $0.start - 1e-6 && t < $0.end - 1e-6 }) ?? tl.segments.last!
    var img = CIImage(cvPixelBuffer: pb)
    let g = seg.gain ?? [1, 1, 1]
    img = img.applyingFilter("CIColorMatrix", parameters: [
        "inputRVector": CIVector(x: g[0], y: 0, z: 0, w: 0), "inputGVector": CIVector(x: 0, y: g[1], z: 0, w: 0),
        "inputBVector": CIVector(x: 0, y: 0, z: g[2], w: 0)])
    if let s = seg.sat, s != 1 { img = img.applyingFilter("CIColorControls", parameters: [kCIInputSaturationKey: s]) }
    var a = 0.0
    if let fo = seg.flash_out, t > seg.end - fo { a = max(a, (t - (seg.end - fo)) / fo) }
    if let fi = seg.flash_in, t < seg.start + fi { a = max(a, 1 - (t - seg.start) / fi) }
    if a > 0 {
        a = min(1, a)
        let wa = white.applyingFilter("CIColorMatrix", parameters: ["inputAVector": CIVector(x: 0, y: 0, z: 0, w: a)])
        img = wa.composited(over: img)
    }
    while !win.isReadyForMoreMediaData { usleep(2000) }
    var outPB: CVPixelBuffer?
    CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &outPB)
    ctx.render(img.cropped(to: CGRect(x: 0, y: 0, width: W, height: H)), to: outPB!)
    adaptor.append(outPB!, withPresentationTime: pts)
    n += 1
}
win.markAsFinished()
let sem = DispatchSemaphore(value: 0)
writer.finishWriting { sem.signal() }
sem.wait()
print("pass1", writer.status == .completed ? "ok" : "FAILED \(String(describing: writer.error))", n, "frames", "reader:", reader.status.rawValue, reader.error as Any)

// ---------- pass 2: add music ----------
let final = AVMutableComposition()
let silent = AVURLAsset(url: tmpURL)
let fv = final.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!
try! fv.insertTimeRange(CMTimeRange(start: .zero, duration: silent.duration), of: silent.tracks(withMediaType: .video)[0], at: .zero)
let music = AVURLAsset(url: URL(fileURLWithPath: tl.music.file))
let fa = final.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
let parts = tl.music.parts ?? [[tl.music.from ?? 0, tl.music.to ?? CMTimeGetSeconds(music.duration)]]
var acur = CMTime.zero
let vdur = silent.duration
for pr in parts {
    let r = CMTimeRange(start: ct(pr[0]), end: ct(pr[1]))
    var dur = r.duration
    if CMTimeCompare(CMTimeAdd(acur, dur), vdur) > 0 { dur = CMTimeSubtract(vdur, acur) }
    if CMTimeCompare(dur, .zero) <= 0 { break }
    try! fa.insertTimeRange(CMTimeRange(start: r.start, duration: dur), of: music.tracks(withMediaType: .audio)[0], at: acur)
    acur = CMTimeAdd(acur, dur)
}
try? FileManager.default.removeItem(at: outURL)
let fadeOut = tl.music.fade_out ?? 0
let ex = AVAssetExportSession(asset: final, presetName: fadeOut > 0 ? AVAssetExportPresetHighestQuality : AVAssetExportPresetPassthrough)!
if fadeOut > 0 {
    let mix = AVMutableAudioMix()
    let p = AVMutableAudioMixInputParameters(track: fa)
    p.setVolume(1, at: .zero)
    p.setVolumeRamp(fromStartVolume: 1, toEndVolume: 0, timeRange: CMTimeRange(start: CMTimeSubtract(acur, ct(fadeOut)), duration: ct(fadeOut)))
    mix.inputParameters = [p]
    ex.audioMix = mix
}
ex.outputURL = outURL
ex.outputFileType = .mp4
let sem2 = DispatchSemaphore(value: 0)
ex.exportAsynchronously { sem2.signal() }
sem2.wait()
print("pass2", ex.status == .completed ? "ok" : "FAILED \(String(describing: ex.error))")
try? FileManager.default.removeItem(at: tmpURL)
