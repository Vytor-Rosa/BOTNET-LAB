import socket
import threading
from datetime import datetime
from router_login import usernames, passwords


SERVER_HOST = "127.0.0.1"
SERVER_PORT = 4444

def gerar_combinacoes():
    for username in usernames:
        for password in passwords:
            yield username, password

def registrar_evento(mensagem):
    """Registra eventos recebidos pelo agente"""
    horario = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open("agent.log", "a", encoding="utf-8") as arquivo:
        arquivo.write(f"[{horario}] {mensagem}\n")


def conectar_servidor():
    """Estabelece conexão com o servidor"""

    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        cliente.connect((SERVER_HOST, SERVER_PORT))
        print("[AGENT] Conectado ao servidor.")

        registrar_evento("Conexão estabelecida com o servidor.")

        return cliente

    except ConnectionRefusedError:
        print("[AGENT] Servidor não está disponível.")
        return None

    except OSError as erro:
        print(f"[AGENT] Erro de conexão: {erro}")
        return None


def receber_comandos(cliente):
    """Recebe mensagens do servidor"""

    try:
        while True:
            dados = cliente.recv(4096)

            if not dados:
                print("[AGENT] Servidor encerrou a conexão.")
                break

            mensagem = dados.decode("utf-8")

            print(f"[C2] Mensagem recebida: {mensagem}")

            registrar_evento(f"Mensagem recebida: {mensagem}")

    except OSError as erro:
        print(f"[AGENT] Erro de comunicação: {erro}")

    finally:
        cliente.close()


def main():
    cliente = conectar_servidor()

    if cliente is None:
        return

    receber_comandos(cliente)


if __name__ == "__main__":
    for usuario, senha in gerar_combinacoes():
        print(f"Usuário: {usuario} | Senha: {senha}")
    main()
