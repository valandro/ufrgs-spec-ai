"""Extrai dos notebooks (parcial e final) os resultados que levam muito tempo para recalcular.

Por que extrair em vez de recalcular: a validação cruzada da seção 4 e a busca da seção 5 levam
dezenas de minutos. O dashboard mostra os números EXATOS que os notebooks imprimiram, lidos das
saídas salvas, sem redigitação manual (que poderia introduzir erros).

Uso (na pasta AI004-aprendizado-maquina-supervisionado):
    python3 dashboard/extrair_resultados.py          # gera dashboard/resultados.json
    python3 dashboard/extrair_resultados.py --oof    # também gera dashboard/oof_treino.npy

--oof: calcula probabilidades fora do fold (cross_val_predict, 5 folds) do modelo final no TREINO.
Elas permitem escolher o limiar de decisão sem olhar o teste. Leva alguns minutos.

Se um notebook for reexecutado e o formato de uma saída mudar, o script para com um erro que diz
qual célula não foi reconhecida, em vez de gravar números errados.
"""
import ast
import io
import json
import re
import sys
from pathlib import Path

import pandas as pd

PASTA = Path(__file__).resolve().parent.parent          # AI004-aprendizado-maquina-supervisionado
NB_PARCIAL = PASTA / "entrega_parcial_lucas_valandro-completo.ipynb"
NB_FINAL = PASTA / "entrega_final_lucas_valandro.ipynb"
SAIDA = Path(__file__).resolve().parent / "resultados.json"


# ----------------------------------------------------------------------------------------------
# Leitura das saídas
# ----------------------------------------------------------------------------------------------
def celula_por_inicio(nb, inicio):
    """Encontra a célula pelo comentário da primeira linha, não pelo índice.

    Por quê: o índice muda quando alguém insere ou apaga uma célula; o comentário de abertura
    (ex.: "# 4.1 Validação cruzada") é estável.
    """
    for c in nb["cells"]:
        if c["cell_type"] == "code" and "".join(c["source"]).lstrip().startswith(inicio):
            return c
    raise ValueError(f"célula que começa com {inicio!r} não encontrada")


def texto(celula):
    """Todo o texto impresso (stdout) pela célula."""
    return "".join("".join(o.get("text", "")) for o in celula.get("outputs", [])
                   if o.get("output_type") == "stream")


def tabela_html(celula):
    """Primeira tabela exibida como DataFrame (saída HTML), lida sem redigitar valores."""
    for o in celula.get("outputs", []):
        html = "".join(o.get("data", {}).get("text/html", ""))
        if "<table" in html:
            return pd.read_html(io.StringIO(html), flavor="lxml")[0]
    raise ValueError("célula sem tabela HTML")


def exige(cond, msg):
    if not cond:
        raise ValueError(f"saída não reconhecida: {msg}")


def media_dp(s):
    """'0.6555 ± 0.0078' -> (0.6555, 0.0078)."""
    m = re.match(r"\s*([-\d.]+)\s*±\s*([-\d.]+)", str(s))
    exige(m, f"valor média ± dp esperado, veio {s!r}")
    return float(m.group(1)), float(m.group(2))


def serie_nome_valor(t):
    """Linhas 'ATRIBUTO   valor' -> dict."""
    return {m.group(1): float(m.group(2))
            for m in re.finditer(r"^([A-Z_]+)\s+([-\d.]+)\s*$", t, re.M)}


# ----------------------------------------------------------------------------------------------
# Entrega Parcial
# ----------------------------------------------------------------------------------------------
def extrair_parcial(nb):
    r = {}

    # Distribuição do alvo (seção 1)
    t = texto(celula_por_inicio(nb, "# O SINASC não traz o alvo pronto"))
    m0 = re.search(r"0 = peso adequado\s+(\d+)\s+([\d.]+)", t)
    m1 = re.search(r"1 = baixo peso\s+(\d+)\s+([\d.]+)", t)
    exige(m0 and m1, "distribuição do alvo")
    r["alvo"] = {"adequado": int(m0.group(1)), "baixo_peso": int(m1.group(1)),
                 "pct_baixo_peso": float(m1.group(2))}

    # Testes exploratórios (seção 2.6): Mann-Whitney e Qui-quadrado
    t = texto(celula_por_inicio(nb, "# 2.6 Testes estatísticos exploratórios"))
    mw = []
    for m in re.finditer(r"^\d+\s+([A-Z_]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(\S+)\s+"
                         r"([\d.]+)\s+(\S+)\s+(.+?)\s+([✓✗])\s*$", t, re.M):
        mw.append({"variavel": m.group(1), "media_adequado": float(m.group(4)),
                   "media_baixo_peso": float(m.group(5)), "p_valor": float(m.group(6)),
                   "efeito_r": float(m.group(7)), "porte": m.group(8),
                   "direcao": m.group(9), "significativo": m.group(10) == "✓"})
    qui = []
    for m in re.finditer(r"^\d+\s+([A-Z_]+)\s+([\d.]+)\s+(\d+)\s+(\S+)\s+([\d.]+)\s+(\S+)\s+(\d+)"
                         r"\s+([✓✗])\s*$", t, re.M):
        qui.append({"variavel": m.group(1), "qui2": float(m.group(2)), "gl": int(m.group(3)),
                    "p_valor": float(m.group(4)), "v_cramer": float(m.group(5)),
                    "porte": m.group(6), "significativo": m.group(8) == "✓"})
    exige(len(mw) == 8 and len(qui) == 7, f"testes da 2.6 ({len(mw)} MW, {len(qui)} χ²)")
    r["mann_whitney"], r["qui_quadrado"] = mw, qui

    # Validação cruzada (seção 4.2): tabela treino x validação, 5 folds
    df = tabela_html(celula_por_inicio(nb, "# 4.2 Validação cruzada estratificada"))
    df = df.rename(columns={df.columns[0]: "modelo"})
    exige({"AUC treino", "AUC validação", "F1 validação"} <= set(df.columns), "tabela 4.2 parcial")
    r["cv"] = [{"modelo": row["modelo"], "auc_treino": row["AUC treino"],
                "auc_validacao": row["AUC validação"], "f1_treino": row["F1 treino"],
                "f1_validacao": row["F1 validação"]} for _, row in df.iterrows()]

    # Avaliação no teste (seção 4.4) — a parcial avaliou o melhor modelo no teste
    t = texto(celula_por_inicio(nb, "# 4.4 Avaliação final do melhor modelo"))
    mm = re.search(r"Melhor modelo \(CV\):\s*(.+)", t)
    ma = re.search(r"AUC-ROC:\s*([\d.]+)", t)
    mc = re.search(r"^\s+1\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(\d+)", t, re.M)
    exige(mm and ma and mc, "avaliação no teste da parcial")
    r["teste"] = {"modelo": mm.group(1).strip(), "auc": float(ma.group(1)),
                  "precisao": float(mc.group(1)), "recall": float(mc.group(2)),
                  "f1": float(mc.group(3))}
    return r


# ----------------------------------------------------------------------------------------------
# Entrega Final
# ----------------------------------------------------------------------------------------------
def extrair_final(nb):
    r = {}

    # Seção 2: os três métodos de seleção
    r["mi"] = serie_nome_valor(texto(celula_por_inicio(nb, "# 2.1 Método 1")))
    r["rf"] = serie_nome_valor(texto(celula_por_inicio(nb, "# 2.2 Método 2")))
    r["rfe"] = serie_nome_valor(texto(celula_por_inicio(nb, "# 2.3 Método 3")))
    exige(len(r["mi"]) == len(r["rf"]) == len(r["rfe"]) == 15, "rankings 2.1 a 2.3")

    t = texto(celula_por_inicio(nb, "# 2.4 Comparação dos três métodos"))
    r["spearman"] = {f"{a} x {b}": float(v)
                     for a, b, v in re.findall(r"Spearman (\w+) x (\w+): ([-\d.]+)", t)}
    r["postos"] = {m.group(1): {"MI": int(m.group(2)), "RF": int(m.group(3)),
                                "RFE": int(m.group(4)), "media": float(m.group(5))}
                   for m in re.finditer(r"^([A-Z_]+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s*$", t, re.M)}
    exige(len(r["spearman"]) == 3 and len(r["postos"]) == 15, "comparação 2.4")

    # 2.5: listas candidatas (média em 5 folds); a tabela tem índice de dois níveis
    t = texto(celula_por_inicio(nb, "# 2.5 Os conjuntos funcionam?"))
    bloco = t.split("Nº de folds")[0]
    linhas, modelo = [], None
    for ln in bloco.splitlines():
        tok = ln.split()
        if len(tok) < 8 or not re.fullmatch(r"-?\d+\.\d+", tok[-1]):
            continue
        nums = [float(x) for x in tok[-6:]]
        conjunto = " ".join(tok[-8:-6])
        prefixo = " ".join(tok[:-8])
        modelo = prefixo or modelo
        linhas.append({"modelo": modelo, "conjunto": conjunto, "auc": nums[0], "pr_auc": nums[1],
                       "d_auc": nums[2], "d_auc_dp": nums[3], "d_pr": nums[4], "d_pr_dp": nums[5]})
    exige(len(linhas) == 18, f"tabela 2.5 ({len(linhas)} linhas)")
    r["selecao"] = linhas

    t = texto(celula_por_inicio(nb, "# 2.6 Decisão"))
    ma = re.search(r"Conjuntos aceitos pela regra: (\[.*\])", t)
    me = re.search(r"Escolhido: (.+?) \(", t)
    mf = re.search(r"fora:\s+(\[.*\])", t)
    exige(ma and me and mf, "decisão 2.6")
    r["selecao_aceitos"] = ast.literal_eval(ma.group(1))
    r["selecao_escolhido"] = me.group(1)
    r["selecao_fora"] = ast.literal_eval(mf.group(1))

    # Seção 4.1: validação cruzada com 10 folds (tabela exibida)
    df = tabela_html(celula_por_inicio(nb, "# 4.1 Validação cruzada com os pipelines"))
    cv = []
    for _, row in df.iterrows():
        item = {"modelo": row["Modelo"], "auc_treino": float(row["AUC Treino"])}
        for col, chave in [("Acurácia", "acuracia"), ("Precisão", "precisao"), ("Recall", "recall"),
                           ("F1", "f1"), ("AUC-ROC", "auc")]:
            item[chave], item[chave + "_dp"] = media_dp(row[col])
        cv.append(item)
    exige(len(cv) == 7, "tabela 4.1")
    r["cv"] = cv

    # 4.2: Friedman e Wilcoxon
    t = texto(celula_por_inicio(nb, "# 4.2 Testes estatísticos"))
    mf = re.search(r"χ² = ([\d.]+), p = ([\d.e-]+)", t)
    mw = re.search(r"Wilcoxon \((.+?) vs (.+?)\):\s*W = ([\d.]+), p = ([\d.e-]+)", t)
    exige(mf and mw, "testes 4.2")
    r["friedman"] = {"qui2": float(mf.group(1)), "p_impresso": mf.group(2), "n_folds": 10,
                     "n_modelos": len(cv)}
    r["wilcoxon"] = {"modelo_a": mw.group(1), "modelo_b": mw.group(2), "W": float(mw.group(3)),
                     "p": float(mw.group(4))}

    # Seção 5.1: resultado da busca
    t = texto(celula_por_inicio(nb, "# 5.1 Resultado da busca"))
    mp = re.search(r"Melhores parâmetros:\s*(\{.*\})", t)
    mv = re.search(r"AUC validação \(CV\):\s*([\d.]+) ± ([\d.]+)", t)
    mt = re.search(r"AUC treino \(CV\):\s*([\d.]+)", t)
    exige(mp and mv and mt, "resultado 5.1")
    r["busca"] = {"parametros": ast.literal_eval(mp.group(1)), "auc_cv": float(mv.group(1)),
                  "auc_cv_dp": float(mv.group(2)), "auc_treino": float(mt.group(1))}
    return r


def main():
    parcial = extrair_parcial(json.load(open(NB_PARCIAL, encoding="utf-8")))
    final = extrair_final(json.load(open(NB_FINAL, encoding="utf-8")))
    SAIDA.write_text(json.dumps({"parcial": parcial, "final": final}, ensure_ascii=False, indent=2),
                     encoding="utf-8")
    print(f"Resultados gravados em {SAIDA}")

    if "--oof" in sys.argv:
        gerar_oof()


def gerar_oof():
    """Probabilidades fora do fold no TREINO, para escolher o limiar sem tocar no teste."""
    import numpy as np
    from sklearn.base import clone
    from sklearn.model_selection import StratifiedKFold, cross_val_predict

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import nucleo

    dados = nucleo.carregar_dados(PASTA)
    modelo = nucleo.carregar_modelo(PASTA)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=nucleo.SEED)
    # clone: pipeline com os MESMOS hiperparâmetros, sem os pesos treinados no treino inteiro.
    # Cada fold treina do zero com 4/5 do treino e prevê o 1/5 restante.
    proba = cross_val_predict(clone(modelo), dados.X_train, dados.y_train, cv=cv,
                              method="predict_proba", n_jobs=-1)[:, 1]
    destino = Path(__file__).resolve().parent / "oof_treino.npy"
    np.save(destino, proba)
    print(f"Probabilidades fora do fold gravadas em {destino}")


if __name__ == "__main__":
    main()
