# Data Express Automation

Utilitário local em Python 3.10+; não requer pacotes externos. Demonstração com dados inteiramente fictícios.

## Executar

```sh
python tools/clean_csv.py tools/example_catalog.csv catalogo_tratado.csv
```

Use um nome de saída que ainda não exista. O original não é alterado. O relatório JSON é exibido no terminal. Resultado esperado da amostra: 5 registros recebidos, 3 exportados, 1 duplicidade removida, 1 linha vazia removida e 1 campo vazio identificado.

## Testar

```sh
python -m unittest discover -s tools -p 'test_*.py' -v
```

## Limites
CSV até 5 MB e 10 mil registros; separador padrão ponto e vírgula; codificação UTF-8 com BOM ou CP1252. Duplicidade por linha inteira após aparar espaços. Não abre XLSX, não corrige categorias automaticamente e não garante proteção contra fórmulas em todos os programas. Revise a saída antes de importar. Nunca envie dados reais de clientes a este repositório público.

## Serviço personalizado
Automação sob orçamento, a partir de R$397 como hipótese comercial. Regras específicas, prazo e critérios de aceite devem ser acordados antes de contratar. Solicite avaliação em https://titan-data-express.onrender.com/#servicos .
