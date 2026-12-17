"""Carga dos dados, do modelo e cálculo das métricas usadas no dashboard.

Este módulo repete, sem alterar, as regras da seção 1.1 do notebook final (que por sua vez repete
a seção 2.0 da parcial). Se as regras mudarem no notebook, mude aqui também: as conferências de
`carregar_dados` param o dashboard se os dados deixarem de bater com o split da parcial.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix,
                             f1_score, precision_recall_curve, precision_score, recall_score,
                             roc_auc_score, roc_curve)

SEED = 42

COLS_NUM_ORIG = ["IDADEMAE", "IDADEPAI", "QTDFILVIVO", "QTDFILMORT", "QTDGESTANT",
                 "QTDPARTNOR", "QTDPARTCES", "MESPRENAT"]
COLS_CAT_ORIG = ["ESTCIVMAE", "ESCMAE", "RACACORMAE", "OCUPACAO", "GRAVIDEZ", "SEXO",
                 "RESIDE_CAPITAL"]
ATRIBUTOS = COLS_NUM_ORIG + COLS_CAT_ORIG

MAPAS = {
    "ESTCIVMAE":  {1: "solteira", 2: "casada", 3: "viúva", 4: "separada", 5: "união estável"},
    "ESCMAE":     {1: "nenhuma", 2: "1-3 anos", 3: "4-7 anos", 4: "8-11 anos", 5: "12+ anos"},
    "RACACORMAE": {1: "branca", 2: "preta", 3: "amarela", 4: "parda", 5: "indígena"},
    "GRAVIDEZ":   {1: "única", 2: "dupla", 3: "tripla+"},
    "SEXO":       {1: "masculino", 2: "feminino"},
}
CBO_ESPECIAL = {"999991": "estudante", "999992": "dona de casa",
                "999993": "aposentada", "999994": "desempregada"}
CBO_GRUPO = {"0": "forças armadas/segurança", "1": "dirigentes", "2": "profissionais nível superior",
             "3": "técnicos nível médio", "4": "serviços administrativos", "5": "serviços e comércio",
             "6": "agropecuária", "7": "produção industrial", "8": "produção industrial",
             "9": "manutenção e reparação"}
COLS_TEXTO = ["CODESTAB", "CODMUNNASC", "CODMUNRES", "CODMUNNATU", "CODOCUPMAE", "CODANOMAL",
              "DTNASC", "HORANASC", "DTCADASTRO", "DTRECEBIM", "DTRECORIGA", "DTNASCMAE",
              "DTULTMENST", "DTDECLARAC", "NUMEROLOTE", "VERSAOSIST"]

# Rótulos legíveis para a interface
NOMES = {
    "IDADEMAE": "Idade da mãe", "IDADEPAI": "Idade do pai", "QTDFILVIVO": "Filhos vivos anteriores",
    "QTDFILMORT": "Perdas fetais anteriores", "QTDGESTANT": "Gestações anteriores",
    "QTDPARTNOR": "Partos normais anteriores", "QTDPARTCES": "Cesáreas anteriores",
    "MESPRENAT": "Mês de início do pré-natal", "ESTCIVMAE": "Estado civil da mãe",
    "ESCMAE": "Escolaridade da mãe", "RACACORMAE": "Raça/cor da mãe", "OCUPACAO": "Ocupação da mãe",
    "GRAVIDEZ": "Tipo de gravidez", "SEXO": "Sexo do bebê", "RESIDE_CAPITAL": "Residência",
}


# ----------------------------------------------------------------------------------------------
# Classe usada dentro do modelo salvo
# ----------------------------------------------------------------------------------------------
class SeletorDeAtributos(BaseEstimator, TransformerMixin):
    """Mesma interface da classe da seção 3.1 do notebook final.

    O joblib guarda só o NOME da classe e os atributos do objeto (metodo, k, atributos_); o código
    tem de existir no momento do load. Para prever, basta o `transform`, que não depende do
    ranking. O `fit` aqui só cobre k = 15 (todos os atributos), o caso do modelo final; refazer o
    ranking com k menor exige as funções da seção 2 do notebook.
    """

    def __init__(self, metodo="RFE", k=13):
        self.metodo = metodo
        self.k = k

    def fit(self, X, y=None):
        if self.metodo != "Todos" and self.k < len(ATRIBUTOS):
            raise NotImplementedError("o dashboard só retreina com k = 15; use o notebook para k menor")
        self.atributos_ = list(ATRIBUTOS)
        return self

    def transform(self, X):
        return X[self.atributos_]

    def get_feature_names_out(self, input_features=None):
        return np.array(self.atributos_)


def carregar_modelo(pasta: Path):
    """Carrega modelo_final.joblib.

    O notebook definiu SeletorDeAtributos no módulo __main__, e o pickle procura a classe lá.
    No Streamlit (e em scripts), __main__ é outro módulo, então a classe é registrada nele antes
    do load. Sem isso: AttributeError "Can't get attribute 'SeletorDeAtributos' on <module '__main__'>".
    """
    sys.modules["__main__"].SeletorDeAtributos = SeletorDeAtributos
    return joblib.load(pasta / "modelo_final.joblib")


# ----------------------------------------------------------------------------------------------
# Dados
# ----------------------------------------------------------------------------------------------
@dataclass
class Dados:
    X_train: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series
    conferencias: list = field(default_factory=list)   # (descrição, passou?)


def montar_X(bruto: pd.DataFrame) -> pd.DataFrame:
    """Regras fixas da seção 1.1: nada é aprendido dos dados; faltantes ficam como NaN."""
    X = bruto[COLS_NUM_ORIG].copy()
    X.loc[X["MESPRENAT"] == 99, "MESPRENAT"] = np.nan
    X.loc[X["IDADEPAI"] >= 99, "IDADEPAI"] = np.nan
    for c in ["QTDFILVIVO", "QTDFILMORT", "QTDGESTANT", "QTDPARTNOR", "QTDPARTCES"]:
        X.loc[X[c] >= 20, c] = np.nan
    for c, mapa in MAPAS.items():
        X[c] = bruto[c].map(mapa)
    ocup = bruto["CODOCUPMAE"]
    X["OCUPACAO"] = ocup.map(CBO_ESPECIAL).fillna(ocup.str[0].map(CBO_GRUPO))
    X["RESIDE_CAPITAL"] = np.where(bruto["CODMUNRES"] == "431490", "Porto Alegre", "interior")
    return X[ATRIBUTOS]


def carregar_dados(pasta: Path) -> Dados:
    caminho = pasta / "sinasc_rs_2024_completo.csv"
    if not caminho.exists():
        raise FileNotFoundError(f"{caminho.name} não encontrado: rode a seção 1.1 do notebook final "
                                "uma vez (ela baixa e grava o arquivo).")
    bruto = pd.read_csv(caminho, dtype={c: str for c in COLS_TEXTO}, low_memory=False)
    # Mesma ordem da parcial: remove registros sem PESO e só então renumera.
    bruto = bruto[bruto["PESO"].notna()].reset_index(drop=True)
    alvo = (bruto["PESO"] < 2500).astype(int)
    X = montar_X(bruto)

    split = pd.read_csv(pasta / "split_indices.csv")
    idx_tr = split.loc[split["conjunto"] == "treino", "indice"].to_numpy()
    idx_te = split.loc[split["conjunto"] == "teste", "indice"].to_numpy()
    y_train = pd.read_csv(pasta / "y_train.csv").squeeze()
    y_test = pd.read_csv(pasta / "y_test.csv").squeeze()

    d = Dados(X.loc[idx_tr].reset_index(drop=True), X.loc[idx_te].reset_index(drop=True),
              y_train, y_test)
    # Mesmas conferências da seção 1.1: o dashboard avisa em vez de mostrar números de outra base.
    d.conferencias = [
        ("Treino e teste não compartilham linhas", set(idx_tr).isdisjoint(idx_te)),
        ("O split cobre a base inteira", len(idx_tr) + len(idx_te) == len(X)),
        ("Alvo do treino igual ao y_train.csv da parcial", np.array_equal(alvo.loc[idx_tr], y_train)),
        ("Alvo do teste igual ao y_test.csv da parcial", np.array_equal(alvo.loc[idx_te], y_test)),
        (f"Tamanhos: treino {len(idx_tr):,} e teste {len(idx_te):,} linhas".replace(",", "."),
         (len(idx_tr), len(idx_te)) == (89588, 22398)),
    ]
    return d


# ----------------------------------------------------------------------------------------------
# Métricas
# ----------------------------------------------------------------------------------------------
def metricas_limiar(y, proba, limiar):
    pred = (proba >= limiar).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {
        "precisao": precision_score(y, pred, zero_division=0),
        "recall": recall_score(y, pred, zero_division=0),
        "f1": f1_score(y, pred, zero_division=0),
        "acuracia": (tp + tn) / len(y),
        "sinalizados": int(tp + fp),
        "matriz": np.array([[tn, fp], [fn, tp]]),
    }


def metricas_globais(y, proba):
    return {
        "auc": roc_auc_score(y, proba),
        "pr_auc": average_precision_score(y, proba),
        "brier": brier_score_loss(y, proba),
        # Referência do Brier: prever sempre a prevalência p dá p(1 - p).
        "brier_ref": y.mean() * (1 - y.mean()),
    }


def curvas(y, proba):
    fpr, tpr, _ = roc_curve(y, proba)
    prec, rec, _ = precision_recall_curve(y, proba)
    return {"fpr": fpr, "tpr": tpr, "precisao": prec, "recall": rec}


def calibracao(y, proba, n_faixas=10):
    """Curva de calibração por quantis: cada faixa tem o mesmo número de casos.

    Por quê quantis: quase todas as probabilidades ficam abaixo de 0,3; faixas de largura fixa
    deixariam as faixas altas com poucos casos e pontos instáveis.
    """
    df = pd.DataFrame({"y": np.asarray(y), "p": proba})
    df["faixa"] = pd.qcut(df["p"], q=n_faixas, duplicates="drop")
    g = df.groupby("faixa", observed=True).agg(prevista=("p", "mean"), observada=("y", "mean"),
                                               n=("y", "size"))
    return g.reset_index(drop=True)


def metricas_por_grupo(X, y, proba, coluna, limiar):
    """AUC e recall separados por grupo: a métrica global pode esconder um grupo mal atendido."""
    linhas = []
    grupos = X[coluna].fillna("faltante")
    for g in grupos.unique():
        m = (grupos == g).to_numpy()
        yg, pg = y[m], proba[m]
        auc = roc_auc_score(yg, pg) if yg.nunique() == 2 else np.nan
        rec = recall_score(yg, (pg >= limiar).astype(int), zero_division=0) if yg.sum() else np.nan
        linhas.append({"grupo": g, "n": int(m.sum()), "baixo_peso": int(yg.sum()),
                       "prevalencia": yg.mean(), "auc": auc, "recall": rec})
    return pd.DataFrame(linhas).sort_values("n", ascending=False).reset_index(drop=True)


def limiar_f1_maximo(y, proba):
    """Limiar que maximiza o F1, calculado nas probabilidades fora do fold do TREINO."""
    prec, rec, lim = precision_recall_curve(y, proba)
    f1 = 2 * prec[:-1] * rec[:-1] / np.clip(prec[:-1] + rec[:-1], 1e-12, None)
    i = int(np.nanargmax(f1))
    return float(lim[i]), float(f1[i])
