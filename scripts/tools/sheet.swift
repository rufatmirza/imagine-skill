// Tiles PNGs into one sheet with a caption under each image.
// Usage: swift <fit>/tools/sheet.swift <out.png> <columns> <cellWidth> <img1> [img2 ...]
// Use it for contact sheets of screenshots and for before/after visuals (see visual.sh).
// Optional environment: SHEET_TITLE adds a title band on top; SHEET_CAPTIONS="Before|After|..." replaces
// the file name captions (one per image, separated by |).
import AppKit

let args = CommandLine.arguments
guard args.count >= 5, let columns = Int(args[2]), let cellWidth = Double(args[3]) else {
    print("usage: sheet.swift out.png columns cellWidth images..."); exit(1)
}
let paths = Array(args[4...])
let images = paths.compactMap { NSImage(contentsOfFile: $0) }
guard images.count == paths.count else { print("could not read an image"); exit(1) }

let ratio = images.map { $0.size.height / $0.size.width }.max() ?? 2.17
let cellHeight = cellWidth * ratio
let env = ProcessInfo.processInfo.environment
let title = env["SHEET_TITLE"] ?? ""
let captions = env["SHEET_CAPTIONS"].map { $0.components(separatedBy: "|") } ?? []
let titleBand = title.isEmpty ? 0.0 : 64.0
let caption = 34.0, pad = 16.0
let rows = Int(ceil(Double(images.count) / Double(columns)))
let width = Double(columns) * (cellWidth + pad) + pad
let height = Double(rows) * (cellHeight + caption + pad) + pad + titleBand

let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(width), pixelsHigh: Int(height),
                           bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                           colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
NSColor(white: 0.93, alpha: 1).setFill()
NSRect(x: 0, y: 0, width: width, height: height).fill()

let attrs: [NSAttributedString.Key: Any] = [.font: NSFont.systemFont(ofSize: 18, weight: .medium), .foregroundColor: NSColor.black]
if !title.isEmpty {
    let titleAttrs: [NSAttributedString.Key: Any] = [.font: NSFont.systemFont(ofSize: 28, weight: .bold), .foregroundColor: NSColor.black]
    (title as NSString).draw(in: NSRect(x: pad, y: height - titleBand + 10, width: width - 2 * pad, height: titleBand - 14), withAttributes: titleAttrs)
}
for (i, image) in images.enumerated() {
    let col = i % columns, row = i / columns
    let x = pad + Double(col) * (cellWidth + pad)
    let top = height - titleBand - pad - Double(row) * (cellHeight + caption + pad)
    let h = cellWidth * image.size.height / image.size.width
    image.draw(in: NSRect(x: x, y: top - h, width: cellWidth, height: h))
    let name = i < captions.count ? captions[i] : ((paths[i] as NSString).lastPathComponent as NSString).deletingPathExtension
    (name as NSString).draw(in: NSRect(x: x, y: top - cellHeight - caption + 4, width: cellWidth, height: caption - 6), withAttributes: attrs)
}
NSGraphicsContext.restoreGraphicsState()
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[1]))
print("wrote \(args[1]) (\(Int(width))x\(Int(height)))")
