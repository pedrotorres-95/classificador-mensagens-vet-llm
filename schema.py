from typing import Literal

from pydantic import BaseModel, Field


class ClassificarMensagem(BaseModel):
    categoria_ia: Literal[
        "emergencia",
        "duvida_administrativa",
        "agendamento",
        "outro",
        "financeiro",
        "duvida_clinica",
    ]
    confianca: float = Field(ge=0.0, le=1)
    justificativa: str
