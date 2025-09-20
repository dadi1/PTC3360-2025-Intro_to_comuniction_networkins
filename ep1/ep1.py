import subprocess
import platform
import re
import time
import numpy as np
import matplotlib.pyplot as plt

def ping_host(hostname):
    """
    Executa um único ping no hostname especificado e retorna o RTT em ms.
    Retorna None se o ping falhar ou não houver resposta.
    """
    # Determina o parâmetro de contagem com base no sistema operacional
    param = '-n' if platform.system().lower() == 'windows' else '-c'

    # Monta o comando a ser executado
    command = ['ping', param, '1', hostname]

    try:
        # Executa o comando, captura a saída e a decodifica como texto
        result = subprocess.run(command, capture_output=True, text=True, timeout=5)

        # Verifica se o comando foi bem-sucedido
        if result.returncode == 0:
            # Procura pelo valor do RTT na saída
            match = re.search(r'time=(\d+\.?\d*)\s*ms', result.stdout)
            if not match:
                # Tenta a versão em português
                match = re.search(r'tempo=(\d+\.?\d*)\s*ms', result.stdout)

            if match:
                # Converte o valor encontrado para float e o retorna
                return float(match.group(1))
        
        # Se o comando falhou ou o RTT não foi encontrado, retorna None
        return None

    except subprocess.TimeoutExpired:
        print(f"Timeout: O ping para {hostname} demorou mais de 5 segundos.")
        return None
    except Exception as e:
        print(f"Ocorreu um erro ao pingar {hostname}: {e}")
        return None

# --- Nova abordagem para o Passo (a) ---
target_host = 'www.ox.ac.uk'
num_samples = 500 # Para o EP, use 500. Para testar, pode usar um número menor como 20.
sample_rtts = []

print(f"Coletando {num_samples} amostras de RTT de {target_host}...")

for i in range(num_samples):
    rtt = ping_host(target_host)
    
    if rtt is not None:
        sample_rtts.append(rtt)
        print(f"Amostra {i+1}/{num_samples}: RTT = {rtt:.2f} ms")
    else:
        print(f"Amostra {i+1}/{num_samples}: Falhou")
    
    # Pausa de 1 segundo entre os pings para não sobrecarregar a rede
    time.sleep(1)

# Converte a lista para um array numpy para facilitar os cálculos
sample_rtts = np.array(sample_rtts)

print(f"\nColeta finalizada. Obtidas {len(sample_rtts)} amostras válidas.")


# --- A partir daqui, o restante do seu código (passos b, c, d) continua o mesmo ---

# Reutilize a função calculate_tcp_timeout da resposta anterior
def calculate_tcp_timeout(sample_rtts):
    # (O código desta função é o mesmo da resposta anterior)
    if len(sample_rtts) == 0:
        return [], [], []
    alpha = 0.125
    beta = 0.25
    estimated_rtts, dev_rtts, timeout_intervals = [], [], []
    estimated_rtt = sample_rtts[0]
    dev_rtt = sample_rtts[0] / 2
    timeout_interval = estimated_rtt + 4 * dev_rtt
    estimated_rtts.append(estimated_rtt)
    dev_rtts.append(dev_rtt)
    timeout_intervals.append(timeout_interval)
    for i in range(1, len(sample_rtts)):
        sample = sample_rtts[i]
        estimated_rtt = (1 - alpha) * estimated_rtt + alpha * sample
        dev_rtt = (1 - beta) * dev_rtt + beta * abs(sample - estimated_rtt)
        timeout_interval = estimated_rtt + 4 * dev_rtt
        estimated_rtts.append(estimated_rtt)
        dev_rtts.append(dev_rtt)
        timeout_intervals.append(timeout_interval)
    return np.array(estimated_rtts), np.array(dev_rtts), np.array(timeout_intervals)

# Se foram coletadas amostras, prossiga com a análise
if len(sample_rtts) > 0:
    # Passo (b): Fazer os cálculos
    estimated_rtts, dev_rtts, timeout_intervals = calculate_tcp_timeout(sample_rtts)

    # Passo (c): Gerar o gráfico
    plt.figure(figsize=(14, 7))
    plt.plot(sample_rtts, label='SampleRTT', alpha=0.7, color='gray', linestyle=':')
    plt.plot(estimated_rtts, label='EstimatedRTT', color='blue', linewidth=2)
    plt.plot(dev_rtts, label='DevRTT', color='green', linewidth=2)
    plt.plot(timeout_intervals, label='TimeoutInterval', color='red', linewidth=2)
    plt.title('Análise de Timeout do TCP')
    plt.xlabel('Número da Amostra')
    plt.ylabel('Tempo (ms)')
    plt.legend()
    plt.grid(True)
    plt.show()

    # Passo (d): Calcular média e desvio padrão
    print("\n--- Estatísticas ---")
    print(f"SampleRTT:       Média = {np.mean(sample_rtts):.2f} ms, Desvio Padrão = {np.std(sample_rtts):.2f} ms")
    print(f"EstimatedRTT:    Média = {np.mean(estimated_rtts):.2f} ms, Desvio Padrão = {np.std(estimated_rtts):.2f} ms")
    print(f"DevRTT:          Média = {np.mean(dev_rtts):.2f} ms, Desvio Padrão = {np.std(dev_rtts):.2f} ms")
    print(f"TimeoutInterval: Média = {np.mean(timeout_intervals):.2f} ms, Desvio Padrão = {np.std(timeout_intervals):.2f} ms")