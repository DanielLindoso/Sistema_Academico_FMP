from db import get_connection

class CidadeRepository:
    @staticmethod
    def listar_todas():
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id_cidade, nome FROM cidade ORDER BY nome;")
                return cur.fetchall()

class CursoRepository:
    @staticmethod
    def listar_todos():
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id_curso, sigla, nome FROM curso ORDER BY sigla;")
                return cur.fetchall()

class AlunoRepository:
    @staticmethod
    def listar_todos():
        """Retorna todos os alunos com o nome da sua respectiva cidade via JOIN."""
        sql = """
            SELECT a.id_aluno, a.nome, a.email, a.telefone, a.id_cidade, c.nome AS cidade_nome
            FROM aluno a
            JOIN cidade c ON a.id_cidade = c.id_cidade
            ORDER BY a.nome;
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()

    @staticmethod
    def cadastrar(nome, email, telefone, id_cidade):
        """Insere um novo aluno no banco de dados com SQL parametrizado."""
        sql = """
            INSERT INTO aluno (nome, email, telefone, id_cidade)
            VALUES (%s, %s, %s, %s)
            RETURNING id_aluno;
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (nome, email, telefone, id_cidade))
                new_id = cur.fetchone()[0]
                conn.commit()
                return new_id

    @staticmethod
    def atualizar(id_aluno, nome, email, telefone, id_cidade):
        """Atualiza os dados de um aluno existente."""
        sql = """
            UPDATE aluno
            SET nome = %s, email = %s, telefone = %s, id_cidade = %s
            WHERE id_aluno = %s;
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (nome, email, telefone, id_cidade, id_aluno))
                conn.commit()

    @staticmethod
    def excluir(id_aluno):
        """Remove um aluno do banco de dados (matrículas são removidas via ON DELETE CASCADE)."""
        sql = "DELETE FROM aluno WHERE id_aluno = %s;"
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (id_aluno,))
                conn.commit()

class MatriculaRepository:
    @staticmethod
    def listar_todas():
        """Retorna todas as matriculas com dados do Aluno, Curso e Cidade usando JOIN."""
        sql = """
            SELECT 
                m.id_aluno,
                m.id_curso,
                a.nome AS aluno_nome,
                c.sigla AS curso_sigla,
                c.nome AS curso_nome,
                cid.nome AS cidade_nome,
                TO_CHAR(m.data_matricula, 'DD/MM/YYYY') AS data_formatada
            FROM matricula m
            JOIN aluno a ON m.id_aluno = a.id_aluno
            JOIN curso c ON m.id_curso = c.id_curso
            JOIN cidade cid ON a.id_cidade = cid.id_cidade
            ORDER BY a.nome, c.sigla;
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()

    @staticmethod
    def cadastrar(id_aluno, id_curso, data_matricula=None):
        """Cadastra uma nova matricula para o aluno em um curso."""
        if data_matricula:
            sql = "INSERT INTO matricula (id_aluno, id_curso, data_matricula) VALUES (%s, %s, %s);"
            params = (id_aluno, id_curso, data_matricula)
        else:
            sql = "INSERT INTO matricula (id_aluno, id_curso) VALUES (%s, %s);"
            params = (id_aluno, id_curso)

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                conn.commit()

    @staticmethod
    def atualizar_data(id_aluno, id_curso, nova_data):
        """Atualiza a data de uma matricula existente."""
        sql = """
            UPDATE matricula 
            SET data_matricula = %s 
            WHERE id_aluno = %s AND id_curso = %s;
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (nova_data, id_aluno, id_curso))
                conn.commit()

    @staticmethod
    def excluir(id_aluno, id_curso):
        """Remove a matricula de um aluno em determinado curso."""
        sql = "DELETE FROM matricula WHERE id_aluno = %s AND id_curso = %s;"
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (id_aluno, id_curso))
                conn.commit()

    @staticmethod
    def relatorio_alunos_por_curso():
        """Gera total de alunos por curso usando LEFT JOIN para incluir cursos sem matriculas."""
        sql = """
            SELECT 
                c.sigla,
                c.nome AS curso_nome,
                COUNT(m.id_aluno) AS total_alunos
            FROM curso c
            LEFT JOIN matricula m ON c.id_curso = m.id_curso
            GROUP BY c.id_curso, c.sigla, c.nome
            ORDER BY total_alunos DESC, c.sigla;
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()