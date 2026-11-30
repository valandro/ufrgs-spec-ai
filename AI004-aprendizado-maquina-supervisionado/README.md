# IA004 — Aprendizado de Máquina Supervisionado

Especialização em IA Avançada · UFRGS · 2026/2

Este arquivo reúne o contexto da disciplina e do trabalho prático, para servir de referência rápida durante o desenvolvimento. A fonte oficial é o enunciado em PDF distribuído no Moodle.

## Trabalho prático — Pipeline de Modelagem Preditiva

Pipeline completo de aprendizado supervisionado: EDA → pré-processamento → modelagem → avaliação estatística → comunicação (model card + vídeo).

- **Grupos:** até 3 integrantes
- **Problema:** classificação ou regressão supervisionada
- **Ambiente:** Python 3.x em Google Colab. AutoML e bibliotecas que abstraem o pipeline (PyCaret, H2O etc.) **não são permitidos**

### Competências avaliadas

- Entender os dados antes de modelar (EDA baseada em evidências)
- Preparar os dados sem vazamento de informação entre treino e teste
- Aplicar e comparar algoritmos supervisionados vistos em aula
- Avaliar com rigor: validação cruzada e testes estatísticos
- Comunicar resultados de forma clara e reprodutível

## Requisitos do dataset

- [ ] Estruturado (tabela)
- [ ] Mínimo de **500 instâncias** e **8 atributos**
- [ ] Atributos numéricos **e** categóricos (só numéricos exige justificativa)
- [ ] Valores faltantes reais, ou possibilidade de simulá-los
- [ ] Domínio aplicado (saúde, finanças, comportamento, engenharia...). Datasets sintéticos didáticos não são aceitos
- [ ] De preferência não sigiloso, pois o notebook precisa rodar do início ao fim
- [ ] Registrar a escolha (fonte + justificativa + link) na primeira aula após a abertura do trabalho

## Cronograma

| Etapa | Prazo | Peso |
|---|---|---|
| Entrega parcial | **01/12/2026** (antes da aula 8) | 15% |
| Atendimento de dúvidas | 10/12/2026 (aula 12) | — |
| Entrega final | **18/12/2026** | 25% |

## Entrega parcial (15%)

Um único notebook (Colab ou `.ipynb`) que execute sem erros do início ao fim. Ainda **não** exige seleção formal de atributos, `Pipeline` do sklearn nem otimização de hiperparâmetros.

1. **Carregamento e visão geral:** shape, tipos, faltantes, distribuição do target, descrição do problema e dos atributos
2. **EDA:** análise univariada e bivariada (cada atributo vs. target), com teste estatístico interpretado (ex.: Mann-Whitney U para numéricos, Qui-quadrado para categóricos)
3. **Pré-processamento:** split estratificado **antes** de qualquer transformação. Imputação, encoding e escalonamento justificados pela EDA
4. **Modelagem inicial:** ≥ 3 algoritmos, validação cruzada (k ≥ 5) e/ou holdout repetido, métricas como média ± desvio padrão, verificação de overfitting (treino vs. validação)
5. **Discussão:** melhor modelo e por quê, se a EDA se confirmou, o que será melhorado na entrega final

| Critério | Peso |
|---|---|
| EDA univariada com visualizações interpretadas | 15% |
| EDA bivariada com teste estatístico e interpretação | 20% |
| Pré-processamento correto (split antes do fit, sem leakage) | 25% |
| Modelos com validação cruzada (≥ 3 algoritmos, métricas completas) | 30% |
| Discussão crítica dos resultados | 10% |

## Entrega final (25%)

É uma **evolução** da parcial (mesmo split, mesmas decisões de pré-processamento), incorporando as aulas 10 a 14.

1. **Notebook revisado** à luz da discussão e dos novos conteúdos
2. **Pipeline anti-leakage:** pré-processamento + seleção de atributos + modelo em um único `Pipeline` do sklearn, usado dentro da CV (nenhum `fit` nos dados de validação de cada fold)
3. **Seleção de atributos:** ≥ 2 métodos comparados (ex.: Mutual Information, RFE, importância por Random Forest), com decisão justificada
4. **Comparação estatística:** ≥ 5 algoritmos via CV, Teste de Friedman + pelo menos um teste pareado (Wilcoxon signed-rank ou t-test pareado) entre os dois melhores, com interpretação além do p-valor
5. **Otimização de hiperparâmetros:** `GridSearchCV` ou `RandomizedSearchCV` sobre o `Pipeline` do melhor modelo, sempre com CV (nunca no teste)
6. **Avaliação final no teste:** uma única vez, com métricas completas e verificação de overfitting
7. **Model card em português (PDF):** dataset, pipeline e metodologia, modelo e parâmetros, métricas, limitações e considerações éticas. Segue o framework de Mitchell et al. ([arXiv:1810.03993](https://arxiv.org/abs/1810.03993)). Template no Moodle
8. **Vídeo de até 5 minutos:** motivação, decisões metodológicas, comparação dos modelos, resultados e conclusões. Todos os integrantes participam. O vídeo é compartilhado com a turma

| Critério | Peso |
|---|---|
| Pipeline completo anti-leakage | 20% |
| Seleção de atributos (≥ 2 métodos justificados) | 15% |
| Comparação estatística (Friedman + pairwise + interpretação) | 15% |
| Otimização de hiperparâmetros via CV | 20% |
| Model card completo com limitações e ética | 15% |
| Vídeo (metodologia explicada + resultados) | 15% |

### Bônus (opcionais)

- **+5%:** dashboard interativa em HTML que carrega o modelo serializado e faz predições a partir de valores digitados
- **+3%:** análise de calibração (curva de calibração + Brier score)

## Requisitos técnicos (valem para as duas entregas)

- [ ] **Reprodutibilidade:** seed fixa para todo elemento aleatório (ex.: `SEED = 42`). O notebook roda com *Kernel > Restart & Run All*
- [ ] **Split único:** feito na parcial com `stratify=y` (classificação) e reutilizado na final. Refazer o split invalida a comparação
- [ ] **Sem data leakage:** nenhum `fit` em teste ou em validação. Na parcial, garantido manualmente. Na final, via `Pipeline`
- [ ] **Validação cruzada:** `StratifiedKFold` (classificação) ou `KFold` (regressão), métricas como média ± desvio padrão
- [ ] **Teste é sagrado:** usado uma única vez, no fim. Toda decisão vem da CV
- [ ] **Código comentado:** explicar *por que* cada escolha foi feita, não só *o que* o código faz

## Formato de entrega (Moodle)

- Notebook (link do Colab ou `.ipynb`) **com todas as saídas executadas**
- Dataset, ou link para download
- Vídeo: link não listado do YouTube, Drive ou similar
- Model card em PDF
- Links do notebook e do vídeo podem ir em um `.txt`

## Boas práticas destacadas no enunciado

- **Comece pela EDA.** Ela justifica o escalonador, a imputação e as features escolhidas, e isso é avaliado
- **Métricas importam mais que acurácia.** Em dados desbalanceados, prefira AUC-ROC e F1 e justifique a escolha
- **Resultados negativos são válidos.** A disciplina avalia o processo, não o AUC
- **Não copie código sem adaptar.** Código idêntico entre grupos = nota zero para ambos
- **Uso de IA é permitido** como apoio (decisões metodológicas, código, gráficos, interpretação), nunca como substituto do raciocínio do grupo

---

## Escolha do dataset — análise

Datasets do domínio bancário/crédito avaliados contra os requisitos e os critérios de maior peso:

| Dataset | Tamanho | Pontos fortes | Pontos de atenção |
|---|---|---|---|
| **Bank Marketing** (UCI, Moro et al. 2014) | 41.188 × 20 (`bank-additional-full`) ou 45.211 × 16 (`ucimlrepo` id=222) | Banco real. Faltantes reais (`"unknown"`), mistura de numéricos e categóricos, ~11% de positivos. Download sem autenticação | Armadilha de leakage em `duration`. `pdays=999` é faltante estrutural. `default` é quase constante |
| **Default of Credit Card Clients** (UCI id=350, Taiwan) | 30.000 × 23 | Risco de crédito direto. O artigo original trata da precisão da probabilidade de default, o que combina com o bônus de calibração | Quase tudo numérico. Sem NaN, mas códigos não documentados (`EDUCATION` 0/5/6, `MARRIAGE` 0) podem virar faltantes |
| **Home Credit Default Risk** (Kaggle) | 307.511 × 122 | O mais próximo de um credit scoring real, com muitos faltantes e ~8% de default | Pesado para o Colab (exige subamostra). O Kaggle exige token, o que atrapalha o *Run All* |
| **German Credit** (UCI id=144) | 1.000 × 20 | Leve, com matriz de custo e atributos sensíveis (bom para a seção de ética) | Muito usado. Teste pequeno (~200 linhas). Faltantes precisam ser simulados |
| **Give Me Some Credit** (Kaggle) | 150.000 × 10 | Faltantes reais (`MonthlyIncome` ~20%) | Só numérico, poucos atributos |

**Evitar:** Credit Card Fraud da ULB (features anonimizadas por PCA, sem interpretação), PaySim (sintético) e Bank Customer Churn do Kaggle (origem duvidosa).

### Recomendação: Bank Marketing

- **Leakage como argumento central:** `duration` (duração da ligação) só existe depois que o resultado é conhecido. Mostrar na EDA que ela domina o modelo e justificar a remoção demonstra exatamente o que o critério de pré-processamento avalia
- **Imputação com decisão real:** tratar `"unknown"` como categoria própria (a ausência é informativa) ou imputar a moda, e comparar as duas opções
- **Custo computacional viável:** aguenta 5+ modelos com `StratifiedKFold(5)` + GridSearch no Colab (para SVM com kernel, use `LinearSVC` ou subamostra)
- **Model card rico:** atributos sensíveis (`age`, `marital`), limitação temporal (dados de 2008–2010, durante a crise financeira, com variáveis macroeconômicas que o split aleatório não respeita) e paralelo com a LGPD art. 20 (revisão de decisões automatizadas)

**Alternativa:** Default of Credit Card Clients, se o objetivo for o bônus de calibração e um problema de risco de crédito propriamente dito.

**Métricas sugeridas:** ROC-AUC como métrica principal da comparação estatística, com PR-AUC e F1 como complementares. Para o desbalanceamento, prefira `class_weight='balanced'`. SMOTE fora de um `Pipeline` do `imblearn` é uma fonte clássica de leakage.
