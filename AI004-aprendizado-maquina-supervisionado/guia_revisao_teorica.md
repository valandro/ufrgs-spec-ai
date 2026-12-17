# Guia de revisão teórica — Entrega Final IA004

Dec 17, 2026 · @Lucas

Todo o notebook gira em torno de uma ideia: **estimar com honestidade como o modelo vai se sair em dados que ele nunca viu**. Cada técnica abaixo existe para proteger essa estimativa: o Pipeline contra vazamento, a validação cruzada contra a sorte de uma única divisão, os testes estatísticos contra diferenças aparentes e o teste único contra decisões tomadas olhando a resposta.

## Mapa do notebook

| Seção | O que faz | Conceitos para revisar |
| --- | --- | --- |
| 1 | Carrega o split da parcial e reconstrói o `X_train` original | Vazamento de dados; reprodutibilidade |
| 2 | Compara MI, Random Forest e RFE e escolhe uma lista | Seleção filter, embedded e wrapper; correlação de Spearman |
| 3 | Monta o Pipeline seleção → pré-processamento → modelo | Pipeline; `ColumnTransformer`; fit e transform |
| 4.1 | Compara 7 algoritmos em 10 folds | Validação cruzada estratificada; métricas; overfitting |
| 4.2 | Friedman e Wilcoxon | Testes não paramétricos pareados; comparações múltiplas |
| 5 | Busca aleatória de hiperparâmetros do Gradient Boosting | `RandomizedSearchCV`; boosting; regularização |
| 6 | Avalia o modelo final no teste | Teste único; limiar de decisão; calibração |
| Model card | Documenta o modelo | Framework de Mitchell et al. (2019) |

## Vazamento de dados e Pipeline

**O problema:** se qualquer informação dos dados de validação ou de teste entra no ajuste do modelo, a nota estimada fica otimista. O modelo parece melhor no papel do que será na prática. Isso é *data leakage*.

**Fit × transform é a chave.** Todo transformador do scikit-learn tem dois momentos:

- `fit` **aprende** algo dos dados: a mediana para imputar, a média e o desvio do `StandardScaler`, as categorias do one-hot, o ranking da seleção de atributos.
- `transform` **aplica** o que foi aprendido, sem aprender nada novo.

A regra é: `fit` só nos dados de treino; nos dados de validação e teste, só `transform`.

**Por que o Pipeline resolve.** O `Pipeline` encadeia transformadores e modelo num único objeto. Quando a validação cruzada chama `pipeline.fit()` na parte de treino de um fold, **todos** os passos são ajustados só com aquela parte. Na validação do fold, só `transform` e `predict`. Não dá para errar a ordem manualmente.

*Diagram: Em cada fold, o Pipeline só aprende com a parte de treino (Pipeline dentro de um fold da validação cruzada · 3 passos, fit em cima e transform embaixo)*

Os passos de cima são os únicos que aprendem; os de baixo só reaplicam o que foi aprendido. Nenhuma linha de validação ou de teste chega à linha de cima.

**Dois níveis de vazamento que o notebook evitou:**

1. **Pré-processamento fora da CV (leve).** O `X_train_prep` da parcial foi escalado com média e desvio do treino inteiro, que inclui as linhas de validação de cada fold. Por isso a seção 1.1 reconstrói o `X_train` **original** e deixa o Pipeline refazer o fit em cada fold.
2. **Seleção de atributos fora da CV (grave).** Escolher atributos olhando o treino inteiro e depois validar com esses mesmos dados é um vazamento clássico (Ambroise e McLachlan, 2002): a seleção já “viu” as linhas de validação. Por isso o `SeletorDeAtributos` fica **dentro** do Pipeline e refaz o ranking em cada fold. A seção 3.3 mostra que cada fold escolheu a própria lista.

**Peças do Pipeline do notebook:**

- `SeletorDeAtributos`: transformador próprio (herda de `BaseEstimator` e `TransformerMixin`). No `fit`, calcula o ranking e guarda os *k* melhores em `atributos_`; no `transform`, devolve só essas colunas.
- `ColumnTransformer`: aplica um tratamento às numéricas e outro às categóricas. Como a lista de colunas muda a cada fold, ele usa `make_column_selector` com uma expressão regular, que escolhe as colunas no momento do fit.

**Armadilha:** o vazamento não gera erro nem aviso. A única defesa é a estrutura do código. É por isso que o enunciado dá 20% da nota ao Pipeline.

**Analogia:** num modelo de risco de crédito, normalizar a renda com a média de clientes que ainda vão chegar no futuro é usar informação que o banco não teria no dia da decisão.

## Validação cruzada estratificada

**O problema:** uma única divisão treino/validação dá uma nota que depende da sorte de quais linhas caíram em cada lado. Não dá para saber se 0,656 é o modelo ou o acaso.

**Como funciona o k-fold:** o treino é dividido em *k* partes (folds). O modelo é treinado *k* vezes; em cada uma, um fold fica de fora para validação e os outros *k* − 1 treinam. Resultado: *k* notas, reportadas como **média ± desvio padrão**. A média estima o desempenho; o desvio mostra o quanto ele varia de uma amostra para outra.

**Por que estratificada:** com 9,9% de positivos, um fold aleatório pode ficar com 8% ou 12% de baixo peso, e a nota oscila por causa disso, não do modelo. O `StratifiedKFold` mantém os mesmos 9,9% em todos os folds.

**Por que 10 folds na seção 4 (e 5 na busca):**

| Escolha | Ganha | Perde |
| --- | --- | --- |
| 5 folds | Metade do tempo; folds de validação maiores (\~17,9 mil linhas) | Só 5 pares para o Wilcoxon: o menor p possível é 0,0625, e o teste nunca rejeita a 5% |
| 10 folds | 10 pares (menor p possível: 0,002); estimativa mais estável | Dobro do tempo; folds de validação menores (\~9 mil linhas, \~890 positivos) |

Na busca da seção 5, são 20 candidatos × folds: 5 folds mantêm o custo viável, e ali não há teste pareado.

**Alternativas:** `RepeatedStratifiedKFold` (repete o k-fold com sorteios diferentes; estimativa mais estável, custo multiplicado); holdout repetido; `GroupKFold` (quando linhas são dependentes, como gêmeos da mesma mãe, para que fiquem no mesmo fold).

**Armadilha:** os folds não são independentes. Com 10 folds, dois treinos quaisquer compartilham \~89% das linhas. Os testes estatísticos assumem independência, então seus p-valores tendem a ser otimistas. O teste t corrigido de Nadeau e Bengio (2003) ajusta a variância para isso.

## Métricas para classes desbalanceadas

**O problema:** com 9,9% de positivos, um “modelo” que sempre responde “não é baixo peso” acerta 90,1%. A acurácia de 0,909 de todos os modelos quase não passa disso: ela mede o tamanho da classe majoritária, não a qualidade do modelo.

**A matriz de confusão** é a base de tudo. Com um limiar (por padrão, 0,5), cada nascimento cai num de quatro grupos: verdadeiro positivo (VP), falso positivo (FP), verdadeiro negativo (VN) e falso negativo (FN).

| Métrica | Fórmula | Pergunta que responde | Modelo final no teste |
| --- | --- | --- | --- |
| Precisão | VP / (VP + FP) | Dos sinalizados, quantos eram mesmo baixo peso? | 0,66 |
| Recall (sensibilidade) | VP / (VP + FN) | Dos bebês de baixo peso, quantos o modelo pegou? | 0,16 |
| F1 | Média harmônica de precisão e recall | Equilíbrio entre as duas | 0,26 |

Essas três dependem do limiar. O recall de 0,16 não é uma propriedade do modelo, e sim do limiar de 0,5 aplicado a ele.

**AUC-ROC (métrica principal do notebook):** a curva ROC mostra a taxa de verdadeiros positivos contra a de falsos positivos para **todos** os limiares. A área sob ela tem uma leitura direta: é a probabilidade de o modelo dar uma nota maior a um bebê de baixo peso sorteado do que a um bebê de peso normal sorteado. 0,5 é sorteio; 1,0 é separação perfeita. Com 0,656, o modelo ordena corretamente cerca de 2 em cada 3 pares. Como não depende do limiar nem da proporção de classes, é boa para **comparar modelos**.

**PR-AUC (precisão × recall):** a área sob a curva de precisão contra recall. A linha de base não é 0,5, e sim a prevalência (0,099). Ela dá mais peso ao que acontece na classe rara, por isso o notebook a usou para desempatar as listas de atributos na seção 2.6.

**Armadilha:** a ROC pode parecer razoável mesmo quando a precisão é baixa, porque a taxa de falsos positivos se dilui entre os muitos negativos. Em classes raras, olhe sempre as duas curvas.

**Analogia:** em detecção de fraude, 99,9% de acurácia não significa nada se a fraude é 0,1% das transações. O que importa é quantas fraudes foram pegas (recall) e quantos clientes legítimos foram bloqueados (precisão).

## Pré-processamento

O pré-processamento repete as decisões da Entrega Parcial, agora dentro do Pipeline. Cada passo resolve um problema que algum algoritmo teria sem ele.

| Passo | Onde | Por que existe | Alternativa e troca |
| --- | --- | --- | --- |
| Imputação pela **mediana** | Numéricas | Quase nenhum modelo do scikit-learn aceita `NaN`. A mediana não é puxada por valores extremos, comuns em contagens como `QTDFILVIVO`. | Média: sensível a extremos. KNN ou iterativa: mais precisas, mais lentas e mais difíceis de explicar. |
| **Indicador de faltante** (`MissingIndicator`) | `IDADEPAI`, `MESPRENAT` | Após imputar, o modelo não sabe mais que o valor faltava. Mas a ausência pode ser informativa: idade do pai não declarada pode indicar pai ausente. A coluna 0/1 preserva esse sinal. | Sem indicador: perde o sinal. Com indicador em tudo: muitas colunas inúteis. |
| `StandardScaler` | Numéricas | Deixa cada coluna com média 0 e desvio 1. Importa para quem mede distância (KNN) ou compara coeficientes (Regressão Logística com regularização e RFE). | Árvores não precisam: só olham a ordem dos valores. `RobustScaler` resiste melhor a extremos. |
| Categoria **“faltante”** | Categóricas | Trata a ausência como uma categoria própria, em vez de chutar a mais frequente. | Moda: esconde o faltante. |
| **One-hot** | Categóricas | Transforma cada categoria numa coluna 0/1, sem inventar uma ordem entre elas. | Codificação ordinal: útil para `ESCMAE`, que tem ordem natural, mas supõe distâncias iguais entre os níveis. |

**Regras fixas × regras aprendidas.** A seção 1.1 aplica só regras fixas, linha a linha, como agrupar o código de ocupação no grande grupo da CBO ou marcar se a mãe mora em Porto Alegre. Como nada é aprendido dos dados, isso pode ficar fora do Pipeline sem vazamento. Tudo o que **calcula** algo a partir dos dados (mediana, média, categorias) fica dentro.

**Armadilha:** o `StandardScaler` aplicado antes da divisão em folds é o vazamento mais comum em trabalhos de aula, e foi exatamente o que a seção 1.1 corrigiu.

## Seleção de atributos

**O problema:** atributos inúteis ou redundantes adicionam ruído, custo e risco de overfitting, e deixam o modelo mais difícil de explicar. Selecionar é manter só os que ajudam.

Existem três famílias, e o notebook usou uma de cada:

| Família | Método no notebook | Como mede | Ponto forte | Viés observado aqui |
| --- | --- | --- | --- | --- |
| **Filter** | Mutual Information (2.1) | Quanto saber o valor do atributo reduz a incerteza sobre o alvo, um atributo por vez, sem treinar modelo | Rápido; capta relações não lineares | Ignora redundância: pôs `QTDGESTANT` e `QTDFILVIVO` no alto, embora carreguem quase a mesma informação (ρ = 0,89) |
| **Embedded** | Importância da Random Forest (2.2) | Quanto cada atributo reduz a impureza nas divisões das árvores, somado na floresta | Mede uso conjunto, com interações | Favorece atributos com muitos valores possíveis, como `OCUPACAO` e `IDADEPAI` |
| **Wrapper** | RFE com Regressão Logística balanceada (2.3) | Treina o modelo, elimina a coluna de menor coeficiente e repete até sobrar uma; o posto do atributo é o da sua coluna mais resistente | Avalia o conjunto com um modelo real | Compara coeficientes de numéricas padronizadas com os de colunas 0/1 do one-hot, que não estão na mesma escala |

**Correlação de Spearman (2.4):** é a correlação entre as **posições** de dois rankings, não entre os valores. Vai de −1 (ordens opostas) a 1 (mesma ordem). MI e Random Forest concordaram (0,74); o RFE quase não concordou com a MI (0,07). Comparar postos, e não valores, é necessário porque cada método mede numa escala diferente.

**Como a lista foi escolhida (2.5 e 2.6):** cada lista foi testada por validação cruzada, com o ranking refeito dentro de cada fold. A regra: uma lista é aceita se a perda de AUC e de PR-AUC em relação aos 15 atributos for menor que a variação entre folds, na Regressão Logística e no Gradient Boosting. Passaram RF 13, RFE 13 e Consenso 13; o RFE 13 venceu pelo maior ganho de PR-AUC, um desempate de cerca de 0,001.

**Por que as listas de 9 perderam:** atributos fracos isoladamente ainda somam informação quando combinados. Tirá-los custou de 0,003 a 0,026 de AUC.

**Por que o modelo final acabou com 15:** o Gradient Boosting já faz uma seleção implícita, porque um atributo que não ajuda simplesmente não é escolhido nas divisões. Por isso remover atributos quase não muda a sua AUC, e a busca da seção 5 escolheu k = 15.

**Armadilha:** importância não é causalidade. `RACACORMAE` ser útil não quer dizer que a raça cause baixo peso; ela pode representar condições de vida e de acesso à saúde.

## Os 7 algoritmos e o overfitting

**Viés × variância, a ideia por trás da tabela.** Um modelo simples demais não capta o padrão (viés alto: erra no treino e na validação). Um modelo flexível demais decora o treino, inclusive o ruído (variância alta: vai muito bem no treino e mal na validação). A **diferença entre a AUC de treino e a de validação** é o termômetro de overfitting.

| Modelo | Ideia central | Configuração | AUC validação | AUC treino | Leitura |
| --- | --- | --- | --- | --- | --- |
| Gradient Boosting | Árvores rasas em sequência; cada uma corrige o erro acumulado das anteriores | 100 árvores, profundidade 3 (padrão) | 0,6555 | 0,6714 | Melhor; diferença pequena |
| AdaBoost | Boosting que aumenta o peso dos exemplos errados a cada rodada | 100 árvores de 1 nível (padrão) | 0,6480 | 0,6512 | Estável, um pouco abaixo |
| Regressão Logística | Soma ponderada dos atributos, passada pela função logística | Padrão, `max_iter=1000` | 0,6473 | 0,6510 | Quase empata com os boostings: o padrão é quase linear |
| Árvore de Decisão | Perguntas sim/não em cascata | `max_depth=6` | 0,6366 | 0,6441 | Limitada pela profundidade |
| Naive Bayes | Teorema de Bayes, supondo atributos independentes e gaussianos | `GaussianNB` | 0,6216 | 0,6283 | Suposições falsas aqui (contagens e colunas 0/1) |
| Random Forest | Muitas árvores profundas em amostras diferentes; votação | 100 árvores sem limite de profundidade | 0,6092 | 0,9968 | Decorou o treino |
| KNN | Classe dos *k* vizinhos mais próximos | k = 7 | 0,5803 | 0,8618 | Decorou o treino; distância sofre com muitas colunas |

**Por que Random Forest e KNN foram mal:** com um alvo ruidoso (os atributos explicam pouco do peso ao nascer), árvores sem limite e vizinhanças pequenas memorizam casos individuais. A média de 100 árvores reduz a variância, mas não o bastante. Com `min_samples_leaf` maior ou k maior, os dois provavelmente melhorariam. A comparação foi feita com parâmetros padrão, o que os desfavorece.

**Bagging × boosting:** a Random Forest (bagging) treina árvores fortes em paralelo e tira a média: reduz variância. O boosting treina árvores fracas em sequência: reduz viés, controlado pela taxa de aprendizado. Num problema com sinal fraco e muito ruído, o boosting com árvores rasas regularizou melhor.

**Por que o SVM com kernel saiu:** o tempo de treino cresce entre o quadrado e o cubo do número de linhas. Na rodada com 5 folds (\~71,7 mil linhas de treino por fold), passou de 70 minutos por fold.

**Armadilha:** a acurácia quase igual (\~0,909) entre os modelos esconde essas diferenças; por isso a comparação usa a AUC.

## Testes estatísticos: Friedman e Wilcoxon

**O problema:** o Gradient Boosting teve AUC média de 0,6555 e o AdaBoost, 0,6480. Essa diferença é real ou poderia sair de outra divisão dos folds? Os testes respondem isso com os mesmos 10 folds para todos os modelos, ou seja, com **dados pareados**.

**Por que dois testes, e não Wilcoxon entre todos os pares:** 7 modelos dão 21 pares. Testando cada um a 5%, a chance de pelo menos um falso positivo chega a cerca de 66% (1 − 0,95²¹). Por isso o roteiro é: primeiro um teste **global** (Friedman), e só se ele rejeitar, um teste **pareado** no par que interessa.

**Friedman (global):**

1. Em cada fold, os modelos recebem postos: 1 para a maior AUC, 7 para a menor.
2. Calcula-se o posto médio de cada modelo nos 10 folds.
3. Hipótese nula: todos os modelos são equivalentes, então os postos médios deveriam ser parecidos (todos perto de 4).
4. A estatística χ² cresce quanto mais os postos médios se afastam entre si.

No notebook, χ² = 57,0 e p ≈ 1,8 × 10⁻¹⁰. O maior χ² possível é *N*(*k* − 1) = 10 × 6 = 60, que só acontece se a ordem dos modelos for idêntica em todos os folds. A razão 57/60 = 0,95 é o **W de Kendall**, que mede essa concordância de 0 a 1: os folds ordenaram os modelos quase sempre do mesmo jeito.

**Wilcoxon signed-rank (pareado):**

1. Em cada fold, calcula-se a diferença de AUC entre os dois modelos.
2. Ordenam-se as diferenças pelo tamanho absoluto, e cada uma recebe um posto.
3. Somam-se os postos das diferenças a favor de cada modelo. *W* é a menor das duas somas.

No notebook, o Gradient Boosting venceu em 9 dos 10 folds, e o único fold do AdaBoost teve a 2ª menor diferença: *W* = 2, p = 0,006. Com *n* folds, o menor p bilateral possível é 2/2ⁿ: 0,0625 com 5 folds, 0,002 com 10. Por isso a rodada com 5 folds não podia rejeitar a 5%, e a seção 4.1 passou a usar 10.

**Por que testes não paramétricos:** com 10 valores, não dá para confiar que as diferenças sigam uma distribuição normal, que o teste t pareado supõe. Postos não precisam dessa suposição e não são dominados por um fold atípico. A troca é um pouco menos de poder quando os dados são de fato normais.

**Alternativa ao Wilcoxon único:** o teste post-hoc de Nemenyi compara todos os pares já corrigindo as comparações múltiplas (Demšar, 2006).

**Armadilha: significativo não é relevante.** A diferença média de 0,0075 de AUC é estatisticamente consistente, mas pequena na prática. O p-valor diz que ela provavelmente existe, não que ela importa.

## Otimização de hiperparâmetros e o Gradient Boosting

**O problema:** hiperparâmetros são as escolhas que o modelo não aprende sozinho (número de árvores, profundidade, taxa de aprendizado). Os valores padrão raramente são os melhores para um conjunto de dados específico.

**Grid × Random search:**

|  | `GridSearchCV` | `RandomizedSearchCV` (usado) |
| --- | --- | --- |
| Como funciona | Testa todas as combinações de uma grade | Sorteia *n* combinações de distribuições |
| Custo | Cresce multiplicando: 4 × 4 × 4 × 3 × 2 × 3 = 1.152 combinações, sem contar a taxa de aprendizado | Fixo: 20 combinações × 5 folds = 100 ajustes |
| Quando usar | Poucos hiperparâmetros, valores discretos | Muitos hiperparâmetros, só alguns realmente importam |

A vantagem da busca aleatória (Bergstra e Bengio, 2012): se só 2 dos 7 hiperparâmetros importam, a grade desperdiça tempo repetindo os mesmos valores deles, enquanto o sorteio testa 20 valores diferentes de cada um.

**Por que `loguniform` na taxa de aprendizado:** o efeito dela é multiplicativo. Ir de 0,02 para 0,04 muda tanto quanto ir de 0,1 para 0,2. A distribuição log-uniforme sorteia com a mesma frequência em cada uma dessas faixas.

**Como o Gradient Boosting aprende:** começa com uma previsão constante. A cada rodada, treina uma árvore pequena para prever o **erro** que o conjunto atual ainda comete (o gradiente da função de perda) e soma essa árvore ao conjunto, multiplicada pela taxa de aprendizado.

| Hiperparâmetro | Escolhido | O que controla | Mais alto | Mais baixo |
| --- | --- | --- | --- | --- |
| `learning_rate` | 0,0532 | Quanto cada árvore corrige | Aprende rápido, arrisca overfitting | Precisa de mais árvores |
| `n_estimators` | 200 | Número de árvores | Mais capacidade, mais tempo | Pode parar antes de aprender |
| `max_depth` | 3 | Interações entre até 3 atributos | Padrões mais complexos | Mais viés |
| `min_samples_leaf` | 100 | Mínimo de casos por folha | Mais regularização | Folhas com poucos casos: ruído |
| `subsample` | 0,6 | Fração das linhas por árvore | Menos aleatoriedade | Mais aleatoriedade, menos variância (*stochastic gradient boosting*, Friedman 2002) |
| `max_features` | 0,5 | Fração das colunas por divisão | — | Árvores mais diferentes entre si |
| `selector__k` | 15 | Atributos mantidos pelo seletor | — | — |

A busca combinou uma taxa menor (0,0532) com o dobro de árvores (200). O produto, cerca de 10,6, é parecido com o do padrão (0,1 × 100 = 10): menos passo, mais passos, quase o mesmo caminho. Isso ajuda a explicar o ganho quase nulo.

**A notação `selector__k`:** no Pipeline, `passo__parâmetro` (dois sublinhados) aponta para o parâmetro de um passo. Assim a busca ajusta o seletor e o classificador ao mesmo tempo.

**`refit=True`:** ao final, a busca retreina a melhor combinação no treino inteiro. Esse é o `best_estimator_`, salvo como `modelo_final.joblib`.

**Armadilha: o `best_score_` é otimista.** Ele é o maior de 20 valores com ruído, e o maior de vários sorteios tende a ser sorte para cima. A estimativa honesta vem do teste, ou de uma validação cruzada aninhada (*nested CV*), em que a busca roda dentro de cada fold externo.

## Avaliação final: teste único, limiar e calibração

**Por que o teste é usado uma única vez:** cada decisão tomada olhando o teste (qual modelo, qual limiar, qual atributo) ajusta o trabalho a essas 22.398 linhas específicas. Depois disso, o teste deixa de ser “dado nunca visto”, e a nota dele vira também otimista. Por isso o teste mede **só o modelo final**, depois que todas as escolhas foram feitas na validação cruzada. Avaliar os 7 modelos no teste, como faz a 6.1, convida a escolher pelo teste.

**Verificação de overfitting no final:** comparar três números do mesmo modelo. AUC de treino (0,674), de validação cruzada (0,656) e de teste (a calcular). Se a de teste ficar perto da de validação, a estimativa da CV era confiável. Se ficar bem abaixo, houve overfitting às escolhas da validação.

**Limiar de decisão:** o modelo devolve uma probabilidade; o limiar transforma em sim/não. O padrão de 0,5 é arbitrário e, com 9,9% de positivos, quase nunca é ultrapassado: por isso o recall fica em 0,16.

- Baixar o limiar aumenta o recall (pega mais bebês de baixo peso) e reduz a precisão (mais alarmes falsos).
- A escolha certa depende do custo de cada erro e da capacidade da rede de saúde de acompanhar os sinalizados.
- O jeito correto de escolher: gerar probabilidades fora do fold no treino (`cross_val_predict`), escolher o limiar nelas e só então aplicar no teste, uma vez.

**Calibração (bônus de 3%):** um modelo é bem calibrado quando, entre os casos com probabilidade de 30%, cerca de 30% são de fato positivos. A AUC não mede isso: ela só avalia a ordem.

- **Curva de calibração:** agrupa as previsões em faixas e compara a probabilidade média prevista com a fração real de positivos. Bem calibrado = pontos sobre a diagonal.
- **Brier score:** média de (probabilidade − resposta real)². Quanto menor, melhor. A referência aqui é quem sempre prevê 9,9%: Brier = 0,099 × 0,901 ≈ 0,089. O modelo precisa ficar abaixo disso para acrescentar algo.
- O Gradient Boosting costuma ser razoavelmente calibrado; o Naive Bayes, não (gera probabilidades extremas).

**Analogia:** num score de crédito, a AUC diz se o banco ordena bem os clientes por risco; a calibração diz se “5% de chance de inadimplência” realmente significa 5%, que é o que entra no cálculo da provisão.

## Model card

**O problema:** um modelo salvo num arquivo não diz para que serve, em quem foi testado, onde falha nem quais riscos traz. Quem o usa depois pode aplicá-lo onde ele não funciona.

**A ideia (Mitchell et al., 2019):** uma ficha padronizada que acompanha o modelo, como a bula de um remédio. As seções do framework original são: detalhes do modelo, uso pretendido, fatores, métricas, dados de avaliação, dados de treino, análise quantitativa, considerações éticas e ressalvas e recomendações.

**Dois conceitos que o professor deve cobrar:**

- **Fatores e análise por grupo:** a métrica global pode esconder um modelo que erra muito mais para um grupo. O framework pede métricas separadas por grupo relevante (aqui: raça/cor, escolaridade, capital ou interior).
- **Uso fora de escopo:** dizer explicitamente o que **não** fazer com o modelo é tão importante quanto dizer o que fazer. Aqui: não usar para negar cuidado, não usar fora do RS ou de 2024 sem revalidar.

**Atributos sensíveis:** usá-los pode tanto revelar desigualdades (e direcionar mais cuidado) quanto reproduzi-las (se o modelo for usado para restringir). O efeito depende da decisão tomada com o modelo, e o model card deve dizer qual é o uso pretendido.

## Perguntas para se autotestar

Perguntas no estilo das que podem surgir na correção ou no vídeo. Tente responder antes de abrir.

- 1\. Por que não dá para usar o X\_train\_prep da parcial na validação cruzada?

  Porque o scaler e o imputer dele foram ajustados no treino inteiro, que inclui as linhas de validação de cada fold. Os folds ficariam contaminados por estatísticas da própria validação.
- 2\. Se a seleção da seção 2 já escolheu 13 atributos, por que o Pipeline refaz a seleção em cada fold?

  A lista da seção 2 foi escolhida olhando todo o treino. Reusá-la dentro da CV deixaria a validação de cada fold influenciar quais atributos entram. O Pipeline reaplica o método (o RFE), não a lista.
- 3\. A acurácia de 0,909 é boa?

  Não diz nada: quem responde sempre “não é baixo peso” tem 0,901. Com classes desbalanceadas, use AUC-ROC, PR-AUC, recall e precisão.
- 4\. O que significa AUC = 0,656?

  Sorteando um bebê de baixo peso e um de peso normal, o modelo dá nota maior ao de baixo peso em cerca de 65,6% das vezes. 50% seria sorteio.
- 5\. Por que o Friedman antes do Wilcoxon?

  Para controlar as comparações múltiplas. Com 21 pares testados a 5%, a chance de algum falso positivo seria de \~66%. O Friedman testa tudo de uma vez; só se ele rejeitar faz sentido olhar o par dos melhores.
- 6\. Com 5 folds, o Wilcoxon deu p = 0,125 mesmo com o Gradient Boosting vencendo 4 de 5. Por quê?

  Com 5 pares, o menor p bilateral possível é 2/2⁵ = 0,0625. O teste não tinha como rejeitar a 5%, qualquer que fosse o resultado. Com 10 folds, o mínimo cai para 0,002.
- 7\. A Random Forest teve AUC de treino 0,997 e de validação 0,609. O que isso indica?

  Overfitting: árvores sem limite de profundidade memorizaram o treino. A solução seria regularizar (limitar profundidade ou aumentar `min_samples_leaf`), não descartar o algoritmo.
- 8\. Por que RandomizedSearchCV e não GridSearchCV?

  A grade completa teria mais de mil combinações. A busca aleatória testa 20 e, como só alguns hiperparâmetros importam de fato, explora mais valores de cada um com o mesmo custo.
- 9\. O best\_score\_ de 0,6563 é a estimativa final do desempenho?

  Não. É o melhor de 20 candidatos, então tende a ser otimista. A estimativa final vem do teste, avaliado uma vez.
- 10\. O recall de 0,16 no teste significa que o modelo é inútil?

  Não necessariamente. O recall depende do limiar; com 0,5, quase nenhuma gestante passa do corte. Baixando o limiar (escolhido no treino), o recall sobe em troca de precisão. A AUC mede a capacidade de ordenar, independente do limiar.
- 11\. Qual a diferença entre AUC e calibração?

  A AUC mede se o modelo ordena bem os casos. A calibração mede se a probabilidade prevista corresponde à frequência real. Um modelo pode ordenar bem e ter probabilidades erradas.
- 12\. Por que o modelo final usa 15 atributos se a seção 2 escolheu 13?

  O número de atributos entrou na busca como hiperparâmetro (11, 13 ou 15), e 15 teve a maior AUC. A diferença entre 13 e 15 é de cerca de 0,001, porque o Gradient Boosting já ignora atributos pouco úteis nas divisões.

**Leituras de referência** (citadas neste guia): Ambroise e McLachlan (2002), sobre viés de seleção; Nadeau e Bengio (2003), teste t corrigido; Demšar (2006), comparação estatística de classificadores; Bergstra e Bengio (2012), busca aleatória; Friedman (2002), *stochastic gradient boosting*; [Mitchell et al. (2019)](https://arxiv.org/abs/1810.03993), model cards.
