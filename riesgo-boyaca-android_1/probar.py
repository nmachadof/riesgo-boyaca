#!/usr/bin/env python3
"""
Servidor de prueba del visor de riesgo de Boyacá.

Sirve la carpeta www/ por HTTP y además hace de puente hacia los geoservicios,
que es lo que el navegador bloquea cuando abres el archivo con doble clic.
Con esto puedes probar todo en el computador antes de compilar el APK.

    python3 probar.py

Luego abre http://localhost:8080 en Chrome o Firefox.
No necesita instalar nada: solo Python 3.

Cada consulta queda registrada en esta ventana, así que si algo falla ves el
motivo exacto en vez de un mensaje genérico.
"""

import http.server
import socketserver
import urllib.request
import urllib.error
import urllib.parse
import os
import sys
import webbrowser
import threading

PUERTO = 8080
CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'www')

PERMITIDOS = {
    'srvags.sgc.gov.co',
    'visualizador.ideam.gov.co',
    'sigserv02.anla.gov.co',
    'geoservicios.upra.gov.co',
    'mapas.parquesnacionales.gov.co',
    'gibs.earthdata.nasa.gov',
}

VERDE, ROJO, GRIS, FIN = '\033[32m', '\033[31m', '\033[90m', '\033[0m'


class Servidor(http.server.SimpleHTTPRequestHandler):

    def __init__(self, *a, **k):
        super().__init__(*a, directory=CARPETA, **k)

    def log_message(self, formato, *args):
        pass  # se registra a mano, más legible

    def do_GET(self):
        if self.path.startswith('/puente'):
            return self.puente()
        return super().do_GET()

    def puente(self):
        consulta = urllib.parse.urlparse(self.path).query
        destino = urllib.parse.parse_qs(consulta).get('url', [None])[0]

        if not destino:
            return self.responder(400, b'Falta el parametro url')

        objetivo = urllib.parse.urlparse(destino)
        if objetivo.hostname not in PERMITIDOS:
            print(f'{ROJO}bloqueado{FIN}  {objetivo.hostname} no esta en la lista')
            return self.responder(403, b'Dominio no autorizado')

        etiqueta = urllib.parse.parse_qs(objetivo.query).get('info_format', ['?'])[0]

        try:
            peticion = urllib.request.Request(
                destino, headers={'User-Agent': 'visor-riesgo-boyaca'})
            with urllib.request.urlopen(peticion, timeout=25) as r:
                cuerpo = r.read()
                tipo = r.headers.get('Content-Type', 'text/plain; charset=utf-8')

            marca = VERDE if cuerpo.strip() else GRIS
            estado = 'ok' if cuerpo.strip() else 'vacio'
            print(f'{marca}{estado:>9}{FIN}  {objetivo.hostname}  '
                  f'{GRIS}{etiqueta}  {len(cuerpo)} bytes{FIN}')
            return self.responder(200, cuerpo, tipo)

        except urllib.error.HTTPError as e:
            print(f'{ROJO}HTTP {e.code}{FIN}  {objetivo.hostname}  {GRIS}{etiqueta}{FIN}')
            return self.responder(e.code, b'El servicio respondio ' + str(e.code).encode())
        except Exception as e:
            print(f'{ROJO}   falla{FIN}  {objetivo.hostname}  {GRIS}{etiqueta}  {e}{FIN}')
            return self.responder(502, str(e).encode())

    def responder(self, codigo, cuerpo, tipo='text/plain; charset=utf-8'):
        self.send_response(codigo)
        self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(cuerpo)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(cuerpo)

    def end_headers(self):
        if not self.path.startswith('/puente'):
            self.send_header('Cache-Control', 'no-store')
        super().end_headers()


def main():
    if not os.path.isdir(CARPETA):
        print(f'{ROJO}No encuentro la carpeta www/{FIN}')
        print('Pon este archivo junto a ella, al mismo nivel.')
        sys.exit(1)

    socketserver.TCPServer.allow_reuse_address = True
    try:
        servidor = socketserver.TCPServer(('', PUERTO), Servidor)
    except OSError:
        print(f'{ROJO}El puerto {PUERTO} esta ocupado.{FIN}')
        print('Cierra el otro programa o cambia PUERTO arriba en este archivo.')
        sys.exit(1)

    url = f'http://localhost:{PUERTO}'
    print(f'\n  Visor de riesgo de Boyaca — modo prueba')
    print(f'  {url}\n')
    print(f'{GRIS}  El puente esta activo: el visor lo usa solo.')
    print(f'  Cada consulta a un geoservicio aparece abajo.')
    print(f'  Ctrl+C para detener.{FIN}\n')

    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print('\n  Detenido.\n')


if __name__ == '__main__':
    main()
