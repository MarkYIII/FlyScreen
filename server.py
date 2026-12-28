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

class KioskHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/wifi/status':
            self.responder_json(self.checar_status())
        elif self.path == '/api/wifi/scan':
            self.responder_json(self.escanear_redes())
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == '/api/wifi/connect':
            tamanho = int(self.headers['Content-Length'])
            corpo = self.rfile.read(tamanho)
            dados = json.loads(corpo)

            ssid = dados.get('ssid', '')
            senha = dados.get('password', '')
            resultado = self.conectar_wifi(ssid, senha)
            self.responder_json(resultado)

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

if __name__ == '__main__':
    servidor = HTTPServer(('127.0.0.1', 8080), KioskHandler)
    print('FlyScreen server rodando em http://127.0.0.1:8080')
    servidor.serve_forever()
