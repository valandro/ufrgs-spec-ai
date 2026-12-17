# Relatório de problemas — Entrega Final IA004

Dec 17, 2026 · @Lucas

A revisão encontrou 24 problemas: 6 bloqueiam a entrega, 8 custam pontos nos critérios, 6 são ajustes menores e 4 são de logística no Moodle. Os mais urgentes são os itens 1 e 2: o teste foi usado com os 7 modelos, e o modelo final ainda não tem AUC de teste.

Revisão do notebook `entrega_final_lucas_valandro.ipynb` (execução de 17/12, 00:50), do model card e dos arquivos da pasta, contra o enunciado. Prazo: Dec 18, 2026.

## Bloqueiam a entrega

Seis problemas violam um requisito explícito do enunciado. Os dois primeiros sozinhos já invalidam o item 6, “avaliar o modelo otimizado no conjunto de teste uma única vez”.

| # | Problema | Onde | O que fazer | Status |
| --- | --- | --- | --- | --- |
| 1 | O teste é usado com os 7 modelos, não só com o modelo final. Pelo enunciado, isso é vazamento, “mesmo que involuntário”. | 6.1, 6.2, 6.3 | Apagar as três células e manter só a 6.4. | Pendente |
| 2 | A 6.4 não mostra a AUC-ROC nem a PR-AUC do modelo final e não verifica overfitting. A única AUC de teste impressa (0,6575) é a do Gradient Boosting padrão, na 6.1. | 6.4 | Imprimir AUC-ROC e PR-AUC; montar uma tabela treino × validação (CV) × teste. | Pendente |
| 3 | O notebook não roda do zero no Colab: os 6 artefatos da Entrega Parcial não estão no GitHub, e o link baixado na seção 1 retorna 404. | 1 | Publicar os artefatos (cerca de 38 MB) ou anexá-los no Moodle; testar num Colab novo com Restart & Run All. | Pendente |
| 4 | As seções 5 e 6 não têm texto de interpretação, e o notebook não tem conclusão. | 5, 6 e fim | Interpretar a busca (ganho e k = 15) e o teste (recall e limiar); fechar com conclusão e limitações. | Pendente |
| 5 | O vídeo não foi gravado. Ele vale 15% da nota. | — | Roteiro de até 5 min: motivação, decisões, comparação, resultados e conclusões. | Pendente |
| 6 | O model card tem campos **\[pendente\]** e o aviso de exemplo no início. | `model_card_lucas_valandro.pdf` | Preencher depois de corrigir a 6.4, remover o aviso, conferir com o template do Moodle e exportar de novo. | Pendente |

## Custam pontos nos critérios avaliados

Oito problemas não violam um requisito, mas enfraquecem a justificativa que a correção avalia. O mais visível é o 7: o modelo final não usa a lista que as seções 2 e 3 defendem.

| # | Problema | Onde | Critério | O que fazer | Status |
| --- | --- | --- | --- | --- | --- |
| 7 | O modelo final usa os 15 atributos (`selector__k = 15`), mas as seções 2 e 3 dizem que a lista escolhida foi a RFE 13. Sem explicação, a seleção parece não ter efeito. | 5.1; textos das seções 2 e 3 | Seleção (15%) | Explicar que *k* entrou na busca e que 13 e 15 atributos diferem em cerca de 0,001 de AUC; ou fixar k = 13 (decisão sua). | Pendente |
| 8 | O ganho da otimização não foi medido: 0,6563 (5 folds da busca) e 0,6555 (10 folds da seção 4) vêm de folds diferentes. | 5 | Otimização (20%) | Avaliar o Gradient Boosting padrão com o mesmo `cv_busca` e comparar fold a fold. | Pendente |
| 9 | Com o limiar de 0,5, o modelo sinaliza só 16% dos bebês de baixo peso no teste, e não há análise de limiar. | 6.4 | Métricas além da acurácia | Escolher o limiar com `cross_val_predict` no treino, antes de abrir o teste. | Pendente |
| 10 | A interpretação da seção 4 cita tempos (43,3 s e 21,0 s por fold) que não aparecem em nenhuma saída: a célula que os media foi apagada. | Interpretação da 4 | Comparação (15%) | Imprimir `fit_time` a partir de `resultados_cv` ou retirar a frase. | Pendente |
| 11 | Random Forest e KNN usaram os parâmetros padrão e decoraram o treino (AUC de treino de 0,997 e 0,862). A interpretação não diz que isso os desfavorece na comparação. | Interpretação da 4 | Comparação (15%) | Acrescentar uma frase de ressalva. | Pendente |
| 12 | A exclusão do SVM não está registrada no notebook. | 3.2 | Código comentado | Comentar: mais de 70 min por fold com cerca de 71,7 mil linhas. | Pendente |
| 13 | O código da 6.4 não tem comentários que expliquem as decisões. | 6.4 | Código comentado | Comentar por que cada métrica e cada gráfico está ali. | Pendente |
| 14 | O desempenho por grupo (raça/cor, escolaridade, capital ou interior) não foi medido, e o model card depende dele na parte de ética. | 6 | Model card (15%) | Calcular AUC e recall por grupo no teste, junto com a 6.4. | Pendente |

## Ajustes menores

Seis ajustes rápidos de texto e apresentação, que somados mostram cuidado com a revisão.

| # | Problema | Onde | O que fazer | Status |
| --- | --- | --- | --- | --- |
| 15 | A data de entrega no cabeçalho está como 19/12. | Cabeçalho | Trocar para 18/12/2026. | Pendente |
| 16 | O cabeçalho mantém o bloco “Ponto de partida” do template, com instruções ao aluno. | Cabeçalho | Remover o bloco ou reescrevê-lo como texto próprio. | Pendente |
| 17 | O checklist da seção 2 continua todo desmarcado. | 2 | Marcar os itens cumpridos. | Pendente |
| 18 | A citação do template na seção 3 fala em “pré-processamento + seleção + modelo”, mas a ordem real do Pipeline é seleção, pré-processamento e modelo. | 3 | Ajustar a ordem na citação. | Pendente |
| 19 | O p-valor do Friedman aparece como 0.000000. | 4.2 | Imprimir em notação científica (cerca de 1,8e-10). | Pendente |
| 20 | A matriz de confusão usa os rótulos 0 e 1, e o título “Curva Precision-Recall” mistura idiomas. | 6.4 | Rótulos “Normal” e “Baixo peso”; título “Curva de precisão × recall”. | Pendente |

## Entrega no Moodle e repositório

Quatro pontos de logística: o trabalho está pronto só no Mac, e o Moodle pede links e arquivos que ainda não existem.

| # | Problema | O que fazer | Status |
| --- | --- | --- | --- |
| 21 | Só existe o arquivo de links da parcial (`entrega_parcial_links.txt`). O enunciado aceita os links do notebook e do vídeo num .txt. | Criar `entrega_final_links.txt` com o link do notebook e o do vídeo. | Pendente |
| 22 | O notebook final só está no Mac; a parcial foi entregue como link do Colab. O Moodle exige o notebook com todas as saídas já executadas. | Subir o .ipynb executado para o Colab ou o Drive, ou anexá-lo direto. | Pendente |
| 23 | As alterações do notebook final não foram commitadas. O git mostra os notebooks parciais antigos como apagados, e o `-completo`, os artefatos e o `modelo_final.joblib` estão fora do git. | Decidir o que versionar e fazer o commit antes de entregar, para não perder trabalho. | Pendente |
| 24 | Os bônus não foram feitos: análise de calibração (+3%, curva e Brier) e dashboard em HTML (+5%). | Opcionais. A calibração é barata: uma célula na seção 6. | Pendente |
