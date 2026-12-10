// Encode the actual browser screenshot sequence as a captioned, captioned 48s MP4.
// No generated market imagery. Requires macOS's bundled Swift/AppKit/AVFoundation.
import AppKit
import AVFoundation
import CoreVideo

let frames = CommandLine.arguments[1]
let output = URL(fileURLWithPath: CommandLine.arguments[2])
let width = 1440, height = 1225
let writer = try AVAssetWriter(outputURL: output, fileType: .mp4)
let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264,
    AVVideoWidthKey: width, AVVideoHeightKey: height,
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 1800000, AVVideoMaxKeyFrameIntervalKey: 10]
])
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB,
    kCVPixelBufferWidthKey as String: width, kCVPixelBufferHeightKey as String: height,
    kCVPixelBufferCGImageCompatibilityKey as String: true,
    kCVPixelBufferCGBitmapContextCompatibilityKey as String: true
])
writer.add(input)
guard writer.startWriting() else { fatalError("Cannot start encoder: \(String(describing: writer.error))") }
writer.startSession(atSourceTime: .zero)
for index in 0..<48 {
    while !input.isReadyForMoreMediaData { Thread.sleep(forTimeInterval: 0.01) }
    let url = URL(fileURLWithPath: frames).appendingPathComponent(String(format: "frame-%03d.png", index))
    let image = NSImage(contentsOf: url)!
    var rect = CGRect(origin: .zero, size: image.size)
    let cgImage = image.cgImage(forProposedRect: &rect, context: nil, hints: nil)!
    var buffer: CVPixelBuffer?
    CVPixelBufferCreate(nil, width, height, kCVPixelFormatType_32ARGB, [kCVPixelBufferCGImageCompatibilityKey as String:true, kCVPixelBufferCGBitmapContextCompatibilityKey as String:true] as CFDictionary, &buffer)
    let pixel = buffer!
    CVPixelBufferLockBaseAddress(pixel, [])
    let context = CGContext(data: CVPixelBufferGetBaseAddress(pixel), width: width, height: height,
        bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(pixel), space: CGColorSpaceCreateDeviceRGB(),
        bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue)!
    context.setFillColor(CGColor(red: 0.04, green: 0.08, blue: 0.12, alpha: 1))
    context.fill(CGRect(x: 0, y: 0, width: width, height: height))
    let scale = min(Double(width)/Double(cgImage.width), Double(height-125)/Double(cgImage.height))
    let imageWidth = Double(cgImage.width)*scale, imageHeight = Double(cgImage.height)*scale
    context.draw(cgImage, in: CGRect(x: (Double(width)-imageWidth)/2, y: Double(height)-imageHeight, width: imageWidth, height: imageHeight))
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(cgContext: context, flipped: false)
    let title: String
    let detail: String
    switch index {
    case 0..<8:
        title = "PART 4.3 · YAHOO CHART → SMA(5) / SMA(20) → CHECKED AI"
        detail = "Real recorded Yahoo hourly candles. AI receives only each processed prefix; unfinished live candles cannot order."
    case 8..<16:
        title = "AUTOMATED SIMULATION · FOUR FILLS, $9,760.41 EQUITY"
        detail = "Live free-model calls; recorded prices. $1 fee / 5 bps slippage. Separate AI account; no broker or real trades."
    case 16..<22:
        title = "DECISION AUDIT · INVALID RESPONSE BLOCKED, LATER FILLS ONLY"
        detail = "Strict JSON, candle identity, SMA direction and position gates. Five-call cap; one HOLD and four accepted decisions."
    case 22..<28:
        title = "GROUNDED CHAT · SELECTED BOT CONTEXT AND SIMULATED OUTCOME"
        detail = "Text explanations cannot trade and may be wrong. Deterministic account numbers remain authoritative."
    case 28..<34:
        title = "CHART VISION · ACTUAL CANVAS IMAGE SENT TO A LIVE MODEL"
        detail = "Full chart context is separate from bot cutoff. Image interpretation is advisory; no executable instructions."
    case 34..<42:
        title = "GEMINI LIVE · TWO-WAY STREAMED AUDIO VERIFIED"
        detail = "Actual provider audio from fictional synthesized input is heard here. Browser also connects and receives spoken replies."
    default:
        title = "PROCESS & CHECKS · FAILURES TESTED, LIMITATIONS DISCLOSED"
        detail = "62 backend tests + 2 indicator checks; CI browser regression. Corrected MIME/empty audio; report logs process and limits."
    }
    let paragraph = NSMutableParagraphStyle(); paragraph.lineBreakMode = .byWordWrapping
    (title as NSString).draw(in: CGRect(x: 28, y: 72, width: 1384, height: 35), withAttributes: [.font:NSFont.boldSystemFont(ofSize:21),.foregroundColor:NSColor(calibratedRed:0.55,green:0.88,blue:0.78,alpha:1),.paragraphStyle:paragraph])
    (detail as NSString).draw(in: CGRect(x: 28, y: 16, width: 1384, height: 48), withAttributes: [.font:NSFont.systemFont(ofSize:20),.foregroundColor:NSColor.white,.paragraphStyle:paragraph])
    NSGraphicsContext.restoreGraphicsState()
    CVPixelBufferUnlockBaseAddress(pixel, [])
    if !adaptor.append(pixel, withPresentationTime: CMTime(value: Int64(index), timescale: 1)) {
        fatalError("Frame encoding failed: \(String(describing: writer.error))")
    }
}
writer.endSession(atSourceTime: CMTime(value: 48, timescale: 1))
input.markAsFinished()
let semaphore = DispatchSemaphore(value: 0)
writer.finishWriting { semaphore.signal() }
semaphore.wait()
guard writer.status == .completed else { fatalError("Video failed: \(String(describing: writer.error))") }
print("Encoded 48 seconds of actual browser captures: \(output.path)")
