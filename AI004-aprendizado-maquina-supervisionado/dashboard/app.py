"""Dashboard de apresentação e validação — IA004, risco de baixo peso ao nascer (SINASC RS 2024).

Execução (na pasta AI004-aprendizado-maquina-supervisionado):
    python3 dashboard/extrair_resultados.py --oof     # uma vez, ou após reexecutar os notebooks
    python3 -m streamlit run dashboard/app.py

Duas fontes de números, sempre identificadas na tela:
- "do notebook": lidos das saídas salvas (dashboard/resultados.json). Recalcular a validação
  cruzada e a busca levaria dezenas de minutos.
- "calculado aqui": o modelo salvo (modelo_final.joblib) avaliado agora no teste. É a avaliação
  ÚNICA do modelo final que o enunciado pede; nenhum outro modelo é avaliado no teste.
"""
import json
import sys
from importlib import metadata
from pathlib import Path

import streamlit as st

# Conferência do ambiente ANTES dos demais imports. Por quê: o modelo salvo só carrega com o
# scikit-learn usado no treino (1.6.1). Rodar com outro Python (ex.: o do pyenv, sem joblib)
# daria um ModuleNotFoundError pouco claro; aqui a tela diz qual comando usar.
SKLEARN_TREINO = "1.6.1"
_faltando = []
for _pacote in ("joblib", "scikit-learn", "numpy", "pandas", "scipy", "plotly", "lxml"):
    try:
        _versao = metadata.version(_pacote)
    except metadata.PackageNotFoundError:
        _faltando.append(f"{_pacote} (não instalado)")
        continue
    if _pacote == "scikit-learn" and _versao != SKLEARN_TREINO:
        _faltando.append(f"scikit-learn {_versao} (o modelo exige {SKLEARN_TREINO})")
if _faltando:
    st.error(f"Este Python ({sys.executable}, versão {sys.version.split()[0]}) não serve para o "
             f"dashboard: {'; '.join(_faltando)}.")
    st.markdown("Rode com o ambiente do dashboard, na pasta `AI004-aprendizado-maquina-supervisionado`:")
    st.code("dashboard/.venv/bin/python -m streamlit run dashboard/app.py", language="bash")
    st.caption("Se a pasta dashboard/.venv não existir, veja os passos em dashboard/README.md.")
    st.stop()

import numpy as np                     # noqa: E402  (depois da conferência do ambiente)
import pandas as pd                    # noqa: E402
import plotly.graph_objects as go      # noqa: E402
from scipy.stats import chi2           # noqa: E402

import nucleo

PASTA_DASH = Path(__file__).resolve().parent
PASTA = PASTA_DASH.parent

# Cores: azul = modelo final / entrega final; laranja = entrega parcial; cinza = demais.
# Par azul-laranja escolhido por continuar distinguível para daltonismo vermelho-verde.
AZUL, LARANJA, CINZA, CINZA_CLARO = "#2563EB", "#EA7317", "#8A8F98", "#D5D8DD"

NOMES_PARCIAL = {"Logistic Regression": "Regressão Logística", "Decision Tree": "Árvore de Decisão",
                 "Naive Bayes": "Naive Bayes", "Random Forest": "Random Forest", "KNN": "KNN"}

st.set_page_config(page_title="Baixo peso ao nascer — IA004", page_icon="📊", layout="wide")


# ----------------------------------------------------------------------------------------------
# Utilitários
# ----------------------------------------------------------------------------------------------
def br(x, casas=4):
    """Número no formato brasileiro (vírgula decimal, ponto de milhar)."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    s = f"{x:,.{casas}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def pct(x, casas=1):
    return br(100 * x, casas) + "%"


def layout(fig, altura=360, **kw):
    """Estilo comum: grade discreta, sem título interno (o título fica no Streamlit)."""
    fig.update_layout(template="plotly_white", height=altura, margin=dict(l=10, r=10, t=30, b=10),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0), **kw)
    return fig


def grafico(fig):
    st.plotly_chart(fig, config={"displaylogo": False})


# ----------------------------------------------------------------------------------------------
# Carga (em cache: roda uma vez por sessão do servidor)
# ----------------------------------------------------------------------------------------------
@st.cache_data
def carregar_resultados():
    caminho = PASTA_DASH / "resultados.json"
    if not caminho.exists():
        return None
    return json.loads(caminho.read_text(encoding="utf-8"))


@st.cache_resource
def carregar_tudo():
    dados = nucleo.carregar_dados(PASTA)
    modelo = nucleo.carregar_modelo(PASTA)
    proba_teste = modelo.predict_proba(dados.X_test)[:, 1]
    caminho_oof = PASTA_DASH / "oof_treino.npy"
    proba_oof = np.load(caminho_oof) if caminho_oof.exists() else None
    return dados, modelo, proba_teste, proba_oof


R = carregar_resultados()
if R is None:
    st.error("dashboard/resultados.json não encontrado. Rode antes: "
             "`python3 dashboard/extrair_resultados.py --oof`")
    st.stop()
P, F = R["parcial"], R["final"]

try:
    dados, modelo, proba_teste, proba_oof = carregar_tudo()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

y_test = dados.y_test.to_numpy()
y_train = dados.y_train.to_numpy()
glob_teste = nucleo.metricas_globais(dados.y_test, proba_teste)

# ----------------------------------------------------------------------------------------------
# Barra lateral: limiar de decisão
# ----------------------------------------------------------------------------------------------
st.sidebar.header("Limiar de decisão")
st.sidebar.caption("Probabilidade a partir da qual a gestante é sinalizada como risco. "
                   "Afeta precisão, recall e matriz de confusão; não afeta AUC nem Brier.")
if proba_oof is not None:
    lim_f1, f1_oof = nucleo.limiar_f1_maximo(dados.y_train, proba_oof)
    opcoes = {"0,50 (padrão do scikit-learn)": 0.5,
              f"{br(lim_f1, 3)} (F1 máximo no treino, fora do fold)": round(lim_f1, 3),
              "Escolher manualmente": None}
else:
    lim_f1 = None
    opcoes = {"0,50 (padrão do scikit-learn)": 0.5, "Escolher manualmente": None}
escolha = st.sidebar.radio("Limiar", list(opcoes), label_visibility="collapsed")
limiar = opcoes[escolha]
if limiar is None:
    limiar = st.sidebar.slider("Limiar", 0.02, 0.60, 0.50, 0.01)
st.sidebar.markdown(f"**Limiar em uso: {br(limiar, 3)}**")
if proba_oof is None:
    st.sidebar.info("Sem `oof_treino.npy`: rode `extrair_resultados.py --oof` para escolher o "
                    "limiar no treino em vez de olhar o teste.")
st.sidebar.divider()
st.sidebar.caption("Escolha o limiar olhando o treino (probabilidades fora do fold). "
                   "O teste só confirma: ajustar o limiar até o teste ficar bom é vazamento.")

# ----------------------------------------------------------------------------------------------
# Cabeçalho
# ----------------------------------------------------------------------------------------------
st.title("Risco de baixo peso ao nascer — SINASC RS 2024")
st.caption("IA004 — Aprendizado de Máquina Supervisionado (UFRGS) · Lucas Valandro da Rocha · "
           "Entrega parcial → entrega final")

abas = st.tabs(["Visão geral", "Dados (parcial)", "Seleção de atributos", "Comparação de modelos",
                "Modelo final", "Simulador"])

# ==============================================================================================
# 1. Visão geral
# ==============================================================================================
with abas[0]:
    total = P["alvo"]["adequado"] + P["alvo"]["baixo_peso"]
    c = st.columns(4)
    c[0].metric("Nascimentos (mães residentes no RS)", br(total, 0))
    c[1].metric("Baixo peso (< 2.500 g)", br(P["alvo"]["pct_baixo_peso"], 2) + "%",
                help="Quem sempre responde 'não é baixo peso' acerta 90,1%: por isso a métrica "
                     "principal é a AUC-ROC, não a acurácia.")
    c[2].metric("AUC teste — parcial", br(P["teste"]["auc"]),
                help=f"{NOMES_PARCIAL.get(P['teste']['modelo'], P['teste']['modelo'])} com parâmetros "
                     "padrão (do notebook parcial).")
    c[3].metric("AUC teste — final", br(glob_teste["auc"]),
                delta=br(glob_teste["auc"] - P["teste"]["auc"]),
                help="Gradient Boosting otimizado, calculado aqui com modelo_final.joblib.")

    st.subheader("O que mudou da parcial para a final")
    mudancas = pd.DataFrame([
        ["Validação", "5 folds sobre X_train_prep (pré-processamento ajustado no treino inteiro)",
         "10 folds com Pipeline: pré-processamento refeito em cada fold"],
        ["Seleção de atributos", "Só exclusão por domínio (vazamento do parto)",
         "MI, Random Forest e RFE comparados; seleção dentro do Pipeline"],
        ["Algoritmos", "5 (RL, Árvore, NB, RF, KNN)", "7 (+ Gradient Boosting, AdaBoost)"],
        ["Testes estatísticos", "—", "Friedman + Wilcoxon pareado"],
        ["Otimização", "—", "RandomizedSearchCV, 20 combinações, 5 folds"],
        ["Melhor modelo", "Regressão Logística", "Gradient Boosting otimizado"],
    ], columns=["Etapa", "Entrega parcial", "Entrega final"])
    st.dataframe(mudancas, hide_index=True, width="stretch")

    st.subheader("Conferências de integridade")
    st.caption("As mesmas verificações da seção 1.1 do notebook final, refeitas ao abrir o dashboard.")
    pr_nb = {"precisao": 0.66, "recall": 0.16, "f1": 0.26}   # classification_report da seção 6.4
    m05 = nucleo.metricas_limiar(y_test, proba_teste, 0.5)
    checks = list(dados.conferencias) + [
        ("Modelo recarregado reproduz o classification_report da 6.4 (limiar 0,5, 2 casas)",
         all(round(m05[k], 2) == v for k, v in pr_nb.items())),
        ("Modelo usa os 15 atributos escolhidos na busca (selector__k = 15)",
         len(modelo.named_steps["selector"].atributos_) == F["busca"]["parametros"]["selector__k"]),
    ]
    for desc, ok in checks:
        st.markdown(f"{'✅' if ok else '❌'} {desc}")

    st.subheader("Situação frente ao enunciado")
    st.caption("Conforme relatorio_problemas_entrega_final.md (17/12/2026). Atualize ao corrigir.")
    situacao = pd.DataFrame([
        ["Pipeline anti-vazamento", "20%", "✅", "Seleção + pré-processamento + modelo no Pipeline"],
        ["Seleção com ≥ 2 métodos", "15%", "✅", "3 métodos (MI, RF, RFE)"],
        ["≥ 5 algoritmos, Friedman + teste pareado", "15%", "✅", "7 algoritmos, 10 folds"],
        ["Otimização por CV no Pipeline", "20%", "✅", "Falta texto de conclusão na seção 5"],
        ["Teste usado uma vez, só no modelo otimizado", "—", "⚠️",
         "Seções 6.1–6.3 avaliam os 7 modelos no teste; 6.4 sem AUC/PR-AUC"],
        ["Model card (PDF)", "15%", "⚠️", "Gerado; campos de teste pendentes"],
        ["Vídeo (até 5 min)", "15%", "⬜", "Pendente"],
        ["Bônus: dashboard", "+5%", "✅", "Este dashboard"],
        ["Bônus: calibração + Brier", "+3%", "⚠️", "Calculado aqui; ainda não está no notebook"],
    ], columns=["Item", "Peso", "Situação", "Observação"])
    st.dataframe(situacao, hide_index=True, width="stretch")

# ==============================================================================================
# 2. Dados (entrega parcial)
# ==============================================================================================
with abas[1]:
    st.caption("Resultados da EDA da entrega parcial, feita só no conjunto de treino.")
    c = st.columns(3)
    c[0].metric("Treino", br(len(y_train), 0), help="80%, estratificado")
    c[1].metric("Teste", br(len(y_test), 0), help="20%, separado antes da EDA")
    c[2].metric("Baixo peso em ambos", pct(y_train.mean(), 2))

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Associação com o alvo — categóricas")
        st.caption("V de Cramér do qui-quadrado (do notebook). Acima de 0,1 já é associação fraca; "
                   "só o tipo de gravidez passa disso.")
        q = pd.DataFrame(P["qui_quadrado"]).sort_values("v_cramer")
        fig = go.Figure(go.Bar(
            x=q["v_cramer"], y=[nucleo.NOMES[v] for v in q["variavel"]], orientation="h",
            marker_color=[AZUL if v == "GRAVIDEZ" else CINZA for v in q["variavel"]],
            customdata=np.stack([q["qui2"], q["p_valor"], q["significativo"]], axis=1),
            hovertemplate="%{y}<br>V = %{x:.3f}<br>χ² = %{customdata[0]:.1f}"
                          "<br>p = %{customdata[1]:.1e}<br>significativo (Bonferroni): "
                          "%{customdata[2]}<extra></extra>"))
        grafico(layout(fig, 300, xaxis_title="V de Cramér"))
    with col2:
        st.subheader("Associação com o alvo — numéricas")
        st.caption("Tamanho de efeito |r| do Mann-Whitney (do notebook). Todos desprezíveis (< 0,1): "
                   "significativos só pelo tamanho da amostra.")
        mw = pd.DataFrame(P["mann_whitney"]).sort_values("efeito_r")
        fig = go.Figure(go.Bar(
            x=mw["efeito_r"], y=[nucleo.NOMES[v] for v in mw["variavel"]], orientation="h",
            marker_color=CINZA,
            customdata=np.stack([mw["media_adequado"], mw["media_baixo_peso"], mw["p_valor"]], axis=1),
            hovertemplate="%{y}<br>|r| = %{x:.3f}<br>média adequado = %{customdata[0]:.2f}"
                          "<br>média baixo peso = %{customdata[1]:.2f}<br>p = %{customdata[2]:.1e}"
                          "<extra></extra>"))
        grafico(layout(fig, 300, xaxis_title="|r|", xaxis_range=[0, 0.1]))

    st.subheader("Taxa de baixo peso por categoria (treino)")
    st.caption("Calculado aqui. A linha tracejada é a taxa geral (9,9%).")
    cat = st.selectbox("Atributo", nucleo.COLS_CAT_ORIG, format_func=nucleo.NOMES.get, index=4)
    g = (pd.DataFrame({"g": dados.X_train[cat].fillna("faltante"), "y": y_train})
         .groupby("g")["y"].agg(["mean", "size", "sum"]).sort_values("mean"))
    fig = go.Figure(go.Bar(
        x=g["mean"], y=g.index, orientation="h", marker_color=AZUL,
        customdata=np.stack([g["size"], g["sum"]], axis=1),
        hovertemplate="%{y}<br>taxa = %{x:.1%}<br>n = %{customdata[0]:,}<br>baixo peso = "
                      "%{customdata[1]:,}<extra></extra>"))
    fig.add_vline(x=y_train.mean(), line_dash="dash", line_color=CINZA)
    grafico(layout(fig, 60 + 32 * len(g), xaxis_tickformat=".0%", xaxis_title="Taxa de baixo peso"))
    if (g["size"] < 500).any():
        st.caption("Categorias com menos de 500 nascimentos: " +
                   ", ".join(f"{i} (n = {br(n, 0)})" for i, n in g["size"][g["size"] < 500].items()) +
                   ". Taxas instáveis.")

# ==============================================================================================
# 3. Seleção de atributos (entrega final, seção 2)
# ==============================================================================================
with abas[2]:
    st.caption("Do notebook final, seção 2. Rankings feitos no treino inteiro; na seção 3 a seleção "
               "passa para dentro do Pipeline.")
    postos = (pd.DataFrame(F["postos"]).T.reset_index(names="atributo").sort_values("media"))
    postos["Atributo"] = postos["atributo"].map(nucleo.NOMES)
    postos["Importância RF"] = postos["atributo"].map(F["rf"])
    postos["MI (×1000)"] = postos["atributo"].map(F["mi"])

    col1, col2 = st.columns([3, 2])
    with col1:
        st.subheader("Posto de cada atributo nos três métodos")
        fig = go.Figure()
        for metodo, cor, simbolo in [("MI", LARANJA, "circle"), ("RF", AZUL, "diamond"),
                                     ("RFE", CINZA, "square")]:
            fig.add_trace(go.Scatter(
                x=postos[metodo], y=postos["Atributo"], mode="markers", name=metodo,
                marker=dict(color=cor, size=11, symbol=simbolo, line=dict(color="white", width=2)),
                hovertemplate="%{y}<br>" + metodo + ": posto %{x}<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        grafico(layout(fig, 480, xaxis=dict(title="Posto (1 = mais importante)", tickvals=[1, 3, 5, 7, 9, 11, 13, 15],
                                            range=[0.5, 15.5])))
    with col2:
        st.subheader("Concordância entre métodos")
        st.caption("Correlação de Spearman entre os rankings.")
        for par, v in F["spearman"].items():
            st.metric(par.replace(" x ", " × "), br(v, 2))
        st.markdown("O RFE discorda dos outros dois: mede a contribuição **dentro de um modelo "
                    "linear**, enquanto MI e RF captam relações não lineares e são enviesados para "
                    "atributos com muitos valores distintos (idades).")

    st.dataframe(postos[["Atributo", "MI", "RF", "RFE", "media", "Importância RF", "MI (×1000)"]]
                 .rename(columns={"media": "Posto médio"}), hide_index=True, width="stretch",
                 column_config={"Importância RF": st.column_config.ProgressColumn(
                     format="%.4f", min_value=0, max_value=1)})

    st.subheader("As listas reduzidas funcionam? (seção 2.5)")
    st.caption("Diferença de AUC em relação aos 15 atributos, média de 5 folds ± desvio padrão. "
               "Barras cruzando o zero = sem perda mensurável.")
    sel = pd.DataFrame(F["selecao"])
    sel = sel[sel["conjunto"] != "Todos 15"]
    col1, col2 = st.columns(2)
    for col, nome_modelo in zip((col1, col2), sel["modelo"].unique()):
        s = sel[sel["modelo"] == nome_modelo]
        with col:
            st.markdown(f"**{nome_modelo}**")
            cores = [AZUL if cj == F["selecao_escolhido"] else
                     (LARANJA if cj in F["selecao_aceitos"] else CINZA) for cj in s["conjunto"]]
            fig = go.Figure(go.Scatter(
                x=s["d_auc"], y=s["conjunto"], mode="markers",
                marker=dict(color=cores, size=11),
                error_x=dict(type="data", array=s["d_auc_dp"], color=CINZA_CLARO, thickness=2),
                customdata=np.stack([s["auc"], s["pr_auc"]], axis=1),
                hovertemplate="%{y}<br>ΔAUC = %{x:+.4f}<br>AUC = %{customdata[0]:.4f}"
                              "<br>PR-AUC = %{customdata[1]:.4f}<extra></extra>"))
            fig.add_vline(x=0, line_color=CINZA)
            fig.update_yaxes(autorange="reversed")
            grafico(layout(fig, 340, xaxis_title="ΔAUC vs 15 atributos"))
    st.markdown(f"Azul = escolhido na seção 2.6 (**{F['selecao_escolhido']}**, sem "
                f"{', '.join(nucleo.NOMES[a] for a in F['selecao_fora'])}). Laranja = também aceito "
                f"pela regra. A busca da seção 5 acabou escolhendo **k = "
                f"{F['busca']['parametros']['selector__k']}** (todos os atributos).")

# ==============================================================================================
# 4. Comparação de modelos (seção 4 da final x seção 4 da parcial)
# ==============================================================================================
with abas[3]:
    cv = pd.DataFrame(F["cv"]).sort_values("auc")
    cvp = {NOMES_PARCIAL[x["modelo"]]: x for x in P["cv"]}

    st.subheader("AUC-ROC na validação cruzada")
    st.caption("Do notebook. Final: 10 folds com Pipeline (média ± desvio). Parcial: 5 folds sobre "
               "dados já pré-processados no treino inteiro. Folds e protocolo diferentes: compare a "
               "ordem, não diferenças de terceira casa.")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[cvp[m]["auc_validacao"] if m in cvp else None for m in cv["modelo"]], y=cv["modelo"],
        mode="markers", name="Parcial (5 folds)",
        marker=dict(color=LARANJA, size=10, symbol="circle-open", line=dict(width=2)),
        hovertemplate="%{y}<br>parcial: %{x:.4f}<extra></extra>"))
    fig.add_trace(go.Scatter(
        x=cv["auc"], y=cv["modelo"], mode="markers", name="Final (10 folds)",
        marker=dict(color=AZUL, size=11),
        error_x=dict(type="data", array=cv["auc_dp"], color=AZUL, thickness=1.5),
        hovertemplate="%{y}<br>final: %{x:.4f}<extra></extra>"))
    grafico(layout(fig, 360, xaxis_title="AUC-ROC (validação)"))

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Treino × validação (overfitting)")
        st.caption("Do notebook final. Distância grande = o modelo decora o treino.")
        fig = go.Figure()
        for _, r in cv.iterrows():
            fig.add_trace(go.Scatter(x=[r["auc"], r["auc_treino"]], y=[r["modelo"]] * 2,
                                     mode="lines", line=dict(color=CINZA_CLARO, width=3),
                                     showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=cv["auc"], y=cv["modelo"], mode="markers", name="Validação",
                                 marker=dict(color=AZUL, size=11),
                                 hovertemplate="%{y}<br>validação %{x:.4f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=cv["auc_treino"], y=cv["modelo"], mode="markers", name="Treino",
                                 marker=dict(color=LARANJA, size=11, symbol="diamond"),
                                 hovertemplate="%{y}<br>treino %{x:.4f}<extra></extra>"))
        grafico(layout(fig, 340, xaxis_title="AUC-ROC"))
        st.caption("Random Forest (0,997) e KNN (0,862) com parâmetros padrão memorizam o treino; "
                   "os demais ficam a menos de 0,02 de distância.")
    with col2:
        st.subheader("Testes estatísticos")
        fr, wx = F["friedman"], F["wilcoxon"]
        gl = fr["n_modelos"] - 1
        p_exato = chi2.sf(fr["qui2"], gl)
        w_kendall = fr["qui2"] / (fr["n_folds"] * gl)
        st.metric("Friedman χ² (7 modelos, 10 folds)", br(fr["qui2"], 1),
                  help=f"O notebook imprime p = {fr['p_impresso']}; o valor exato é calculado aqui.")
        st.markdown(f"p = {format(p_exato, '.2e').replace('.', ',')} · W de Kendall = {br(w_kendall, 2)} "
                    f"(máximo possível de χ² = {fr['n_folds'] * gl}): a ordem dos modelos foi quase "
                    "a mesma em todos os folds.")
        st.metric(f"Wilcoxon {wx['modelo_a']} × {wx['modelo_b']}", f"p = {br(wx['p'], 4)}",
                  help=f"W = {wx['W']:.0f}: soma dos postos dos folds em que {wx['modelo_b']} venceu.")
        st.markdown(f"{wx['modelo_a']} venceu em 9 dos 10 folds. Diferença consistente, mas pequena: "
                    f"{br(cv['auc'].max() - cv.sort_values('auc')['auc'].iloc[-2])} de AUC.")
        st.info("O menor p possível do Wilcoxon com n folds é 2/2ⁿ: 0,0625 com 5 folds (nunca "
                "significativo) e 0,002 com 10. Por isso a comparação usa 10 folds.")

    st.subheader("Todas as métricas (validação cruzada, 10 folds)")
    tab = cv.sort_values("auc", ascending=False)
    st.dataframe(pd.DataFrame({
        "Modelo": tab["modelo"],
        **{nome: [f"{br(m)} ± {br(d)}" for m, d in zip(tab[k], tab[k + "_dp"])]
           for nome, k in [("AUC-ROC", "auc"), ("Acurácia", "acuracia"), ("Precisão", "precisao"),
                           ("Recall", "recall"), ("F1", "f1")]},
        "AUC treino": [br(v) for v in tab["auc_treino"]],
    }), hide_index=True, width="stretch")
    st.caption("Precisão, recall e F1 com limiar 0,5: por isso o recall baixo em todos.")

# ==============================================================================================
# 5. Modelo final
# ==============================================================================================
with abas[4]:
    b = F["busca"]
    st.subheader("Gradient Boosting otimizado")
    c = st.columns(4)
    c[0].metric("AUC treino (média dos folds)", br(b["auc_treino"]), help="Do notebook, seção 5.1")
    c[1].metric("AUC validação cruzada", br(b["auc_cv"]), help=f"± {br(b['auc_cv_dp'])}, 5 folds")
    c[2].metric("AUC teste", br(glob_teste["auc"]), delta=br(glob_teste["auc"] - b["auc_cv"]),
                help="Calculado aqui. Delta em relação à validação cruzada.")
    c[3].metric("PR-AUC teste", br(glob_teste["pr_auc"]),
                help=f"Linha de base = prevalência ({br(y_test.mean(), 3)})")
    st.caption("Treino, validação e teste próximos (diferenças < 0,02): sem sinal de overfitting. "
               "O teste ficar levemente acima da validação está dentro da variação entre folds.")

    with st.expander("Hiperparâmetros escolhidos"):
        st.dataframe(pd.DataFrame([{"Hiperparâmetro": k.split("__")[1], "Valor": v}
                                   for k, v in b["parametros"].items()]),
                     hide_index=True, width="stretch")

    curv = nucleo.curvas(dados.y_test, proba_teste)
    m = nucleo.metricas_limiar(y_test, proba_teste, limiar)
    # Ponto do limiar atual nas curvas
    fpr_l = m["matriz"][0, 1] / m["matriz"][0].sum()

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Curva ROC (teste)** — AUC {br(glob_teste['auc'])}")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="Aleatório",
                                 line=dict(color=CINZA, dash="dash", width=1), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=curv["fpr"], y=curv["tpr"], mode="lines", name="Modelo",
                                 line=dict(color=AZUL, width=2),
                                 hovertemplate="FPR %{x:.3f}<br>recall %{y:.3f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=[fpr_l], y=[m["recall"]], mode="markers",
                                 name=f"Limiar {br(limiar, 2)}",
                                 marker=dict(color=LARANJA, size=12, line=dict(color="white", width=2))))
        grafico(layout(fig, 360, xaxis_title="Falsos positivos / negativos reais",
                       yaxis_title="Recall"))
    with col2:
        st.markdown(f"**Curva precisão × recall (teste)** — PR-AUC {br(glob_teste['pr_auc'])}")
        fig = go.Figure()
        fig.add_hline(y=y_test.mean(), line_dash="dash", line_color=CINZA,
                      annotation_text="prevalência", annotation_position="top right")
        fig.add_trace(go.Scatter(x=curv["recall"], y=curv["precisao"], mode="lines", name="Modelo",
                                 line=dict(color=AZUL, width=2),
                                 hovertemplate="recall %{x:.3f}<br>precisão %{y:.3f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=[m["recall"]], y=[m["precisao"]], mode="markers",
                                 name=f"Limiar {br(limiar, 2)}",
                                 marker=dict(color=LARANJA, size=12, line=dict(color="white", width=2))))
        grafico(layout(fig, 360, xaxis_title="Recall", yaxis_title="Precisão", yaxis_range=[0, 1]))

    st.subheader(f"Decisão com limiar {br(limiar, 3)}")
    col1, col2 = st.columns([2, 3])
    with col1:
        # Matriz de confusão como tabela: com só 4 células, números legíveis valem mais que cor.
        mat = m["matriz"]
        frac = mat / mat.sum(axis=1, keepdims=True)
        st.markdown("**Matriz de confusão (teste)**")
        st.table(pd.DataFrame(
            [[f"{br(mat[i, j], 0)} ({pct(frac[i, j])})" for j in range(2)] for i in range(2)],
            index=["Real: adequado", "Real: baixo peso"],
            columns=["Previsto: adequado", "Previsto: baixo peso"]))
        st.caption("Entre parênteses: fração da linha, ou seja, quanto de cada classe real cai em "
                   "cada previsão. Na linha 'baixo peso', a célula da direita é o recall.")
    with col2:
        linhas = [("Teste", y_test, proba_teste)]
        if proba_oof is not None:
            linhas.insert(0, ("Treino, fora do fold", y_train, proba_oof))
        tab = []
        for nome, yy, pp in linhas:
            mm = nucleo.metricas_limiar(yy, pp, limiar)
            tab.append({"Conjunto": nome, "Precisão": br(mm["precisao"], 3),
                        "Recall": br(mm["recall"], 3), "F1": br(mm["f1"], 3),
                        "Acurácia": br(mm["acuracia"], 3),
                        "Sinalizadas": f"{br(mm['sinalizados'], 0)} ({pct(mm['sinalizados'] / len(yy))})"})
        st.dataframe(pd.DataFrame(tab), hide_index=True, width="stretch")
        st.markdown(
            f"Com este limiar, o modelo sinaliza **{br(m['sinalizados'], 0)}** gestantes no teste e "
            f"encontra **{br(mat[1, 1], 0)} de {br(mat[1].sum(), 0)}** bebês de baixo peso "
            f"(recall {pct(m['recall'])}). De cada 10 sinalizadas, cerca de "
            f"**{br(10 * m['precisao'], 1)}** têm de fato baixo peso.")
        if proba_oof is not None and lim_f1 is not None:
            st.caption(f"O limiar de F1 máximo foi escolhido nas probabilidades fora do fold do "
                       f"treino ({br(lim_f1, 3)}, F1 = {br(f1_oof, 3)}), sem consultar o teste.")

    st.subheader("Calibração (bônus)")
    col1, col2 = st.columns([3, 2])
    cal = nucleo.calibracao(dados.y_test, proba_teste)
    with col1:
        fig = go.Figure()
        lim_sup = float(max(cal["prevista"].max(), cal["observada"].max())) * 1.1
        fig.add_trace(go.Scatter(x=[0, lim_sup], y=[0, lim_sup], mode="lines",
                                 name="Calibração perfeita",
                                 line=dict(color=CINZA, dash="dash", width=1), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=cal["prevista"], y=cal["observada"], mode="lines+markers",
                                 name="Modelo (10 faixas de mesmo tamanho)",
                                 line=dict(color=AZUL, width=2), marker=dict(size=9),
                                 customdata=cal["n"],
                                 hovertemplate="prevista %{x:.1%}<br>observada %{y:.1%}"
                                               "<br>n = %{customdata:,}<extra></extra>"))
        grafico(layout(fig, 340, xaxis=dict(title="Probabilidade média prevista", tickformat=".0%"),
                       yaxis=dict(title="Taxa observada de baixo peso", tickformat=".0%")))
    with col2:
        st.metric("Brier score (teste)", br(glob_teste["brier"]),
                  delta=br(glob_teste["brier"] - glob_teste["brier_ref"]), delta_color="inverse",
                  help="Erro quadrático médio da probabilidade. Menor é melhor.")
        st.markdown(f"Referência: prever sempre a prevalência dá Brier = p(1 − p) = "
                    f"**{br(glob_teste['brier_ref'])}**. O modelo melhora "
                    f"{pct(1 - glob_teste['brier'] / glob_teste['brier_ref'])} sobre essa referência.")
        # Composição da faixa de maior risco, calculada (não presumida)
        faixa = pd.qcut(proba_teste, 10, labels=False, duplicates="drop")
        multipla = dados.X_test["GRAVIDEZ"].isin(["dupla", "tripla+"]).to_numpy()
        no_topo = int((multipla & (faixa == faixa.max())).sum())
        st.markdown(f"Os pontos ficam perto da diagonal: quando o modelo diz 10%, cerca de 10% "
                    f"nascem com baixo peso. A faixa de maior risco se afasta das demais porque "
                    f"reúne {br(no_topo, 0)} das {br(int(multipla.sum()), 0)} gestações múltiplas do "
                    f"teste ({pct(multipla[faixa == faixa.max()].mean(), 0)} da faixa).")

    st.subheader("Desempenho por grupo")
    st.caption("Calculado aqui, no teste. A métrica global pode esconder um grupo mal atendido.")
    grupo = st.selectbox("Grupo", ["RACACORMAE", "ESCMAE", "RESIDE_CAPITAL", "GRAVIDEZ",
                                   "ESTCIVMAE", "OCUPACAO", "SEXO"], format_func=nucleo.NOMES.get)
    pg = nucleo.metricas_por_grupo(dados.X_test, dados.y_test, proba_teste, grupo, limiar)
    pg["confiável"] = pg["baixo_peso"] >= 30
    fig = go.Figure(go.Scatter(
        x=pg["auc"], y=pg["grupo"], mode="markers",
        marker=dict(size=np.clip(np.sqrt(pg["n"]) / 4, 8, 30),
                    color=[AZUL if ok else CINZA_CLARO for ok in pg["confiável"]],
                    line=dict(color=CINZA, width=1)),
        customdata=np.stack([pg["n"], pg["baixo_peso"], pg["recall"]], axis=1),
        hovertemplate="%{y}<br>AUC %{x:.3f}<br>n = %{customdata[0]:,}<br>baixo peso = "
                      "%{customdata[1]:,}<br>recall = %{customdata[2]:.1%}<extra></extra>"))
    fig.add_vline(x=glob_teste["auc"], line_dash="dash", line_color=CINZA,
                  annotation_text="geral", annotation_position="top")
    grafico(layout(fig, 80 + 34 * len(pg), xaxis_title="AUC-ROC no grupo"))
    st.dataframe(pg.assign(n=pg["n"].map(lambda v: br(v, 0)),
                           baixo_peso=pg["baixo_peso"].map(lambda v: br(v, 0)),
                           prevalencia=pg["prevalencia"].map(pct), auc=pg["auc"].map(br),
                           recall=pg["recall"].map(lambda v: pct(v)))
                 .rename(columns={"grupo": "Grupo", "n": "Nascimentos", "baixo_peso": "Baixo peso",
                                  "prevalencia": "Prevalência", "auc": "AUC",
                                  "recall": f"Recall (limiar {br(limiar, 2)})",
                                  "confiável": "≥ 30 casos"}),
                 hide_index=True, width="stretch")
    st.caption("Pontos claros: menos de 30 casos de baixo peso no grupo; a AUC é instável.")

# ==============================================================================================
# 6. Simulador
# ==============================================================================================
with abas[5]:
    st.warning("Demonstração acadêmica. O modelo não foi validado para uso clínico e não deve "
               "orientar decisões sobre uma gestante real.")
    Xtr = dados.X_train
    with st.form("simulador"):
        c = st.columns(3)
        entrada = {}
        for i, col in enumerate(nucleo.COLS_NUM_ORIG):
            with c[i % 3]:
                padrao = float(Xtr[col].median())
                maximo = float(Xtr[col].max())
                if col in ("IDADEPAI", "MESPRENAT"):
                    if st.checkbox(f"{nucleo.NOMES[col]}: não informado", key=f"na_{col}"):
                        entrada[col] = np.nan
                        continue
                entrada[col] = st.number_input(nucleo.NOMES[col], 0.0, maximo, padrao, 1.0,
                                               format="%.0f")
        for i, col in enumerate(nucleo.COLS_CAT_ORIG):
            with c[i % 3]:
                cats = Xtr[col].value_counts().index.tolist()   # mais frequente primeiro
                entrada[col] = st.selectbox(nucleo.NOMES[col], cats + ["não informado"], index=0)
                if entrada[col] == "não informado":
                    entrada[col] = np.nan
        enviar = st.form_submit_button("Calcular risco", type="primary")

    x = pd.DataFrame([entrada])[nucleo.ATRIBUTOS]
    p = float(modelo.predict_proba(x)[0, 1])
    percentil = float((proba_teste < p).mean())
    c = st.columns(3)
    # Sem `delta`: o Streamlit desenharia seta para cima mesmo quando o risco está abaixo da média
    c[0].metric("Risco estimado", pct(p))
    c[0].caption(f"{br(p / y_train.mean(), 1)}× a taxa geral de {pct(y_train.mean())}")
    c[1].metric("Percentil no teste", pct(percentil, 0),
                help="Fração das gestantes do teste com risco estimado menor que este.")
    c[2].metric(f"Sinalizada (limiar {br(limiar, 2)})", "Sim" if p >= limiar else "Não")
    fig = go.Figure(go.Histogram(x=proba_teste, nbinsx=80, marker_color=CINZA_CLARO,
                                 hovertemplate="%{x}<br>%{y:,} gestantes<extra></extra>",
                                 name="Teste"))
    # Rótulos dentro da área do gráfico, abaixo da barra de ferramentas do Plotly
    fig.add_vline(x=p, line_color=AZUL, line_width=3)
    fig.add_vline(x=limiar, line_color=LARANJA, line_dash="dash")
    fig.add_annotation(x=p, y=0.85, yref="paper", text="esta gestante", showarrow=False,
                       xanchor="left", xshift=6, font=dict(color=AZUL))
    fig.add_annotation(x=limiar, y=0.6, yref="paper", text="limiar", showarrow=False,
                       xanchor="left", xshift=6, font=dict(color=LARANJA))
    grafico(layout(fig, 260, showlegend=False, xaxis=dict(title="Probabilidade prevista",
                                                         tickformat=".0%"),
                   yaxis_title="Gestantes (teste)"))
