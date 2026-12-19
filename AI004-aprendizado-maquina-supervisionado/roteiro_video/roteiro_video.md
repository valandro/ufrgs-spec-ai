# Roteiro do vídeo — Entrega Final IA004

**Duração alvo:** 4min45s, com 15 segundos de folga para o limite de 5 minutos.
**Fala:** cerca de 660 palavras. Em ritmo de apresentação (140 palavras por minuto), dá por volta de 4min40s. Os tempos das cenas abaixo foram calculados nesse ritmo.
**Prints:** a pasta `prints/` tem as saídas do notebook já executado. Também dá para gravar a tela do próprio notebook rolando até cada célula. Os prints servem de guia do que mostrar.

| Cena | Tempo | Assunto | Item do enunciado |
|---|---|---|---|
| 1 | 0:00–0:30 | O problema e o desbalanceamento | Contexto |
| 2 | 0:30–1:05 | A entrega parcial | Base da final |
| 3 | 1:05–1:35 | Pipeline sem vazamento | Pipeline anti-leakage (20%) |
| 4 | 1:35–2:15 | Seleção de atributos | Seleção com ≥ 2 métodos (15%) |
| 5 | 2:15–2:40 | Comparação de algoritmos | ≥ 5 algoritmos + Friedman + teste pareado (15%) |
| 6 | 2:40–3:10 | Otimização | Otimização por CV dentro do Pipeline (20%) |
| 7 | 3:10–4:10 | Avaliação única no teste e limiar | Teste usado uma vez + calibração com Brier (bônus) |
| 8 | 4:10–4:45 | Grupos, limites e fechamento | Model card + dashboard (bônus) |

---

## Cena 1 — O problema (0:00–0:30)

![Distribuição do alvo](prints/01_parcial_alvo.png)

**Mostrar:** parcial, seção 1 (distribuição do alvo). Apontar a barra laranja de 9,9% e a linha "Acurácia de um modelo trivial: 90.1%".

> A pergunta deste trabalho: com informações disponíveis no pré-natal, dá para estimar o risco de um bebê nascer com baixo peso, com menos de 2.500 gramas? Usei os 112 mil nascimentos de mães residentes no Rio Grande do Sul em 2024, do SINASC. Só 9,9% são de baixo peso. Um modelo que diga sempre "peso adequado" acerta 90%. Por isso a acurácia não serve de critério, e a métrica principal é a AUC-ROC.

---

## Cena 2 — A entrega parcial (0:30–1:05)

![Limpeza](prints/02_parcial_limpeza.png)
![Split](prints/03_parcial_split.png)
![Validação cruzada da parcial](prints/04_parcial_cv.png)

**Mostrar:** a limpeza (22 colunas removidas por vazamento), depois o split com 9,93% nos dois lados, depois a tabela da CV com o *gap* da Random Forest (0,38) e do KNN (0,28).

> Na entrega parcial, preparei o terreno. Removi 22 colunas que só existem depois do parto, e que entregariam a resposta, e mais 25 colunas administrativas. Ficaram 15 atributos. Fiz um split estratificado 80/20 uma única vez e salvei os índices, para que a entrega final usasse exatamente o mesmo teste. Na primeira comparação, a Random Forest decorou o treino: AUC de 0,997 no treino contra 0,61 na validação. A Regressão Logística venceu, com AUC perto de 0,65.

*Reserva, se sobrar tempo:* `prints/05_parcial_teste.png`, com o teste da Regressão Logística na parcial (AUC 0,6525).

---

## Cena 3 — Pipeline sem vazamento (1:05–1:35)

![Pipeline](prints/06_final_pipeline.png)
![Cada fold escolhe seus atributos](prints/10_final_folds.png)

**Mostrar:** a função `make_full_pipeline` (seção 3.2). Destacar as três etapas e a docstring "recebe o X_train ORIGINAL". Depois a seção 3.3, com um fold por linha.

> A primeira mudança da entrega final foi levar tudo para dentro de um Pipeline: seleção de atributos, pré-processamento e classificador. O pipeline recebe os dados originais, com os valores faltantes, e cada etapa é ajustada só com a parte de treino de cada fold. Aqui dá para ver que cada fold escolhe os próprios atributos sem olhar a validação. Assim, nenhuma informação da validação, e muito menos do teste, vaza para o ajuste.

---

## Cena 4 — Seleção de atributos (1:35–2:15)

![Rankings dos três métodos](prints/07_final_rankings.png)
![Listas testadas por CV](prints/08_final_selecao_cv.png)
![Decisão](prints/09_final_decisao.png)

**Mostrar:** o gráfico de postos (seção 2.4) e as três linhas de Spearman. Na tabela da 2.5, apontar as linhas "RFE 13" e "RFE 9" (−0,026). Fechar na decisão da 2.6.

> Para selecionar atributos, comparei três métodos de famílias diferentes. A Mutual Information é um filtro. A importância por Random Forest é um método embutido. O RFE com Regressão Logística balanceada é um wrapper e foi escolhido por lidar bem com o desbalanceamento. Os dois primeiros concordam bastante, com Spearman de 0,74, e o RFE chega a outra ordem. Testei listas de 13 e de 9 atributos por validação cruzada. Nenhuma lista de 9 se sustentou. Pela regra definida antes do teste, venceu o RFE com 13 atributos, sem QTDGESTANT e QTDPARTCES.

---

## Cena 5 — Comparação de algoritmos (2:15–2:40)

![Comparação dos 7 modelos](prints/11_final_comparacao.png)
![Friedman e Wilcoxon](prints/12_final_friedman.png)

**Mostrar:** na tabela da 4.1, as colunas Acurácia (todas perto de 0,91) e AUC-ROC, e depois a coluna "AUC Treino" da Random Forest (0,9968). Em seguida, o resultado dos testes da 4.2.

> Depois, comparei sete algoritmos completos em validação cruzada estratificada com 10 folds. A acurácia fica perto de 0,91 em todos; o que diferencia é a AUC. O Gradient Boosting liderou, com 0,656. O teste de Friedman rejeitou a equivalência entre os modelos, com qui-quadrado de 57. O Wilcoxon pareado confirmou o Gradient Boosting acima do AdaBoost, o segundo colocado, com p de 0,006.

---

## Cena 6 — Otimização (2:40–3:10)

![Busca](prints/13_final_busca_codigo.png)
![Resultado da busca](prints/14_final_busca_resultado.png)

**Mostrar:** o `param_dist` com `selector__k` e o `RandomizedSearchCV` sobre `pipelines[melhor_nome]`. No resultado, apontar `selector__k: 15` e a AUC de 0,6563.

> A otimização usou um RandomizedSearchCV com 20 combinações e 5 folds, sempre sobre o pipeline inteiro. O número de atributos entrou como hiperparâmetro, e a busca escolheu manter os 15. Ou seja, a seleção não ajudou o modelo final, e o ganho da otimização foi pequeno, de 0,6555 para 0,6563. É um resultado honesto: o sinal desses dados é fraco e está espalhado entre os atributos.

---

## Cena 7 — Avaliação única no teste (3:10–4:10)

![Limiar escolhido no treino](prints/15_final_limiar_oof.png)
![Teste](prints/16_final_teste.png)
![Overfitting](prints/17_final_overfitting.png)
![Curvas e calibração](prints/18_final_curvas.png)

**Mostrar:** na 6.1, a frase "o teste ainda não foi usado". Na 6.2, as três métricas do teste. Na 6.3, a tabela de treino, validação e teste. Na 6.4, apontar a curva de calibração sobre a diagonal. Na ressalva do F1, apontar na curva PR os dois pontos (o cinza do 0,5 e o losango laranja do 0,129) e mostrar com o cursor que um limiar menor anda para a direita: mais recall, menos precisão.

> Antes de abrir o teste, escolhi o limiar de decisão no próprio treino, com probabilidades fora do fold: 0,129. Só então avaliei o teste, uma única vez. A AUC foi de 0,661, em linha com a validação, sem sinal de overfitting. A PR-AUC foi de 0,28, quase o triplo do acaso. O Brier de 0,080 é 10% melhor que prever sempre a média, e a curva de calibração acompanha a diagonal. Com o limiar de 0,129, o recall sobe de 16% para 25%, e a precisão cai de 66% para 32%. Uma ressalva: o F1 trata os dois erros como igualmente graves, mas deixar passar um bebê de baixo peso é pior que um acompanhamento a mais. Num uso real, o limiar viria da capacidade da rede de saúde ou de um critério que pese mais o recall, como o F2.

*Reserva:* `prints/19_final_matrizes.png`, com as matrizes de confusão nos dois limiares.

---

## Cena 8 — Grupos, limites e fechamento (4:10–4:45)

![Desempenho por grupo](prints/20_final_grupos.png)

**Mostrar:** na tabela por grupo, apontar primeiro as linhas de raça/cor (branca, parda, preta) e depois "única" (AUC 0,597) e "dupla" (taxa 0,657, recall 1,000). Se der tempo, 3 segundos do dashboard rodando.

> Por grupo, o modelo não é pior para mães pretas e pardas. Mas a tabela mostra a principal limitação. Os gêmeos têm 66% de baixo peso, e o modelo sinaliza todos eles. Nas gestações únicas, que são 97% dos nascimentos, a AUC cai para 0,60. O teto de 0,66 vem dos dados: o SINASC não tem pressão arterial, tabagismo nem estado nutricional da mãe. O modelo, o model card e um dashboard estão no repositório.

---

## Antes de gravar

- [ ] Ler as falas em voz alta com cronômetro. Se passar de 4min50s, corte primeiro a última frase da cena 6 ("É um resultado honesto...") e depois a frase da PR-AUC na cena 7.
- [ ] Deixar o notebook aberto e já executado (os números das falas são os desta execução).
- [ ] Ampliar a fonte do Jupyter (Cmd +) para as tabelas ficarem legíveis no vídeo.
- [ ] Se for mostrar o dashboard, deixá-lo aberto antes, em outra aba.
