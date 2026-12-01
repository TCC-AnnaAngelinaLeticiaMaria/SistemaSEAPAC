import base64, io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def br_for_float(valor):
    if valor is None:
        return 0.0
    if isinstance(valor, (int, float)):
        return float(valor)
    return float(
        str(valor).replace("R$", "").strip().replace(".", "").replace(",", ".")
    )


def grafico_barrasVerticais(anos, valores, titulo, ylabel, cor="#6ab04c", prefixo=""):
    fig, ax = plt.subplots(figsize=(7, 3.5))

    if len(anos) == 1:
        largura = 0.25
    elif len(anos) <= 3:
        largura = 0.4
    else:
        largura = 0.4
    barras = ax.bar([str(a) for a in anos], valores, color=cor, width=largura)

    ax.set_title(titulo, fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Ano")
    ax.spines[["top", "right"]].set_visible(False)
    ax.axhline(0, color="#333", linewidth=0.8)

    rotulos = [
        f"{prefixo}{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        for v in valores
    ]
    ax.bar_label(barras, labels=rotulos, padding=2, fontsize=8)

    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def grafico_mix(anos, valores_monetarios, valores_nao_monetarios):
    fig, ax = plt.subplots(figsize=(7, 3.5))

    x = range(len(anos))
    largura = 0.20

    barras_monetarias = ax.bar(
        [i - largura / 2 for i in x],
        valores_monetarios,
        width=largura,
        color="#6ab04c",
        label="Monetário (R$)",
    )

    barras_nao_monetarias = ax.bar(
        [i + largura / 2 for i in x],
        valores_nao_monetarios,
        width=largura,
        color="#4a7c59",
        label="Não monetário (quantidade)",
    )

    ax.set_xlabel("Ano")
    ax.set_ylabel("Valor numérico")
    ax.set_xticks(list(x))
    ax.set_xticklabels([str(ano) for ano in anos])

    ax.set_title(
        "Valores monetários e não monetários por ano",
        fontsize=11,
        fontweight="bold",
    )

    ax.legend(frameon=False, fontsize=8)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for barras, valores in [
        (barras_monetarias, valores_monetarios),
        (barras_nao_monetarias, valores_nao_monetarios),
    ]:
        rotulos = [
            f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            for v in valores
        ]

        ax.bar_label(
            barras,
            labels=rotulos,
            padding=3,
            fontsize=8,
        )

    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    return base64.b64encode(buffer.getvalue()).decode("utf-8")
