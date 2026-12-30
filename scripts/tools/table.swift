// Renders a small markdown spec (title, notes, tables) to a PNG, for non-UI proposal visuals.
// Usage: swift <fit>/tools/table.swift <spec.md> <out.png> [width]
//
// Spec format (a subset of markdown):
//   # Title                      one per file, top
//   > note                       grey line under the title (any number)
//   ## Section                   heading above a table (optional)
//   | A | B | C |                table header, then a |---| line, then rows
//   - bullet                     a line of text under a table
// Columns whose header starts with "Today" or "Before" get a red tint, "After", "New" or "Proposed" a green tint.
// **bold** inside a cell is drawn bold.
import SwiftUI
import AppKit

struct Block { enum Kind { case title, note, section, table, bullet }; var kind: Kind; var text: String = ""; var rows: [[String]] = [] }

func parse(_ source: String) -> [Block] {
    var blocks: [Block] = []
    for raw in source.components(separatedBy: .newlines) {
        let line = raw.trimmingCharacters(in: .whitespaces)
        if line.isEmpty { continue }
        if line.hasPrefix("# ") { blocks.append(Block(kind: .title, text: String(line.dropFirst(2)))) }
        else if line.hasPrefix("## ") { blocks.append(Block(kind: .section, text: String(line.dropFirst(3)))) }
        else if line.hasPrefix("> ") { blocks.append(Block(kind: .note, text: String(line.dropFirst(2)))) }
        else if line.hasPrefix("- ") { blocks.append(Block(kind: .bullet, text: String(line.dropFirst(2)))) }
        else if line.hasPrefix("|") {
            let cells = line.split(separator: "|", omittingEmptySubsequences: false).dropFirst().dropLast()
                .map { $0.trimmingCharacters(in: .whitespaces) }
            if cells.allSatisfy({ $0.allSatisfy { "-: ".contains($0) } }) { continue }
            if blocks.last?.kind == .table { blocks[blocks.count - 1].rows.append(cells) }
            else { blocks.append(Block(kind: .table, rows: [cells])) }
        }
    }
    return blocks
}

func styled(_ text: String) -> Text {
    (try? AttributedString(markdown: text)).map(Text.init) ?? Text(text)
}

func columnTint(for header: String) -> Color {
    let h = header.lowercased()
    if h.hasPrefix("today") || h.hasPrefix("before") { return Color(red: 0.99, green: 0.93, blue: 0.92) }
    if h.hasPrefix("after") || h.hasPrefix("new") || h.hasPrefix("proposed") || h.hasPrefix("v2") { return Color(red: 0.91, green: 0.97, blue: 0.91) }
    return .clear
}

struct TableView: View {
    let rows: [[String]]
    let width: CGFloat
    var body: some View {
        let header = rows[0]
        let count = header.count
        // First column 24% of the width, the rest share what is left.
        let first = count > 1 ? width * 0.24 : width
        let other = count > 1 ? (width - first) / CGFloat(count - 1) : 0
        VStack(spacing: 0) {
            ForEach(Array(rows.enumerated()), id: \.offset) { r, row in
                HStack(alignment: .top, spacing: 0) {
                    ForEach(0..<count, id: \.self) { c in
                        styled(c < row.count ? row[c] : "")
                            .font(.system(size: r == 0 ? 20 : 19, weight: r == 0 ? .bold : (c == 0 ? .semibold : .regular)))
                            .foregroundStyle(Color(white: 0.1))
                            .fixedSize(horizontal: false, vertical: true)
                            .padding(.horizontal, 14).padding(.vertical, 11)
                            .frame(width: c == 0 ? first : other, alignment: .topLeading)
                            .frame(maxHeight: .infinity, alignment: .topLeading)
                            .background(r == 0 ? Color(white: 0.88) : columnTint(for: header[c]))
                    }
                }
                .fixedSize(horizontal: false, vertical: true)
                if r < rows.count - 1 { Rectangle().fill(Color(white: 0.82)).frame(height: 1) }
            }
        }
        .background(Color.white)
        .clipShape(.rect(cornerRadius: 12))
        .overlay(RoundedRectangle(cornerRadius: 12).stroke(Color(white: 0.8)))
    }
}

struct Page: View {
    let blocks: [Block]
    let width: CGFloat
    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            ForEach(Array(blocks.enumerated()), id: \.offset) { _, block in
                switch block.kind {
                case .title: styled(block.text).font(.system(size: 34, weight: .bold)).padding(.bottom, 2)
                case .note: styled(block.text).font(.system(size: 19)).foregroundStyle(Color(white: 0.35)).fixedSize(horizontal: false, vertical: true)
                case .section: styled(block.text).font(.system(size: 24, weight: .bold)).padding(.top, 12)
                case .bullet: HStack(alignment: .firstTextBaseline, spacing: 8) { Text("•"); styled(block.text).fixedSize(horizontal: false, vertical: true) }.font(.system(size: 19))
                case .table: TableView(rows: block.rows, width: width - 72)
                }
            }
        }
        .foregroundStyle(Color(white: 0.1))
        .padding(36)
        .frame(width: width, alignment: .leading)
        .fixedSize(horizontal: false, vertical: true)
        .background(Color(white: 0.96))
    }
}

let args = CommandLine.arguments
guard args.count >= 3, let source = try? String(contentsOfFile: args[1], encoding: .utf8) else {
    print("usage: table.swift spec.md out.png [width]"); exit(1)
}
let width = args.count > 3 ? CGFloat(Double(args[3]) ?? 1500) : 1500
MainActor.assumeIsolated {
    let renderer = ImageRenderer(content: Page(blocks: parse(source), width: width))
    renderer.scale = 1
    guard let image = renderer.nsImage, let tiff = image.tiffRepresentation,
          let rep = NSBitmapImageRep(data: tiff), let png = rep.representation(using: .png, properties: [:]) else {
        print("render failed"); exit(1)
    }
    try! png.write(to: URL(fileURLWithPath: args[2]))
    print("wrote \(args[2]) (\(Int(image.size.width))x\(Int(image.size.height)))")
}
