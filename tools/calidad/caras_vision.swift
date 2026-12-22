// Detecta caras con el framework Vision de macOS (sin descargas). Uso: swift tools/calidad/caras_vision.swift a.png b.png ...
// Imprime un JSON: [{"ruta": "a.png", "caras": [[x, y, ancho, alto], ...]}] con cajas normalizadas 0..1 y origen arriba a la izquierda.
import Foundation
import Vision
import ImageIO

var salida: [[String: Any]] = []
for ruta in CommandLine.arguments.dropFirst() {
    var caras: [[Double]] = []
    if let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: ruta) as CFURL, nil), let img = CGImageSourceCreateImageAtIndex(src, 0, nil) {
        let req = VNDetectFaceRectanglesRequest()
        try? VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
        for o in (req.results ?? []) {
            let b = o.boundingBox
            caras.append([Double(b.minX), Double(1 - b.maxY), Double(b.width), Double(b.height)])
        }
    }
    salida.append(["ruta": ruta, "caras": caras])
}
let datos = try JSONSerialization.data(withJSONObject: salida)
print(String(data: datos, encoding: .utf8) ?? "[]")
