# Dashboard — risco de baixo peso ao nascer (IA004)

Dashboard em Streamlit para apresentar e validar os resultados das entregas parcial e final.

## Como rodar

Na pasta `AI004-aprendizado-maquina-supervisionado`:

```bash
# 1. Ambiente próprio (reaproveita o scikit-learn 1.6.1 já instalado, sem alterar pacotes globais)
/usr/bin/python3 -m venv --system-site-packages dashboard/.venv
dashboard/.venv/bin/pip install streamlit

# 2. Extrai os resultados dos notebooks (refaça sempre que reexecutar um notebook)
dashboard/.venv/bin/python dashboard/extrair_resultados.py --oof

# 3. Abre o dashboard em http://localhost:8501
dashboard/.venv/bin/python -m streamlit run dashboard/app.py
```

> **Use sempre `dashboard/.venv/bin/python`.** O `streamlit` e o `python3` do terminal podem
> apontar para outro Python (por exemplo, o 3.14 do pyenv), sem joblib nem scikit-learn 1.6.1.
> O modelo salvo só carrega com o scikit-learn 1.6.1; nesse caso o dashboard mostra o comando certo.

Arquivos necessários na pasta da disciplina: `sinasc_rs_2024_completo.csv`, `split_indices.csv`,
`y_train.csv`, `y_test.csv` e `modelo_final.joblib`, todos gerados pelos notebooks.

## De onde vem cada número

| Fonte | O quê |
| --- | --- |
| Notebook (`resultados.json`) | EDA, rankings de seleção, validação cruzada, Friedman/Wilcoxon, busca |
| Calculado ao abrir | Avaliação do modelo final no teste, calibração, desempenho por grupo, simulador |
| `oof_treino.npy` | Probabilidades fora do fold no treino, usadas para escolher o limiar sem olhar o teste |

`extrair_resultados.py` lê as saídas salvas dos notebooks, sem redigitar nenhum valor. Se o formato
de uma saída mudar, o script para com um erro que aponta a célula, em vez de gravar números errados.

## Arquivos

- `app.py` — interface (6 abas)
- `nucleo.py` — carga dos dados (regras da seção 1.1), carga do modelo e métricas
- `extrair_resultados.py` — extrai os resultados dos notebooks e gera as probabilidades fora do fold
