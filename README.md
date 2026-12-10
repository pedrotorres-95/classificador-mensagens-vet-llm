# Classificador de Mensagens Veterinárias com LLM

## Sobre o Projeto

Este projeto realiza a classificação, por meio de um modelo de Inteligência Artificial, de mensagens fictícias, enviadas por tutores de animais ao canal de atendimento de um hospital veterinário, em 6 categorias: emergencia, duvida_clinica, duvida_administrativa, financeiro, agendamento e outro.

A stack utilizada foi `Python`, o `Groq` com o modelo `qwen/qwen3.8-27b`, `Pydantic` e `Pandas`.

## Estrutura de Arquivos

- `data/dev.csv` - planilha com as mensagens utilizadas na classificação.
- `schema.py` - modelo de validação `Pydantic`.
- `prompts/` - versões de prompt utilizadas nas classificações
- `classificador.py` - realiza a chamada API, valida a resposta em JSON e trata eventuais falhas.
- `avaliar.py` - roda a classificação em todas as mensagens, calcula a taxa de acertos e exporta o relatório.
- `resultados/` - armazena o resultado das classificações.

## Configuração e Váriaveis de Ambiente

Basta criar um arquivo `.env` baseado no `.env.example` com a variável `GROQ_API_KEY`.

## Como rodar e avaliar localmente

```
.\.venv\Scripts\activate 
pip install -r requirements.txt
python avaliar.py
```

## Resultados

O resultado da primeira versão do prompt (v1) foi de 28/30 (93.3%) para 30/30 (100%) na segunda versão do prompt (v2). Lendo o resultado da v1, percebi que o modelo relativizava quadros, que em animais adultos podiam ser considerados leves, em filhotes que por terem menor reserva hídrica/energética evoluem muito rápido para gravidade de morte.