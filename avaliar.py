import time

import pandas as pd

from classificador import classificar_mensagem
from prompts import v1, v2, v3

PROMPTS = {"v1": v1.SYSTEM_PROMPT, "v2": v2.SYSTEM_PROMPT, "v3": v3.SYSTEM_PROMPT}

VERSAO = "v3"
CONJUNTO = "teste"


def avaliar_linha(mensagem):
    """
    Função que recebe a mensagem do cliente, envia para o modelo e adapta o retorno para o Pandas
    """
    time.sleep(5)  # respeitar o limite gratuito de 1000 OTPM da Groq
    resultado = classificar_mensagem(mensagem, PROMPTS[VERSAO])

    if resultado is None:
        return pd.Series([None, None])

    return pd.Series([resultado.categoria_ia, resultado.justificativa])


df = pd.read_csv(f"data/{CONJUNTO}.csv")

df[["categoria_ia", "justificativa"]] = df["mensagem"].apply(avaliar_linha)

df["acertos"] = df["categoria"] == df["categoria_ia"]

df.to_csv(f"resultados/{CONJUNTO}_{VERSAO}.csv", index=False)

# Conta a quatidade de acertos e calcula a porcentagem de acurácia
respondidas = df[df["categoria_ia"].notna()]
print(df[["id", "categoria", "categoria_ia"]])
if len(respondidas) > 0:
    acertos = respondidas["acertos"].sum()
    taxa_acertos = respondidas["acertos"].mean() * 100
    print(f"Porcentagem de acertos: {acertos}/{len(respondidas)}({taxa_acertos:.1f}%)")
else:
    print("Nenhuma chamada a API foi aceita. Sem métricas a retornar.")

# Conta a quantidade de erros e exibe na tela as respectivas linhas em que o modelo errou
regra_erros = (~df["acertos"]) & (df["categoria_ia"].notna())
erros = df[regra_erros]
print(erros[["id", "mensagem", "categoria", "categoria_ia"]])
print(f"Número de erros: {len(erros)}")

# Conta quantos valores nulos e formatos quebrados retornaram do modelo
formato_quebrado = df["categoria_ia"].isna().sum()
print(f"Falhas de formato/API: {formato_quebrado}")

# Conta quantas emergências foram perdidas (categoria era emergência, mas o modelo classificou como outra categoria)
emergencia_perdida = (
    (df["categoria"] == "emergencia")
    & (df["categoria_ia"] != "emergencia")
    & df["categoria_ia"].notna()
).sum()
print(f"Número de emergências perdidas: {emergencia_perdida}")

# Conta quantos alarmes falsos tiveram (categoria não era emergência, mas o modelo classificou como emergencia)
alarmes_falsos = (
    (df["categoria"] != "emergencia") & (df["categoria_ia"] == "emergencia")
).sum()
print(f"Número de alarmes falsos: {alarmes_falsos}")
