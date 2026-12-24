// Toca la pantalla como un dedo. Los pasos vienen en GUION, separados por "|" (los arma pruebas/embebido.py):
// abre <modo> <dirección> [navegador] · espera <segundos> · toca <boton o ciudad, los de estado.json> · foto <nombre> · estado <nombre>
import XCTest

final class Pruebas: XCTestCase {
    func testGuion() throws {
        let pedido = ProcessInfo.processInfo.environment, salida = pedido["SALIDA"]!
        let app = XCUIApplication()
        app.launchEnvironment["SALIDA"] = salida
        app.launch()
        let origen = app.coordinate(withNormalizedOffset: .zero)
        for paso in pedido["GUION"]!.split(separator: "|") {
            let p = paso.split(separator: " ", maxSplits: 3).map(String.init)
            switch p[0] {
            case "abre":
                app.terminate()
                try? FileManager.default.removeItem(atPath: salida + "/estado.json")
                app.launchEnvironment["MODO"] = p[1]
                app.launchEnvironment["DIRECCION"] = p[2]
                app.launchEnvironment["UA"] = p.count > 3 ? p[3] : ""
                app.launch()
            case "espera": Thread.sleep(forTimeInterval: Double(p[1])!)
            case "toca":
                let datos = try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: salida + "/estado.json"))) as! [String: Any]
                // 59: la página empieza a verse debajo de la hora. Sin ese botón a la vista no toca nada, y embebido.py lo nota.
                if let c = datos[p[1]] as? [Double] { origen.withOffset(CGVector(dx: c[0], dy: c[1] + 59)).tap() }
            case "foto": try XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: salida + "/" + p[1] + ".png"))
            case "estado":
                let copia = salida + "/" + p[1] + ".json"
                try? FileManager.default.removeItem(atPath: copia)
                try FileManager.default.copyItem(atPath: salida + "/estado.json", toPath: copia)
            default: XCTFail("paso desconocido: \(p[0])")
            }
        }
    }
}
