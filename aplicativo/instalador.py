"""Instalador gráfico da tradução para a edição GOG."""

import json
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from editor import GOG
from menu import InstalacaoMenu, MENU
from recursos import Instalacao, PADRAO


def main():
    janela = tk.Tk()
    janela.title("Instalador Wasteland Remastered PT-BR")
    pasta = tk.StringVar(value=str(GOG) if GOG.is_dir() else "")
    estado = tk.StringVar(value="Selecione a pasta que contém Wasteland Remastered.exe.")
    textos = tk.BooleanVar(value=True)
    menu = tk.BooleanVar(value=True)

    def escolher():
        caminho = filedialog.askdirectory(parent=janela)
        if caminho:
            pasta.set(caminho)

    def executar(restaurar):
        jogo = Path(pasta.get())
        if not (jogo / "Wasteland Remastered.exe").is_file():
            messagebox.showerror(janela.title(), "Selecione a pasta do executável GOG.")
            return
        selecionados = []
        if textos.get():
            selecionados.append(("Textos do jogo", Instalacao(jogo), PADRAO))
        if menu.get():
            selecionados.append(("Menu", InstalacaoMenu(jogo), None))
        if not selecionados:
            estado.set("Selecione pelo menos um recurso.")
            return
        if not messagebox.askyesno(janela.title(), "O jogo está fechado?", parent=janela):
            return
        concluidos = []
        try:
            for _, instalacao, _ in selecionados:
                instalacao.carregar()
            for nome, instalacao, fonte in selecionados:
                if restaurar:
                    instalacao.restaurar()
                else:
                    catalogo = MENU if fonte is None else json.loads(fonte.read_text(encoding="utf-8"))
                    instalacao.aplicar(catalogo)
                concluidos.append(nome)
        except (OSError, ValueError) as erro:
            estado.set(f"Concluído: {', '.join(concluidos) or 'nenhum recurso'}.")
            messagebox.showerror(janela.title(), str(erro), parent=janela)
            return
        estado.set(("Restaurado: " if restaurar else "Instalado: ") + ", ".join(concluidos))

    painel = ttk.Frame(janela, padding=16)
    painel.pack(fill="both", expand=True)
    ttk.Label(painel, text="Pasta do jogo GOG").pack(anchor="w")
    linha = ttk.Frame(painel)
    linha.pack(fill="x", pady=6)
    ttk.Entry(linha, textvariable=pasta, width=64).pack(side="left", fill="x", expand=True)
    ttk.Button(linha, text="Procurar", command=escolher).pack(side="left", padx=(8, 0))
    ttk.Checkbutton(painel, text="Textos do jogo", variable=textos).pack(anchor="w")
    ttk.Checkbutton(painel, text="Menu principal", variable=menu).pack(anchor="w")
    ttk.Label(painel, text="Para ver o menu em PT-BR, selecione inglês no jogo.").pack(anchor="w", pady=6)
    botoes = ttk.Frame(painel)
    botoes.pack(anchor="w", pady=6)
    ttk.Button(botoes, text="Aplicar PT-BR", command=lambda: executar(False)).pack(side="left")
    ttk.Button(botoes, text="Restaurar inglês", command=lambda: executar(True)).pack(side="left", padx=8)
    ttk.Label(painel, textvariable=estado, wraplength=500).pack(anchor="w")
    janela.mainloop()


if __name__ == "__main__":
    main()
