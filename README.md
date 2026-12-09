# Simulação do Protocolo BB84 em Condições Realistas

## Contexto e Motivação do Projeto
Este projeto foi desenvolvido no âmbito da disciplina de Introdução à Computação Quântica da Universidade Federal do Ceará. O trabalho aborda a distribuição quântica de chaves, uma das aplicações mais consolidadas da área de informação quântica, com foco no protocolo BB84 proposto originalmente por Charles Bennett e Gilles Brassard em 1984.

Diferente das abordagens puramente teóricas que assumem canais de comunicação perfeitos, este estudo modela um ambiente físico realista. Na prática, sistemas ópticos utilizados para transmitir qubits sofrem atenuação nas fibras ópticas, imperfeições nos detectores e interações indesejadas com o ambiente que causam decoerência. O objetivo do projeto é analisar como essas limitações físicas afetam a segurança do protocolo, contrastando a comunicação quântica com a criptografia clássica e avaliando a capacidade de detectar um espião em meio ao ruído natural do canal.

## Fundamentação Teórica e Comparação Clássica
Na criptografia clássica moderna, como nos algoritmos RSA ou Diffie-Hellman, a segurança baseia-se na dificuldade computacional de resolver problemas matemáticos complexos, como a fatoração de números inteiros muito grandes. Nesse paradigma, um invasor pode interceptar e copiar silenciosamente todo o tráfego de dados na rede sem deixar vestígios físicos, armazenando as informações para decifrá-las no futuro caso obtenha maior poder computacional.

O protocolo BB84 oferece segurança incondicional fundamentada nas leis da mecânica quântica, especificamente no princípio da indeterminação e no teorema da não-clonagem. Como um estado quântico desconhecido não pode ser copiado perfeitamente e qualquer tentativa de medição perturba o sistema, a presença de um interceptador altera estatisticamente os estados recebidos. Isso permite que os usuários legítimos detectem a espionagem antes de utilizar a chave criptográfica.

## Estrutura e Explicação Detalhada do Código
O código foi implementado em Python no arquivo bb84_realista.py utilizando o formalismo de matrizes densidade, que permite representar tanto estados quânticos puros quanto misturas estatísticas geradas pelo ruído. Abaixo está a descrição de cada componente do programa:

### 1. Definição de Operadores e Projetores
No início do arquivo, são construídas as matrizes complexas fundamentais usando a biblioteca numpy. Define-se a porta lógica quântica de Hadamard e os vetores de estado da base computacional. A partir deles, são criados os operadores de projeção ortogonal para duas bases distintas: a base retilínea Z e a base diagonal X. Esses projetores são armazenados em um dicionário para serem consultados durante a preparação e a medição dos estados.

### 2. Função medir_qubit
Esta função simula o postulado da medição projetiva da mecânica quântica. Ela recebe a matriz densidade atual do qubit, a base escolhida pelo receptor e um gerador de números aleatórios. A probabilidade de obter o resultado zero é calculada pelo traço do produto entre o projetor correspondente e a matriz densidade. Com base nessa probabilidade, o resultado binário é sorteado e o estado do sistema é atualizado para o projetor correspondente, simulando o colapso da função de onda.

### 3. Função canal_quantico
Modela as imperfeições físicas do meio de transmissão entre o emissor e o receptor. Primeiramente, verifica se o fóton foi perdido durante o trajeto de acordo com a probabilidade de perda definida. Caso o fóton sobreviva, aplica-se o canal de despolarização, que substitui o estado quântico original por um estado maximamente misto proporcional à matriz identidade com uma determinada probabilidade de ruído.

### 4. Função entropia_binaria
Calcula a entropia de Shannon para uma variável aleatória binária a partir da taxa de erro observada. Essa medida quantifica a incerteza residual e o limite máximo de informação que pode ter vazado para o ambiente ou para um possível invasor.

### 5. Função simular_bb84
Executa uma rodada completa do protocolo entre Alice, Bob e opcionalmente Eva. O fluxo interno ocorre nas seguintes etapas:

* Geração aleatória dos bits e das bases de Alice, Bob e Eva.
* Preparação de cada pulso quântico por Alice na forma de uma matriz densidade pura.
* Interceptação opcional por Eva, que realiza um ataque do tipo interceptar e reenviar, medindo o qubit em uma base aleatória e enviando o estado colapsado adiante.
* Passagem do pulso pelo canal quântico ruidoso e com perdas.
* Medição dos pulsos que chegam ao destino por Bob em bases escolhidas aleatoriamente.
* Peneiramento clássico, onde Alice e Bob comparam suas bases e mantêm apenas os bits em que ambos utilizaram a mesma base de preparação e medição.
* Estimação de parâmetros, onde metade dos bits peneirados é sacrificada e comparada publicamente para calcular a taxa de erro de bit quântico. Se essa taxa ultrapassar o limiar teórico de segurança de 11 por cento estabelecido por Shor e Preskill, a comunicação é abortada.
* Cálculo da taxa líquida de chave secreta por pulso enviado, descontando os bits perdidos, os bits descartados no peneiramento, os bits revelados no teste e os bits gastos na etapa de amplificação de privacidade.

### 6. Função gerar_analise_grafica
Realiza uma simulação estatística de Monte Carlo. O código varre diferentes intensidades de ruído de despolarização, variando de zero a trinta por cento, e executa cem repetições independentes para cada nível de ruído, tanto no cenário seguro quanto no cenário sob ataque. Ao final, calcula as médias de erro, taxa de chave, probabilidade de detecção do invasor e probabilidade de falso alarme, exportando os resultados em uma figura com três gráficos comparativos.

## Requisitos e Instalação
O projeto requer Python 3 e as bibliotecas numpy para manipulação matricial e matplotlib para visualização gráfica. Para instalar as dependências, execute o comando abaixo no terminal:

```bash
pip install numpy matplotlib
```

## Como Executar
Com o arquivo bb84_realista.py salvo no diretório local, inicie a simulação executando:

```bash
python bb84_realista.py
```

## Interpretação dos Resultados
Ao rodar o script, o terminal exibirá o resultado numérico de uma transmissão única de cinco mil pulsos, informando a taxa de erro medida e a eficiência de geração de chave. Em seguida, será criado o arquivo de imagem resultados_bb84.png contendo três painéis:

* O primeiro gráfico demonstra que a presença de Eva eleva a taxa de erro basal para pelo menos 25 por cento mesmo em canais sem ruído, tornando a espionagem facilmente detectável frente ao limiar de 11 por cento.
* O segundo gráfico ilustra como a taxa de geração de bits seguros cai conforme o ruído natural do canal aumenta, chegando a zero quando o ruído atinge patamares críticos.
* O terceiro gráfico evidencia o compromisso estatístico em amostras finitas, mostrando que níveis muito altos de ruído natural provocam flutuações que geram falsos alarmes, levando o sistema a abortar comunicações legítimas.
