"""
Gera uma base FICTÍCIA de orçado x realizado (DRE mensal por centro de custo)
para o dashboard de FP&A no Power BI.

Saída (pasta data/):
  dim_centro_custo.csv -> os 6 centros de custo
  dim_conta.csv        -> as contas da DRE, com grupo e ordem de exibição
  fato_dre.csv         -> um valor por mês x centro de custo x conta x cenário

Os valores já vêm com o sinal da DRE: receita positiva; deduções, custos e
despesas negativos. Assim, somar tudo dá o resultado operacional (EBITDA).
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)  # semente fixa: rodar de novo gera a mesma base

PASTA_DATA = Path(__file__).resolve().parent.parent / "data"
PASTA_DATA.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Dimensões
# ---------------------------------------------------------------------------
centros = pd.DataFrame({
    "cod_cc": ["CC01", "CC02", "CC03", "CC04", "CC05", "CC06"],
    "centro_custo": ["Comercial", "Operações", "Marketing", "Tecnologia",
                     "Pessoas (RH)", "Administrativo e Financeiro"],
    "diretoria": ["Receita", "Operações", "Receita", "Corporativo",
                  "Corporativo", "Corporativo"],
})

contas = pd.DataFrame({
    "cod_conta": ["C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09"],
    "conta": ["Receita bruta", "Deduções e impostos sobre vendas",
              "Custo dos serviços prestados", "Salários e encargos",
              "Marketing e publicidade", "Viagens e representação",
              "Software e nuvem", "Aluguel e ocupação", "Serviços de terceiros"],
    "grupo": ["Receita bruta", "Deduções", "Custos"] + ["Despesas operacionais"] * 6,
    "ordem_grupo": [1, 2, 3, 4, 4, 4, 4, 4, 4],
    "ordem_conta": [1, 2, 3, 4, 5, 6, 7, 8, 9],
})

# ---------------------------------------------------------------------------
# 2. Premissas do orçamento
# ---------------------------------------------------------------------------
MESES = pd.date_range("2024-01-01", "2025-12-01", freq="MS")  # 24 meses

# Peso de cada mês na receita (dezembro vende mais); média = 1
SAZONALIDADE = np.array([0.85, 0.88, 0.95, 0.97, 1.00, 0.98,
                         0.96, 1.00, 1.02, 1.05, 1.12, 1.22])
SAZONALIDADE = SAZONALIDADE / SAZONALIDADE.mean()

RECEITA_MES_2024 = 3_200_000   # receita média mensal orçada em 2024
PCT_DEDUCOES = 0.1125          # impostos sobre a receita
PCT_CUSTO = 0.35               # custo dos serviços sobre a receita
CRESC_RECEITA_2025 = 1.15      # orçamento 2025: receita +15%
CRESC_DESPESAS_2025 = 1.08     # orçamento 2025: despesas +8%
DISSIDIO_ORCADO = 1.05         # reajuste de salários em setembro (orçado)
DISSIDIO_REAL_2025 = 1.07      # reajuste que de fato saiu em 2025

# Despesas mensais orçadas em 2024, por (centro de custo, conta), em R$
DESPESAS_2024 = {
    ("CC01", "C04"): 180_000, ("CC01", "C06"): 25_000,
    ("CC02", "C04"): 320_000, ("CC02", "C06"): 10_000, ("CC02", "C09"): 60_000,
    ("CC03", "C04"): 70_000,  ("CC03", "C05"): 120_000,
    ("CC04", "C04"): 150_000, ("CC04", "C07"): 80_000, ("CC04", "C09"): 30_000,
    ("CC05", "C04"): 60_000,  ("CC05", "C09"): 20_000,
    ("CC06", "C04"): 110_000, ("CC06", "C08"): 90_000, ("CC06", "C09"): 40_000,
}

# ---------------------------------------------------------------------------
# 3. Orçado e realizado, mês a mês
#    Realizado = orçado + uma variação aleatória pequena + 4 "histórias"
#    que o dashboard vai ter de mostrar (todas em 2025):
#      a) mar-jun: perda de um cliente, receita 10% abaixo
#      b) jul-dez: contrato novo de nuvem, Software e nuvem +20%
#      c) set-dez: dissídio de 7% contra 5% orçado
#      d) out-dez: campanha de fim de ano, Marketing +30%
# ---------------------------------------------------------------------------
linhas = []
for mes in MESES:
    ano, m = mes.year, mes.month
    fator_rec = 1 if ano == 2024 else CRESC_RECEITA_2025
    fator_desp = 1 if ano == 2024 else CRESC_DESPESAS_2025

    # Receita, deduções e custo (os dois últimos acompanham a receita)
    rec_orc = RECEITA_MES_2024 * fator_rec * SAZONALIDADE[m - 1]
    rec_real = rec_orc * (1 + rng.normal(0, 0.03))
    if ano == 2025 and 3 <= m <= 6:                       # história a
        rec_real *= 0.90

    linhas += [
        (mes, "CC01", "C01", rec_orc, rec_real),
        (mes, "CC01", "C02", -rec_orc * PCT_DEDUCOES, -rec_real * PCT_DEDUCOES),
        (mes, "CC02", "C03", -rec_orc * PCT_CUSTO,
         -rec_real * PCT_CUSTO * (1 + rng.normal(0, 0.02))),
    ]

    # Despesas
    for (cc, conta), base in DESPESAS_2024.items():
        orc = base * fator_desp
        if conta == "C04" and m >= 9:
            orc *= DISSIDIO_ORCADO
        if conta == "C05":
            orc *= SAZONALIDADE[m - 1]

        desvio = 0.02 if conta == "C04" else 0.06   # salário varia pouco
        real = orc * (1 + rng.normal(0, desvio))
        if ano == 2025 and conta == "C07" and m >= 7:     # história b
            real *= 1.20
        if ano == 2025 and conta == "C04" and m >= 9:     # história c
            real *= DISSIDIO_REAL_2025 / DISSIDIO_ORCADO
        if ano == 2025 and conta == "C05" and m >= 10:    # história d
            real *= 1.30

        linhas.append((mes, cc, conta, -orc, -real))

# Formato longo: uma coluna "cenario" (Orçado/Realizado) e uma coluna "valor"
largo = pd.DataFrame(linhas, columns=["data", "cod_cc", "cod_conta", "Orçado", "Realizado"])
fato = largo.melt(id_vars=["data", "cod_cc", "cod_conta"],
                  var_name="cenario", value_name="valor")
fato["valor"] = fato["valor"].round(2)

# ---------------------------------------------------------------------------
# 4. Salvar (separador ; e vírgula decimal, o padrão do Power BI em português)
# ---------------------------------------------------------------------------
opcoes = dict(sep=";", decimal=",", index=False, encoding="utf-8-sig")
centros.to_csv(PASTA_DATA / "dim_centro_custo.csv", **opcoes)
contas.to_csv(PASTA_DATA / "dim_conta.csv", **opcoes)
fato.to_csv(PASTA_DATA / "fato_dre.csv", date_format="%Y-%m-%d", **opcoes)

# ---------------------------------------------------------------------------
# 5. Conferência rápida
# ---------------------------------------------------------------------------
print(f"fato_dre: {len(fato)} linhas | {fato['data'].nunique()} meses")
fato["ano"] = fato["data"].dt.year
receita = fato[fato["cod_conta"] == "C01"].pivot_table(
    index="ano", columns="cenario", values="valor", aggfunc="sum")
ebitda = fato.pivot_table(index="ano", columns="cenario", values="valor", aggfunc="sum")
print("\nReceita bruta (R$ mi):")
print((receita / 1e6).round(2))
print("\nEBITDA (R$ mi):")
print((ebitda / 1e6).round(2))
print("\nMargem EBITDA:")
print((ebitda / receita).round(3))