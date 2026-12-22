// Reconoce texto con el framework Vision de macOS (sin descargas). Uso: swift tools/calidad/textos_vision.swift a.png b.png ...
// Imprime un JSON: [{"ruta": "a.png", "bloques": [{"texto": "...", "conf": 0..1, "caja": [x, y, ancho, alto]}]}] con cajas normalizadas 0..1, origen arriba a la izquierda.
// El texto puede salir mal con fuentes estilizadas; las cajas son lo fiable.
import Foundation
import Vision
import ImageIO
var salida: [[String: Any]] = []
for ruta in CommandLine.arguments.dropFirst() {
    var bloques: [[String: Any]] = []
    if let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: ruta) as CFURL, nil), let img = CGImageSourceCreateImageAtIndex(src, 0, nil) {
        let req = VNRecognizeTextRequest()
        req.recognitionLevel = .accurate
        req.usesLanguageCorrection = false
        try? VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
        for o in (req.results ?? []) {
            guard let c = o.topCandidates(1).first else { continue }
            let b = o.boundingBox
            bloques.append(["texto": c.string, "conf": Double(c.confidence), "caja": [Double(b.minX), Double(1 - b.maxY), Double(b.width), Double(b.height)]])
        }
    }
    salida.append(["ruta": ruta, "bloques": bloques])
}
print(String(data: try JSONSerialization.data(withJSONObject: salida), encoding: .utf8) ?? "[]")
