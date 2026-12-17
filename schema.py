from typing import Literal

from pydantic import BaseModel, ConfigDict


class ClassificarMensagem(BaseModel):
    """
    Classe que molda a resposta do modelo em JSON e cria um método de validação.
    """

    model_config = ConfigDict(extra="forbid")  # exigência do modo strict da APi

    justificativa: str  # justificativa vem antes de categoria_ia para forçar a análise antes da decisão
    categoria_ia: Literal[
        "emergencia",
        "duvida_administrativa",
        "agendamento",
        "outro",
        "financeiro",
        "duvida_clinica",
    ]
