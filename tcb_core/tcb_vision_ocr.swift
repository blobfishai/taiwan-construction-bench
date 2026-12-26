import Foundation
import Vision
import PDFKit
import AppKit

struct PageResult: Codable {
    let page: Int
    let text: String
}

func recognizeCGImage(_ cgImage: CGImage) throws -> String {
    var lines: [String] = []
    var ocrError: Error?
    let request = VNRecognizeTextRequest { req, err in
        if let err = err {
            ocrError = err
            return
        }
        guard let obs = req.results as? [VNRecognizedTextObservation] else { return }
        for item in obs {
            if let top = item.topCandidates(1).first {
                lines.append(top.string)
            }
        }
    }
    request.recognitionLevel = .accurate
    request.recognitionLanguages = ["zh-Hant", "zh-Hans", "en-US"]
    request.usesLanguageCorrection = false

    let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
    try handler.perform([request])
    if let err = ocrError {
        throw err
    }
    return lines.joined(separator: "\n")
}

func renderPDFPage(_ page: PDFPage, dpi: CGFloat) -> CGImage? {
    let bounds = page.bounds(for: .mediaBox)
    let scale = dpi / 72.0
    let width = max(1, Int(bounds.width * scale))
    let height = max(1, Int(bounds.height * scale))
    let colorSpace = CGColorSpaceCreateDeviceRGB()
    guard let ctx = CGContext(
        data: nil,
        width: width,
        height: height,
        bitsPerComponent: 8,
        bytesPerRow: 0,
        space: colorSpace,
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
    ) else { return nil }

    ctx.setFillColor(NSColor.white.cgColor)
    ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))
    ctx.scaleBy(x: scale, y: scale)
    ctx.translateBy(x: -bounds.origin.x, y: -bounds.origin.y)
    page.draw(with: .mediaBox, to: ctx)
    return ctx.makeImage()
}

let args = CommandLine.arguments
if args.count < 2 {
    fputs("Usage: tcb_vision_ocr <file_path> [dpi=180] [max_pages=24]\n", stderr)
    exit(2)
}

let filePath = args[1]
let dpi = args.count >= 3 ? CGFloat(Double(args[2]) ?? 180.0) : 180.0
let maxPages = args.count >= 4 ? (Int(args[3]) ?? 24) : 24
let url = URL(fileURLWithPath: filePath)
let ext = url.pathExtension.lowercased()

var results: [PageResult] = []
do {
    if ext == "pdf" {
        guard let doc = PDFDocument(url: url) else {
            fputs("Failed to open PDF: \(filePath)\n", stderr)
            exit(3)
        }
        let n = min(doc.pageCount, maxPages)
        for i in 0..<n {
            guard let page = doc.page(at: i), let cg = renderPDFPage(page, dpi: dpi) else {
                continue
            }
            let text = try recognizeCGImage(cg)
            results.append(PageResult(page: i + 1, text: text))
        }
    } else {
        guard let nsImg = NSImage(contentsOf: url) else {
            fputs("Failed to open image: \(filePath)\n", stderr)
            exit(4)
        }
        var rect = CGRect(origin: .zero, size: nsImg.size)
        guard let cg = nsImg.cgImage(forProposedRect: &rect, context: nil, hints: nil) else {
            fputs("Failed to obtain CGImage: \(filePath)\n", stderr)
            exit(5)
        }
        let text = try recognizeCGImage(cg)
        results.append(PageResult(page: 1, text: text))
    }
    let enc = JSONEncoder()
    let data = try enc.encode(results)
    if let out = String(data: data, encoding: .utf8) {
        print(out)
    }
} catch {
    fputs("OCR error: \(error)\n", stderr)
    exit(6)
}
