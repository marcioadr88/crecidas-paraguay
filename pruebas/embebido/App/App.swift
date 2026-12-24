// Imita el navegador de adentro de una app, como el de X: la página en un WKWebView, con el posteo tapando la parte de abajo.
// Lo maneja pruebas/embebido.py. MODO dice cómo le avisa la app a la página qué parte queda tapada.
import UIKit
import WebKit

@main class Delegado: UIResponder, UIApplicationDelegate {}

class Escena: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?
    func scene(_ s: UIScene, willConnectTo: UISceneSession, options: UIScene.ConnectionOptions) {
        window = UIWindow(windowScene: s as! UIWindowScene)
        window!.rootViewController = Pantalla()
        window!.makeKeyAndVisible()
    }
}

class Pantalla: UIViewController, WKUIDelegate {
    let pedido = ProcessInfo.processInfo.environment
    let hora: CGFloat = 59, abajo: CGFloat = 232   // iPhone 16, medido en las capturas de X del 22-12-2026
    var web: WKWebView!

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .black
        guard let direccion = pedido["DIRECCION"].flatMap(URL.init) else { return }
        let c = WKWebViewConfiguration()
        c.websiteDataStore = .nonPersistent()   // cada vez es la primera visita, con el aviso inicial
        c.userContentController.addUserScript(WKUserScript(source: """
          window.__toques = [];
          for (const t of ['touchstart', 'click']) addEventListener(t, e => __toques.push([t, Math.round((e.touches ? e.touches[0] : e).clientY)]), true);
        """, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        let b = view.bounds
        web = WKWebView(frame: CGRect(x: 0, y: hora, width: b.width, height: b.height - hora), configuration: c)
        web.uiDelegate = self
        if let ua = pedido["UA"], !ua.isEmpty { web.customUserAgent = ua }
        view.addSubview(web)
        switch pedido["MODO"] {
        case "tapado":   // como X: la página sigue por debajo del posteo
            web.obscuredContentInsets = UIEdgeInsets(top: 0, left: 0, bottom: abajo, right: 0)
        case "tapado-arriba":   // y también por debajo de la hora
            web.frame = b
            web.scrollView.contentInsetAdjustmentBehavior = .never
            web.obscuredContentInsets = UIEdgeInsets(top: hora, left: 0, bottom: abajo, right: 0)
        case "cambia":   // el posteo se achica con la página ya abierta
            web.obscuredContentInsets = UIEdgeInsets(top: 0, left: 0, bottom: abajo, right: 0)
            DispatchQueue.main.asyncAfter(deadline: .now() + 3) { self.web.obscuredContentInsets.bottom = self.abajo - 56 }
        default:   // "recortado": la ventana de la página termina donde empieza el posteo
            web.frame.size.height -= abajo
        }
        let posteo = UIView(frame: CGRect(x: 0, y: b.height - 192, width: b.width, height: 192))
        posteo.backgroundColor = .black
        view.addSubview(posteo)
        web.load(URLRequest(url: direccion, cachePolicy: .reloadIgnoringLocalCacheData))
        Timer.scheduledTimer(withTimeInterval: 0.3, repeats: true) { [weak self] _ in self?.anotar() }
    }

    // Un enlace que abre otra ventana se carga en la misma, como en X.
    func webView(_ w: WKWebView, createWebViewWith c: WKWebViewConfiguration, for a: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        w.load(a.request)
        return nil
    }

    // Deja en un archivo qué cree la página y dónde está corrida de verdad.
    func anotar() {
        web.evaluateJavaScript("""
          (() => {
            const centro = q => { const e = document.querySelector(q); if (!e || !e.getClientRects().length) return null; const b = e.getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2]; };
            return JSON.stringify({ direccion: location.href, scrollY, innerHeight, sobra: getComputedStyle(document.documentElement).getPropertyValue('--sobra').trim(), dialogo: document.querySelector('dialog[open]')?.id ?? null,
              boton: centro('dialog[open] .boton'), ciudad: centro('#ciudad-mapa'), tablero: Math.round(document.querySelector('.tablero').getBoundingClientRect().bottom), toques: window.__toques.slice(-2) });
          })()
        """) { r, _ in
            guard var texto = r as? String else { return }
            let corrida = self.web.scrollView.contentOffset.y + (self.pedido["MODO"] == "tapado-arriba" ? self.hora : 0)
            texto = texto.dropLast() + ",\"corrida\":\(corrida)}"
            try? texto.write(to: URL(fileURLWithPath: self.pedido["SALIDA"]! + "/estado.json"), atomically: true, encoding: .utf8)
        }
    }
}
