from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import os
import re
import subprocess
import sys

if getattr(sys, 'frozen', False):
    os.chdir(sys._MEIPASS)

ROTACOES = ['normal', 'left', 'inverted', 'right']
NOMES_ROTACAO = {
    'normal': 'Paisagem (Normal)',
    'left': 'Retrato (90° Esquerda)',
    'inverted': 'Paisagem Invertida (180°)',
    'right': 'Retrato (90° Direita)'
}
indice_rotacao = 0

def obter_caminho_config():
    # Procura uma pasta gravável (pendrive ou disco local) para salvar as configurações
    caminhos_possiveis = ['/run/live/medium', '/lib/live/mount/medium']
    
    # Adiciona qualquer pendrive ou partição montada em /media ou /mnt
    for base in ['/media', '/mnt']:
        if os.path.isdir(base):
            for item in os.listdir(base):
                caminhos_possiveis.append(os.path.join(base, item))

    for pasta in caminhos_possiveis:
        if os.path.isdir(pasta) and os.access(pasta, os.W_OK):
            return os.path.join(pasta, 'flyscreen_config.json')

    # Fallback: salva na pasta local do script (útil no Windows ou disco instalado)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flyscreen_config.json')

def ler_config():
    caminho = obter_caminho_config()
    if os.path.exists(caminho):
        try:
            with open(caminho, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def salvar_config(novos_dados):
    caminho = obter_caminho_config()
    dados = ler_config()
    dados.update(novos_dados)
    try:
        with open(caminho, 'w', encoding='utf-8') as f:
            json.dump(dados, f, indent=2)
    except Exception:
        pass

class KioskHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/wifi/status':
            self.responder_json(self.checar_status())
        elif self.path == '/api/wifi/scan':
            self.responder_json(self.escanear_redes())
        elif self.path == '/api/config':
            self.responder_json(ler_config())
        else:
            super().do_GET()

    def do_POST(self):
        tamanho = int(self.headers.get('Content-Length', 0))
        corpo = self.rfile.read(tamanho) if tamanho > 0 else b'{}'
        dados = json.loads(corpo)

        if self.path == '/api/wifi/connect':
            ssid = dados.get('ssid', '')
            senha = dados.get('password', '')
            resultado = self.conectar_wifi(ssid, senha)
            self.responder_json(resultado)

        elif self.path == '/api/config/ip':
            salvar_config({'deskreen_url': dados.get('url', '')})
            self.responder_json({'sucesso': True})

        elif self.path == '/api/screen/rotate':
            resultado = self.girar_tela()
            self.responder_json(resultado)

    def responder_json(self, dados):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(dados).encode('utf-8'))

    def girar_tela(self):
        global indice_rotacao
        indice_rotacao = (indice_rotacao + 1) % len(ROTACOES)
        nova_orientacao = ROTACOES[indice_rotacao]

        try:
            env = os.environ.copy()
            env['DISPLAY'] = ':0'
            subprocess.check_output(['xrandr', '-o', nova_orientacao], env=env, stderr=subprocess.STDOUT)
            return {
                'sucesso': True,
                'orientacao': nova_orientacao,
                'mensagem': f'Tela girada para: {NOMES_ROTACAO[nova_orientacao]}'
            }
        except Exception:
            return {
                'sucesso': False,
                'orientacao': nova_orientacao,
                'mensagem': 'No Windows, gire o monitor nas Configurações de Exibição do sistema.'
            }

    def checar_status(self):
        try:
            saida = subprocess.check_output(
                ['nmcli', '-t', '-f', 'STATE', 'general'], text=True
            ).strip()
            return {'conectado': (saida == 'connected'), 'estado': saida}
        except Exception:
            pass

        try:
            saida = subprocess.check_output(
                ['netsh', 'wlan', 'show', 'interfaces'],
                text=True, encoding='cp850', errors='ignore'
            ).lower()
            conectado = ('conectado' in saida or 'connected' in saida) and (
                'desconectado' not in saida and 'disconnected' not in saida
            )
            return {'conectado': conectado, 'estado': 'windows'}
        except Exception:
            return {'conectado': False, 'estado': 'offline'}

    def escanear_redes(self):
        try:
            saida = subprocess.check_output(
                ['nmcli', '-t', '-f', 'SSID,SIGNAL', 'dev', 'wifi', 'list', '--rescan', 'yes'],
                text=True
            )
            redes = []
            vistos = set()
            for linha in saida.splitlines():
                if ':' in linha:
                    ssid, sinal = linha.rsplit(':', 1)
                    if ssid and ssid not in vistos:
                        vistos.add(ssid)
                        redes.append({'ssid': ssid, 'sinal': int(sinal)})
            redes.sort(key=lambda x: x['sinal'], reverse=True)
            return {'redes': redes}
        except Exception:
            pass

        try:
            saida = subprocess.check_output(
                ['netsh', 'wlan', 'show', 'networks', 'mode=bssid'],
                text=True, encoding='cp850', errors='ignore'
            )
            redes = []
            ssid_atual = None

            for linha in saida.splitlines():
                linha = linha.strip()
                match_ssid = re.match(r'^SSID\s+\d+\s*:\s*(.+)$', linha)
                if match_ssid:
                    ssid_atual = match_ssid.group(1).strip()

                match_sinal = re.match(r'^(?:Sinal|Signal)\s*:\s*(\d+)%', linha)
                if match_sinal and ssid_atual:
                    sinal = int(match_sinal.group(1))
                    existente = next((r for r in redes if r['ssid'] == ssid_atual), None)
                    if existente:
                        if sinal > existente['sinal']:
                            existente['sinal'] = sinal
                    else:
                        redes.append({'ssid': ssid_atual, 'sinal': sinal})
                    ssid_atual = None

            redes.sort(key=lambda x: x['sinal'], reverse=True)
            return {'redes': redes}
        except Exception:
            return {'redes': []}

    def conectar_wifi(self, ssid, senha):
        try:
            comando = ['nmcli', 'dev', 'wifi', 'connect', ssid]
            if senha:
                comando.extend(['password', senha])
            subprocess.check_output(comando, stderr=subprocess.STDOUT, text=True)
            # Salva o Wi-Fi no arquivo de configuração para reconectar no próximo boot
            salvar_config({'wifi_ssid': ssid, 'wifi_password': senha})
            return {'sucesso': True, 'mensagem': f'Conectado a {ssid}!'}
        except subprocess.CalledProcessError:
            return {'sucesso': False, 'mensagem': 'Senha incorreta ou falha na conexão.'}
        except Exception:
            pass

        try:
            subprocess.check_output(
                ['netsh', 'wlan', 'connect', f'name={ssid}'],
                stderr=subprocess.STDOUT, text=True, encoding='cp850', errors='ignore'
            )
            return {'sucesso': True, 'mensagem': f'Conectado a {ssid}!'}
        except Exception:
            return {
                'sucesso': False,
                'mensagem': 'No Windows, conecte primeiro pelo menu do sistema se for uma rede nova.'
            }

def reconectar_wifi_salvo():
    # Ao iniciar o sistema, tenta conectar no último Wi-Fi salvo no arquivo JSON
    config = ler_config()
    ssid = config.get('wifi_ssid')
    senha = config.get('wifi_password')
    if ssid:
        try:
            comando = ['nmcli', 'dev', 'wifi', 'connect', ssid]
            if senha:
                comando.extend(['password', senha])
            subprocess.run(comando, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass

if __name__ == '__main__':
    # Se rodar com o argumento --autoconnect no boot, apenas reconecta o Wi-Fi e sai
    if '--autoconnect' in sys.argv:
        reconectar_wifi_salvo()
        sys.exit(0)

    servidor = HTTPServer(('127.0.0.1', 8080), KioskHandler)
    print('FlyScreen server rodando em http://127.0.0.1:8080')
    servidor.serve_forever()
