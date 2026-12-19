# toolturn-check

[English](README.md) · Python 3.10 ou superior · Sem dependências de execução

Ao encurtar o histórico de um agente, é fácil guardar a resposta de uma ferramenta e apagar a chamada correspondente. A ferramenta identifica esse corte antes de enviar a conversa para o modelo. Tudo roda localmente.

## Experimente

```sh
python toolturn.py openai examples/parallel.json --keep 2
python toolturn.py anthropic examples/broken.json
python toolturn.py anthropic examples/valid-claude.json --json
```

No primeiro caso, as últimas duas mensagens começam com o resultado de uma chamada anterior. Para preservar as duas chamadas paralelas e as respectivas respostas, o corte recua até o índice 1 e mantém quatro mensagens. No segundo caso, falta um resultado e o outro está depois do texto do usuário. O terceiro mostra a correção. Recupere os resultados originais antes de tentar uma nova chamada com efeitos externos.

## Uso no projeto

Passe um array de mensagens ou um objeto com `messages`. Use `-` para ler da entrada padrão. A saída usa índices a partir de zero. Com `--json`, `findings` indica os problemas por código e caminho e `start` indica onde começar a fatia. Sem plano válido, `start` fica nulo. O programa não imprime IDs, argumentos, resultados ou mensagens. O arquivo deve caber na memória.

```python
from toolturn import check

def compactar(mensagens):
    relatorio = check(mensagens, "anthropic")
    if relatorio.findings:
        raise ValueError(relatorio.findings)
    return mensagens[relatorio.suffix(12):]
```

`suffix(12)` mantém pelo menos 12 mensagens quando disponíveis e inclui a chamada se o corte cair dentro de um grupo. Com zero, a fatia é vazia. Preserve separadamente instruções de sistema, contexto inicial, limites de tokens e requisitos do provedor.

Códigos de saída são 0 para histórico sem problemas de pareamento, 1 para ocorrências e 2 para entrada inválida ou erro de uso. Rode `python -m unittest` para testar.

O escopo cobre chamadas síncronas concluídas em Chat Completions e Anthropic Messages. Uma chamada em andamento aparece como pendente. Ficam fora do escopo chamadas assíncronas, ferramentas do servidor, Responses, deltas de streaming, logs brutos e validação completa da API. Os exemplos são fictícios.

[Contribua com um caso de regressão](CONTRIBUTING.md) · [Licença MIT](LICENSE)
