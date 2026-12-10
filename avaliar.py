import time

import pandas as pd

from classificador import classificar_mensagem


def avaliar_linha(mensagem):
    time.sleep(5)
    resultado = classificar_mensagem(mensagem)

    if resultado is None:
        return pd.Series([None, None, None])

    return pd.Series(
        [resultado.categoria_ia, resultado.confianca, resultado.justificativa]
    )


df_dev = pd.read_csv("data/dev.csv")
# df_teste = df_dev.head(3).copy()


df_dev[["categoria_ia", "confianca", "justificativa"]] = df_dev["mensagem"].apply(
    avaliar_linha
)

df_dev["acertos"] = df_dev["categoria"] == df_dev["categoria_ia"]

df_dev.to_csv("resultados/resultado_v2.csv", index=False)

acertos = df_dev["acertos"].sum()
taxa_acertos = df_dev["acertos"].mean() * 100

print(df_dev[["id", "categoria", "categoria_ia", "confianca"]])
print(f"Porcentagem de acertos: {acertos}/{len(df_dev)}({taxa_acertos:.1f}%)")

erros = df_dev[~df_dev["acertos"]]
print(erros[["id", "mensagem", "categoria", "categoria_ia"]])
