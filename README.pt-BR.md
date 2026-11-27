# Data Cleaner

Uma aplicação Streamlit para inspecionar a qualidade de arquivos CSV e preparar uma cópia tratada. Ela ajuda a identificar ausências e duplicatas antes de escolher alterações e não grava no arquivo original.


![Data Cleaner dashboard](assets/dashboard.jpg)

## Funcionalidades

Importação de CSV ou base fictícia, separador e codificação configuráveis; indicadores e ausências por coluna antes/depois; padronização de nomes; remoção de espaços e duplicatas; conversão de textos vazios; conversão explícita para número ou data; exclusão de linhas com ausências ou preenchimento numérico pela mediana; prévia e exportação de CSV e relatório JSON. Se uma conversão tiver algum valor inválido, toda a coluna é preservada.

## Instalação e execução no Windows

Instale Python 3.12 ou superior e execute no PowerShell, dentro da pasta do projeto:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Abra o endereço local informado. Para testar: `.\.venv\Scripts\python.exe -m pytest`.

## Exemplo e resultados

Escolha a base fictícia, marque remoção de espaços e duplicatas, confira as duas prévias e baixe os resultados. A base original tem 5 linhas, 2 células vazias e 1 duplicata; após essas operações restam 4 linhas.

## Organização

`app.py`: interface; `src/processing.py`: leitura, qualidade e limpeza; `data/`: dados fictícios; `tests/`: testes; `docs/LEARNING_GUIDE.md`: explicação educacional.

## Limitações

O CSV é carregado em memória e a primeira linha é interpretada como cabeçalho. Células vazias contam como ausentes. Para preencher pela mediana, converta a coluna em número; a conversão numérica também transforma vazios em ausentes. Números usam ponto decimal, sem separadores de milhar regionais. Datas são interpretadas com dia primeiro; confira formatos ambíguos. CSV não preserva tipos nativos. Programas de planilha podem interpretar células iniciadas por `=`, `+`, `-` ou `@` como fórmulas: inspecione exportações de fontes não confiáveis antes de abri-las. Não há correção semântica automática. O pandas pode renomear cabeçalhos duplicados na importação.

## Melhorias futuras

Políticas de ausências por coluna, formatos de data configuráveis e processamento de arquivos maiores em partes.

## Licença

Nenhuma licença foi escolhida. Todos os direitos estão reservados até que o autor escolha uma licença; não presuma permissão para reutilizar ou redistribuir.
