import os
import time

from dotenv import load_dotenv
from groq import APIConnectionError, Groq, GroqError, RateLimitError
from pydantic import ValidationError

from schema import ClassificarMensagem

load_dotenv()
chave = os.getenv("GROQ_API_KEY")
client = Groq(api_key=chave)


def classificar_mensagem(texto, system_prompt):
    """
    Função que recebe o texto do cliente e as regras fixas e retorna o objeto ClassificarMensagem validado.
    """
    max_tentativas = 3

    for tentativa in range(max_tentativas):
        try:
            resposta = client.chat.completions.create(
                model="qwen/qwen3.8-27b",
                temperature=0,  # trava o modelo para ser o mais determinístico possível
                reasoning_effort="none",  # desliga o pensamento oculto do modelo
                max_completion_tokens=300,  # dar margem para o buffer do modo strict não truncar a justificativa
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": texto},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "classificacao_mensagem",
                        "schema": ClassificarMensagem.model_json_schema(),
                        "strict": True,
                    },
                },
            )

            texto_json = resposta.choices[0].message.content
            texto_validado = ClassificarMensagem.model_validate_json(texto_json)
            return texto_validado

        except ValidationError as erro:
            print(f"JSON fora do padrão esperado: {erro}")
            return None

        except (RateLimitError, APIConnectionError) as erro:
            if tentativa < max_tentativas - 1:
                espera = 15 * (tentativa + 1)
                print(f"API recusou. Nova tentativa em {espera}s...")
                time.sleep(espera)
            else:
                print(
                    f"Falha definitiva ao comunicar com o serviço externo após {max_tentativas} tentativas: {erro}"
                )

        except GroqError as erro:
            if ("json_validate_failed" in str(erro)) and (
                tentativa < max_tentativas - 1
            ):
                continue
            else:
                print(f"Falha definitiva ao comunicar com o serviço externo:{erro}")
                return None

    return None


if __name__ == "__main__":
    from prompts import v3

    resultado = classificar_mensagem(
        "Quero agendar banho e tosa pro Thor, shih tzu",
        v3.SYSTEM_PROMPT,
    )

    if resultado is not None:
        print(resultado.categoria_ia, resultado.justificativa)
