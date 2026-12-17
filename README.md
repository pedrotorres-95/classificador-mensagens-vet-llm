# Classificador de Mensagens Veterinárias com LLM

## Sobre o Projeto

Este projeto realiza a classificação de mensagens, por meio de um modelo de Inteligência Artificial, enviadas por tutores de animais ao canal de atendimento de um hospital veterinário, em 6 categorias (em ordem de prioridade): `emergencia`, `duvida_clinica`, `financeiro`, `agendamento`, `duvida_administrativa` e `outro`. Todas as 60 mensagens são sintéticas (geradas por IA e rotuladas por mim), o que caracteriza uma limitação, pois dados sintéticos costumam ser mais limpos e bem estruturados que mensagens reais.

- `emergencia`: Quando a mensagem representar um risco de vida ou piora grave nas próximas horas, use o tutor palavras de urgência ou não, tenha em mente que quadros que são considerados leves ou não urgentes em animais adultos podem ser extremamente graves em filhotes, que possuem reservas hídricas/energéticas muito baixas, quadros agudos podem evoluir para risco de morte muito rapidamente.
- `duvida_clinica`: Quando a mensagem for uma pergunta sobre saúde, sintoma ou tratamento que exija a avaliação de um veterinário, sem sinal de emergência.
- `financeiro`: Quando a mensagem se tratar de uma transação que já aconteceu ou já foi emitida (pagamento feito, cobrança, estorno, nota fiscal, boleto enviado). Perguntas sobre formas de pagamento ou preço de procedimentos antes de qualquer transação são classificadas como duvida_administrativa.
- `agendamento`: Quando a mensagem for sobre marcar, remarcar ou cancelar consulta, exame, vacina, banho ou tosa.
- `duvida_administrativa`: Quando a mensagem pedir informação sobre o funcionamento do hospital: horário, serviços, documentos, preço sem pedido de agendamento e resultado de exame.
- `outro`: Mensagem sem intenção identificável ou fora do escopo.

## Stack do Projeto

A stack utilizada foi `Python`, o `Groq` com o modelo `qwen/qwen3.8-27b`, `Pydantic` e `Pandas`.

## Estrutura de Arquivos

- `data/dev.csv` - planilha com as mensagens utilizadas na classificação.
- `data/teste.csv` - planilha com as mensagens utilizadas para teste na classificação
- `schema.py` - modelo de validação `Pydantic`.
- `prompts/` - versões de prompt utilizadas nas classificações
- `classificador.py` - realiza a chamada API, valida a resposta em JSON e trata eventuais falhas.
- `avaliar.py` - roda a classificação em todas as mensagens, calcula a taxa de acertos e exporta o relatório.
- `resultados/` - armazena o resultado das classificações.

## Configuração e Variáveis de Ambiente

Basta criar um arquivo `.env` baseado no `.env.example` com a variável `GROQ_API_KEY`.

## Como rodar e avaliar localmente

Ajustar a constante `CONJUNTO` (`"dev"` ou `"teste"`) e `VERSAO` no topo de `avaliar.py` antes de executar `python avaliar.py`.

```
.\.venv\Scripts\activate 
pip install -r requirements.txt
python avaliar.py
```

## Resultados

- `v1`: prompt inicial (`categoria_ia` vinha antes de `justificativa`, com campo `confianca`)
- `v2`: incluiu alerta de gravidade em filhotes (chegou a 100% no `dev`, mas caiu para 90% perdendo 2 emergências de adultos no `teste` cego).
- `v3`: removeu `confianca`, moveu `justificativa` (com triagem em 2 perguntas) para antes da categoria e ativou `json_schema` estrito na API. 

| Versão | Conjunto | Acertos (Acurácia) | Emergências Perdidas | Alarmes Falsos |
| :--- | :--- | :--- | :--- | :--- |
| `v1` | `dev` | 28/30 (93.3%) | 2/8 | 0 |
| `v2` | `dev` | 30/30 (100%) | 0/8 | 0 |
| `v2` | `teste` (cego) | 27/30 (90.0%) | 2/8 | 0 |
| `v3` | `dev` | 29/30 (96.7%) | 1/8 | 0 |
| `v3` | `teste` | 29/30 (96.7%) | 1/8 | 0 |

*Nota: `v1` e `v2` no commit `455496a` e `v3` na versão atual do repositório*

## Principais Achados e Limitações

### Capítulo 1: `v1` no `dev` (`28/30` - 2 emergências perdidas)

- Como rodou: JSON começava por `categoria_ia`, seguido de `confianca` e `justificativa` no final. O formato JSON pedido só via texto no prompt.
- O que errou: perdeu 2 emergências de filhotes (IDs 17 e 23).
- Achado na justificativa: no ID 17, leu a gíria "ta bem molinho" (prostrado/apático) como "fezes moles", subestimando a gravidade.

### Capítulo 2: `v2` no `dev` (`30/30`) vs. Choque no `teste` cego (`27/30` - 2 emergências perdidas)

- O que mudou: adicionei na regra de `emergencia` a vulnerabilidade de filhotes (baixa reserva hídrica/energética). Gabaritou o `dev` (`30/30`).
- O choque no `teste` inédito (`27/30`): como os casos novos eram de animais adultos, a regra de filhotes não cobriu. Perdeu 2 emergências graves de adultos (ID 31: tentativa de vômito sem sair nada + barriga dura; ID 36: rosto inchado após picada) e errou o ID 60 (vaga de emprego marcada como `duvida_administrativa` em vez de `outro`, neste caso, o gabarito estava legitimamente ambíguo).
- Duas falhas de arquitetura descobertas:
    - `confianca` falsa: o modelo devolveu de `0.95` a `1.0` em todas as 60 respostas, inclusive nos erros (`0.95`).
    - Racionalização pós-escolha + espera por "colapso": como `categoria_ia` vinha antes da `justificativa` (e com `reasoning_effort="none"`), o modelo chutava a categoria antes de pensar (exigindo sinais de colapso explícito) e só justificava depois, no ID 36, chegou a citar risco de edema de glote na justificativa depois de já ter classificado como `duvida_clinica`.

### Capítulo 3: `v3` + Blindagem (`29/30` no `dev` e `29/30` no `teste` - 1 emergência perdida em cada)

- O pacote de mudanças: removi `confianca`, coloquei `justificativa` antes de `categoria_ia`, guiei a justificativa com 2 perguntas de triagem em até 2 frases e travei o schema na API (`json_schema` com `strict=True`, `extra="forbid"` e Retry com espera crescente).
- Resultado e limitações sinceras:
    - Subiu o `teste` de `90.0%` para `96.7%` (salvou o cão picado do ID 36 e passou a ler "molinho" como apatia no ID 17).
    - Onde ainda falha (IDs 23 e 31): nos dois únicos erros, a IA identificou o risco grave na justificativa (hipoglicemia e obstrução/torção), mas como o tutor terminou com pergunta calma ("Isso é normal?"/"Pode ser gases?"), o formato de pergunta puxou `duvida_clinica`.
    - Autocrítica metodológica: (1) a `v3` mudou 3 coisas juntas no prompt/schema, impedindo isolar o efeito exato de cada uma, (2) o `teste` deixou de ser 100% independente na `v3` porque o erro do ID 60 inspirou a pergunta "é cliente?", e (3) com `max_completion_tokens=150` + `strict=True`, a hipótese mais provável é que a API reserve uma margem interna (~100 tokens para garantir o fechamento do JSON) cortando as frases em ~134 caracteres (`finish_reason="stop"`, ~54 tokens) e fazia o Qwen vazar tokens chineses no fechamento. Subir o teto para `300` eliminou 100% dos cortes e ideogramas (gastando ~57 tokens reais) e manteve o placar em `29/30`, provando que os 2 erros não eram causados pelo corte.
    - Nos IDs 9, 28 e 49, o modelo copiou literalmente a justificativa do único exemplo do prompt ("...horário de funcionamento..."), inclusive no ID 28, que perguntava sobre plano de saúde. Mostrando a ancoragem por one-shot, justificando o uso de exemplos variados futuramente.

## Próximos Passos

- Para resolver os IDs 23 e 31, adicionarei um campo `risco_nas_proximas_horas: bool` no schema e irei mover a regra de segurança do prompt para o código Python (se `True`, o código força `emergencia`), deixando para o modelo a interpretação do texto e para o código a garantia determinística da regra crítica.