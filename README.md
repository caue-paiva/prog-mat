# Armazenamento de recursos em jogos de sobrevivência

Implementação Python de Bin Packing com capacidades heterogêneas e conflitos. Minimiza baús utilizados e armazena todos os itens. Base: [caue-paiva/prog-mat](https://github.com/caue-paiva/prog-mat), commit `a2943f1ea499052a24b09e428c8ccc51956a7124`. Materiais originais em `contexto/` e `enunciado/`; documentação histórica preservada, enquanto o estado implementado está nos arquivos abaixo.

## Comece aqui

- `projeto/PLANO_EXECUCAO.md`: plano anterior ao código, decisões e critérios de aceitação.
- `projeto/MODELO_IMPLEMENTADO.md`: formulação efetivamente executada e demonstração da redução.
- `report/relatorio.pdf` e `report/relatorio.md`: relatório e fonte, na ordem do enunciado.
- `projeto/ENTREGA.md`: checklist e limitações conhecidas.
- `projeto/APRESENTACOES.md`: roteiros das duas apresentações.
- `src/survival_packing/`: implementação; `tests/`: testes independentes.
- `instances/`: 12 entradas sintéticas (20, 50, 100, 200 itens; sementes 11, 22, 33).
- `results/pilot/`: execução original, incluindo a comparação dos solvers em 20 itens.
- `results/comparacao_academica_60s/`: comparação entre Gurobi e SCIP em 50, 100 e 200 itens, com resultados, logs, ambiente e CSV.

## Instalação

Python 3.10 ou superior. Ambiente testado: Python 3.12. Solvers opcionais para permitir executar FFD sem licença ou dependência externa.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e '.[solvers,test,report]'
python -m pytest -q
```

A instalação de gurobipy não garante licença suficiente para todos os modelos. Configurar uma licença acadêmica apropriada conforme a documentação oficial do Gurobi. Não colocar arquivos de licença no pacote ou no Git. Sem licença/dependência, a execução registra `unavailable`; erros de implementação ficam como `error`.

## Executar

```bash
survival-packing solve instances/game_n20_s11.json --method ffd --out results/local_ffd.json
survival-packing solve instances/game_n20_s11.json --method scip --time-limit 10 --out results/local_scip.json
survival-packing solve instances/game_n20_s11.json --method gurobi --time-limit 10 --out results/local_gurobi.json
survival-packing validate instances/game_n20_s11.json results/local_scip.json
# Reproduzir o piloto sem sobrescrever os resultados entregues:
survival-packing benchmark --instances instances --out results/reproduction --time-limit 10
# Rodar um novo benchmark de 60 s com licença acadêmica ativa:
survival-packing benchmark --instances instances --out results/reproducao_60s --methods gurobi scip --time-limit 60
```

Alternativa sem instalar o pacote: `PYTHONPATH=src python -m survival_packing.cli ...` (Linux/macOS). `--no-reduction` mantém todo o inventário nos modelos e permite aferir a redução; não comparar seu tempo diretamente com uma execução reduzida sem identificar a diferença.

`generate --out instances` recria os dados determinísticos. Faça isso em outra pasta se tiver editado as instâncias. `benchmark` recusa diretório de saída não vazio e grava cada resultado imediatamente. A ordem das instâncias é lexicográfica, fixa. Uma medição por instância/método; as três sementes representam instâncias diferentes, não repetições do mesmo tempo. O piloto não é um estudo estatístico de desempenho.

## Código e material da disciplina

- `exact.py` usa as variáveis binárias de alocação `x[i, j]` e de uso `y[j]` do Bin Packing da Aula 05. O vínculo entre carga e uso do baú segue a ideia de ativação da Aula 06. Gurobi e SCIP recebem a mesma formulação, incluindo os pares incompatíveis.
- `heuristic.py` segue a ordem do slide 3 da Apresentação 2. Ordena os itens do maior para o menor, tenta o primeiro baú já aberto que aceite o item e, se necessário, abre o maior baú ainda disponível.
- `validation.py` confere a alocação a partir dos itens e baús da instância. As métricas em `results/` registram as rodadas usadas nos slides e no relatório, com os respectivos ambientes e limites de tempo.

## Dados e resultados

Ver `instances/game_n20_s11.json` como exemplo completo. `items` tem `id`, `size` inteiro positivo em UA, `category`; `chests` tem `id`, `capacity`; regras simétricas em `incompatible_categories`, ou conflitos adicionais de IDs em `conflicts`. O estoque é finito. Ausência de regra significa compatibilidade. Capacidades e tamanhos inteiros até 10^9; dados fracionários devem ser escalados antes da leitura. Unidades geométricas não são modeladas.

JSON de saída: status, objetivo, alocações, cargas, bound global, gap nativo (fração), gap comum (porcentagem), tempos, parâmetros, versão e flag de validação. `objective: null` não equivale a zero. O campo `raw_status` preserva a causa de término. `feasible` pode vir de limite de tempo; `no_solution` não prova infactibilidade. `heuristic_failed` significa que a heurística não produziu alocação completa. Para resultados sem solução não execute `validate`.

O tempo total dos solvers inclui construção, otimização, extração e validação da solução. No FFD, a medida cobre a ordenação, o empacotamento e o cálculo do limite inferior por volume. A validação final fica fora da medida do FFD. Os limites de 10 e 60 segundos se aplicam à etapa de otimização dos solvers.

## Relatório e pacote

```bash
python report/build_report.py
python scripts/package.py
```

O PDF é gerado a partir de `report/relatorio.md`, que inclui a análise da rodada com licença acadêmica. `report/update_source.py` é o gerador histórico do piloto e da extensão, e sobrescreve esse Markdown. O pacote final inclui código, dados e relatório.
