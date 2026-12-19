# Roteiro do vídeo — Entrega Final IA004

**Duração alvo:** 4min51s, com 8 segundos de folga para o limite de 5 minutos.
**Fala:** cerca de 680 palavras. Em ritmo de apresentação (140 palavras por minuto), dá por volta de 4min51s. Os tempos das cenas abaixo foram calculados nesse ritmo.
**Prints:** a pasta `prints/` tem as saídas do notebook já executado. Também dá para gravar a tela do próprio notebook rolando até cada célula. Os prints servem de guia do que mostrar.

| Cena | Tempo | Assunto | Item do enunciado |
|---|---|---|---|
| 0 | 0:00–0:15 | Abertura: quem apresenta e o que vem | — |
| 1 | 0:15–0:55 | O problema e o desbalanceamento | Contexto |
| 2 | 0:55–1:24 | A entrega parcial | Base da final |
| 3 | 1:24–1:52 | Pipeline sem vazamento | Pipeline anti-leakage (20%) |
| 4 | 1:52–2:28 | Seleção de atributos | Seleção com ≥ 2 métodos (15%) |
| 5 | 2:28–3:02 | Comparação de algoritmos | ≥ 5 algoritmos + Friedman + teste pareado (15%) |
| 6 | 3:02–3:28 | Otimização | Otimização por CV dentro do Pipeline (20%) |
| 7 | 3:28–4:06 | Avaliação única no teste e limiar | Teste usado uma vez + calibração com Brier (bônus) |
| 8 | 4:06–4:33 | Grupos e limites | Model card + dashboard (bônus) |
| 9 | 4:33–4:51 | Conclusão do projeto | Fechamento |

---

## Cena 0 — Abertura (0:00–0:15)

**Mostrar:** a primeira célula do notebook final, com o título e o seu nome. Se for gravar com câmera, este é o momento de aparecer.

> Olá, sou Lucas Valandro da Rocha, e este é meu trabalho final de Aprendizado de Máquina Supervisionado, da especialização em IA Avançada da UFRGS. Vou da entrega parcial ao modelo final, explicando cada decisão.

---

## Cena 1 — O problema (0:15–0:55)

![Distribuição do alvo](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/01_parcial_alvo.png)

**Mostrar:** parcial, seção 1 (distribuição do alvo). Apontar a barra laranja de 9,9% e a linha "Acurácia de um modelo trivial: 90.1%".

> A pergunta deste trabalho: com informações do pré-natal, dá para estimar o risco de um bebê nascer com menos de 2.500 gramas? Usei os 112 mil nascimentos de 2024 do SINASC no Rio Grande do Sul. Só 9,9% são de baixo peso: um modelo que diga sempre "peso adequado" acerta 90% sem aprender nada. Por isso a acurácia não serve. A métrica principal é a AUC-ROC, porque mede se o modelo coloca os casos de risco à frente dos outros, sem depender de um limiar. É o que uma triagem precisa: decidir quem acompanhar primeiro.

---

## Cena 2 — A entrega parcial (0:55–1:24)

![Limpeza](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/02_parcial_limpeza.png)
![Split](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/03_parcial_split.png)
![Validação cruzada da parcial](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/04_parcial_cv.png)

**Mostrar:** a limpeza (22 colunas removidas por vazamento), depois o split com 9,93% nos dois lados, depois a tabela da CV com o *gap* da Random Forest (0,38) e do KNN (0,28).

> Na entrega parcial, removi 22 colunas que só existem depois do parto, como o Apgar, porque elas entregariam a resposta. Fiz um split estratificado 80/20, para manter os 9,9% de casos nos dois lados, e salvei os índices, para a entrega final usar o mesmo teste. Na primeira comparação, a Random Forest decorou o treino: AUC de 0,997 no treino contra 0,61 na validação. A Regressão Logística venceu.

*Reserva, se sobrar tempo:* [05_parcial_teste.png](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/05_parcial_teste.png), com o teste da Regressão Logística na parcial (AUC 0,6525).

---

## Cena 3 — Pipeline sem vazamento (1:24–1:52)

![Pipeline](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/06_final_pipeline.png)
![Cada fold escolhe seus atributos](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/10_final_folds.png)

**Mostrar:** a função `make_full_pipeline` (seção 3.2). Destacar as três etapas e a docstring "recebe o X_train ORIGINAL". Depois a seção 3.3, com um fold por linha.

> Na entrega final, levei tudo para dentro de um Pipeline: seleção de atributos, pré-processamento e classificador. Isso importa porque a mediana, a padronização e a escolha de atributos também aprendem com os dados. Feitas no treino inteiro, elas veriam as linhas de validação de cada fold, e a AUC ficaria otimista. Dentro do Pipeline, cada etapa é refeita só com o treino do fold.

---

## Cena 4 — Seleção de atributos (1:52–2:28)

![Rankings dos três métodos](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/07_final_rankings.png)
![Listas testadas por CV](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/08_final_selecao_cv.png)
![Decisão](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/09_final_decisao.png)

**Mostrar:** o gráfico de postos (seção 2.4) e as três linhas de Spearman. Na tabela da 2.5, apontar as linhas "RFE 13" e "RFE 9" (−0,026). Fechar na decisão da 2.6.

> Usei três métodos de seleção de famílias diferentes, porque cada um enxerga os atributos de um jeito. A Mutual Information avalia um atributo por vez. A Random Forest mede o uso conjunto. O RFE retreina o modelo a cada eliminação, com pesos balanceados para a classe rara. Testei listas de 13 e de 9 atributos, com os rankings refeitos dentro dos folds. As de 9 perderam desempenho e, pela regra definida antes, o RFE com 13 venceu e virou a primeira etapa do Pipeline.

---

## Cena 5 — Comparação de algoritmos (2:28–3:02)

![Comparação dos 7 modelos](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/11_final_comparacao.png)
![Friedman e Wilcoxon](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/12_final_friedman.png)

**Mostrar:** na tabela da 4.1, as colunas Acurácia (todas perto de 0,91) e AUC-ROC, e depois a coluna "AUC Treino" da Random Forest (0,9968). Em seguida, o resultado dos testes da 4.2.

> Com o RFE na frente, comparei sete algoritmos em validação cruzada com 10 folds. Usei 10, e não 5, porque com só 5 pares o Wilcoxon nunca chega a p menor que 0,05. O Gradient Boosting liderou, com AUC de 0,656. O Friedman testa primeiro se todos são equivalentes, o que evita 21 comparações par a par e diferenças achadas por acaso. Ele rejeitou a equivalência. Depois, o Wilcoxon confirmou o Gradient Boosting acima do AdaBoost, com p de 0,006.

---

## Cena 6 — Otimização (3:02–3:28)

![Busca](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/13_final_busca_codigo.png)
![Resultado da busca](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/14_final_busca_resultado.png)

**Mostrar:** o `param_dist` com `selector__k` e o `RandomizedSearchCV` sobre `pipelines[melhor_nome]`. No resultado, apontar `selector__k: 15` e a AUC de 0,6563.

> Na otimização, usei busca aleatória, que cobre o espaço melhor que uma grade de mesmo custo: 20 combinações e 5 folds, sempre sobre o pipeline inteiro. O número de atributos entrou como hiperparâmetro, e a busca manteve os 15. A seleção não ajudou, e o ganho foi pequeno: de 0,6555 para 0,6563. O sinal desses dados é fraco e está espalhado.

---

## Cena 7 — Avaliação única no teste (3:28–4:06)

![Limiar escolhido no treino](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/15_final_limiar_oof.png)
![Teste](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/16_final_teste.png)
![Overfitting](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/17_final_overfitting.png)
![Curvas e calibração](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/18_final_curvas.png)

**Mostrar:** na 6.1, a frase "o teste ainda não foi usado". Na 6.2, a AUC e o Brier do teste. Na 6.3, a tabela de treino, validação e teste. Na 6.4, apontar a curva de calibração sobre a diagonal. Na ressalva do F1, apontar na curva PR os dois pontos (o cinza do 0,5 e o losango laranja do 0,129) e mostrar com o cursor que um limiar menor anda para a direita: mais recall, menos precisão.

> Escolhi o limiar no próprio treino, com probabilidades fora do fold, para não olhar o teste: 0,129, o de maior F1. No teste, usado uma única vez, a AUC foi de 0,661, próxima da validação: sem overfitting. O Brier foi 10% melhor que prever sempre a média, então as probabilidades são confiáveis. Com 0,129, o recall sobe de 16% para 25%, e a precisão cai de 66% para 32%. Mas o F1 pesa igual os dois erros; num uso real, o limiar viria da capacidade da rede de saúde.

*Reserva:* [19_final_matrizes.png](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/19_final_matrizes.png), com as matrizes de confusão nos dois limiares.

---

## Cena 8 — Grupos e limites (4:06–4:33)

![Desempenho por grupo](https://raw.githubusercontent.com/valandro/ufrgs-spec-ai/main/AI004-aprendizado-maquina-supervisionado/roteiro_video/prints/20_final_grupos.png)

**Mostrar:** na tabela por grupo, apontar primeiro as linhas de raça/cor (branca, parda, preta) e depois "única" (AUC 0,597) e "dupla" (taxa 0,657, recall 1,000). Se der tempo, 3 segundos do dashboard rodando.

> Por grupo, o modelo não é pior para mães pretas e pardas. A principal limitação está no tipo de gravidez: os gêmeos têm 66% de baixo peso, e o modelo sinaliza todos. Nas gestações únicas, 97% dos nascimentos, a AUC cai para 0,60. O teto de 0,66 vem dos dados: o SINASC não tem pressão arterial, tabagismo nem estado nutricional da mãe.

---

## Cena 9 — Conclusão (4:33–4:51)

**Mostrar:** a primeira página do model card em PDF ou o dashboard aberto. Se gravar com câmera, voltar a aparecer.

> Concluindo: o modelo final é um Gradient Boosting num Pipeline sem vazamento, com AUC de 0,66 no teste e probabilidades calibradas. Serve para ordenar gestantes numa triagem, não para decidir sozinho. O modelo, o model card e o dashboard estão no repositório. Obrigado!

---

## Antes de gravar

- [ ] Ler as falas em voz alta com cronômetro. Se passar de 4min55s, corte primeiro a última frase da cena 6 ("O sinal desses dados é fraco e está espalhado.") e depois o trecho "e a precisão cai de 66% para 32%" da cena 7.
- [ ] Deixar o notebook aberto e já executado (os números das falas são os desta execução).
- [ ] Ampliar a fonte do Jupyter (Cmd +) para as tabelas ficarem legíveis no vídeo.
- [ ] Se for mostrar o dashboard, deixá-lo aberto antes, em outra aba.
