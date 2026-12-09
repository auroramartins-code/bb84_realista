# Simulacao do Protocolo BB84 em Condicoes Realistas

Contexto e Motivacao do Projeto
Este projeto foi desenvolvido no ambito da disciplina de Introducao a Computacao Quantica da Universidade Federal do Ceara. O trabalho aborda a distribuicao quantica de chaves, uma das aplicacoes mais consolidadas da area de informacao quantica, com foco no protocolo BB84 proposto originalmente por Charles Bennett e Gilles Brassard em 1984.

Diferente das abordagens puramente teoricas que assumem canais de comunicacao perfeitos, este estudo modela um ambiente fisico realista. Na pratica, sistemas opticos utilizados para transmitir qubits sofrem atenuacao nas fibras opticas, imperfeicoes nos detectores e interacoes indesejadas com o ambiente que causam decoerencia. O objetivo do projeto e analisar como essas limitacoes fisicas afetam a seguranca do protocolo, contrastando a comunicacao quantica com a criptografia classica e avaliando a capacidade de detectar um espião em meio ao ruido natural do canal.

Fundamentacao Teorica e Comparacao Classica
Na criptografia classica moderna, como nos algoritmos RSA ou Diffie-Hellman, a seguranca baseia-se na dificuldade computacional de resolver problemas matematicos complexos, como a fatoracao de numeros inteiros muito grandes. Nesse paradigma, um invasor pode interceptar e copiar silenciosamente todo o trafego de dados na rede sem deixar vestigios fisicos, armazenando as informacoes para decifra-las no futuro caso obtenha maior poder computacional.

O protocolo BB84 oferece seguranca incondicional fundamentada nas leis da mecanica quantica, especificamente no principio da indeterminacao e no teorema da nao-clonagem. Como um estado quantico desconhecido nao pode ser copiado perfeitamente e qualquer tentativa de medicao perturba o sistema, a presenca de um interceptador altera estatisticamente os estados recebidos. Isso permite que os usuarios legitimos detectem a espionagem antes de utilizar a chave criptografica.

Estrutura e Explicacao Detalhada do Codigo
O codigo foi implementado em Python no arquivo bb84_realista.py utilizando o formalismo de matrizes densidade, que permite representar tanto estados quanticos puros quanto misturas estatisticas geradas pelo ruido. Abaixo esta a descricao de cada componente do programa:

1. Definicao de Operadores e Projetores
No inicio do arquivo, sao construidas as matrizes complexas fundamentais usando a biblioteca numpy. Define-se a porta logica quantica de Hadamard e os vetores de estado da base computacional. A partir deles, sao criados os operadores de projecao ortogonal para duas bases distintas: a base retilinea Z e a base diagonal X. Esses projetores sao armazenados em um dicionario para serem consultados durante a preparacao e a medicao dos estados.

2. Funcao medir_qubit
Esta funcao simula o postulado da medicao projetiva da mecanica quantica. Ela recebe a matriz densidade atual do qubit, a base escolhida pelo receptor e um gerador de numeros aleatorios. A probabilidade de obter o resultado zero e calculada pelo traco do produto entre o projetor correspondente e a matriz densidade. Com base nessa probabilidade, o resultado binario e sorteado e o estado do sistema e atualizado para o projetor correspondente, simulando o colapso da funcao de onda.

3. Funcao canal_quantico
Modela as imperfeicoes fisicas do meio de transmissao entre o emissor e o receptor. Primeiramente, verifica se o foton foi perdido durante o trajeto de acordo com a probabilidade de perda definida. Caso o foton sobreviva, aplica-se o canal de despolarizacao, que substitui o estado quantico original por um estado maximamente misto proporcional a matriz identidade com uma determinada probabilidade de ruido.

4. Funcao entropia_binaria
Calcula a entropia de Shannon para uma variavel aleatoria binaria a partir da taxa de erro observada. Essa medida quantifica a incerteza residual e o limite maximo de informacao que pode ter vazado para o ambiente ou para um possivel invasor.

5. Funcao simular_bb84
Executa uma rodada completa do protocolo entre Alice, Bob e opcionalmente Eva. O fluxo interno ocorre nas seguintes etapas:
* Geracao aleatoria dos bits e das bases de Alice, Bob e Eva.
* Preparacao de cada pulso quantico por Alice na forma de uma matriz densidade pura.
* Interceptacao opcional por Eva, que realiza um ataque do tipo interceptar e reenviar, medindo o qubit em uma base aleatoria e enviando o estado colapsado adiante.
* Passagem do pulso pelo canal quantico ruidoso e com perdas.
* Medicao dos pulsos que chegam ao destino por Bob em bases escolhidas aleatoriamente.
* Peneiramento classico, onde Alice e Bob comparam suas bases e mantem apenas os bits em que ambos utilizaram a mesma base de preparacao e medicao.
* Estimacao de parametros, onde metade dos bits peneirados e sacrificada e comparada publicamente para calcular a taxa de erro de bit quantico. Se essa taxa ultrapassar o limiar teorico de seguranca de 11 por cento estabelecido por Shor e Preskill, a comunicacao e abortada.
* Calculo da taxa liquida de chave secreta por pulso enviado, descontando os bits perdidos, os bits descartados no peneiramento, os bits revelados no teste e os bits gastos na etapa de amplificacao de privacidade.

6. Funcao gerar_analise_grafica
Realiza uma simulacao estatistica de Monte Carlo. O codigo varre diferentes intensidades de ruido de despolarizacao, variando de zero a trinta por cento, e executa cem repeticoes independentes para cada nivel de ruido, tanto no cenario seguro quanto no cenario sob ataque. Ao final, calcula as medias de erro, taxa de chave, probabilidade de deteccao do invasor e probabilidade de falso alarme, exportando os resultados em uma figura com tres graficos comparativos.

Requisitos e Instalacao
O projeto requer Python 3 e as bibliotecas numpy para manipulacao matricial e matplotlib para visualizacao grafica. Para instalar as dependencias, execute o comando abaixo no terminal:

pip install numpy matplotlib

Como Executar
Com o arquivo bb84_realista.py salvo no diretorio local, inicie a simulacao executando:

python bb84_realista.py

Interpretacao dos Resultados
Ao rodar o script, o terminal exibira o resultado numerico de uma transmissao unica de cinco mil pulsos, informando a taxa de erro medida e a eficiencia de geracao de chave. Em seguida, sera criado o arquivo de imagem resultados_bb84.png contendo tres paineis:

* O primeiro grafico demonstra que a presenca de Eva eleva a taxa de erro basal para pelo menos 25 por cento mesmo em canais sem ruido, tornando a espionagem facilmente detectavel frente ao limiar de 11 por cento.
* O segundo grafico ilustra como a taxa de geracao de bits seguros cai conforme o ruido natural do canal aumenta, chegando a zero quando o ruido atinge patamares criticos.
* O terceiro grafico evidencia o compromisso estatistico em amostras finitas, mostrando que niveis muito altos de ruido natural provocam flutuacoes que geram falsos alarmes, levando o sistema a abortar comunicacoes legitimas.
