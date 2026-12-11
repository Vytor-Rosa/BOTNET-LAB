# ouve e registra os dispositivos que estão enviando ping

from scapy.all import sniff, ICMP, IP

def detectar_ping(pacote):
    # Verifica se o pacote é ICMP e do tipo 8 (Echo Request / Ping recebido)
    if pacote.haslayer(ICMP) and pacote[ICMP].type == 8:
        ip_origem = pacote[IP].src
        ip_destino = pacote[IP].dst
        print(f"[PING RECEBIDO] De: {ip_origem} -> Para: {ip_destino}")

print("Monitorando pings recebidos... (Pressione Ctrl+C para parar)")

# Inicia a captura filtrando apenas pacotes ICMP
sniff(filter="icmp", prn=detectar_ping, store=False)