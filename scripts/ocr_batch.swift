#!/usr/bin/env swift

// Batch OCR using macOS Vision framework.
// Output: basename<TAB>detected_text (first 500 chars, cleaned)
// Usage: swift ocr_batch.swift /path/to/directory

import Vision
import Foundation
import AppKit

guard CommandLine.arguments.count > 1 else {
    fputs("Usage: swift ocr_batch.swift <directory>\n", stderr)
    exit(1)
}

let dirPath = CommandLine.arguments[1]
let dirURL = URL(fileURLWithPath: dirPath)
let fm = FileManager.default
let extensions = ["png", "jpeg", "jpg", "heic"]

guard let files = try? fm.contentsOfDirectory(at: dirURL, includingPropertiesForKeys: nil)
    .filter({ extensions.contains($0.pathExtension.lowercased()) })
    .sorted(by: { $0.lastPathComponent < $1.lastPathComponent }) else {
    fputs("ERROR: Could not list directory: \(dirPath)\n", stderr)
    exit(1)
}

fputs("Processing \(files.count) images...\n", stderr)

for fileURL in files {
    let basename = fileURL.deletingPathExtension().lastPathComponent

    guard let image = NSImage(contentsOf: fileURL),
          let cgImage = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("\(basename)\tERROR_LOADING")
        continue
    }

    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .fast
    request.usesLanguageCorrection = false

    let handler = VNImageRequestHandler(cgImage: cgImage)
    do {
        try handler.perform([request])
    } catch {
        print("\(basename)\tOCR_ERROR")
        continue
    }

    guard let observations = request.results, !observations.isEmpty else {
        print("\(basename)\tNO_TEXT")
        continue
    }

    let allText = observations
        .compactMap { $0.topCandidates(1).first?.string }
        .joined(separator: " ")

    let truncated = String(allText.prefix(500))
    let clean = truncated
        .replacingOccurrences(of: "\t", with: " ")
        .replacingOccurrences(of: "\n", with: " ")
        .replacingOccurrences(of: "\r", with: " ")
    print("\(basename)\t\(clean)")
}
