# Entrega e rastreabilidade

| Exigência | Artefato | Situação |
|---|---|---|
| Plano de implementação e validação | PLANO_EXECUCAO.md | Concluído antes do código |
| Modelo completo | MODELO_IMPLEMENTADO.md; relatório seção 2 | Implementado |
| Solver comercial e livre | exact.py; results/pilot; results/comparacao_academica_60s | Ambos executados nos quatro tamanhos. A comparação em 50, 100 e 200 itens usou licença acadêmica, uma thread e limite de 60 s por solver |
| Método alternativo | heuristic.py | Executado nas 12 instâncias |
| Validação independente | validation.py; tests; results/tests.txt | Testes e alocações verificados |
| Dados e reprodutibilidade | instances; experiments; README | Incluídos |
| Relatório PDF em cinco seções | report/relatorio.pdf | Incluído, com limitações explícitas |
| Código + dados + relatório em ZIP | projeto_sobrevivencia.zip | Gerado por scripts/package.py |
| Duas apresentações | APRESENTACOES.md | Roteiros; realização depende do grupo |
| Aplicação distinta | Tema de inventário em jogo de sobrevivência | Apresentado ao professor, com retorno positivo relatado pelo grupo |
| Integrantes e avaliações individuais | Sem dados pessoais fornecidos | Preencher pelo grupo |

## Antes de enviar ao e-disciplinas

1. Conferir os cinco nomes do Grupo 7, transcritos dos slides da primeira apresentação, e a identificação da instituição.
2. Conferir a descrição do cenário e a identificação dos dados como sintéticos.
3. Conferir as tabelas do piloto de 20 itens e da comparação acadêmica de 50, 100 e 200 itens no PDF, incluindo os resultados com limite de tempo.
4. Conferir as duas apresentações e a autoavaliação/avaliação de pares.
5. Extrair o ZIP, instalar dependências, rodar testes e uma instância antes do envio. Enviar um único arquivo pelo canal oficial; nenhum envio é realizado automaticamente.

Os documentos antigos de contexto descrevem o estado anterior à implementação e foram mantidos como fonte. Para o estado atual, consultar README, PLANO_EXECUCAO, MODELO_IMPLEMENTADO e este checklist.
