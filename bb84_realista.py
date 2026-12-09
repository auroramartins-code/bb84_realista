import numpy as np
import matplotlib.pyplot as plt

# Operadores e projetores fundamentais
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
ket0 = np.array([[1], [0]], dtype=complex)
ket1 = np.array([[0], [1]], dtype=complex)

P0 = ket0 @ ket0.conj().T
P1 = ket1 @ ket1.conj().T
P_plus = (H @ ket0) @ (H @ ket0).conj().T
P_minus = (H @ ket1) @ (H @ ket1).conj().T

# Base 0: Z (retilínea) | Base 1: X (diagonal)
PROJETORES = {
    0: (P0, P1),
    1: (P_plus, P_minus),
}


def medir_qubit(rho: np.ndarray, base: int, rng: np.random.Generator) -> tuple[int, np.ndarray]:
    M0, M1 = PROJETORES[base]
    p0 = float(np.clip(np.real(np.trace(M0 @ rho)), 0.0, 1.0))
    bit = 0 if rng.random() < p0 else 1
    rho_pos_medida = M0 if bit == 0 else M1
    return bit, rho_pos_medida


def canal_quantico(
    rho: np.ndarray, p_ruido: float, p_perda: float, rng: np.random.Generator
) -> np.ndarray | None:
    if rng.random() < p_perda:
        return None
    return (1.0 - p_ruido) * rho + p_ruido * (np.eye(2, dtype=complex) / 2.0)


def entropia_binaria(q: float) -> float:
    if q <= 0.0 or q >= 1.0:
        return 0.0
    return float(-q * np.log2(q) - (1.0 - q) * np.log2(1.0 - q))


def simular_bb84(
    n_pulsos: int = 2000,
    p_ruido: float = 0.05,
    p_perda: float = 0.20,
    eva_ativa: bool = False,
    fracao_amostra: float = 0.5,
    limiar_qber: float = 0.11,
    seed: int | None = None,
) -> dict:
    rng = np.random.default_rng(seed)

    bits_alice = rng.integers(0, 2, size=n_pulsos)
    bases_alice = rng.integers(0, 2, size=n_pulsos)
    bases_bob = rng.integers(0, 2, size=n_pulsos)
    bases_eva = rng.integers(0, 2, size=n_pulsos)

    bits_alice_peneirados = []
    bits_bob_peneirados = []

    for i in range(n_pulsos):
        # 1. Preparação do estado por Alice
        rho = PROJETORES[bases_alice[i]][bits_alice[i]]

        # 2. Interceptação de Eva (se ativa)
        if eva_ativa:
            _, rho = medir_qubit(rho, bases_eva[i], rng)

        # 3. Transmissão pelo canal com ruído e perdas
        rho_recebido = canal_quantico(rho, p_ruido, p_perda, rng)
        if rho_recebido is None:
            continue

        # 4. Medição por Bob
        bit_bob, _ = medir_qubit(rho_recebido, bases_bob[i], rng)

        # 5. Peneiramento (sifting) de bases compatíveis
        if bases_alice[i] == bases_bob[i]:
            bits_alice_peneirados.append(bits_alice[i])
            bits_bob_peneirados.append(bit_bob)

    a_sif = np.array(bits_alice_peneirados)
    b_sif = np.array(bits_bob_peneirados)
    n_peneirados = len(a_sif)

    if n_peneirados < 10:
        return {"qber": 1.0, "taxa_chave": 0.0, "abortado": True, "n_peneirados": n_peneirados}

    # 6. Estimação de parâmetros (amostra pública para medir QBER)
    n_teste = max(1, int(n_peneirados * fracao_amostra))
    indices_teste = rng.choice(n_peneirados, size=n_teste, replace=False)

    erros = np.sum(a_sif[indices_teste] != b_sif[indices_teste])
    qber = float(erros / n_teste)
    abortado = qber > limiar_qber

    # 7. Taxa de chave secreta líquida por pulso enviado
    taxa_peneirada = (n_peneirados - n_teste) / n_pulsos
    taxa_chave = 0.0 if abortado else taxa_peneirada * max(0.0, 1.0 - 2.0 * entropia_binaria(qber))

    return {
        "qber": qber,
        "taxa_chave": taxa_chave,
        "abortado": abortado,
        "n_peneirados": n_peneirados,
    }


def gerar_analise_grafica():
    niveis_ruido = np.linspace(0.0, 0.30, 16)
    n_repeticoes = 100

    qber_sem_eva, qber_com_eva = [], []
    taxa_sem_eva, taxa_com_eva = [], []
    prob_falso_alarme, prob_deteccao_eva = [], []

    for p_ruido in niveis_ruido:
        res_sem = [simular_bb84(n_pulsos=1500, p_ruido=p_ruido, eva_ativa=False) for _ in range(n_repeticoes)]
        res_com = [simular_bb84(n_pulsos=1500, p_ruido=p_ruido, eva_ativa=True) for _ in range(n_repeticoes)]

        qber_sem_eva.append(np.mean([r["qber"] for r in res_sem]) * 100)
        qber_com_eva.append(np.mean([r["qber"] for r in res_com]) * 100)

        taxa_sem_eva.append(np.mean([r["taxa_chave"] for r in res_sem]))
        taxa_com_eva.append(np.mean([r["taxa_chave"] for r in res_com]))

        # Falso alarme: protocolo aborta mesmo sem Eva presente
        prob_falso_alarme.append(np.mean([r["abortado"] for r in res_sem]) * 100)
        # Detecção de Eva: protocolo aborta corretamente quando Eva intercepta
        prob_deteccao_eva.append(np.mean([r["abortado"] for r in res_com]) * 100)

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

    # Gráfico 1: QBER vs Ruído do Canal
    axes[0].plot(niveis_ruido * 100, qber_sem_eva, "o-", label="Sem Eva (Canal natural)")
    axes[0].plot(niveis_ruido * 100, qber_com_eva, "s-", label="Com Eva (Intercept-Resend)")
    axes[0].axhline(11.0, color="red", linestyle="--", label="Limiar de Segurança (11%)")
    axes[0].set_title("QBER vs. Ruído de Despolarização")
    axes[0].set_xlabel("Probabilidade de Ruído (%)")
    axes[0].set_ylabel("QBER (%)")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # Gráfico 2: Taxa de Chave Secreta
    axes[1].plot(niveis_ruido * 100, taxa_sem_eva, "o-", color="green", label="Sem Eva")
    axes[1].plot(niveis_ruido * 100, taxa_com_eva, "s-", color="gray", label="Com Eva")
    axes[1].set_title("Taxa de Chave Secreta por Pulso")
    axes[1].set_xlabel("Probabilidade de Ruído (%)")
    axes[1].set_ylabel("Bits Seguros / Pulso")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    # Gráfico 3: Detecção de Eva vs Falso Alarme
    axes[2].plot(niveis_ruido * 100, prob_deteccao_eva, "^-", color="purple", label="Detecção de Eva")
    axes[2].plot(niveis_ruido * 100, prob_falso_alarme, "x--", color="orange", label="Falso Alarme (sem Eva)")
    axes[2].set_title("Confiabilidade da Detecção (N=1500)")
    axes[2].set_xlabel("Probabilidade de Ruído (%)")
    axes[2].set_ylabel("Probabilidade (%)")
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig("resultados_bb84.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    exemplo = simular_bb84(n_pulsos=5000, p_ruido=0.04, p_perda=0.15, eva_ativa=False, seed=42)
    print(f"Execução única (sem Eva): QBER = {exemplo['qber']:.2%}, Taxa de chave = {exemplo['taxa_chave']:.4f}")
    gerar_analise_grafica()