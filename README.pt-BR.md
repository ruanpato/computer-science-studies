[English](README.md) · **Português**

# Estudos de ciência da computação

Trabalhos e projetos de estudo de ciência da computação: os fundamentos, construídos e documentados. Os
trabalhos foram escritos entre 2016 e 2022, durante a graduação e no treino para competições de programação,
e mantêm as datas originais. Tudo o que entrou depois leva a data em que foi escrito. Isto é um registro de
estudo.

Os meus trabalhos e estudos foram organizados aqui, e alguns foram refeitos, aprimorados ou recriados, com
ajuda de IA.

## Conteúdo

| Área | O que há aqui | Linguagens |
|---|---|---|
| [Algoritmos e estruturas de dados](algorithms-and-data-structures/) | As primeiras listas de exercícios em C e um jogo de terminal; listas encadeadas, pilhas, filas, heaps, hashing, ordenação, busca binária, árvores binárias de busca, árvores AVL, árvores rubro-negras e árvores B, e um jogo de dominó sobre listas encadeadas; buscas em grafos, árvores geradoras mínimas, caminhos mínimos, ordenação topológica, fluxo máximo e coloração de grafos, e desenhos dos passos das buscas, das árvores e dos caminhos; a análise de algoritmos ao lado de ordenações medidas; anotações de aula e listas de problemas de técnicas avançadas de programação. | C, C++, Python |
| [Programação competitiva](competitive-programming/) | Soluções de problemas do URI Online Judge, escritas no treino para a Maratona de Programação (ICPC). | C, C++, Pascal, Python |
| [Programação orientada a objetos](object-oriented-programming/) | Classes e objetos, herança e interfaces (folha de pagamento, publicações, um zoológico) e um sistema de loja. | Java |
| [Desenvolvimento web](web-development/) | As primeiras páginas em HTML, uma landing page, uma página pessoal, um formulário processado em PHP e um projeto de front-end. | HTML, CSS, PHP |
| [Bancos de dados](databases/) | Um esquema, o seu modelo entidade-relacionamento e as suas formas normais, conferidos com o PostgreSQL, e exercícios de gatilhos e funções. Um simulador de SGBD: tabelas em páginas com slots, valores longos fora da linha, um índice em árvore B+, um SQL pequeno e o número de páginas que cada consulta lê. Um armazenamento chave-valor sobre uma árvore LSM: um log, arquivos ordenados que nunca mudam, intercalações e filtros de Bloom, comparado com essa árvore B+. Um motor de transações: um log de undo/redo com checkpoints, testado com uma queda em cada ponto, e o bloqueio em duas fases estrito com detecção de deadlocks. Algoritmos de grafos num banco de grafos, o Neo4j, comparados com os programas em C++ da área de grafos. | SQL, PL/pgSQL, Cypher, C, Python |
| [Engenharia de software](software-engineering/) | Um sistema de agendamento para uma clínica veterinária, e os seus requisitos, casos de uso e casos de teste em texto que um navegador consegue seguir. Um estudo de caso de um projeto com Scrum. | PHP, MySQL, JavaScript, Python |
| [Organização de computadores](computer-organization/) | Circuitos de portas para o Logisim Evolution, da tabela verdade pelos mapas de Karnaugh: um conversor de ASCII para braille e um display de sete segmentos. Sistemas digitais em VHDL: conversores de código Gray, somadores, registradores, máquinas de estados de Moore e de Mealy, e um processador de 16 bits com acumulador, com o seu montador e um jogo que roda nele. MIPS: campo minado em assembly e exercícios. RISC-V: exercícios e os triângulos dos números de Stirling em assembly, cada um comparado com uma versão em C. Um simulador de cache que reproduz os acessos à memória dos programas RISC-V, e um pipeline de cinco estágios que os roda. | VHDL, assembly MIPS e RISC-V, C, Java, Perl, Python |
| [Sistemas operacionais](operating-systems/) | Concorrência com threads POSIX: prevenção de deadlock, o jantar dos filósofos, mutexes e semáforos, média iterativa e o barbeiro dorminhoco. Dois simuladores para o terminal: o escalonamento da CPU com sete políticas e gráficos de Gantt, e a substituição de páginas com FIFO, LRU, ótima e relógio, a anomalia de Belady e o conjunto de trabalho. Um pequeno shell de Unix com pipelines, redirecionamentos e controle de jobs. | C |
| [Redes de computadores](computer-networks/) | Servidores e clientes de eco por TCP e UDP e um cliente HTTP, direto sobre sockets. Um protocolo de roteamento por vetor de distâncias sobre UDP: roteadores que acham as rotas mais baratas, percebem um roteador que para e passam mensagens adiante, testados em redes inteiras contra os caminhos mínimos. | C, Python |
| [Sistemas distribuídos](distributed-systems/) | Um broker MQTT 3.1.1 do zero com curingas nos tópicos, QoS 0 e 1, sessões guardadas, mensagens retidas e testamentos, comparado com o Mosquitto; sensores simulados, um nó de borda que resume as leituras em janelas de tempo, e um painel. Uma tabela hash distribuída ao estilo do Chord, simulada a partir de uma semente: hashing consistente, tabelas de dedos, nós que entram, saem e falham, cópias das chaves, e gráficos da carga e dos saltos. Relógios lógicos, de Lamport e vetoriais, e a eleição de um líder, a do valentão e num anel, numa rede simulada com quedas e partições. Um armazenamento chave-valor replicado na mesma rede, com um primário e reservas ou com quóruns, e um verificador dos históricos dele: valores velhos, escritas perdidas e linearizabilidade. Multiplicação de matrizes e soma de prefixos em paralelo, com OpenMP e com MPI, com os mesmos bits dos programas sequenciais, e o ganho delas medido e confrontado com a lei de Amdahl. | Go, C |
| [Segurança](security/) | Um problema de RSA, a codificação de Huffman, uma cifra de substituição e o ataque que a quebra, uma autoridade certificadora de teste com um verificador das suas cadeias, e um tutorial sobre assinar commits do Git com chaves GPG. | C, JavaScript, Python |
| [Computação gráfica](computer-graphics/) | Uma cena em three.js, uma parada de ônibus no deserto feita de formas simples, com testes que olham o que um navegador desenha, e arquivos de estudo. Um rasterizador em software que desenha a mesma cena sem biblioteca gráfica, das matrizes à luz de cada pixel, e mostra o que cada etapa sabe. Um traçador de raios que a desenha com sombras, espelhos e vidro, e compara as duas imagens. | JavaScript, C |
| [Matemática para computação](mathematics-for-computing/) | Álgebra linear computacional do zero: eliminação de Gauss, LU, QR, mínimos quadrados e o método da potência, cada um comparado com o NumPy; métodos numéricos com as suas ordens de convergência medidas: raízes, Gauss-Seidel, interpolação, integração e equações diferenciais, comparados com o SciPy; matemática discreta: contagem, recorrências, números de Stirling, indução e aritmética modular, até um RSA pequeno; cada trabalho com uma ferramenta de linha de comando. | Python |
| [Probabilidade e estatística](probability-and-statistics/) | Uma calculadora de distribuição binomial em C, em Fortran e como página web, conferida com os mesmos casos. Simulações a partir de números uniformes: a Poisson, a normal e a exponencial, o teorema central do limite, estimativas de Monte Carlo, a cobertura de intervalos de confiança, e os erros e o poder dos testes z e t. Algoritmos aleatorizados: o quicksort, o teste de Miller-Rabin, um filtro de Bloom e a amostragem com reservatório. Filas simuladas evento por evento, comparadas com as fórmulas da M/M/1, da M/M/c e da M/G/1. | C, Fortran, TypeScript, Python |
| [Linguagens de programação](programming-languages/) | Exercícios de programação funcional, e um interpretador de um subconjunto de Scheme, com escopo léxico, closures, chamadas em cauda próprias, uma biblioteca no próprio Scheme e uma sessão que mostra erros e ambientes, e um mini-Prolog, com unificação, retrocesso, o corte, a negação por falha e a árvore de resolução de uma consulta. | Haskell, Scheme, Prolog |
| [Teoria da computação](theory-of-computation/) | Um kit de autômatos finitos: AFD, AFN e AFN-ε, a construção de subconjuntos, a minimização, operações de fechamento e a construção de Thompson a partir de expressões regulares, com uma ferramenta de linha de comando, e uma página que desenha os autômatos e anima a leitura de uma palavra; um gerador de analisadores léxicos que constrói um só AFD mínimo a partir das regras de tokens e escreve o analisador léxico de Tatu, a linguagem da trilha do compilador; um kit de gramáticas livres de contexto e autômatos com pilha, com a remoção da recursão à esquerda, a forma normal de Chomsky e o algoritmo CYK; um simulador de máquinas de Turing, com uma máquina universal e um texto sobre decidibilidade e o problema da parada; um resolvedor DPLL de SAT com reduções de SAT para 3-SAT, clique e cobertura de vértices que também trazem as soluções de volta; e exercícios resolvidos passo a passo, conferidos com essas ferramentas. | Go, TypeScript |
| [Compiladores](compilers/) | O front end do compilador de Tatu: arquivos de gramática, FIRST e FOLLOW, a coleção canônica de conjuntos de itens LR(0), a tabela SLR(1) com os seus conflitos, LALR(1) e LR(1) canônico para comparação, e um analisador sintático que tira os tokens do analisador léxico gerado e constrói a árvore sintática; e a análise semântica: um esquema de tradução com atributos sintetizados e herdados, uma tabela de símbolos com escopos aninhados, a checagem de tipos com erros em linha e coluna, e a árvore sintática anotada, com um interpretador que a executa; e o back end: código de três endereços, quatro passes de otimização que podem ser desligados, e assembly RISC-V com quadros de pilha, a convenção de chamada e alocação de registradores por varredura linear, rodado no RARS, comparado com o interpretador e com traços para o simulador de cache; e a referência de Tatu, com programas de exemplo e uma comparação do código compilado com RISC-V escrito à mão. Cada parte tem uma ferramenta de linha de comando. | Go |
| [Inteligência artificial](artificial-intelligence/) | Redes neurais do zero em NumPy: um neurônio sigmoide, a descida do gradiente, um perceptron multicamadas com retropropagação, a conferência do gradiente e uma comparação peso por peso com o scikit-learn. Redes bayesianas: inferência exata por enumeração e por eliminação de variáveis, e amostragem por rejeição, por ponderação por verossimilhança e por Gibbs, com os erros de cada uma. Busca em largura e A* com heurísticas admissíveis no tabuleiro do campo minado, e minimax com poda alfa-beta no dominó, com uma partida para jogar no terminal. Um shell de sistema especialista: regras em texto simples, encadeamento para frente e para trás, e respostas a como e por quê. Um controlador fuzzy com inferência de Mamdani, o seu centroide exato e um ventilador simulado. Um planejador STRIPS para o mundo dos blocos e mais dois, com os planos conferidos à parte da busca. | Python |
| [Aprendizado de máquina](machine-learning/) | Pré-processamento da coleção de notícias da CBC sobre COVID-19: o CSV descrito e limpo de uma linha malformada e de artigos repetidos, tokens com os seus tipos, as stopwords do scikit-learn, lemas pelo morphy do WordNet comparados com o NLTK, o vocabulário depois de cada passo e uma conferência manual, gravados em JSON Lines para a extração de tópicos, com uma ferramenta de linha de comando. Os tópicos dessa coleção: bigramas, alocação latente de Dirichlet por um amostrador de Gibbs, o número de tópicos escolhido pela coerência, rótulos escritos à mão, uma comparação com a NMF, os tópicos por semana e um mapa interativo. A competição Titanic do Kaggle: atributos da lista de passageiros, oito modelos comparados por validação cruzada estratificada em pipelines do scikit-learn com sementes fixas, uma busca aninhada, o arquivo de envio conferido contra o formato, um registro dos envios e o notebook para o Kaggle. Textos sobre aprendizado supervisionado e não supervisionado, cujos exemplos resolvidos rodam no código do repositório. | Python |
| [Recuperação de informação](information-retrieval/) | Um índice invertido para o português: tokens com os pronomes ligados aos verbos, stopwords, o stemmer RSLP comparado com o NLTK, listas de postagens posicionais em byte variável e código gama de Elias, um formato documentado em disco, e busca de palavras e frases conferida com uma varredura linear. Recuperação booleana, TF-IDF com similaridade do cosseno e BM25 sobre esse índice, medidos com precisão, revocação, MAP e nDCG nas 150 consultas da coleção JurisTCU, com uma varredura dos parâmetros do BM25 e um prompt de busca que marca as ocorrências e explica uma pontuação. Uma busca nas manchetes do raspador de notícias, que responde enquanto a consulta é digitada e junta as manchetes que contam a mesma notícia. | Python |
| [Meta-heurísticas](metaheuristics/) | Heurísticas de busca para o problema do caixeiro-viajante em instâncias da TSPLIB: busca aleatória, vizinho mais próximo, busca local, busca tabu, recozimento simulado, colônias de formigas, um algoritmo evolutivo e um memético, com uma só interface e um só orçamento de cálculos de custo, comparados em muitas execuções, com a solução exata de instâncias pequenas, um limite inferior e percursos desenhados no terminal; e uma comparação estatística delas, por testes de postos com correções, tamanhos de efeito e gráficos. Programação linear e inteira em frações exatas: o método simplex com todos os quadros, o branch and bound, uma demonstração com cada resposta, e os mesmos programas no HiGHS. | C++, Python |
| [Estudo por conta própria](self-study/) | Pequenas implementações, uma primeira API REST e aprendizado de máquina clássico, escritos enquanto eu aprendia. | Python, C |

## Linha do tempo

| Ano | Escrito naquele ano |
|---|---|
| 2016 | Fundamentos de programação, estruturas de dados, sistemas digitais, programação competitiva |
| 2017 | Estruturas de dados, programação orientada a objetos, desenvolvimento web, bancos de dados, programação competitiva |
| 2018 | Estruturas de dados, programação orientada a objetos, MIPS, bancos de dados, programação competitiva |
| 2019 | Técnicas avançadas de programação, grafos, estruturas de dados, fundamentos de programação, MIPS, bancos de dados, engenharia de software, computação gráfica, programação competitiva, estudo por conta própria |
| 2020 | Sistemas operacionais, MIPS, estudo por conta própria |
| 2021 | Sistemas operacionais, segurança |
| 2022 | Redes de computadores, probabilidade e estatística, linguagens de programação |
| 2026 | O repositório passa a ser organizado por assunto, e os trabalhos novos chegam em ondas: veja os [milestones](https://github.com/ruanpato/computer-science-studies/milestones) |

## Como rodar

Todo trabalho roda em container, com Docker ou Podman, por um único comando na raiz:

```sh
./run <pasta> test      # compila o trabalho e roda os testes
./run <pasta> run       # roda o programa
./run <pasta> demo      # roda uma sessão roteirizada, sem entrada
./run --list            # todos os trabalhos e a toolchain de cada um
./run --all test        # testa todos os trabalhos e mostra um resumo
./run --changed test    # testa só os trabalhos que as suas mudanças afetam
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `./run --help` lista todos os comandos, e
[docs/conventions.md](docs/conventions.md) descreve o arquivo `work.toml` de um trabalho.

[docs/running.pt-BR.md](docs/running.pt-BR.md) cobre a instalação do Docker ou do Podman no Linux, no macOS e
no Windows, a primeira execução e a limpeza.

## Tags

| Tag | O que marca |
|---|---|
| `coursework-2016` … `coursework-2022` | O repositório no fim de cada ano dos trabalhos |
| [`coursework-complete`](https://github.com/ruanpato/computer-science-studies/tree/coursework-complete) | Os trabalhos como foram escritos entre 2016 e 2022 |
| `wave-0` … `wave-3` | O fim de cada onda de trabalho |

## Convenções

Os nomes, a organização dos arquivos, o estilo de código por linguagem e as mensagens de commit estão em
[docs/conventions.md](docs/conventions.md). As mensagens de commit seguem o
[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).

## Licenças

- Código: licença MIT, em [LICENSE](LICENSE).
- Texto (READMEs, notas e demais documentos): CC BY 4.0, em [LICENSE-docs](LICENSE-docs).
- Uma pasta que tem o seu próprio `LICENSE` mantém o dela.
