---
language:
- pt
license: other  # defina a licença antes de publicar (ex.: mit, apache-2.0, cc-by-4.0)
library_name: sklearn
pipeline_tag: tabular-classification
tags:
- tabular-classification
- sklearn
- gradient-boosting
- saude
- baixo-peso-ao-nascer
- sinasc
metrics:
- roc_auc
- accuracy
- precision
- recall
- f1
model-index:
- name: risco-baixo-peso-sinasc-rs-2024
  results:
  - task:
      type: tabular-classification
      name: Risco de baixo peso ao nascer
    dataset:
      type: sinasc-rs-2024
      name: SINASC 2024 — mães residentes no RS (treino, validação cruzada)
      split: train
    metrics:
    - type: roc_auc
      value: 0.6563
      name: AUC-ROC (validação cruzada estratificada, 5 folds)
  - task:
      type: tabular-classification
      name: Risco de baixo peso ao nascer
    dataset:
      type: sinasc-rs-2024
      name: SINASC 2024 — mães residentes no RS (teste)
      split: test
    metrics:
    - type: accuracy
      value: 0.91
      name: Acurácia (limiar 0,5)
    - type: precision
      value: 0.66
      name: Precisão da classe baixo peso (limiar 0,5)
    - type: recall
      value: 0.16
      name: Recall da classe baixo peso (limiar 0,5)
    - type: f1
      value: 0.26
      name: F1 da classe baixo peso (limiar 0,5)
---

# Model Card — Risco de baixo peso ao nascer (SINASC RS 2024)

Modelo de Gradient Boosting que estima a probabilidade de um bebê nascer com baixo peso (menos de 2.500 g) a partir de informações disponíveis no pré-natal. Ele tem AUC-ROC de 0,656 na validação cruzada e foi desenvolvido como trabalho final da disciplina IA004 (UFRGS). Não foi validado para uso clínico.

> Itens marcados como **[pendente]** dependem da correção da seção 6 do notebook (avaliação final no teste).

## Model Details

### Model Description

O modelo é um `Pipeline` do scikit-learn com três etapas, ajustadas só com dados de treino:

1. **Seleção de atributos** (`SeletorDeAtributos`, classe própria): ranking por RFE (eliminação recursiva com Regressão Logística balanceada), mantendo os *k* = 15 atributos mais bem colocados.
2. **Pré-processamento** (`ColumnTransformer`): mediana e `StandardScaler` nas numéricas; indicador de valor faltante em `IDADEPAI` e `MESPRENAT`; categoria "faltante" e one-hot nas categóricas.
3. **Classificador**: `GradientBoostingClassifier`.

A saída é a probabilidade da classe 1 (baixo peso ao nascer).

- **Developed by:** Lucas Valandro da Rocha (IA004 — Aprendizado de Máquina Supervisionado, UFRGS, 2026/2)
- **Model type:** classificação binária em dados tabulares
- **Language(s):** documentação em português; os dados são códigos da declaração de nascido vivo
- **License:** a definir
- **Finetuned from model:** não se aplica (treinado do zero)

### Model Sources

- **Repository:** [github.com/valandro/ufrgs-spec-ai](https://github.com/valandro/ufrgs-spec-ai), pasta `AI004-aprendizado-maquina-supervisionado`
- **Notebook:** `entrega_final_lucas_valandro.ipynb`
- **Arquivo do modelo:** `modelo_final.joblib` (0,3 MB, o Pipeline inteiro)

## Uses

### Direct Use

Apoiar a triagem de gestantes no pré-natal, ordenando-as pelo risco estimado de baixo peso ao nascer, para priorizar acompanhamento mais próximo. O modelo é um apoio à decisão de um profissional de saúde, não um substituto.

### Downstream Use

- Estudar quais informações do pré-natal se associam ao baixo peso ao nascer no Rio Grande do Sul.
- Servir de linha de base para modelos com mais variáveis clínicas.

### Out-of-Scope Use

- **Decidir sozinho quem recebe ou deixa de receber cuidado.** Com o limiar padrão de 0,5, o modelo deixa passar 84% dos casos de baixo peso.
- **Diagnóstico individual.** A AUC de 0,656 indica separação apenas parcial entre os grupos.
- **Outros estados, anos ou populações sem nova validação.** O modelo só viu nascimentos de mães residentes no RS em 2024.
- **Restringir acesso a serviços com base em atributos sensíveis** (raça/cor, escolaridade, ocupação).

## Bias, Risks, and Limitations

- **Poder de separação modesto:** AUC de 0,656. Informações clínicas importantes, como pressão arterial, tabagismo e estado nutricional da mãe, não estão no SINASC.
- **Recall baixo no limiar padrão:** com 0,5, o modelo sinaliza só 16% dos bebês de baixo peso do teste.
- **Atributos sensíveis:** o modelo usa `RACACORMAE`, `ESCMAE`, `OCUPACAO`, `ESTCIVMAE`, `IDADEMAE` e `RESIDE_CAPITAL`. Eles descrevem condições de vida associadas ao baixo peso; usados para ampliar cuidado, direcionam atenção a grupos de maior risco; usados para restringir, reproduziriam desigualdades.
- **Desempenho por grupo não medido [pendente]:** não se sabe se o modelo erra mais para algum grupo de raça/cor, escolaridade ou local de residência.
- **Abrangência:** um estado e um ano. Mudanças na população ou no preenchimento da declaração de nascido vivo podem alterar o desempenho.
- **Gêmeos e irmãos:** bebês da mesma gestação podem estar um no treino e outro no teste, o que pode deixar a AUC levemente otimista. O efeito não foi medido.
- **Calibração não avaliada:** as probabilidades servem para ordenar gestantes, não como risco absoluto.
- **Otimização com ganho quase nulo:** AUC de 0,6563 na busca (5 folds) contra 0,6555 do modelo padrão na comparação (10 folds), com folds diferentes.

### Recommendations

- Escolher o limiar de decisão com probabilidades fora do fold no treino (`cross_val_predict`), conforme a capacidade de acompanhamento da rede de saúde, nunca olhando o teste.
- Medir AUC e recall por raça/cor, escolaridade e local de residência antes de qualquer uso.
- Avaliar a calibração (curva de calibração e Brier score).
- Revalidar com dados de outros anos antes de aplicar a nascimentos futuros.

## How to Get Started with the Model

O arquivo foi salvo com `joblib` e contém a classe própria `SeletorDeAtributos`. Para carregá-lo:

1. Use **scikit-learn 1.6.1** (a mesma versão do treino).
2. Defina a classe `SeletorDeAtributos` (seção 3.1 do notebook) antes do `joblib.load`.

```python
import joblib
import pandas as pd

# A classe SeletorDeAtributos precisa estar definida neste módulo antes do load:
# copie a célula 3.1 do notebook (classe + função preprocessador_dinamico).

modelo = joblib.load("modelo_final.joblib")

# X deve ter as 15 colunas originais, com as mesmas regras da seção 1.1 do notebook
# (faltantes como NaN; OCUPACAO no grande grupo da CBO; RESIDE_CAPITAL = "Porto Alegre" ou "interior").
X = pd.read_csv("novos_nascimentos.csv")
probabilidade = modelo.predict_proba(X)[:, 1]   # risco estimado de baixo peso
```

## Training Details

### Training Data

Microdados do [SINASC](https://opendatasus.saude.gov.br/dataset/sistema-de-informacao-sobre-nascidos-vivos-sinasc) (Sistema de Informações sobre Nascidos Vivos, Ministério da Saúde) de 2024, recortados para mães residentes no Rio Grande do Sul. O alvo, `BAIXO_PESO`, vale 1 quando o bebê nasce com menos de 2.500 g (critério da OMS).

| Conjunto | Nascimentos | Baixo peso | Uso |
| --- | --- | --- | --- |
| Treino | 89.588 | 8.898 (9,9%) | Seleção, comparação e otimização, sempre por validação cruzada |
| Teste | 22.398 | 2.224 (9,9%) | Avaliação única do modelo final |

O split estratificado 80/20 foi feito uma única vez, na Entrega Parcial (`split_indices.csv`). Colunas com informações do parto ou posteriores a ele foram removidas para evitar vazamento.

| Atributo | Tipo | Significado |
| --- | --- | --- |
| `IDADEMAE` | Numérico | Idade da mãe |
| `IDADEPAI` | Numérico | Idade do pai (muitas vezes faltante) |
| `QTDFILVIVO` | Numérico | Filhos nascidos vivos anteriores |
| `QTDFILMORT` | Numérico | Perdas fetais e abortos anteriores |
| `QTDGESTANT` | Numérico | Gestações anteriores |
| `QTDPARTNOR` | Numérico | Partos normais anteriores |
| `QTDPARTCES` | Numérico | Cesáreas anteriores |
| `MESPRENAT` | Numérico | Mês de início do pré-natal (muitas vezes faltante) |
| `ESTCIVMAE` | Categórico | Estado civil da mãe |
| `ESCMAE` | Categórico | Escolaridade da mãe |
| `RACACORMAE` | Categórico | Raça/cor da mãe |
| `OCUPACAO` | Categórico | Ocupação da mãe (grande grupo da CBO) |
| `GRAVIDEZ` | Categórico | Tipo de gravidez: única, dupla, tripla ou mais |
| `SEXO` | Categórico | Sexo do bebê |
| `RESIDE_CAPITAL` | Categórico | Mãe residente em Porto Alegre ou no interior |

### Training Procedure

#### Preprocessing

Feito dentro do Pipeline, refeito em cada fold só com a parte de treino:

- **Numéricas:** imputação pela mediana, indicador de faltante (`IDADEPAI`, `MESPRENAT`) e `StandardScaler`.
- **Categóricas:** imputação com a categoria "faltante" e one-hot.
- **Seleção:** o `SeletorDeAtributos` refaz o ranking RFE a cada ajuste. As colunas são escolhidas por `make_column_selector`, porque a lista muda de fold para fold.

#### Training Hyperparameters

- **Training regime:** CPU, precisão padrão do scikit-learn (float64)
- **Busca:** `RandomizedSearchCV`, 20 combinações, `StratifiedKFold` com 5 folds, métrica AUC-ROC, `refit=True`, `random_state=42`

| Hiperparâmetro | Espaço de busca | Escolhido |
| --- | --- | --- |
| `learning_rate` | log-uniforme entre 0,02 e 0,2 | 0,0532 |
| `n_estimators` | 100, 200, 300, 500 | 200 |
| `max_depth` | 2, 3, 4, 5 | 3 |
| `min_samples_leaf` | 1, 20, 50, 100 | 100 |
| `subsample` | 0,6; 0,8; 1,0 | 0,6 |
| `max_features` | todas; 0,5 | 0,5 |
| `selector__k` | 11, 13, 15 | 15 |

#### Speeds, Sizes, Times

- **Tamanho do arquivo:** 0,3 MB (`modelo_final.joblib`)
- **Tempo de treino:** não registrado no notebook

## Evaluation

### Testing Data, Factors & Metrics

#### Testing Data

22.398 nascimentos (20% do total, estratificado), separados na Entrega Parcial e usados uma única vez, ao final.

#### Factors

Grupos relevantes para análise: raça/cor da mãe, escolaridade, local de residência (capital ou interior) e tipo de gravidez. A análise por grupo ainda não foi feita **[pendente]**.

#### Metrics

- **AUC-ROC (principal):** mede a capacidade de ordenar os casos, sem depender do limiar nem da proporção de classes.
- **PR-AUC:** foca na classe rara; a linha de base é a prevalência (0,099).
- **Precisão, recall e F1 da classe baixo peso:** dependem do limiar de decisão.
- **Acurácia:** reportada só como referência. Quem responde sempre "não é baixo peso" acerta 90,1%.

### Results

**Comparação de algoritmos** (parâmetros padrão, validação cruzada estratificada com 10 folds no treino):

| Modelo | AUC-ROC validação | AUC-ROC treino |
| --- | --- | --- |
| **Gradient Boosting** | **0,6555 ± 0,0078** | 0,6714 |
| AdaBoost | 0,6480 ± 0,0088 | 0,6512 |
| Regressão Logística | 0,6473 ± 0,0058 | 0,6510 |
| Árvore de Decisão | 0,6366 ± 0,0079 | 0,6441 |
| Naive Bayes | 0,6216 ± 0,0107 | 0,6283 |
| Random Forest | 0,6092 ± 0,0101 | 0,9968 |
| KNN | 0,5803 ± 0,0102 | 0,8618 |

Teste de Friedman: χ² = 57,0, p ≈ 1,8 × 10⁻¹⁰. Wilcoxon entre Gradient Boosting e AdaBoost: W = 2, p = 0,006 (Gradient Boosting venceu em 9 dos 10 folds).

**Modelo final otimizado:**

| Medida | Valor | Origem |
| --- | --- | --- |
| AUC-ROC, validação cruzada | 0,6563 ± 0,0054 | Busca (5 folds) |
| AUC-ROC, treino | 0,6741 | Média dos folds da busca |
| AUC-ROC, teste | **[pendente]** | Seção 6 do notebook |
| PR-AUC, teste | **[pendente]** | Seção 6 do notebook |
| Acurácia, teste | 0,91 | Limiar 0,5 |
| Precisão (baixo peso), teste | 0,66 | Limiar 0,5 |
| Recall (baixo peso), teste | 0,16 | Limiar 0,5 |
| F1 (baixo peso), teste | 0,26 | Limiar 0,5 |

Os valores do teste com limiar 0,5 vêm do `classification_report`, arredondados para duas casas.

#### Summary

O Gradient Boosting foi o melhor dos 7 algoritmos, com diferença estatisticamente consistente, mas pequena na prática (0,0075 de AUC sobre o AdaBoost). A diferença entre treino (0,674) e validação (0,656) não indica overfitting. O desempenho é limitado pelos dados: os atributos do SINASC explicam pouco do peso ao nascer.

## Model Examination

A seleção de atributos (seção 2 do notebook) comparou três métodos:

- `GRAVIDEZ` (gestação múltipla) ficou em 1º nos três métodos e concentra 76% da importância na Random Forest.
- Em seguida, pelo posto médio dos três métodos: `MESPRENAT`, `IDADEMAE`, `IDADEPAI`, `OCUPACAO` e `SEXO`.
- Spearman entre os rankings: Mutual Information × Random Forest 0,74; Mutual Information × RFE 0,07; Random Forest × RFE 0,40.

Importância não é causalidade: `RACACORMAE` ser útil não quer dizer que a raça cause baixo peso, e sim que pode representar condições de vida e de acesso à saúde.

## Environmental Impact

- **Hardware Type:** Apple M4 (CPU, 10 núcleos), 16 GB de memória
- **Hours used:** não registrado
- **Cloud Provider / Compute Region:** não se aplica (execução local)
- **Carbon Emitted:** não medido; treino apenas em CPU, sem GPU

## Technical Specifications

### Model Architecture and Objective

Ensemble de 200 árvores de regressão de profundidade 3, ajustadas em sequência pelo gradiente da perda logística (log-loss), com taxa de aprendizado 0,0532, `subsample` 0,6 e `max_features` 0,5.

### Compute Infrastructure

#### Hardware

Apple M4, 10 núcleos (4 de desempenho e 6 de eficiência), 16 GB.

#### Software

Python 3.9.6, scikit-learn 1.6.1, pandas 2.3.3, joblib. Semente fixa `SEED = 42` em todos os elementos aleatórios.

## Citation

**BibTeX:**

```bibtex
@misc{rocha2026baixopeso,
  author       = {Lucas Valandro da Rocha},
  title        = {Risco de baixo peso ao nascer a partir do SINASC RS 2024},
  year         = {2026},
  howpublished = {Trabalho final da disciplina IA004, Especialização em IA Avançada, UFRGS},
  note         = {https://github.com/valandro/ufrgs-spec-ai}
}
```

**Dados:** Ministério da Saúde, Sistema de Informações sobre Nascidos Vivos (SINASC), 2024. OpenDataSUS.

**Framework de model card:** Mitchell, M. et al. *Model Cards for Model Reporting*. FAT\* 2019. [arXiv:1810.03993](https://arxiv.org/abs/1810.03993).

## Glossary

- **AUC-ROC:** probabilidade de o modelo dar nota maior a um caso positivo sorteado do que a um negativo sorteado.
- **PR-AUC:** área sob a curva de precisão × recall.
- **Recall:** fração dos bebês de baixo peso que o modelo sinaliza.
- **Precisão:** fração dos sinalizados que são de fato baixo peso.
- **RFE:** *Recursive Feature Elimination*, seleção que elimina atributos um a um a partir de um modelo.
- **Validação cruzada estratificada:** divisão do treino em *k* partes com a mesma proporção de classes em cada uma.

## More Information

O notebook segue o enunciado da disciplina: Pipeline anti-vazamento, seleção de atributos com três métodos, comparação de 7 algoritmos com Friedman e Wilcoxon, otimização por validação cruzada e avaliação única no teste.

## Model Card Authors

Lucas Valandro da Rocha

## Model Card Contact

Pelo repositório no GitHub: [github.com/valandro/ufrgs-spec-ai](https://github.com/valandro/ufrgs-spec-ai)
