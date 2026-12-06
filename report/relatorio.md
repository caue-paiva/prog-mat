# Otimização de armazenamento de recursos em jogos de sobrevivência

**Restrições de compatibilidade e capacidade | SME 0110 - Programação Matemática**

**Grupo 7 | Bacharelado em Ciências de Computação | ICMC-USP**

Ayrton da Costa Ganem Filho, Cauê Paiva Lira, Letícia Barbosa Neves, Luiz Felipe Diniz Costa e Yuri Donizete Claudino de Faria Santos.

06/12/2026

## 1. Introdução

Jogadores de sobrevivência acumulam madeira, pedra, metal, alimentos, poções e materiais perigosos. Organizar esses recursos em um inventário limitado de baús é uma aplicação didática de alocação: todos os itens precisam ser guardados, e certos pares não podem coexistir. A tarefa é minimizar a quantidade de baús utilizados, respeitando capacidade escalar e incompatibilidades. Isso difere de uma mochila de seleção, na qual seria permitido descartar itens.

O cenário foi proposto pelo grupo e não corresponde a regras ou dados coletados de um jogo comercial. A analogia computacional é a consolidação de materiais em recipientes limitados, com separação de classes incompatíveis. A implementação pode apoiar o planejamento de inventário de um jogo ou servir de protótipo para alocação logística, mas a transferência industrial exigiria validar unidades, restrições de segurança e dados reais.

O Bin Packing com conflitos foi estudado por Fernandes Muritiba et al. (2010), combinando restrições de capacidade com incompatibilidades entre itens. Dósa (2007) apresenta a garantia de aproximação do FFD clássico, que ordena itens por tamanho antes de aplicar First Fit. Essa garantia não é assumida aqui: estoque finito, capacidades diferentes e conflitos alteram o problema. Bacci e Nicoloso (2017) mostram que a estrutura do grafo de conflitos pode afetar a dificuldade dos benchmarks; por isso, uma única família de conflitos por categoria não sustenta conclusões gerais de desempenho.

## 2. Modelagem Matemática

### 2.1 Hipóteses, conjuntos e parâmetros

$I$ é o conjunto de itens indivisíveis; $J$ é o inventário finito de baús; $E$ é o conjunto de pares não ordenados de itens incompatíveis. Cada item tem tamanho $w_i$ inteiro positivo e categoria $k_i$; cada baú tem capacidade $C_j$ inteira positiva. A unidade é UA (unidade abstrata de armazenamento), usada tanto em tamanhos quanto em capacidades. Não há encaixe geométrico, custos diferenciados nem elegibilidade por tipo de baú. Todas as entradas são validadas antes da solução.

As decisões operacionais adotadas nesta implementação são configuráveis e não representam regras previamente aprovadas pelo grupo: alimento e pocao conflitam com explosivo e combustivel. As demais combinações são permitidas. Os quatro pares de categorias geram conflitos entre todos os respectivos itens; regras adicionais por ID também são aceitas. Uma regra de categoria consigo mesma impede dois itens dessa categoria de compartilharem um baú.

### 2.2 Variáveis, função objetivo e restrições

$x_{ij}$ é binária e vale 1 quando o item $i$ é alocado ao baú $j$. $y_j$ é binária e vale 1 quando o baú $j$ é utilizado. O mesmo modelo é construído nas APIs nativas de Gurobi (Gurobi Optimization, 2026) e PySCIPOpt (PySCIPOpt, 2026).

| Família | Formulação | Interpretação |
|---|---|---|
| Objetivo | $\min \sum_{j\in J} y_j$ | Menor número de baús |
| Alocação | $\sum_{j\in J} x_{ij} = 1$, $\forall\, i\in I$ | Todo item exatamente uma vez |
| Capacidade | $\sum_{i\in I} w_i x_{ij} \leq C_j y_j$, $\forall\, j\in J$ | Consumo limitado à capacidade ativa |
| Vínculo | $x_{ij} \leq y_j$, $\forall\, i\in I,\; j\in J$ | Item só entra em baú ativo |
| Conflitos | $x_{ij} + x_{hj} \leq 1$, $\forall\, \{i,h\}\in E,\; j\in J$ | Pares incompatíveis separados |
| Não vazio | $y_j\leq \sum_{i\in I} x_{ij}$, $\forall\, j\in J$ | Baú ativo contém item |
| Domínio | $x_{ij}\in\{0,1\}$, $\forall\, i\in I,\; j\in J$; $y_j\in\{0,1\}$, $\forall\, j\in J$ | Decisões binárias |

O vínculo explícito reforça a relaxação. A restrição de não vazio não muda o ótimo, mas impede baús ativos vazios em incumbentes. Se $w_i > C_j$, fixa-se $x_{ij}=0$. A simetria $y_{\mathrm{anterior}} \geq y_{\mathrm{seguinte}}$ é imposta somente entre baús de capacidade idêntica, que são intercambiáveis sob as hipóteses adotadas. Não se impõe essa ordenação entre capacidades distintas.

Antes da simetria, para $n=\vert I\vert$ e $m=\vert J\vert$, são $nm+m$ variáveis e $n+2m+nm+\vert E\vert m$ restrições, sem contar limites de variáveis. O crescimento dos conflitos pode tornar o modelo compacto caro mesmo com poucas categorias. Não é necessário um Big-$M$ arbitrário: $C_j$ é o limite físico.

### 2.3 Redução de candidatos e limites

O inventário original dos experimentos tem $m=n$. Se FFD produz solução completa com $U$ baús, preservam-se apenas os $U$ maiores baús para a otimização. Prova: $\mathrm{OPT}\leq U$; ordene as capacidades dos $k\leq U$ baús de uma solução ótima. A $r$-ésima maior capacidade global é pelo menos tão grande quanto a $r$-ésima dessa solução. Transferir cada grupo de itens para os $k$ maiores baús mantém capacidades e conflitos, pois os grupos são preservados. Assim existe ótimo no inventário reduzido. A operação é idêntica nos dois solvers; se FFD falha, não se reduz $J$. A opção --no-reduction desativa a transformação.

A prova depende de a compatibilidade ser exclusivamente entre itens, sem custo ou restrição por tipo de recipiente. Selecionar arbitrariamente $U$ baús, ou aplicar a redução a uma extensão com baús especializados, não teria a mesma garantia.

O limite inferior de volume é o menor $k$ cuja soma das $k$ maiores capacidades cobre a soma dos tamanhos. Ele ignora indivisibilidade e conflitos, portanto pode ser fraco. Se não houver $k$, o inventário é insuficiente. Nos resultados dos solvers, $\mathrm{LB}$ significa o melhor bound global da busca, não necessariamente a relaxação linear inicial. O gap comum é calculado em porcentagem a partir do valor incumbente $\mathrm{UB}$.

$$
\mathrm{Gap}\;(\%) = 100\,\frac{\mathrm{UB}-\mathrm{LB}}{\max(\vert\mathrm{UB}\vert,1)}
$$

O gap nativo de cada solver é armazenado separadamente, em fração. Ausência de bound ou incumbente gera null, não zero.

Na minimização, uma alocação inteira válida dá um limitante superior e uma relaxação dá um limitante inferior. A busca atualiza o limitante global ao explorar e podar nós. Cortes válidos podem excluir soluções fracionárias e fortalecer o limitante, preservando as soluções inteiras.

## 3. Solução via Solvers de Otimização

### 3.1 Implementação, ambiente e protocolo

O pacote possui módulos separados para leitura, verificação, heurística, modelo exato, geração e CLI. Gurobi e SCIP recebem as mesmas entradas, restrições, redução e parâmetros comparáveis: uma thread, seed 0, tolerância de gap alvo zero e nenhum warm start. O limite do piloto é de 10 segundos de otimização por instância. Construção e extração são medidas fora desse limite. Os logs e saídas estruturadas estão em results/pilot; cada registro contém o SHA-256 da entrada.

Ambiente registrado: Python 3.12.14; Linux-6.18.57-x86_64-with-glibc2.39; processador exposto como x86_64, 9 CPUs lógicas visíveis, uma thread por solver. Gurobi 13.0.3; PySCIPOpt 6.3.0; SCIP 10.0.2; NumPy 2.5.4. O ambiente virtualizado não expõe o modelo físico detalhado da CPU; não se assume equivalência com uma máquina local.

São 12 instâncias: $n\in\{20,50,100,200\}$ e sementes em $\{11,22,33\}$. Tamanhos são amostrados uniformemente entre 1 e 9 UA; categorias, uniformemente entre sete opções. Há $n$ baús: $\left\lfloor\frac{n}{10}\right\rfloor$ de 20 UA, $\left\lfloor\frac{n}{5}\right\rfloor$ de 15 UA e os demais de 10 UA. Como cada item cabe no menor baú, existe uma solução trivial com um item por baú. O estoque dos maiores é finito. As sementes representam instâncias diferentes, com apenas uma medição de cada método por instância, não repetições para estimar variância temporal.

### 3.2 Resultados do piloto

A tabela mostra objetivo e tempo total em segundos. Ótimos dos solvers têm gap comum de 0%. O traço significa objetivo inexistente. T = limite de tempo sem incumbente; L = indisponível por licença. A coluna FFD é solução factível, sem alegação geral de ótimo.

| $n$ / seed | FFD: baús | SCIP: baús / status | SCIP: total s | Gurobi: baús / status | Gurobi: total s |
|---|---|---|---|---|---|
| 20 / 11 | 8 | 8 / ótimo | 0.0328 | 8 / ótimo | 0.0131 |
| 20 / 22 | 6 | 5 / ótimo | 0.0197 | 5 / ótimo | 0.0117 |
| 20 / 33 | 7 | 7 / ótimo | 0.0311 | 7 / ótimo | 0.0134 |
| 50 / 11 | 15 | 14 / ótimo | 0.1907 | - / L | 0.0396 |
| 50 / 22 | 16 | 16 / ótimo | 0.1911 | - / L | 0.0286 |
| 50 / 33 | 17 | 17 / ótimo | 0.2065 | - / L | 0.0519 |
| 100 / 11 | 30 | 29 / ótimo | 2.8015 | - / L | 0.1776 |
| 100 / 22 | 29 | 29 / ótimo | 1.9539 | - / L | 0.1887 |
| 100 / 33 | 31 | 31 / ótimo | 2.7787 | - / L | 0.2926 |
| 200 / 11 | 58 | - / T | 11.3700 | - / L | 1.4463 |
| 200 / 22 | 60 | - / T | 11.2809 | - / L | 1.2946 |
| 200 / 33 | 63 | - / T | 11.7442 | - / L | 1.4839 |

SCIP provou o ótimo nas nove instâncias com até 100 itens. Gurobi provou os mesmos objetivos nas três instâncias de 20 itens. Em 50, 100 e 200 itens, Gurobi encerrou com erro de licença 10010, “Model too large for size-limited license”. Esses tempos medem preparação e falha, não desempenho de otimização; não entram em uma classificação de rapidez. A comparação do piloto entre os solvers cobre o subconjunto de 20 itens, no qual Gurobi apresentou menores tempos nesta execução única. Não se conclui superioridade geral.

Em 200 itens, SCIP encerrou o piloto com status timelimit, sem incumbente e sem bound global finito registrado. Isso não significa infactibilidade: FFD fornece uma solução completa para cada entrada. O tempo total ultrapassa 10 s porque construção e extração não estão dentro do limite de otimização. Não há gap de solver definido sem solução inteira.

No caso 20/22, o FFD encontrou uma alocação de 6 baús, que dá um limitante superior independente. A relaxação na raiz registrada no log do Gurobi vale cerca de 4,9333. Como o objetivo inteiro conta baús, esse valor implica um limitante inferior de 5. Os dois solvers encontraram e certificaram uma solução de 5 baús. O gap final é de 0%, com o limitante global final igual a 5.

### 3.3 Validação e rastreabilidade

Foram aprovados 34 testes automatizados. Os testes incluem bordas (vazio, capacidade exata, item grande e estoque insuficiente), conflitos, categorias auto-incompatíveis, dados inválidos e soluções adulteradas. Doze pequenas instâncias aleatórias com cinco itens e três baús são resolvidas por enumeração independente das $3^5$ alocações possíveis; cada solver é comparado a esse ótimo com e sem redução (48 comparações solver/oráculo). Isso testa a implementação e a transformação de candidatos, além de comparar os dois solvers entre si.

O verificador não consulta variáveis dos solvers: reconta IDs, cargas, pares de conflitos, baús e objetivo a partir da alocação final. A extração também verifica ativação $y_j$. Objetivo nunca é consultado sem incumbente. Estados de erro, licença, ausência de solução e infactibilidade provada permanecem distintos. Resultados sem solução não são certificados como factíveis. As saídas JSON preservam a alocação completa e os tempos separados de construção/otimização/total; summary.csv consolida as métricas.

### 3.4 Execução complementar de 200 itens

Após a ausência de incumbentes no piloto, repetiu-se somente SCIP em 200 itens com limite de 60 s, mantendo os demais parâmetros. Esta análise é separada do piloto de 10 s e não constitui comparação temporal com os outros métodos sob o mesmo orçamento. Resultados em results/extended.

| Instância | Status | Objetivo | LB global | Gap % | Tempo total s |
|---|---|---|---|---|---|
| game_n200_s11 | optimal | 57 | 57.0 | 0.00 | 35.749 |
| game_n200_s22 | optimal | 59 | 59.0 | 0.00 | 34.309 |
| game_n200_s33 | feasible | 63 | 62.0 | 1.59 | 61.421 |

A rodada complementar provou os ótimos 57 e 59 nas sementes 11 e 22. Na semente 33, encontrou 63 baús e bound 62, com gap de 1,59%; o ótimo pode ser 62 ou 63. A seção 3.6 apresenta uma rodada posterior dos dois solvers com o mesmo limite de 60 s.

### 3.5 Reexecução local de 50, 100 e 200 itens

Em 30/11/2026, os dois solvers foram acionados nas mesmas nove instâncias em Windows 11 com Python 3.14.3, Gurobi 13.0.3 e PySCIPOpt 6.3.0. A rodada usou uma thread, semente 0, a mesma redução de candidatos, sem warm start e limite de 10 s de otimização por instância. Os arquivos brutos, tempos e hashes estão em results/comparacao_2026-11-30. As seis alocações completas passaram pela validação independente.

| $n$ / semente | SCIP status | Baús | LB global | Gap % | Total s | Gurobi status |
|---|---|---|---|---|---|---|
| 50 / 11 | Ótimo | 14 | 14.0 | 0.0 | 0.162 | Licença (10010) |
| 50 / 22 | Ótimo | 16 | 16.0 | 0.0 | 0.126 | Licença (10010) |
| 50 / 33 | Ótimo | 17 | 17.0 | 0.0 | 0.142 | Licença (10010) |
| 100 / 11 | Ótimo | 29 | 29.0 | 0.0 | 1.926 | Licença (10010) |
| 100 / 22 | Ótimo | 29 | 29.0 | 0.0 | 1.529 | Licença (10010) |
| 100 / 33 | Ótimo | 31 | 31.0 | 0.0 | 1.857 | Licença (10010) |
| 200 / 11 | Tempo limite | - | - | - | 10.710 | Licença (10010) |
| 200 / 22 | Tempo limite | - | - | - | 10.664 | Licença (10010) |
| 200 / 33 | Tempo limite | - | - | - | 10.424 | Licença (10010) |

SCIP reproduziu os seis ótimos de 50 e 100 itens. Em 200 itens, atingiu o limite de 10 s sem incumbente nem limitante global finito. A seção 3.4 registra os resultados de 60 s obtidos no ambiente original. O Gurobi retornou erro 10010 nos nove casos antes de resolver os modelos. A seção 3.6 registra a comparação após a ativação da licença acadêmica.

### 3.6 Comparação com a licença acadêmica

A primeira apresentação mostrou os resultados do piloto. Com a licença restrita do Gurobi, a comparação com o SCIP ficou limitada às instâncias de 20 itens. Entre a apresentação e a entrega, ativamos a licença acadêmica do Gurobi e executamos os dois solvers nas mesmas nove instâncias de 50, 100 e 200 itens. O repositório e o pacote de entrega incluem o código e os resultados atualizados dessa rodada.

Os testes ocorreram no ambiente Windows descrito na seção 3.5, com limite de 60 s de otimização por instância para cada solver. Cada execução usou uma thread, semente 0, a mesma redução de candidatos e nenhum warm start. A tabela registra uma medição por método e instância. O tempo total inclui construção, otimização e extração.

| $n$ / semente | Gurobi: status / baús / LB / gap / tempo | SCIP: status / baús / LB / gap / tempo |
|---|---|---|
| 50 / 11 | Ótimo / 14 / 14 / 0.00% / 0.095 s | Ótimo / 14 / 14 / 0.00% / 0.154 s |
| 50 / 22 | Ótimo / 16 / 16 / 0.00% / 0.073 s | Ótimo / 16 / 16 / 0.00% / 0.171 s |
| 50 / 33 | Ótimo / 17 / 17 / 0.00% / 0.087 s | Ótimo / 17 / 17 / 0.00% / 0.147 s |
| 100 / 11 | Ótimo / 29 / 29 / 0.00% / 0.552 s | Ótimo / 29 / 29 / 0.00% / 1.854 s |
| 100 / 22 | Ótimo / 29 / 29 / 0.00% / 0.588 s | Ótimo / 29 / 29 / 0.00% / 1.735 s |
| 100 / 33 | Ótimo / 31 / 31 / 0.00% / 0.616 s | Ótimo / 31 / 31 / 0.00% / 1.974 s |
| 200 / 11 | Ótimo / 57 / 57 / 0.00% / 3.600 s | Ótimo / 57 / 57 / 0.00% / 20.518 s |
| 200 / 22 | Ótimo / 59 / 59 / 0.00% / 4.590 s | Ótimo / 59 / 59 / 0.00% / 22.002 s |
| 200 / 33 | Ótimo / 62 / 62 / 0.00% / 4.479 s | Factível / 63 / 62 / 1.59% / 60.518 s |

Nesta rodada, Gurobi certificou 9 ótimos e SCIP certificou 8. Os valores objetivos coincidiram nos 8 casos com ótimo certificado por ambos.
Gurobi registrou menor tempo total em 8 dos 8 casos com ótimo certificado pelos dois solvers. A comparação descreve esta rodada e esta família de instâncias.
Em 200/33, os resultados foram Gurobi Ótimo / 62 / 62 / 0.00% / 4.479 s e SCIP Factível / 63 / 62 / 1.59% / 60.518 s.

As 18 alocações completas passaram pela validação independente. Os logs, saídas e hashes das instâncias estão em results/comparacao_academica_60s.

## 4. Método de Solução Alternativo

### 4.1 FFD adaptado

A escolha deriva da simplicidade e rapidez do FFD clássico (Dósa, 2007), adaptado para as mesmas regras dos solvers. O FFD é uma heurística construtiva. Parte de uma alocação vazia e decide onde colocar cada item. Como extensão de busca local, seria possível tentar esvaziar um baú movendo seus itens para outros recipientes e validando capacidade e conflitos. A busca tabu seria outra extensão possível para explorar soluções além de ótimos locais. Os experimentos deste relatório avaliam o FFD adaptado. Primeiro ordenar os itens por tamanho decrescente, com desempate pela posição original. Para cada item, percorrer baús abertos na ordem de abertura, verificando carga e incompatibilidade com todos os ocupantes. Usar o primeiro factível. Se nenhum servir, abrir o maior baú disponível que comporte o item; desempatar pela posição na entrada. Se nenhum puder abrir, retornar heuristic_failed e nenhuma solução parcial como limite superior.

Abrir os maiores primeiro evita consumir muitos recipientes pequenos, mas não garante êxito com inventário finito. Exemplo: itens $[4,3,3]$ e baús $[6,4]$, sem conflitos. FFD coloca 4 no baú 6 e 3 no baú 4, restando um 3 sem lugar. Existe solução com os dois itens de tamanho 3 no baú de capacidade 6 e o item de tamanho 4 no baú de capacidade 4. Portanto falha gulosa não prova infactibilidade. Em baús uniformes de 10, $[6,5,3,2,2,2]$ leva FFD a três recipientes, embora $[6,2,2]$ e $[5,3,2]$ provem ótimo dois.

Na implementação direta, ordenar custa $O(n\log n + m\log m)$. As varreduras de baús e seus ocupantes totalizam $O(n^2+nm)$ no pior caso, usando consulta de conflitos em conjunto hash. A preparação de $E$ por categorias custa $O(n^2)$ e ocorre na leitura, antes da cronometragem dos algoritmos. Memória adicional é $O(n+m+\vert E\vert)$. Não se atribui à variante o bound $\frac{11}{9}$ do FFD clássico.

### 4.2 Qualidade e tempo observados

FFD produziu soluções válidas nas 12 instâncias. A comparação abaixo usa ótimo provado de SCIP (piloto até 100 itens; execuções de 60 s para 200, incluindo os ótimos certificados por Gurobi). Quando não há ótimo, a referência é apenas o limitante inferior de volume $(\mathrm{LB})$. Com $H$ baús na solução do FFD, usamos o excesso em relação ao ótimo $(\mathrm{OPT})$ e a distância ao limitante inferior, ambos em porcentagem.

$$
\mathrm{Excesso}\;(\%)=100\,\frac{H-\mathrm{OPT}}{\mathrm{OPT}} \qquad \mathrm{Dist\hat{a}ncia}\;(\%)=100\,\frac{H-\mathrm{LB}}{\mathrm{LB}}
$$

Estes números não são o gap nativo de solver.

| $n$ / seed | FFD $H$ | Referência | Tipo | Excesso ou distância (%) | Tempo FFD ms |
|---|---|---|---|---|---|
| 20 / 11 | 8 | 8 | ótimo | 0.00 | 0.062 |
| 20 / 22 | 6 | 5 | ótimo | 20.00 | 0.055 |
| 20 / 33 | 7 | 7 | ótimo | 0.00 | 0.076 |
| 50 / 11 | 15 | 14 | ótimo | 7.14 | 0.108 |
| 50 / 22 | 16 | 16 | ótimo | 0.00 | 0.114 |
| 50 / 33 | 17 | 17 | ótimo | 0.00 | 0.114 |
| 100 / 11 | 30 | 29 | ótimo | 3.45 | 0.454 |
| 100 / 22 | 29 | 29 | ótimo | 0.00 | 0.258 |
| 100 / 33 | 31 | 31 | ótimo | 0.00 | 0.238 |
| 200 / 11 | 58 | 57 | ótimo | 1.75 | 3.121 |
| 200 / 22 | 60 | 59 | ótimo | 1.69 | 1.523 |
| 200 / 33 | 63 | 62 | ótimo | 1.61 | 0.904 |

No piloto, FFD coincide com o ótimo em seis das nove instâncias de até 100 itens. Perde um baú em 20/22, 50/11 e 100/11: excesso relativo de 20%, 7,14% e 3,45%, respectivamente. Nas três instâncias de 200 itens, os excessos do FFD sobre o ótimo foram de 1,75%, 1,69% e 1,61%, respectivamente. Na semente 33, a rodada acadêmica certificou o ótimo de 62 baús, frente aos 63 do FFD. Esses resultados indicam rapidez útil para interação em jogo, mas não garantem desempenho em inventários apertados ou grafos de conflito diferentes.

O tempo FFD observado é inferior a 4 ms nas 12 instâncias, incluindo ordenação e empacotamento. A validação final da heurística é posterior à medida, enquanto o total dos solvers inclui extração/validação; leitura e serialização ficam fora de ambos. A diferença de escopo é explicitada para evitar falsa precisão. Uma comparação estatística exigiria repetir medições, controlar aquecimento de bibliotecas e variar classes de instâncias. Sem warm start, o solver pode não achar incumbente em 10 s, mesmo existindo uma solução gulosa imediata.

## 5. Conclusão

A implementação concretiza o tema com um modelo binário de empacotamento, duas interfaces de solver, heurística adaptada e validação independente. No piloto, ambos os solvers concordam nos três casos de 20 itens; SCIP prova o ótimo em todos os casos de até 100. A extensão de 60 s prova dois ótimos adicionais em 200 itens e obtém uma solução factível no terceiro caso, com gap de 1,59%. A heurística é rápida e factível na família sintética usada, mas apresenta perdas conhecidas e pode falhar em outras entradas factíveis.

A rodada acadêmica de 60 s completou a comparação em 50, 100 e 200 itens. O ótimo de 62 baús certificado pelo Gurobi na semente 33 de 200 itens mostra que é possível economizar um baú em relação às soluções factíveis do SCIP e do FFD nessa instância. Os dados sintéticos, uma única família de conflitos por categoria e uma medição por método e instância limitam a generalização.

O aprendizado central é distinguir formulação de algoritmo, solução factível de prova de ótimo, falha gulosa de infactibilidade e bound global de relaxação inicial. A redução segura de candidatos mostra como explorar dominância sem alterar o problema. Como evolução, propõem-se warm start igual nos dois solvers, variáveis de presença de categoria para reduzir restrições, estoques mais apertados, conflitos individuais aleatórios e dados de uma aplicação validada. Recursos geométricos ou tipos de baú exigiriam rever a prova de redução.

### Referências

BACCI, T.; NICOLOSO, S. **On the benchmark instances for the Bin Packing with Conflicts**. [S. l.]: arXiv, 2017. Preprint arXiv:1706.03526. Disponível em: https://arxiv.org/abs/1706.03526. Acesso em: 30 nov. 2026.

DÓSA, G. The tight bound of first fit decreasing bin-packing algorithm is $\mathrm{FFD}(I)\leq \frac{11}{9}\,\mathrm{OPT}(I)+\frac{6}{9}$. In: CHEN, B.; PATERSON, M.; ZHANG, G. (ed.). **Combinatorics, Algorithms, Probabilistic and Experimental Methodologies**. Berlin: Springer, 2007. p. 1–11. (Lecture Notes in Computer Science, v. 4614). DOI: 10.1007/978-3-540-74450-4_1.

FERNANDES MURITIBA, A. E.; IORI, M.; MALAGUTI, E.; TOTH, P. Algorithms for the bin packing problem with conflicts. **INFORMS Journal on Computing**, [S. l.], v. 22, n. 3, p. 401–415, 2010. DOI: 10.1287/ijoc.1090.0355.

GUROBI OPTIMIZATION. **Python Model Class Reference**. [S. l.]: Gurobi Optimization, [2026]. Disponível em: https://docs.gurobi.com/projects/optimizer/en/current/reference/python/model.html. Acesso em: 30 nov. 2026.

PYSCIPOPT. **Model API**. [S. l.]: PySCIPOpt, [2026]. Disponível em: https://pyscipopt.readthedocs.io/en/stable/api/model.html. Acesso em: 30 nov. 2026.
