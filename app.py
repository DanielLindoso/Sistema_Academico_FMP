import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import psycopg

from repositories import (
    CidadeRepository,
    CursoRepository,
    AlunoRepository,
    MatriculaRepository
)

class SistemaAcademicoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema Acadêmico FMP - Banco de Dados I")
        self.root.geometry("950x650")
        self.root.minsize(850, 600)

        # Mapeamentos (Nome -> ID)
        self.cidades_map = {}
        self.alunos_map = {}
        self.cursos_map = {}
        self.selected_aluno_id = None

        self._criar_layout()
        self._carregar_comboboxes()
        self.carregar_alunos()
        self.carregar_matriculas()
        self.carregar_relatorio()

    def _criar_layout(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Aba 1: Alunos
        self.tab_alunos = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_alunos, text="Gestão de Alunos")
        self._criar_aba_alunos()

        # Aba 2: Matrículas
        self.tab_matriculas = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_matriculas, text="Gestão de Matrículas")
        self._criar_aba_matriculas()

        # Aba 3: Relatórios
        self.tab_relatorios = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_relatorios, text="Relatórios por Curso")
        self._criar_aba_relatorios()

    # --- ABA ALUNOS ---
    def _criar_aba_alunos(self):
        form_frame = ttk.LabelFrame(self.tab_alunos, text=" Formulário de Aluno ", padding=10)
        form_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(form_frame, text="Nome:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.ent_nome = ttk.Entry(form_frame, width=40)
        self.ent_nome.grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)

        ttk.Label(form_frame, text="E-mail:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.ent_email = ttk.Entry(form_frame, width=40)
        self.ent_email.grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)

        ttk.Label(form_frame, text="Telefone:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.ent_telefone = ttk.Entry(form_frame, width=25)
        self.ent_telefone.grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)

        ttk.Label(form_frame, text="Cidade:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.cb_cidade = ttk.Combobox(form_frame, state="readonly", width=37)
        self.cb_cidade.grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)

        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10, sticky=tk.W)

        ttk.Button(btn_frame, text="Cadastrar", command=self.salvar_aluno).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Atualizar", command=self.atualizar_aluno).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Excluir", command=self.excluir_aluno).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Limpar", command=self.limpar_form_aluno).pack(side=tk.LEFT, padx=5)

        # Treeview Alunos
        list_frame = ttk.LabelFrame(self.tab_alunos, text=" Alunos Cadastrados ", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        cols = ("id", "nome", "email", "telefone", "cidade")
        self.tree_alunos = ttk.Treeview(list_frame, columns=cols, show="headings", selectmode="browse")
        self.tree_alunos.heading("id", text="ID")
        self.tree_alunos.heading("nome", text="Nome")
        self.tree_alunos.heading("email", text="E-mail")
        self.tree_alunos.heading("telefone", text="Telefone")
        self.tree_alunos.heading("cidade", text="Cidade")

        self.tree_alunos.column("id", width=50, anchor=tk.CENTER)
        self.tree_alunos.column("nome", width=200)
        self.tree_alunos.column("email", width=200)
        self.tree_alunos.column("telefone", width=120)
        self.tree_alunos.column("cidade", width=150)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree_alunos.yview)
        self.tree_alunos.configure(yscroll=scrollbar.set)
        
        self.tree_alunos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree_alunos.bind("<<TreeviewSelect>>", self.selecionar_aluno)

    # --- ABA MATRÍCULAS ---
    def _criar_aba_matriculas(self):
        form_frame = ttk.LabelFrame(self.tab_matriculas, text=" Nova Matrícula / Atualizar Data ", padding=10)
        form_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(form_frame, text="Aluno:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.cb_mat_aluno = ttk.Combobox(form_frame, state="readonly", width=45)
        self.cb_mat_aluno.grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)

        ttk.Label(form_frame, text="Curso:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.cb_mat_curso = ttk.Combobox(form_frame, state="readonly", width=45)
        self.cb_mat_curso.grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)

        ttk.Label(form_frame, text="Data (AAAA-MM-DD):").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.ent_mat_data = ttk.Entry(form_frame, width=20)
        self.ent_mat_data.grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)

        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10, sticky=tk.W)

        ttk.Button(btn_frame, text="Matricular Aluno", command=self.salvar_matricula).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Atualizar Data", command=self.atualizar_data_matricula).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Excluir Matrícula", command=self.excluir_matricula).pack(side=tk.LEFT, padx=5)

        # Treeview Matrículas
        list_frame = ttk.LabelFrame(self.tab_matriculas, text=" Matrículas Realizadas (JOIN) ", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        cols = ("id_aluno", "id_curso", "aluno", "curso", "cidade", "data")
        self.tree_mat = ttk.Treeview(list_frame, columns=cols, show="headings", selectmode="browse")
        self.tree_mat.heading("id_aluno", text="ID Aluno")
        self.tree_mat.heading("id_curso", text="ID Curso")
        self.tree_mat.heading("aluno", text="Aluno")
        self.tree_mat.heading("curso", text="Curso")
        self.tree_mat.heading("cidade", text="Cidade")
        self.tree_mat.heading("data", text="Data Matrícula")

        self.tree_mat.column("id_aluno", width=60, anchor=tk.CENTER)
        self.tree_mat.column("id_curso", width=60, anchor=tk.CENTER)
        self.tree_mat.column("aluno", width=220)
        self.tree_mat.column("curso", width=220)
        self.tree_mat.column("cidade", width=130)
        self.tree_mat.column("data", width=110, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree_mat.yview)
        self.tree_mat.configure(yscroll=scrollbar.set)

        self.tree_mat.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # --- ABA RELATÓRIOS ---
    def _criar_aba_relatorios(self):
        top_frame = ttk.Frame(self.tab_relatorios, padding=10)
        top_frame.pack(fill=tk.X)

        ttk.Button(top_frame, text="Atualizar Relatório", command=self.carregar_relatorio).pack(side=tk.LEFT)

        list_frame = ttk.LabelFrame(self.tab_relatorios, text=" Total de Alunos por Curso (GROUP BY + LEFT JOIN) ", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        cols = ("sigla", "curso", "total")
        self.tree_rel = ttk.Treeview(list_frame, columns=cols, show="headings")
        self.tree_rel.heading("sigla", text="Sigla")
        self.tree_rel.heading("curso", text="Nome do Curso")
        self.tree_rel.heading("total", text="Total de Alunos")

        self.tree_rel.column("sigla", width=100, anchor=tk.CENTER)
        self.tree_rel.column("curso", width=350)
        self.tree_rel.column("total", width=150, anchor=tk.CENTER)

        self.tree_rel.pack(fill=tk.BOTH, expand=True)

    # --- MÉTODOS DE CARREGAMENTO ---
    def _carregar_comboboxes(self):
        try:
            cidades = CidadeRepository.listar_todas()
            self.cidades_map = {nome: cid_id for cid_id, nome in cidades}
            self.cb_cidade['values'] = list(self.cidades_map.keys())

            cursos = CursoRepository.listar_todos()
            self.cursos_map = {f"{sigla} - {nome}": id_c for id_c, sigla, nome in cursos}
            self.cb_mat_curso['values'] = list(self.cursos_map.keys())
        except Exception as e:
            messagebox.showerror("Erro de Conexão", f"Não foi possível carregar dados iniciais: {e}")

    def carregar_alunos(self):
        for item in self.tree_alunos.get_children():
            self.tree_alunos.delete(item)

        try:
            alunos = AlunoRepository.listar_todos()
            self.alunos_map.clear()
            options_mat = []
            for a in alunos:
                self.tree_alunos.insert("", tk.END, values=(a[0], a[1], a[2], a[3] or "", a[5]))
                label = f"{a[0]} - {a[1]}"
                self.alunos_map[label] = a[0]
                options_mat.append(label)

            self.cb_mat_aluno['values'] = options_mat
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao listar alunos: {e}")

    def carregar_matriculas(self):
        for item in self.tree_mat.get_children():
            self.tree_mat.delete(item)

        try:
            matriculas = MatriculaRepository.listar_todas()
            for m in matriculas:
                self.tree_mat.insert("", tk.END, values=(m[0], m[1], m[2], f"{m[3]} - {m[4]}", m[5], m[6]))
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao listar matrículas: {e}")

    def carregar_relatorio(self):
        for item in self.tree_rel.get_children():
            self.tree_rel.delete(item)

        try:
            dados = MatriculaRepository.relatorio_alunos_por_curso()
            for row in dados:
                self.tree_rel.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar relatório: {e}")

    # --- AÇÕES DA ABA ALUNO ---
    def selecionar_aluno(self, event):
        selected = self.tree_alunos.selection()
        if not selected:
            return
        item = self.tree_alunos.item(selected[0])
        vals = item['values']

        self.selected_aluno_id = vals[0]
        self.ent_nome.delete(0, tk.END)
        self.ent_nome.insert(0, vals[1])

        self.ent_email.delete(0, tk.END)
        self.ent_email.insert(0, vals[2])

        self.ent_telefone.delete(0, tk.END)
        self.ent_telefone.insert(0, vals[3])

        self.cb_cidade.set(vals[4])

    def limpar_form_aluno(self):
        self.selected_aluno_id = None
        self.ent_nome.delete(0, tk.END)
        self.ent_email.delete(0, tk.END)
        self.ent_telefone.delete(0, tk.END)
        self.cb_cidade.set('')
        if self.tree_alunos.selection():
            self.tree_alunos.selection_remove(self.tree_alunos.selection())

    def salvar_aluno(self):
        nome = self.ent_nome.get().strip()
        email = self.ent_email.get().strip()
        telefone = self.ent_telefone.get().strip()
        cidade_nome = self.cb_cidade.get()

        if not nome or not email or not cidade_nome:
            messagebox.showwarning("Validação", "Nome, E-mail e Cidade são obrigatórios.")
            return

        id_cidade = self.cidades_map.get(cidade_nome)

        try:
            AlunoRepository.cadastrar(nome, email, telefone, id_cidade)
            messagebox.showinfo("Sucesso", "Aluno cadastrado com sucesso!")
            self.limpar_form_aluno()
            self.carregar_alunos()
        except psycopg.errors.UniqueViolation:
            messagebox.showerror("Erro de Integridade", "Este e-mail já está cadastrado no sistema!")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao cadastrar aluno: {e}")

    def atualizar_aluno(self):
        if not self.selected_aluno_id:
            messagebox.showwarning("Aviso", "Selecione um aluno na lista para atualizar.")
            return

        nome = self.ent_nome.get().strip()
        email = self.ent_email.get().strip()
        telefone = self.ent_telefone.get().strip()
        cidade_nome = self.cb_cidade.get()

        if not nome or not email or not cidade_nome:
            messagebox.showwarning("Validação", "Nome, E-mail e Cidade são obrigatórios.")
            return

        id_cidade = self.cidades_map.get(cidade_nome)

        try:
            AlunoRepository.atualizar(self.selected_aluno_id, nome, email, telefone, id_cidade)
            messagebox.showinfo("Sucesso", "Dados do aluno atualizados com sucesso!")
            self.limpar_form_aluno()
            self.carregar_alunos()
            self.carregar_matriculas()
            self.carregar_relatorio()
        except psycopg.errors.UniqueViolation:
            messagebox.showerror("Erro de Integridade", "O e-mail informado já pertence a outro aluno!")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao atualizar aluno: {e}")

    def excluir_aluno(self):
        if not self.selected_aluno_id:
            messagebox.showwarning("Aviso", "Selecione um aluno na lista para excluir.")
            return

        if messagebox.askyesno("Confirmar Exclusão", "Tem certeza que deseja excluir o aluno selecionado?\nTodas as suas matrículas também serão removidas (CASCADE)."):
            try:
                AlunoRepository.excluir(self.selected_aluno_id)
                messagebox.showinfo("Sucesso", "Aluno e suas matrículas associadas foram excluídos.")
                self.limpar_form_aluno()
                self.carregar_alunos()
                self.carregar_matriculas()
                self.carregar_relatorio()
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao excluir aluno: {e}")

    # --- AÇÕES DA ABA MATRÍCULA ---
    def salvar_matricula(self):
        aluno_sel = self.cb_mat_aluno.get()
        curso_sel = self.cb_mat_curso.get()
        data_str = self.ent_mat_data.get().strip()

        if not aluno_sel or not curso_sel:
            messagebox.showwarning("Validação", "Selecione um aluno e um curso para realizar a matrícula.")
            return

        id_aluno = self.alunos_map.get(aluno_sel)
        id_curso = self.cursos_map.get(curso_sel)
        data_valida = None

        if data_str:
            try:
                data_valida = datetime.strptime(data_str, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Validação", "Formato de data inválido. Use AAAA-MM-DD (ex: 2026-11-27).")
                return

        try:
            MatriculaRepository.cadastrar(id_aluno, id_curso, data_valida)
            messagebox.showinfo("Sucesso", "Matrícula realizada com sucesso!")
            self.ent_mat_data.delete(0, tk.END)
            self.carregar_matriculas()
            self.carregar_relatorio()
        except psycopg.errors.UniqueViolation:
            messagebox.showerror("Erro de Integridade", "Este aluno já está matriculado neste curso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao efetuar matrícula: {e}")

    def atualizar_data_matricula(self):
        selected = self.tree_mat.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione uma matrícula na lista para atualizar a data.")
            return

        item = self.tree_mat.item(selected[0])
        id_aluno, id_curso = item['values'][0], item['values'][1]

        data_str = self.ent_mat_data.get().strip()
        if not data_str:
            messagebox.showwarning("Validação", "Informe a nova data no campo Data (AAAA-MM-DD).")
            return

        try:
            nova_data = datetime.strptime(data_str, "%Y-%m-%d").date()
            MatriculaRepository.atualizar_data(id_aluno, id_curso, nova_data)
            messagebox.showinfo("Sucesso", "Data da matrícula atualizada com sucesso!")
            self.ent_mat_data.delete(0, tk.END)
            self.carregar_matriculas()
        except ValueError:
            messagebox.showerror("Validação", "Formato de data inválido. Use AAAA-MM-DD (ex: 2026-11-27).")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao atualizar data da matrícula: {e}")

    def excluir_matricula(self):
        selected = self.tree_mat.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione uma matrícula na lista para excluir.")
            return

        item = self.tree_mat.item(selected[0])
        id_aluno, id_curso = item['values'][0], item['values'][1]

        if messagebox.askyesno("Confirmar Exclusão", "Deseja cancelar esta matrícula?"):
            try:
                MatriculaRepository.excluir(id_aluno, id_curso)
                messagebox.showinfo("Sucesso", "Matrícula excluída com sucesso!")
                self.carregar_matriculas()
                self.carregar_relatorio()
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao excluir matrícula: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaAcademicoApp(root)
    root.mainloop()