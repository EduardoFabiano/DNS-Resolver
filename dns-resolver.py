import socket
import re
from urllib.parse import urlparse

def eh_ip_v4(entrada):
    padrao_ipv4 = r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$"
    if re.match(padrao_ipv4, entrada):
        return all(0 <= int(octeto) <= 255 for octeto in entrada.split('.'))
    return False

def eh_ip_v6(entrada):
    padrao_ipv6 = r"^(?:[0-9a-fA-F]{1,4}:){1,7}[0-9a-fA-F]{1,4}$"
    if "::" in entrada:
        return True
    return bool(re.match(padrao_ipv6, entrada))

def limpar_entrada(entrada):
    if "://" in entrada:
        entrada = urlparse(entrada).netloc
    elif "/" in entrada:
        entrada = entrada.split('/')[0]
        
    if ":" in entrada and not eh_ip_v6(entrada):
        entrada = entrada.split(':')[0]
    elif "]" in entrada:
        entrada = entrada.replace('[', '').split(']')[0]
        
    return entrada

def resolver_dns(alvo):
    alvo_limpo = limpar_entrada(alvo)
    print(f"\nAlvo: {alvo_limpo}")
    
    if eh_ip_v4(alvo_limpo) or eh_ip_v6(alvo_limpo):
        print(f"Buscando nome de domínio para o IP: {alvo_limpo}")
        try:
            nome_oficial, aliases, _ = socket.gethostbyaddr(alvo_limpo)
            print(f"Domínio Principal: {nome_oficial}")
            if aliases:
                print(f"Apelidos: {', '.join(aliases)}")
        except socket.herror:
            print("Erro: Nenhum nome de domínio associado a este IP.")
        except Exception as e:
            print(f"Ocorreu um erro na busca reversa: {e}")

    else:
        print(f"Resolvendo o domínio: {alvo_limpo}")
        try:
            resultados = socket.getaddrinfo(alvo_limpo, None)
            ips_v4 = set()
            ips_v6 = set()
            
            for item in resultados:
                endereco_ip = item[4][0]
                if eh_ip_v4(endereco_ip):
                    ips_v4.add(endereco_ip)
                elif eh_ip_v6(endereco_ip):
                    ips_v6.add(endereco_ip)
            
            if ips_v4:
                print("Endereços IPv4:")
                for ip in sorted(ips_v4):
                    print(f"   -> {ip}")
            
            if ips_v6:
                if ips_v4:
                    print()
                print("Endereços IPv6:")
                for ip in sorted(ips_v6):
                    print(f"   -> {ip}")
                    
            if not ips_v4 and not ips_v6:
                print("Aviso: Nenhum endereço IP retornado.")
                
        except socket.gaierror:
            print("Erro: Não foi possível resolver este domínio.")
        except Exception as e:
            print(f"Ocorreu um erro na busca direta: {e}")
    print()

def exibir_menu():
    print("SISTEMA DE RESOLUÇÃO DE NOMES E DOMÍNIOS")
    print("1. Resolver Domínio ou Endereço de IP / URL")
    print("2. Sair do Programa")

if __name__ == "__main__":
    while True:
        exibir_menu()
        try:
            opcao = input("Escolha uma opção: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nPrograma encerrado.")
            break
            
        if opcao == "1":
            entrada_usuario = input("Digite o alvo para consulta: ").strip()
            if not entrada_usuario:
                print("\nEntrada inválida.\n")
                continue
            resolver_dns(entrada_usuario)
            
        elif opcao == "2":
            print("\nPrograma encerrado.")
            break
            
        else:
            print("\nOpção inválida. Escolha 1 ou 2.\n")
