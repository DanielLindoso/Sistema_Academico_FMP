# Mini Sistema Acadêmico FMP

O Mini Sistema Acadêmico FMP é um projeto desenvolvido em Python para auxiliar no gerenciamento de alunos e matrículas. O programa possui uma interface gráfica feita com Tkinter e utiliza o PostgreSQL para armazenar as informações.

## Integrantes

- Kauan Santos
- Daniel Lindoso
- Igor Sebastião
- Vitor Vieira

## Tecnologias

- Python 3.14
- Tkinter
- PostgreSQL
- Psycopg 3

## O que o sistema faz

- Cadastra, consulta, altera e exclui alunos.
- Relaciona cada aluno a uma cidade.
- Permite cadastrar e consultar matrículas em cursos.
- Permite alterar a data ou excluir uma matrícula.
- Mostra a quantidade de alunos por curso.

## Organização dos arquivos

```text
Sistema_Academico_FMP/
├── app.py
├── db.py
├── repositories.py
├── requirements.txt
└── sql/
    ├── 00_create_database.sql
    ├── 01_schema.sql
    └── 02_seed.sql
```

O arquivo `app.py` contém a interface do sistema. A conexão com o PostgreSQL fica em `db.py`, enquanto as operações realizadas no banco estão em `repositories.py`. Na pasta `sql` estão os scripts usados para criar o banco, montar as tabelas e inserir os dados iniciais.

## Como instalar e executar

### 1. Requisitos

Antes de começar, instale o Python 3.14 e o PostgreSQL. Também será necessário ter o pgAdmin ou o `psql` para executar os arquivos SQL.

### 2. Baixar o projeto

```bash
git clone https://github.com/DanielLindoso/Sistema_Academico_FMP.git
cd Sistema_Academico_FMP
```

### 3. Criar o ambiente virtual

No Windows, abra o PowerShell dentro da pasta do projeto e execute:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 4. Instalar a biblioteca

Com o ambiente virtual ativado, execute:

```bash
python -m pip install -r requirements.txt
```

O `requirements.txt` instala o Psycopg 3, utilizado para conectar o Python ao PostgreSQL.

### 5. Criar e preparar o banco

Os arquivos SQL devem ser executados nesta ordem:

1. `sql/00_create_database.sql`
2. `sql/01_schema.sql`
3. `sql/02_seed.sql`

No pgAdmin, execute o primeiro arquivo conectado ao banco `postgres`. Depois, selecione o banco `bd_final_fmp` e execute os outros dois arquivos.

O banco criado se chama `bd_final_fmp`. O primeiro script cria o banco, o segundo cria as tabelas e o terceiro insere alguns dados iniciais.

**Importante:** o arquivo `01_schema.sql` apaga as tabelas existentes antes de criá-las novamente. Por isso, não execute esse arquivo se quiser manter os dados que já estão no banco.

### 6. Configurar a conexão

No arquivo `db.py`, a aplicação utiliza estas configurações:

| Variável | Valor padrão |
|---|---|
| `DB_NAME` | `bd_final_fmp` |
| `DB_USER` | `postgres` |
| `DB_PASSWORD` | `postgres` |
| `DB_HOST` | `localhost` |
| `DB_PORT` | `5432` |

Se a senha do seu PostgreSQL for diferente, informe a senha correta pela variável `DB_PASSWORD`. No PowerShell, por exemplo:

```powershell
$env:DB_PASSWORD = "sua_senha"
```

### 7. Iniciar o programa

Depois de preparar o banco e configurar a conexão, execute:

```bash
python app.py
```

## Modelo do banco de dados

O banco possui quatro tabelas:

- **CIDADE:** guarda o código e o nome da cidade.
- **ALUNO:** guarda os dados do aluno e o código da cidade onde está relacionado.
- **CURSO:** guarda o código, a sigla e o nome do curso.
- **MATRICULA:** relaciona alunos e cursos e registra a data da matrícula.

As chaves primárias são `id_cidade`, `id_aluno` e `id_curso` nas respectivas tabelas. Em `MATRICULA`, a chave primária é composta por `id_aluno` e `id_curso`. Esses dois campos também são chaves estrangeiras que apontam para `ALUNO` e `CURSO`.

### Relacionamentos

- Uma cidade pode estar relacionada a vários alunos (1:N).
- Um aluno pode ter várias matrículas (1:N).
- Um curso pode aparecer em várias matrículas (1:N).

Dessa forma, a relação entre alunos e cursos é muitos-para-muitos (N:N), resolvida pela tabela `MATRICULA`.

## Repositório

[GitHub - Sistema Acadêmico FMP](https://github.com/DanielLindoso/Sistema_Academico_FMP)
