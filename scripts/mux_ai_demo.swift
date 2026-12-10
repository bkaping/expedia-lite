// Combine real browser video with the actual Gemini audio response, at t=34s.
import AVFoundation
import Foundation
let video=AVURLAsset(url:URL(fileURLWithPath:CommandLine.arguments[1]))
let audio=AVURLAsset(url:URL(fileURLWithPath:CommandLine.arguments[2]))
let composition=AVMutableComposition()
let vt=composition.addMutableTrack(withMediaType:.video,preferredTrackID:kCMPersistentTrackID_Invalid)!
try vt.insertTimeRange(CMTimeRange(start:.zero,duration:video.duration),of:video.tracks(withMediaType:.video)[0],at:.zero)
let at=composition.addMutableTrack(withMediaType:.audio,preferredTrackID:kCMPersistentTrackID_Invalid)!
try at.insertTimeRange(CMTimeRange(start:.zero,duration:audio.duration),of:audio.tracks(withMediaType:.audio)[0],at:CMTime(seconds:34,preferredTimescale:600))
let export=AVAssetExportSession(asset:composition,presetName:AVAssetExportPresetHighestQuality)!
export.outputURL=URL(fileURLWithPath:CommandLine.arguments[3]);export.outputFileType = .mp4
export.shouldOptimizeForNetworkUse=true
let done=DispatchSemaphore(value:0)
export.exportAsynchronously {done.signal()};done.wait()
guard export.status == .completed else {fatalError("Export failed: \(String(describing:export.error))")}
let result=AVURLAsset(url:export.outputURL!)
print("Video duration: \(result.duration.seconds) seconds; audio tracks: \(result.tracks(withMediaType:.audio).count)")
