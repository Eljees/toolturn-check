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

## Quando duas mensagens são o máximo

```sh
python toolturn.py openai examples/parallel.json --at-most 2
# Keep messages[4:] (1 message)
```

Use `relatorio.at_most(2)` para obter o maior trecho final que caiba em duas mensagens. O corte pula o grupo inteiro e deixa apenas a resposta final do assistente. Com `--keep 2`, o corte recua e preserva quatro mensagens. Escolha uma das opções. Se a última troca inteira ultrapassar o limite, o trecho pode ficar vazio. Confira o papel da primeira mensagem, o contexto e o orçamento de tokens antes de enviar.

## Teste o corte com uma mensagem de sistema fixa

Na raiz do repositório, execute `python -m unittest test_history_window`. O [exemplo local](test_history_window.py) reproduz [um problema de corte do histórico](https://github.com/atharvapatil115/Nova-Agent/issues/1). Guardar a instrução de sistema e as últimas 29 mensagens pode deixar dois resultados sem suas chamadas. Nesse caso, cabem 28 mensagens válidas no total, incluindo a instrução.

Para testar sua implementação, substitua `trim` em `verify_window(self, trim)` por uma função local. Ela recebe a lista e o limite. Deve devolver a instrução fixa e o maior trecho final que preserve as chamadas e os resultados. Retorne `None` para interromper o planejamento quando só sobrar a instrução. O teste confere a ordem e os vínculos em 192 históricos fictícios. Ele pressupõe um lote concluído e um limite de mensagens. Limites de tokens e restrições sobre o papel da primeira mensagem exigem regras próprias.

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
