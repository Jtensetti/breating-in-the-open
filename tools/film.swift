// Turn the pictures from spel/prov/film.gd into a film, macOS only.
// swiftc -O tools/film.swift -o film && ./film out.mp4 <folder> [from seconds] [length seconds]
import AVFoundation
import ImageIO

let a = CommandLine.arguments
guard a.count >= 3 else { print("film out.mp4 folder [from] [length]"); exit(2) }
let out = URL(fileURLWithPath: a[1])
let all = try FileManager.default.contentsOfDirectory(atPath: a[2]).filter { $0.hasSuffix(".jpg") }
    .compactMap { n in Int(n.dropLast(4)).map { ($0, a[2] + "/" + n) } }.sorted { $0.0 < $1.0 }
guard let first = all.first?.0 else { print("no pictures"); exit(1) }
let from = first + Int((Double(a.count > 3 ? a[3] : "0") ?? 0) * 1000)
let to = from + Int((Double(a.count > 4 ? a[4] : "1e6") ?? 1e6) * 1000)
let shots = all.filter { $0.0 >= from && $0.0 <= to }
guard !shots.isEmpty else { print("no pictures in that span"); exit(1) }

func load(_ path: String) -> CGImage? {
    CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil).flatMap { CGImageSourceCreateImageAtIndex($0, 0, nil) }
}
let (w, h) = (960, 540)
try? FileManager.default.removeItem(at: out)
let writer = try AVAssetWriter(outputURL: out, fileType: .mp4)
let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: w, AVVideoHeightKey: h,
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 1_600_000]])
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
    kCVPixelBufferWidthKey as String: w, kCVPixelBufferHeightKey as String: h])
writer.add(input)
guard writer.startWriting() else { print("cannot write: \(String(describing: writer.error))"); exit(1) }
writer.startSession(atSourceTime: .zero)
var written = 0
for (ms, path) in shots {
    // A pilot that is stopped can leave a last picture half written.
    guard let picture = load(path), let pool = adaptor.pixelBufferPool else { print("skipped \(path)"); continue }
    var buffer: CVPixelBuffer?
    CVPixelBufferPoolCreatePixelBuffer(nil, pool, &buffer)
    guard let buffer else { print("no buffer"); exit(1) }
    CVPixelBufferLockBaseAddress(buffer, [])
    let ctx = CGContext(data: CVPixelBufferGetBaseAddress(buffer), width: w, height: h, bitsPerComponent: 8,
        bytesPerRow: CVPixelBufferGetBytesPerRow(buffer), space: CGColorSpace(name: CGColorSpace.sRGB)!,
        bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
    ctx.draw(picture, in: CGRect(x: 0, y: 0, width: w, height: h))
    CVPixelBufferUnlockBaseAddress(buffer, [])
    while !input.isReadyForMoreMediaData { usleep(2000) }
    if adaptor.append(buffer, withPresentationTime: CMTime(value: Int64(ms - from), timescale: 1000)) { written += 1 }
}
input.markAsFinished()
let done = DispatchSemaphore(value: 0)
writer.finishWriting { done.signal() }
done.wait()
guard writer.status == .completed else { print("failed: \(String(describing: writer.error))"); exit(1) }
print("\(written) pictures, \(Double(shots.last!.0 - from) / 1000) s")
