import os

from dotenv import load_dotenv
from groq import Groq, GroqError
from pydantic import ValidationError

from prompts.v2 import SYSTEM_PROMPT
from schema import ClassificarMensagem

load_dotenv()
chave = os.getenv("GROQ_API_KEY")
client = Groq(api_key=chave)


def classificar_mensagem(texto):
    try:
        resposta = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            temperature=0,
            reasoning_effort="none",
            max_completion_tokens=200,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": texto},
            ],
        )
        texto_json = resposta.choices[0].message.content
        texto_validado = ClassificarMensagem.model_validate_json(texto_json)
        return texto_validado

    except ValidationError as erro:
        print(f"JSON fora do padrão esperado: {erro}")
        return None
    except GroqError as erro:
        print(f"Falha ao comunicar com o serviço externo: {erro}")
        return None


"""
resultado = classificar_mensagem("Meu cachorro está cagando em água há 3 dias")
if resultado is not None:
    print(resultado.categoria_ia, resultado.confianca, resultado.justificativa)
"""
