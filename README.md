# FP&A: orçado x realizado no Power BI

Relatório de Power BI que compara o orçamento com o realizado da DRE gerencial de uma empresa de serviços, mês a mês e por centro de custo. Ele responde às perguntas de um fechamento de FP&A: quanto o resultado desviou do orçado, onde está o desvio e em que conta.

Os dados são **fictícios**, gerados em Python (`scripts/gerar_base.py`), com premissas de orçamento e quatro eventos que o relatório precisa revelar.

![Página executiva](imagens/executiva.png)

## Resumo (2025)

- **Cresceu, mas ficou abaixo do orçamento:** receita de R$ 42,4 mi, 10,7% acima de 2024, porém 4,0% abaixo do orçado. O resultado operacional (R$ 4,47 mi) cresceu 8,5% sobre 2024 e ficou 23,6% abaixo do orçado.
- **O desvio vem da receita do Comercial:** a receita bruta ficou R$ 1,75 mi abaixo do orçado, concentrada de março a junho. Deduções e custos, que acompanham a receita, devolveram R$ 0,65 mi, e a variação total fechou em R$ −1,38 mi.
- **Despesas com estouros pontuais:** Software e nuvem gastou 10,4% acima do orçado e Marketing 6,8%. Em reais pesam pouco, mas são os maiores desvios relativos.
- **11 de 12 meses abaixo do orçado:** só fevereiro superou (+R$ 26,5 mil); os piores foram maio (−R$ 259 mil) e março (−R$ 229 mil).

## Perguntas de negócio

1. Quanto o resultado do ano desviou do orçamento e de 2024?
2. Em que meses o desvio aconteceu?
3. Quais diretorias e centros de custo explicam o desvio?
4. Em que contas da DRE está o desvio, em reais e em percentual?

## Páginas do relatório

**Executiva:** título e texto escritos por medidas DAX, que mudam com o ano escolhido; KPIs de receita e resultado (vs. orçado e vs. ano anterior); variação mês a mês em verde (favorável) e vermelho (desfavorável).

**Centros de custo:** orçado, realizado e variação por diretoria e centro de custo, barras com o desvio de cada centro e a linha do orçado x realizado por mês. Clicar numa barra ou linha filtra a página.

![Página Centros de custo](imagens/centros-de-custo.png)

**DRE:** gráfico de cascata que vai do orçado ao realizado conta a conta, a DRE completa (grupo e conta) e o desvio relativo (Var %) de cada conta.

![Página DRE](imagens/dre.png)

O menu lateral tem a navegação entre as páginas e os filtros de Ano, Mês e Diretoria / centro de custo, sincronizados entre as páginas.

## Modelo de dados

Modelo estrela: uma tabela fato com um valor por mês, centro de custo, conta e cenário (Orçado ou Realizado), e três dimensões ligadas a ela por relações muitos-para-um de direção única.

![Modelo estrela](imagens/modelo.png)

| Tabela | Conteúdo |
| --- | --- |
| `fato_dre` | data, centro de custo, conta, cenário e valor (com o sinal da DRE: receita positiva, custos e despesas negativos) |
| `dim_calendario` | criada em DAX (2024 e 2025), com ano, mês, trimestre e ano-mês; marcada como tabela de datas |
| `dim_centro_custo` | 6 centros de custo em 3 diretorias |
| `dim_conta` | 9 contas em 4 grupos, com a ordem de exibição da DRE |

Como os valores já vêm com o sinal da DRE, a soma de tudo é o resultado operacional, e **variação positiva é sempre favorável**, seja receita acima do orçado, seja despesa abaixo.

## Medidas DAX

| Medida | Fórmula (resumida) |
| --- | --- |
| Orçado / Realizado | `CALCULATE(SUM(fato_dre[valor]), fato_dre[cenario] = "Orçado")` |
| Variação | `[Realizado] - [Orçado]` |
| Var % | `DIVIDE([Variação], ABS([Orçado]))` |
| Receita | `CALCULATE([Realizado], dim_conta[grupo] = "Receita bruta")` |
| Realizado ano anterior | `CALCULATE([Realizado], SAMEPERIODLASTYEAR(dim_calendario[Data]))` |
| YoY % | `DIVIDE([Realizado] - [Realizado ano anterior], ABS([Realizado ano anterior]))` |
| Título executivo, Texto desvios, Título gráfico mensal | textos montados com `FORMAT`, `TOPN` e `CONCATENATEX`: apontam o pior centro de custo, as contas com maior desvio e quantos meses ficaram abaixo do orçado |

O `ABS` no denominador mantém o sinal da Var % correto também nas linhas de despesa, que são negativas.

## Os dados fictícios

`scripts/gerar_base.py` gera 24 meses (2024 e 2025) com semente fixa, então rodar de novo produz a mesma base. O orçamento de 2025 prevê receita +15% e despesas +8%, com sazonalidade mensal. O realizado é o orçado com uma variação aleatória pequena e quatro eventos em 2025:

1. Março a junho: perda de um cliente, receita 10% abaixo.
2. Julho a dezembro: contrato novo de nuvem, Software e nuvem +20%.
3. Setembro a dezembro: dissídio de 7%, contra 5% orçado.
4. Outubro a dezembro: campanha de fim de ano, Marketing +30%.

## Como abrir

1. Instale o [Power BI Desktop](https://www.microsoft.com/pt-br/power-platform/products/power-bi/desktop) (gratuito).
2. Abra `fpa-orcado-realizado.pbix`. Os dados já estão no arquivo.
3. Para gerar a base de novo: `python scripts/gerar_base.py` (pandas e numpy). Os CSVs vão para `data/`.

## Estrutura

```
fpa-orcado-realizado/
├── data/                         # CSVs da base fictícia
├── imagens/                      # prints do relatório
├── scripts/gerar_base.py         # gera a base
├── temas-powerbi/                # tema azul-marinho (JSON) e fundo das páginas
├── fpa-orcado-realizado.pbix
└── README.md
```

## Ferramentas

Power BI (Power Query, modelo estrela, DAX, formatação condicional, tema personalizado) · Python (pandas, numpy) · Git/GitHub
