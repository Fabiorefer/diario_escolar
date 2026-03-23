import tkinter as tk
from tkinter import messagebox
import json
import os


class TelaNotas(tk.Toplevel):

    def __init__(self, master, usuario):
        super().__init__(master)

        self.usuario = usuario

        self.title("Lançamento de Notas")
        self.geometry("650x600")

        # DISCIPLINA
        tk.Label(self, text="Disciplina").pack()

        self.lista_disc = tk.Listbox(self, height=4, exportselection=False)
        self.lista_disc.pack()

        # TURMA
        tk.Label(self, text="Turma").pack()

        self.lista_turma = tk.Listbox(self, height=4, exportselection=False)
        self.lista_turma.pack()

        # BIMESTRE
        tk.Label(self, text="Bimestre").pack()

        self.bimestre = tk.StringVar()

        self.combo = tk.OptionMenu(
            self,
            self.bimestre,
            "1º Bimestre",
            "2º Bimestre",
            "3º Bimestre",
            "4º Bimestre",
            command=self.trocar_bimestre
        )

        self.combo.pack(pady=5)

        # FRAME
        self.frame = tk.Frame(self)
        self.frame.pack(fill="both", expand=True)

        topo = tk.Frame(self.frame)
        topo.pack(fill="x")

        tk.Label(topo, text="Aluno", width=20).grid(row=0, column=0)
        tk.Label(topo, text="Avaliação 1", width=10).grid(row=0, column=1)
        tk.Label(topo, text="Avaliação 2", width=10).grid(row=0, column=2)
        tk.Label(topo, text="Média", width=10).grid(row=0, column=3)

        self.frame_alunos = tk.Frame(self.frame)
        self.frame_alunos.pack()

        tk.Button(self, text="Salvar Notas", command=self.salvar).pack(pady=10)

        self.campos = {}

        self.carregar_disciplinas()

        self.lista_disc.bind("<<ListboxSelect>>", self.carregar_turmas)
        self.lista_turma.bind("<<ListboxSelect>>", self.carregar_alunos)

    def pasta(self):
        pasta = f"dados/professores/{self.usuario}"
        os.makedirs(pasta, exist_ok=True)
        return pasta

    def caminho_alunos(self):
        return f"{self.pasta()}/alunos.json"

    def caminho_notas(self):
        return f"{self.pasta()}/notas.json"

    def carregar_disciplinas(self):

        arquivo = f"{self.pasta()}/disciplinas.json"

        if not os.path.exists(arquivo):
            return

        with open(arquivo, "r") as f:
            dados = json.load(f)

        self.lista_disc.delete(0, tk.END)

        for d in dados:
            self.lista_disc.insert(tk.END, d)

    def carregar_turmas(self, event=None):

        self.lista_turma.delete(0, tk.END)

        sel = self.lista_disc.curselection()

        if not sel:
            return

        disciplina = self.lista_disc.get(sel[0])

        arquivo = f"{self.pasta()}/turmas.json"

        if not os.path.exists(arquivo):
            return

        with open(arquivo, "r") as f:
            dados = json.load(f)

        for t in dados.get(disciplina, []):
            self.lista_turma.insert(tk.END, t)

    def trocar_bimestre(self, event=None):
        self.carregar_alunos()

    def carregar_alunos(self, event=None):

        for w in self.frame_alunos.winfo_children():
            w.destroy()

        self.campos.clear()

        disc_sel = self.lista_disc.curselection()
        turma_sel = self.lista_turma.curselection()

        if not disc_sel or not turma_sel:
            return

        disciplina = self.lista_disc.get(disc_sel[0])
        turma = self.lista_turma.get(turma_sel[0])
        bimestre = self.bimestre.get()

        arquivo = self.caminho_alunos()

        if not os.path.exists(arquivo):
            return

        with open(arquivo, "r") as f:
            dados = json.load(f)

        alunos = dados.get(disciplina, {}).get(turma, [])

        notas = {}

        if os.path.exists(self.caminho_notas()):
            with open(self.caminho_notas(), "r") as f:
                dados_notas = json.load(f)

            notas = dados_notas.get(disciplina, {}).get(turma, {}).get(bimestre, {})

        for i, aluno in enumerate(alunos):

            tk.Label(self.frame_alunos, text=aluno, width=20).grid(row=i, column=0)

            av1 = tk.Entry(self.frame_alunos, width=10)
            av1.grid(row=i, column=1)

            av2 = tk.Entry(self.frame_alunos, width=10)
            av2.grid(row=i, column=2)

            media = tk.Label(self.frame_alunos, text="", width=10)
            media.grid(row=i, column=3)

            if aluno in notas:

                if "avaliacao1" in notas[aluno]:
                    av1.insert(0, notas[aluno]["avaliacao1"])

                if "avaliacao2" in notas[aluno]:
                    av2.insert(0, notas[aluno]["avaliacao2"])

                if "media" in notas[aluno]:
                    media.config(text=f"{notas[aluno]['media']:.1f}")

            def calcular(e, a1=av1, a2=av2, m=media):
                try:
                    n1 = float(a1.get())
                    n2 = float(a2.get())
                    m.config(text=f"{(n1+n2)/2:.1f}")
                except:
                    pass

            av1.bind("<KeyRelease>", calcular)
            av2.bind("<KeyRelease>", calcular)

            self.campos[aluno] = (av1, av2, media)

    def salvar(self):

        if not self.bimestre.get():
            messagebox.showwarning("Aviso", "Selecione o bimestre")
            return

        disc_sel = self.lista_disc.curselection()
        turma_sel = self.lista_turma.curselection()

        if not disc_sel or not turma_sel:
            messagebox.showwarning("Aviso", "Selecione disciplina e turma")
            return

        disciplina = self.lista_disc.get(disc_sel[0])
        turma = self.lista_turma.get(turma_sel[0])
        bimestre = self.bimestre.get()

        arquivo = self.caminho_notas()

        if os.path.exists(arquivo):
            with open(arquivo, "r") as f:
                dados = json.load(f)
        else:
            dados = {}

        dados.setdefault(disciplina, {})
        dados[disciplina].setdefault(turma, {})
        dados[disciplina][turma].setdefault(bimestre, {})

        for aluno, (av1, av2, media_label) in self.campos.items():

            if aluno not in dados[disciplina][turma][bimestre]:
                dados[disciplina][turma][bimestre][aluno] = {}

            if av1.get() != "":
                dados[disciplina][turma][bimestre][aluno]["avaliacao1"] = float(av1.get())

            if av2.get() != "":
                dados[disciplina][turma][bimestre][aluno]["avaliacao2"] = float(av2.get())

            nota1 = dados[disciplina][turma][bimestre][aluno].get("avaliacao1")
            nota2 = dados[disciplina][turma][bimestre][aluno].get("avaliacao2")

            if nota1 is not None and nota2 is not None:
                media = (nota1 + nota2) / 2
                dados[disciplina][turma][bimestre][aluno]["media"] = media

        with open(arquivo, "w") as f:
            json.dump(dados, f, indent=4)

        messagebox.showinfo("Sucesso", "Notas salvas com sucesso")