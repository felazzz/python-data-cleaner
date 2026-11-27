# Guia de aprendizado — Data Cleaner

## Visão geral e fluxo

O Streamlit executa `app.py` do começo a cada interação. A interface lê os bytes enviados (ou o CSV fictício), chama `read_csv`, monta um objeto `Options` com as escolhas, chama `clean` sobre uma cópia e usa `quality` para comparar antes e depois. Os botões serializam os resultados para download, sem modificar a origem. A ordem dos tratamentos é: espaços, vazios, conversões, ausências, duplicatas e nomes de colunas. Alterar essa ordem pode mudar o resultado.

## Arquivos e comunicação

- `app.py`: widgets, mensagens, prévias e downloads. Importa funções de `src.processing`.
- `src/processing.py`: regras independentes da interface. `Options` agrupa escolhas; `read_csv` configura a leitura como texto; `quality` conta ausentes e duplicatas; `normalized_names` garante nomes únicos; `clean` retorna uma cópia e um registro de operações.
- `data/sample_data.csv`: exemplo fictício com espaços, ausências, duplicata e valor inválido.
- `tests/test_processing.py`: verifica comportamentos, inclusive preservação dos dados.
- `requirements.txt`: bibliotecas; `.gitignore`: evita versionar ambiente virtual e arquivos temporários.

## Conceitos e bibliotecas

Pandas oferece `DataFrame`, `read_csv`, `isna`, `duplicated`, `drop_duplicates`, `to_numeric` e `to_datetime` para trabalhar com tabelas. Streamlit transforma funções e widgets Python em uma interface local. Pytest executa funções `test_` e verifica resultados com `assert`. `pathlib.Path` localiza a amostra independentemente do diretório corrente. `dataclass` reduz código repetitivo ao guardar opções. `copy(deep=True)` impede mudanças diretas no DataFrame recebido; `try/except` permite mostrar falhas de leitura de maneira compreensível. Type hints documentam entradas e saídas, mas não substituem validação.

## Como modificar

Para adicionar uma regra, acrescente uma opção em `Options`, implemente-a em `clean` operando em `result`, adicione um widget em `app.py` e um teste com entrada e resultado esperados. Preserve as opções desmarcadas por padrão. Execute `python -m pytest` no ambiente virtual. Leia também as limitações no README antes de alterar conversões ou exportação.

## Perguntas de entrevista

1. Por que ler inicialmente como texto? Para evitar inferências que alterem identificadores como `001`.
2. Qual a diferença entre valor ausente e texto vazio? O primeiro é representado por um marcador; o segundo é uma string. O relatório considera ambos.
3. Por que cancelar uma conversão inteira diante de valor inválido? Para não transformar silenciosamente informação em ausente.
4. Por que usar mediana? Ela é menos sensível a valores extremos que a média, mas ainda modifica a distribuição.
5. Qual a diferença entre `drop_duplicates` e `dropna`? A primeira remove linhas repetidas; a segunda trata ausências.
6. O que muda quando a ordem das operações muda? Por exemplo, remover espaços pode tornar linhas idênticas.

## Exercícios sem IA

1. Crie um CSV pequeno e calcule manualmente as ausências; compare com o relatório.
2. Escreva um teste para duas colunas que gerem o mesmo nome normalizado.
3. Adicione uma opção para transformar textos em minúsculas e teste-a.
4. Experimente uma data ambígua e documente o resultado.
5. Explique a alguém o caminho dos bytes enviados até o download e onde o original é preservado.
