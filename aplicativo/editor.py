"""Editor local de textos para Wasteland Remastered."""
import json
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from menu import InstalacaoMenu, MENU
from recursos import Instalacao, PADRAO, catalogo, gravar, json_bytes, textos, validar

GOG = Path(r"C:\Program Files (x86)\GOG Galaxy\Games\Wasteland Remastered")


class Editor(ttk.Frame):
    def __init__(self, janela):
        super().__init__(janela, padding=12)
        self.pack(fill="both", expand=True)
        self.instalacao = None
        self.fonte = {}
        self.edicoes = {}
        self.chave = None
        self.padrao = json.loads(PADRAO.read_text(encoding="utf-8"))
        self.filtro = tk.StringVar()
        self.status = tk.StringVar(value="Selecione a pasta da instalação GOG.")
        janela.title("Wasteland Remastered PT-BR")
        janela.geometry("980x640")
        barra = ttk.Frame(self)
        barra.pack(fill="x")
        for rotulo, acao in (
            ("Selecionar jogo", self.selecionar),
            ("Salvar edição", self.salvar),
            ("Aplicar PT-BR", self.aplicar),
            ("Restaurar inglês", self.restaurar),
            ("Aplicar menu PT-BR", self.aplicar_menu),
            ("Restaurar menu", self.restaurar_menu),
        ):
            ttk.Button(barra, text=rotulo, command=lambda fn=acao: self.executar(fn)).pack(
                side="left", padx=(0, 8)
            )
        ttk.Label(self, textvariable=self.status, wraplength=900).pack(anchor="w", pady=8)
        painel = ttk.Panedwindow(self, orient="horizontal")
        painel.pack(fill="both", expand=True)
        lateral = ttk.Frame(painel, padding=(0, 0, 8, 0))
        painel.add(lateral, weight=1)
        ttk.Label(lateral, text="Buscar por chave ou texto").pack(anchor="w")
        ttk.Entry(lateral, textvariable=self.filtro).pack(fill="x", pady=(0, 6))
        self.lista = tk.Listbox(lateral, exportselection=False, width=24)
        self.lista.pack(side="left", fill="both", expand=True)
        rolagem = ttk.Scrollbar(lateral, orient="vertical", command=self.lista.yview)
        rolagem.pack(side="right", fill="y")
        self.lista.configure(yscrollcommand=rolagem.set)
        self.lista.bind("<<ListboxSelect>>", self.mostrar)
        self.filtro.trace_add("write", self.filtrar)
        direita = ttk.Frame(painel)
        painel.add(direita, weight=4)
        ttk.Label(direita, text="Original em inglês").pack(anchor="w")
        self.ingles = tk.Text(direita, wrap="word", height=10, state="disabled")
        self.ingles.pack(fill="both", expand=True)
        ttk.Label(direita, text="Texto em português", padding=(0, 10, 0, 0)).pack(anchor="w")
        self.portugues = tk.Text(direita, wrap="word", height=10, undo=True)
        self.portugues.pack(fill="both", expand=True)
        if GOG.is_dir():
            self.executar(lambda: self.abrir(GOG))

    def executar(self, acao):
        try:
            acao()
        except PermissionError as erro:
            messagebox.showerror(
                "Acesso ao arquivo",
                f"Feche o jogo e confira a permissão de gravação na pasta.\n\n{erro}",
            )
        except (OSError, ValueError) as erro:
            messagebox.showerror("Wasteland Remastered PT-BR", str(erro))

    def selecionar(self):
        pasta = filedialog.askdirectory()
        if pasta:
            self.abrir(Path(pasta))

    def abrir(self, pasta):
        instalacao = Instalacao(pasta)
        _, original = instalacao.carregar()
        fonte = textos(catalogo(original)[3])
        edicoes = {}
        if instalacao.edicoes.exists():
            edicoes = json.loads(instalacao.edicoes.read_text(encoding="utf-8"))
        self.instalacao, self.fonte, self.edicoes = instalacao, fonte, edicoes
        self.chave = None
        self.preencher("")
        self.filtrar()
        self.status.set(f"{len(fonte):,} entradas • {pasta}")

    def filtrar(self, *_):
        busca = self.filtro.get().casefold()
        self.lista.delete(0, "end")
        for chave, ingles in self.fonte.items():
            traducao = self.edicoes.get(chave, self.padrao.get(chave, ""))
            if busca in chave.casefold() or busca in ingles.casefold() or busca in traducao.casefold():
                self.lista.insert("end", chave)

    def preencher(self, chave):
        self.ingles.configure(state="normal")
        self.ingles.delete("1.0", "end")
        self.ingles.insert("1.0", self.fonte.get(chave, ""))
        self.ingles.configure(state="disabled")
        self.portugues.delete("1.0", "end")
        self.portugues.insert("1.0", self.edicoes.get(chave, self.padrao.get(chave, "")))
        self.portugues.edit_reset()

    def mostrar(self, _):
        selecao = self.lista.curselection()
        if selecao:
            self.chave = self.lista.get(selecao[0])
            self.preencher(self.chave)

    def salvar(self):
        if not self.chave:
            raise ValueError("Selecione uma entrada para editar.")
        nova = self.portugues.get("1.0", "end-1c")
        edicoes = self.edicoes.copy()
        if nova:
            validar(self.chave, self.fonte[self.chave], nova)
            edicoes[self.chave] = nova
        else:
            edicoes.pop(self.chave, None)
        gravar(self.instalacao.edicoes, json_bytes(edicoes))
        self.edicoes = edicoes
        self.preencher(self.chave)
        self.status.set(f"Edição salva • {self.chave}")

    def aplicar(self):
        if self.instalacao is None:
            raise ValueError("Selecione a instalação GOG.")
        if messagebox.askyesno("Aplicar PT-BR", "O jogo está fechado?"):
            self.instalacao.aplicar(self.padrao | self.edicoes)
            self.status.set(f"Catálogo aplicado • Backup em {self.instalacao.backup.parent}")

    def restaurar(self):
        if self.instalacao is None:
            raise ValueError("Selecione a instalação GOG.")
        if messagebox.askyesno("Restaurar inglês", "O jogo está fechado?"):
            self.instalacao.restaurar()
            self.status.set("Arquivo original em inglês restaurado.")

    def aplicar_menu(self):
        if self.instalacao is None:
            raise ValueError("Selecione a instalação GOG.")
        if messagebox.askyesno("Aplicar menu PT-BR", "O jogo está fechado?"):
            InstalacaoMenu(self.instalacao.arquivo.parent.parent).aplicar(MENU)
            self.status.set("Menu PT-BR aplicado. Selecione inglês nas opções de idioma do jogo.")

    def restaurar_menu(self):
        if self.instalacao is None:
            raise ValueError("Selecione a instalação GOG.")
        if messagebox.askyesno("Restaurar menu", "O jogo está fechado?"):
            InstalacaoMenu(self.instalacao.arquivo.parent.parent).restaurar()
            self.status.set("Arquivo original do menu restaurado.")


if __name__ == "__main__":
    janela = tk.Tk()
    Editor(janela)
    janela.mainloop()
