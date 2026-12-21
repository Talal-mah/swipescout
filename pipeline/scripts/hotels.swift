import Vision
import AppKit
let img = NSImage(contentsOfFile: CommandLine.arguments[1])!
let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil)!
let W = cg.width, H = cg.height
// five-column poster; read it in horizontal strips so the small text stays legible
var y = 0
while y < H {
    let h = min(900, H - y)
    let part = cg.cropping(to: CGRect(x: 0, y: y, width: W, height: h))!
    let req = VNRecognizeTextRequest(); req.recognitionLevel = .accurate
    try? VNImageRequestHandler(cgImage: part).perform([req])
    for o in req.results ?? [] {
        guard let s = o.topCandidates(1).first?.string else { continue }
        let b = o.boundingBox
        let cy = Double(y) + (1 - b.midY) * Double(h)
        if y > 0 && cy < Double(y) + 40 { continue }
        if cy > Double(y + 860) && y + h < H { continue }
        print("\(Int(b.midX * 5))\t\(Int(cy))\t\(s)")
    }
    y += 820
}
