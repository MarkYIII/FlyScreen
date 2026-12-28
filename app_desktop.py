from http.server import HTTPServer
import threading
import webview
from server import KioskHandler

class ApiDesktop:
    def alternar_tela_cheia(self):
        janela.toggle_fullscreen()

def iniciar_servidor():
    servidor = HTTPServer(('127.0.0.1', 8080), KioskHandler)
    servidor.serve_forever()

def configurar_pagina(window):
    # 1. Atalho F11 para alternar tela cheia
    js_f11 = """
    window.addEventListener('keydown', function(e) {
        if (e.key === 'F11') {
            e.preventDefault();
            window.pywebview.api.alternar_tela_cheia();
        }
    });
    """
    window.evaluate_js(js_f11)

    # 2. Injeta <style> no <head> quando abrir o Deskreen para forçar vídeo em 100% da tela
    url_atual = window.get_current_url() or ''
    if '127.0.0.1:8080' not in url_atual:
        js_css = """
        const estilo = document.createElement('style');
        estilo.innerHTML = `
            html, body {
                margin: 0 !important;
                padding: 0 !important;
                overflow: hidden !important;
                background-color: #000000 !important;
            }
            video {
                position: fixed !important;
                inset: 0 !important;
                width: 100vw !important;
                height: 100vh !important;
                max-width: none !important;
                max-height: none !important;
                object-fit: fill !important;
                z-index: 99999 !important;
            }
        `;
        document.head.appendChild(estilo);
        """
        window.evaluate_js(js_css)

if __name__ == '__main__':
    thread_servidor = threading.Thread(target=iniciar_servidor, daemon=True)
    thread_servidor.start()

    api = ApiDesktop()
    janela = webview.create_window(
        'FlyScreen - By @daniell.uaii',
        'http://127.0.0.1:8080',
        width=960,
        height=600,
        background_color='#090d16',
        js_api=api
    )

    janela.events.loaded += lambda: configurar_pagina(janela)
    webview.start()
