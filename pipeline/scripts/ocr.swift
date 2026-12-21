import Vision
import AppKit
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("=== \(path) FAIL"); continue }
    let req = VNRecognizeTextRequest(); req.recognitionLevel = .accurate; req.usesLanguageCorrection = true
    try? VNImageRequestHandler(cgImage: cg).perform([req])
    print("=== \((path as NSString).lastPathComponent) \(cg.width)x\(cg.height)")
    for o in req.results ?? [] { if let s = o.topCandidates(1).first { print(s.string) } }
}
