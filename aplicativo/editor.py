"""Editor local de textos para Wasteland Remastered."""
import json
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from menu import InstalacaoMenu, MENU, textos_menu
from recursos import Instalacao, PADRAO, catalogo, gravar, json_bytes, textos, validar

GOG = Path(r"C:\Program Files (x86)\GOG Galaxy\Games\Wasteland Remastered")


class Editor(ttk.Frame):
    def __init__(self, janela):
        super().__init__(janela, padding=12)
        self.pack(fill="both", expand=True)
        self.instalacao = None
        self.jogo = None
        self.fonte = {}
        self.edicoes = {}
        self.chave = None
        self.catalogo_jogo = json.loads(PADRAO.read_text(encoding="utf-8"))
        self.padrao = self.catalogo_jogo
        self.filtro = tk.StringVar()
        self.status = tk.StringVar(value="Selecione a pasta da instalação GOG.")
        janela.title("Wasteland Remastered PT-BR 1.0")
        janela.geometry("980x640")
        barra = ttk.Frame(self)
        barra.pack(fill="x")
        for rotulo, acao in (
            ("Selecionar jogo", self.selecionar),
            ("Salvar edição", self.salvar),
            ("Importar JSON", self.importar),
            ("Aplicar PT-BR", self.aplicar),
            ("Restaurar inglês", self.restaurar),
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
        self.recurso = ttk.Combobox(
            lateral, state="readonly", width=21,
            values=("Textos do jogo", "Interface e manual"),
        )
        self.recurso.current(0)
        self.recurso.pack(fill="x", pady=(0, 6))
        self.recurso.bind("<<ComboboxSelected>>", self.trocar_recurso)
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
        anterior = self.jogo
        self.jogo = pasta
        try:
            self.carregar_recurso()
        except (OSError, ValueError):
            self.jogo = anterior
            raise

    def trocar_recurso(self, _):
        if self.jogo is not None:
            anterior = isinstance(self.instalacao, InstalacaoMenu)
            self.executar(self.carregar_recurso)
            self.recurso.current(int(isinstance(self.instalacao, InstalacaoMenu)))
            if anterior != isinstance(self.instalacao, InstalacaoMenu):
                self.filtro.set("")

    def carregar_recurso(self):
        interface = self.recurso.current() == 1
        instalacao = InstalacaoMenu(self.jogo) if interface else Instalacao(self.jogo)
        _, original = instalacao.carregar()
        fonte = textos_menu(original) if interface else textos(catalogo(original)[3])
        edicoes = self.ler_edicoes(instalacao)
        self.instalacao, self.fonte, self.edicoes = instalacao, fonte, edicoes
        self.padrao = MENU if interface else self.catalogo_jogo
        self.chave = None
        self.preencher("")
        self.filtrar()
        total = len(self.padrao.keys() | edicoes.keys())
        self.status.set(f"{total} entradas em PT-BR disponíveis. Pasta do jogo: {self.jogo}")

    @staticmethod
    def ler_edicoes(instalacao):
        if not instalacao.edicoes.exists():
            return {}
        dados = json.loads(instalacao.edicoes.read_text(encoding="utf-8"))
        if not isinstance(dados, dict):
            raise ValueError("As edições precisam ser um objeto JSON.")
        return dados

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
        self.status.set(f"Edição salva em {self.chave}. Clique em Aplicar PT-BR para atualizar o jogo.")

    def importar(self):
        if self.instalacao is None:
            raise ValueError("Selecione a instalação GOG.")
        caminho = filedialog.askopenfilename(filetypes=(("Catálogo JSON", "*.json"),))
        if not caminho:
            return
        novas = json.loads(Path(caminho).read_text(encoding="utf-8-sig"))
        if not isinstance(novas, dict):
            raise ValueError("O catálogo precisa ser um objeto JSON de chaves e textos.")
        edicoes = self.edicoes | novas
        _, original = self.instalacao.carregar()
        self.instalacao.montar(original, self.padrao | edicoes)
        gravar(self.instalacao.edicoes, json_bytes(edicoes))
        self.edicoes = edicoes
        self.preencher(self.chave)
        self.filtrar()
        self.status.set(f"{len(novas)} entradas importadas. Clique em Aplicar PT-BR para usar no jogo.")

    def aplicar(self):
        self.alterar_recursos(restaurar=False)

    def restaurar(self):
        self.alterar_recursos(restaurar=True)

    def alterar_recursos(self, restaurar):
        if self.instalacao is None:
            raise ValueError("Selecione a instalação GOG.")
        if not messagebox.askyesno("Wasteland Remastered PT-BR", "O jogo está fechado?"):
            return

        preparo = []
        for instalacao, padrao in (
            (Instalacao(self.jogo), self.catalogo_jogo),
            (InstalacaoMenu(self.jogo), MENU),
        ):
            atual, original = instalacao.carregar()
            destino = original if restaurar else instalacao.montar(
                original, padrao | self.ler_edicoes(instalacao),
            )
            preparo.append((instalacao, atual, original, destino))

        gravados = []
        try:
            for instalacao, atual, original, destino in preparo:
                if atual == destino:
                    continue
                if restaurar:
                    if instalacao.arquivo.read_bytes() != atual:
                        raise ValueError("O jogo mudou durante a operação.")
                    gravar(instalacao.arquivo, destino)
                else:
                    instalacao.gravar_patch(atual, original, destino)
                gravados.append((instalacao, atual, destino))
        except (OSError, ValueError) as erro:
            for instalacao, atual, destino in reversed(gravados):
                try:
                    if instalacao.arquivo.read_bytes() != destino:
                        raise ValueError("O recurso foi alterado durante a operação.")
                    gravar(instalacao.arquivo, atual)
                except (OSError, ValueError) as reversao:
                    raise ValueError(
                        f"{erro} | Falha ao reverter {instalacao.arquivo.name}: {reversao}"
                    ) from erro
            raise
        self.status.set(
            "Textos e menu originais restaurados." if restaurar else
            "Textos, menu e fontes PT-BR aplicados. Use inglês nas opções de idioma do jogo."
        )


if __name__ == "__main__":
    janela = tk.Tk()
    Editor(janela)
    janela.mainloop()
