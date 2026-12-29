import os
import re
import sys
import json
import time
import unicodedata
import tkinter as tk
from tkinter import ttk
from deep_translator import GoogleTranslator, MyMemoryTranslator
import argostranslate.translate
import urllib.request
import urllib.parse



IGNORAR_PALAVRAS = {
    "if", "elif", "else", "for", "while", "match", "break", "continue", "pass",
    "return", "class", "class_name", "extends", "is", "in", "as", "self", "signal",
    "func", "static", "const", "enum", "var", "onready", "export", "setget", "tool",
    "yield", "assert", "await", "preload", "load", "true", "false", "null", "PI", "TAU", "INF", "NAN",
    "and", "or", "not", "void",
    "bool", "int", "float", "String", "Vector2", "Vector2i", "Rect2", "Vector3", "Transform2D",
    "Plane", "Quat", "AABB", "Basis", "Transform3D", "Color", "NodePath", "RID", "Object",
    "Array", "Dictionary", "PackedByteArray", "PackedInt32Array", "PackedFloat32Array", "PackedStringArray",
    "_init", "_ready", "_process", "_physics_process", "_input", "_unhandled_input",
    "_enter_tree", "_exit_tree", "print", "prints", "printt", "push_error", "push_warning",
    "str", "int", "float", "abs", "sign", "floor", "ceil", "round", "clamp", "lerp", "move_toward",
    "min", "max", "randi", "randf", "randf_range", "randi_range", "randomize",
    "move_and_slide", "move_and_collide", "is_on_floor", "is_on_wall", "is_on_ceiling",
    "get_node", "has_node", "add_child", "remove_child", "queue_free", "instantiate",
    "connect", "disconnect", "emit_signal", "get_tree", "get_parent", "get_children",
    "play", "stop", "is_playing", "set_process", "set_physics_process",
    "position", "global_position", "rotation", "scale", "velocity", "visible", "modulate",
    "name", "text", "disabled", "monitoring", "monitorable", "flip_h", "flip_v", "animation",
    "delta", "event", "body", "area", "x", "y", "z", "w"
}

CLASSES_NATIVAS_GODOT = {
    # Nós Base e Câmera
    "Node", "Node2D", "Node3D", "CanvasItem", "CanvasLayer", "Viewport", "SubViewport",
    "Camera2D", "Camera3D", "WorldEnvironment", "Marker2D", "Marker3D", "RemoteTransform2D",
    
    # Física e Colisão 2D
    "CharacterBody2D", "RigidBody2D", "StaticBody2D", "AnimatableBody2D", "Area2D",
    "CollisionShape2D", "CollisionPolygon2D", "RayCast2D", "ShapeCast2D",
    "PhysicsBody2D", "Joint2D", "PinJoint2D", "GrooveJoint2D", "DampedSpringJoint2D",
    
    # Visuais, Sprites e TileMaps 2D
    "Sprite2D", "AnimatedSprite2D", "TileMap", "TileMapLayer", "ParallaxBackground",
    "ParallaxLayer", "Parallax2D", "Line2D", "Polygon2D", "Path2D", "PathFollow2D",
    "CPUParticles2D", "GPUParticles2D", "Light2D", "PointLight2D", "DirectionalLight2D",
    "LightOccluder2D", "BackBufferCopy", "VisibleOnScreenNotifier2D", "VisibleOnScreenEnabler2D",
    
    # Animação e Áudio
    "AnimationPlayer", "AnimationTree", "Tween",
    "AudioStreamPlayer", "AudioStreamPlayer2D", "AudioStreamPlayer3D",
    
    # Interface (UI / Control)
    "Control", "Container", "BoxContainer", "HBoxContainer", "VBoxContainer",
    "CenterContainer", "MarginContainer", "PanelContainer", "ScrollContainer",
    "GridContainer", "TabContainer", "SplitContainer", "HSplitContainer", "VSplitContainer",
    "AspectRatioContainer", "FlowContainer", "HFlowContainer", "VFlowContainer",
    "Label", "RichTextLabel", "Button", "TextureButton", "CheckBox", "CheckButton",
    "OptionButton", "MenuButton", "LinkButton", "ColorPickerButton",
    "LineEdit", "TextEdit", "CodeEdit", "SpinBox", "Slider", "HSlider", "VSlider",
    "ProgressBar", "TextureProgressBar", "TextureRect", "ColorRect", "NinePatchRect",
    "Panel", "TabBar", "Tree", "ItemList", "Popup", "PopupMenu", "PopupPanel",
    "AcceptDialog", "ConfirmationDialog", "FileDialog", "Window",
    
    # Utilitários e Navegação
    "Timer", "HTTPRequest", "ResourcePreloader", "NavigationAgent2D", "NavigationRegion2D",
    "NavigationObstacle2D", "NavigationLink2D", "MultiplayerSpawner", "MultiplayerSynchronizer",
    
    # Principais 3D (caso use)
    "MeshInstance3D", "CharacterBody3D", "RigidBody3D", "StaticBody3D", "Area3D",
    "CollisionShape3D", "RayCast3D", "DirectionalLight3D", "OmniLight3D", "SpotLight3D",
    "GPUParticles3D", "CPUParticles3D", "CSGBox3D", "CSGMesh3D"
}


class TradutorProjetoGodot:
    def __init__(self, idioma_destino='en', pasta_addon=""):
        self.idioma_destino = idioma_destino
        self.arquivo_cache = os.path.join(pasta_addon, "cache_traducoes.json") if pasta_addon else "cache_traducoes.json"
        self.cache_traducoes = self._carregar_cache()
        self.conteudos_arquivos = {}

    def _carregar_cache(self):
        if os.path.exists(self.arquivo_cache):
            try:
                with open(self.arquivo_cache, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _salvar_cache(self):
        try:
            with open(self.arquivo_cache, "w", encoding="utf-8") as f:
                json.dump(self.cache_traducoes, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _traduzir_em_lote(self, lista_textos, callback_progresso=None, evento_cancelar=None):
        unicos = []
        for t in lista_textos:
            t_limpo = t.strip()
            if (
                t_limpo
                and len(t_limpo) > 1
                and not t_limpo.isnumeric()
                and t_limpo not in self.cache_traducoes
                and t_limpo not in unicos
            ):
                unicos.append(t_limpo)

        total = len(unicos)
        if total == 0:
            if callback_progresso:
                callback_progresso(100, "Tudo carregado do cache! (100%)")
            return

        # Servidores públicos gratuitos do Lingva (não bloqueiam IP igual à API direta)
        servidores = [
            "https://lingva.ml",
            "https://lunar.icu",
            "https://plausibility.cloud"
        ]

        def traduzir_texto_lingva(texto):
            texto_codificado = urllib.parse.quote(texto, safe='')
            for base_url in servidores:
                if evento_cancelar and evento_cancelar.is_set():
                    return texto
                try:
                    url = f"{base_url}/{self.idioma_destino}/{texto_codificado}"
                    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=6) as resp:
                        dados = json.loads(resp.read().decode("utf-8"))
                        if "translation" in dados and dados["translation"]:
                            return dados["translation"].strip()
                except Exception:
                    continue
            return texto

        # Agrupa em blocos de até 25 itens por vez para ir rápido
        tamanho_bloco = 25
        processados = 0

        for i in range(0, total, tamanho_bloco):
            if evento_cancelar and evento_cancelar.is_set():
                return

            bloco = unicos[i:i + tamanho_bloco]
            texto_junto = "\n".join(bloco)
            resposta = traduzir_texto_lingva(texto_junto)
            linhas = resposta.split("\n")

            if len(linhas) == len(bloco):
                for orig, trad in zip(bloco, linhas):
                    self.cache_traducoes[orig] = trad.strip() if trad.strip() else orig
                processados += len(bloco)
                if callback_progresso:
                    pct = int((processados / total) * 100)
                    callback_progresso(pct, f"Traduzindo: {processados}/{total} ({pct}%)")
            else:
                for orig in bloco:
                    if evento_cancelar and evento_cancelar.is_set():
                        return
                    self.cache_traducoes[orig] = traduzir_texto_lingva(orig)
                    processados += 1
                    if callback_progresso:
                        pct = int((processados / total) * 100)
                        callback_progresso(pct, f"Traduzindo: {processados}/{total} ({pct}%)")

        if not (evento_cancelar and evento_cancelar.is_set()):
            self._salvar_cache()



    def _remover_acentos(self, texto):
        return ''.join(
            c for c in unicodedata.normalize('NFD', texto)
            if unicodedata.category(c) != 'Mn'
        )

    def _formatar_snake_case(self, texto_traduzido):
        sem_acento = self._remover_acentos(texto_traduzido)
        limpo = re.sub(r'[^a-zA-Z0-9_]', '_', sem_acento.lower())
        limpo = re.sub(r'_+', '_', limpo).strip('_')
        return limpo if limpo else "translated_item"

    def _formatar_pascal_case(self, texto_traduzido):
        sem_acento = self._remover_acentos(texto_traduzido)
        palavras = re.sub(r'[^a-zA-Z0-9]', ' ', sem_acento).split()
        
        partes_formatadas = []
        for p in palavras:
            # Mantém siglas e termos como 2D, 3D, UI, HUD, NPC em maiúsculo
            if p.upper() in {"2D", "3D", "UI", "HUD", "NPC", "HP", "MP", "XP", "AI", "BGM", "SFX"}:
                partes_formatadas.append(p.upper())
            else:
                # Garante que '2d' colado no fim de uma palavra (ex: 'sprite2d') vire 'Sprite2D'
                p_formatada = p[0].upper() + p[1:] if len(p) > 1 else p.upper()
                p_formatada = re.sub(r'(\d)d$', r'\1D', p_formatada)
                partes_formatadas.append(p_formatada)
                
        resultado = ''.join(partes_formatadas)
        return resultado if resultado else "TranslatedNode"


    def _extrair_itens_do_codigo(self, codigo):
        nomes = set()
        textos = []

        padrao_decl = re.compile(r'\b(?:var|func|signal|const)\s+([a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*)')
        for match in padrao_decl.finditer(codigo):
            nomes.add(match.group(1))

        padrao_func = re.compile(r'\bfunc\s+[a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*\s*\(([^)]*)\)')
        for match in padrao_func.finditer(codigo):
            for param in match.group(1).split(','):
                nome_param = re.split(r'[:=]', param)[0].strip()
                if re.match(r'^[a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*$', nome_param):
                    nomes.add(nome_param)

        for linha in codigo.splitlines():
            if "#" in linha:
                partes = re.split(r'(#(?=(?:[^"]*"[^"]*")*[^"]*$)(?=(?:[^\']*\'[^\']*\')*[^\']*$))', linha, maxsplit=1)
                if len(partes) == 3 and partes[2].strip():
                    textos.append(partes[2].strip())
                    linha_sem_coment = partes[0]
                else:
                    linha_sem_coment = linha
            else:
                linha_sem_coment = linha

            for match in re.finditer(r'(["\'])(.*?)\1', linha_sem_coment):
                conteudo = match.group(2)
                if " " in conteudo.strip() and not conteudo.startswith(("res://", "user://", "$", "%", "/")):
                    textos.append(conteudo.strip())

        nomes_filtrados = [n for n in nomes if n not in IGNORAR_PALAVRAS and not n.startswith("_") and len(n) > 1]
        return nomes_filtrados, textos

    def processar_projeto(self, dados_entrada, callback_progresso=None, evento_cancelar=None):
        caminho_projeto = dados_entrada.get("projeto_path", "")
        lista_nos = dados_entrada.get("nos", [])
        lista_arquivos = dados_entrada.get("arquivos", [])

        print(f"Lendo scripts em: {caminho_projeto}", flush=True)
        todos_identificadores = set()
        todos_textos = []
        self.conteudos_arquivos = {}

        pastas_ignoradas = {"addons", ".godot", ".git", "venv", "env", "__pycache__", "builds", "export"}

        for raiz, dirs, arquivos in os.walk(caminho_projeto):
            # Impede o os.walk de entrar em pastas pesadas ou ocultas
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in pastas_ignoradas]

            for arq in arquivos:
                if arq.endswith(".gd"):
                    caminho_completo = os.path.join(raiz, arq)
                    with open(caminho_completo, 'r', encoding='utf-8') as f:
                        codigo = f.read()
                        self.conteudos_arquivos[caminho_completo] = codigo
                        nomes, textos = self._extrair_itens_do_codigo(codigo)
                        todos_identificadores.update(nomes)
                        todos_textos.extend(textos)

        print(f"Encontrados {len(self.conteudos_arquivos)} scripts .gd, {len(lista_nos)} nós e {len(lista_arquivos)} arquivos.", flush=True)

        frases_nos = {}
        for no in lista_nos:
            # Remove números no final (ex: "Sprite2D2" -> "Sprite2D") para checar se é classe nativa
            nome_base_no = re.sub(r'\d+$', '', no)
            if nome_base_no in CLASSES_NATIVAS_GODOT:
                continue

            frase = re.sub(r'([a-z])([A-Z])', r'\1 \2', no).replace("_", " ").strip()
            frases_nos[no] = frase
            todos_textos.append(frase)


        frases_arquivos = {}
        for arq in lista_arquivos:
            frase = re.sub(r'([a-z])([A-Z])', r'\1 \2', arq).replace("_", " ").strip()
            frases_arquivos[arq] = frase
            todos_textos.append(frase)

        frases_vars = {}
        for var in todos_identificadores:
            frase = re.sub(r'([a-z])([A-Z])', r'\1 \2', var).replace("_", " ").strip()
            frases_vars[var] = frase
            todos_textos.append(frase)

        self._traduzir_em_lote(todos_textos)

        itens_revisao = []
        vistos = set()

        for no, frase in sorted(frases_nos.items()):
            if no not in vistos:
                trad = self._formatar_pascal_case(self.cache_traducoes.get(frase, frase))
                itens_revisao.append(("Nó", no, trad))
                vistos.add(no)

        for arq, frase in sorted(frases_arquivos.items()):
            if arq not in vistos:
                trad = self._formatar_snake_case(self.cache_traducoes.get(frase, frase))
                itens_revisao.append(("Arquivo", arq, trad))
                vistos.add(arq)

        for var, frase in sorted(frases_vars.items()):
            if var not in vistos:
                trad = self._formatar_snake_case(self.cache_traducoes.get(frase, frase))
                if trad in IGNORAR_PALAVRAS:
                    trad = f"{trad}_custom"
                itens_revisao.append(("Código", var, trad))
                vistos.add(var)

        for no in lista_nos:
            nome_base_no = re.sub(r'\d+$', '', no)
            # Ignora classes nativas e qualquer nó que contenha "Sprite" no nome
            if nome_base_no in CLASSES_NATIVAS_GODOT or "sprite" in no.lower():
                continue

            frase = re.sub(r'([a-z])([A-Z])', r'\1 \2', no).replace("_", " ").strip()
            frases_nos[no] = frase
            todos_textos.append(frase)



        return itens_revisao


def abrir_interface_revisao(tradutor, itens_revisao, caminho_saida_json):
    root = tk.Tk()
    root.title("Revisão de Tradução - Godot Project")
    root.geometry("700x500")
    root.lift()
    root.attributes("-topmost", True)
    root.after_idle(root.attributes, "-topmost", False)


    lbl_info = tk.Label(root, text="Dê um duplo clique na coluna 'Tradução' para editar qualquer nome antes de aplicar:", pady=8)
    lbl_info.pack()

    frame_tabela = tk.Frame(root)
    frame_tabela.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    colunas = ("tipo", "original", "traduzido")
    tree = ttk.Treeview(frame_tabela, columns=colunas, show="headings")
    tree.heading("tipo", text="Tipo")
    tree.heading("original", text="Nome Original")
    tree.heading("traduzido", text="Tradução (Editável)")

    tree.column("tipo", width=90, anchor="center")
    tree.column("original", width=280)
    tree.column("traduzido", width=280)

    scrollbar = ttk.Scrollbar(frame_tabela, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    for tipo, orig, trad in itens_revisao:
        tree.insert("", tk.END, values=(tipo, orig, trad))

    def ao_duplo_clique(event):
        item_id = tree.identify_row(event.y)
        coluna = tree.identify_column(event.x)
        if not item_id or coluna != "#3":
            return

        x, y, largura, altura = tree.bbox(item_id, coluna)
        valores = tree.item(item_id, "values")

        entry = tk.Entry(tree)
        entry.place(x=x, y=y, width=largura, height=altura)
        entry.insert(0, valores[2])
        entry.focus()

        def salvar_edicao(event=None):
            novo_valor = entry.get().strip()
            if novo_valor:
                tree.item(item_id, values=(valores[0], valores[1], novo_valor))
            entry.destroy()

        entry.bind("<Return>", salvar_edicao)
        entry.bind("<FocusOut>", salvar_edicao)

    tree.bind("<Double-1>", ao_duplo_clique)

    def confirmar_e_aplicar():
        mapa_final = {}
        for row_id in tree.get_children():
            _, orig, trad = tree.item(row_id, "values")
            if orig != trad:
                mapa_final[orig] = trad

        tradutor.salvar_scripts_no_projeto(mapa_final)

        with open(caminho_saida_json, 'w', encoding='utf-8') as f:
            json.dump(mapa_final, f, ensure_ascii=False, indent=2)

        root.destroy()

    btn_confirmar = tk.Button(
        root,
        text="Confirmar e Aplicar no Godot",
        bg="#2e7d32",
        fg="white",
        font=("Arial", 10, "bold"),
        pady=8,
        command=confirmar_e_aplicar
    )
    btn_confirmar.pack(fill=tk.X, padx=10, pady=10)

    root.mainloop()


def iniciar_app_com_progresso(tradutor, dados, caminho_saida_json):
    import threading

    root = tk.Tk()
    root.title("Tradutor de Projeto - Godot")
    root.geometry("720x520")
    root.lift()
    root.attributes("-topmost", True)
    root.after_idle(root.attributes, "-topmost", False)

    evento_cancelar = threading.Event()

    # Tela de Progresso Inicial
    frame_progresso = tk.Frame(root)
    frame_progresso.pack(fill=tk.BOTH, expand=True, padx=40, pady=120)

    lbl_status = tk.Label(frame_progresso, text="Iniciando tradução... 0%", font=("Arial", 12, "bold"))
    lbl_status.pack(pady=10)

    barra = ttk.Progressbar(frame_progresso, orient=tk.HORIZONTAL, length=450, mode="determinate", maximum=100)
    barra.pack(pady=15)

    def cancelar_tudo():
        evento_cancelar.set()
        root.destroy()
        sys.exit(0)

    btn_cancelar_prog = tk.Button(
        frame_progresso, text="Cancelar Tradução", bg="#c62828", fg="white",
        font=("Arial", 10, "bold"), padx=20, pady=6, command=cancelar_tudo
    )
    btn_cancelar_prog.pack(pady=15)

    root.protocol("WM_DELETE_WINDOW", cancelar_tudo)

    def atualizar_progresso(porcentagem, texto):
        if not evento_cancelar.is_set():
            root.after(0, lambda: (barra.configure(value=porcentagem), lbl_status.configure(text=texto)))

    def mostrar_tabela_revisao(itens_revisao):
        frame_progresso.destroy()

        lbl_info = tk.Label(root, text="Dê um duplo clique na coluna 'Tradução' para editar qualquer nome antes de aplicar:", pady=8)
        lbl_info.pack()

        frame_tabela = tk.Frame(root)
        frame_tabela.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        colunas = ("tipo", "original", "traduzido")
        tree = ttk.Treeview(frame_tabela, columns=colunas, show="headings")
        tree.heading("tipo", text="Tipo")
        tree.heading("original", text="Nome Original")
        tree.heading("traduzido", text="Tradução (Editável)")
        tree.column("tipo", width=90, anchor="center")
        tree.column("original", width=290)
        tree.column("traduzido", width=290)

        scrollbar = ttk.Scrollbar(frame_tabela, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        for tipo, orig, trad in itens_revisao:
            tree.insert("", tk.END, values=(tipo, orig, trad))

        def ao_duplo_clique(event):
            item_id = tree.identify_row(event.y)
            coluna = tree.identify_column(event.x)
            if not item_id or coluna != "#3":
                return
            x, y, largura, altura = tree.bbox(item_id, coluna)
            valores = tree.item(item_id, "values")
            entry = tk.Entry(tree)
            entry.place(x=x, y=y, width=largura, height=altura)
            entry.insert(0, valores[2])
            entry.focus()

            def salvar_edicao(event=None):
                novo_valor = entry.get().strip()
                if novo_valor:
                    tree.item(item_id, values=(valores[0], valores[1], novo_valor))
                entry.destroy()

            entry.bind("<Return>", salvar_edicao)
            entry.bind("<FocusOut>", salvar_edicao)

        tree.bind("<Double-1>", ao_duplo_clique)

        frame_botoes = tk.Frame(root)
        frame_botoes.pack(fill=tk.X, padx=10, pady=10)

        def confirmar_e_aplicar():
            mapa_final = {}
            for row_id in tree.get_children():
                _, orig, trad = tree.item(row_id, "values")
                if orig != trad:
                    mapa_final[orig] = trad

            tradutor.salvar_scripts_no_projeto(mapa_final)
            with open(caminho_saida_json, 'w', encoding='utf-8') as f:
                json.dump(mapa_final, f, ensure_ascii=False, indent=2)
            root.destroy()

        btn_cancelar = tk.Button(
            frame_botoes, text="Cancelar", bg="#c62828", fg="white",
            font=("Arial", 10, "bold"), pady=8, width=15, command=cancelar_tudo
        )
        btn_cancelar.pack(side=tk.LEFT, padx=(0, 10))

        btn_confirmar = tk.Button(
            frame_botoes, text="Confirmar e Aplicar no Godot", bg="#2e7d32", fg="white",
            font=("Arial", 10, "bold"), pady=8, command=confirmar_e_aplicar
        )
        btn_confirmar.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def tarefa_background():
        itens = tradutor.processar_projeto(dados, callback_progresso=atualizar_progresso, evento_cancelar=evento_cancelar)
        if not evento_cancelar.is_set():
            root.after(0, lambda: mostrar_tabela_revisao(itens))

    threading.Thread(target=tarefa_background, daemon=True).start()
    root.mainloop()

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(1)

    caminho_entrada = sys.argv[1]
    caminho_saida = sys.argv[2]
    pasta_do_addon = os.path.dirname(os.path.abspath(__file__))

    with open(caminho_entrada, 'r', encoding='utf-8') as f:
        dados = json.load(f)

    tradutor = TradutorProjetoGodot(idioma_destino='en', pasta_addon=pasta_do_addon)
    iniciar_app_com_progresso(tradutor, dados, caminho_saida)



def salvar_scripts_no_projeto(self, mapa_final):
        identificadores_ordenados = sorted(
            mapa_final.items(),
            key=lambda item: len(item[0]),
            reverse=True
        )

        for caminho_orig, codigo_orig in self.conteudos_arquivos.items():
            linhas_traduzidas = []
            for linha in codigo_orig.splitlines():
                comentario = ""
                if "#" in linha:
                    partes = re.split(r'(#(?=(?:[^"]*"[^"]*")*[^"]*$)(?=(?:[^\']*\'[^\']*\')*[^\']*$))', linha, maxsplit=1)
                    if len(partes) == 3:
                        linha_codigo = partes[0]
                        texto_comentario = partes[2].strip()
                        trad_coment = self.cache_traducoes.get(texto_comentario, texto_comentario)
                        comentario = f" # {trad_coment}" if texto_comentario else " #"
                    else:
                        linha_codigo = linha
                else:
                    linha_codigo = linha

                strings_salvas = []

                def substituir_string(match):
                    aspas = match.group(1)
                    conteudo = match.group(2)
                    if conteudo.startswith(("res://", "user://", "$", "%", "/")) or ("_" in conteudo and " " not in conteudo):
                        traduzida = conteudo
                    else:
                        traduzida = self.cache_traducoes.get(conteudo.strip(), conteudo)
                    marcador = f"TOKENSTR{len(strings_salvas)}END"
                    strings_salvas.append(f"{aspas}{traduzida}{aspas}")
                    return marcador

                linha_sem_strings = re.sub(r'(["\'])(.*?)\1', substituir_string, linha_codigo)

                for original, traduzido in identificadores_ordenados:
                    padrao = rf'(?<![a-zA-ZÀ-ÿ0-9_]){re.escape(original)}(?![a-zA-ZÀ-ÿ0-9_])'
                    linha_sem_strings = re.sub(padrao, traduzido, linha_sem_strings)

                for idx, str_original in enumerate(strings_salvas):
                    linha_sem_strings = linha_sem_strings.replace(f"TOKENSTR{idx}END", str_original)

                linhas_traduzidas.append(linha_sem_strings + comentario)

            with open(caminho_orig, 'w', encoding='utf-8') as f:
                f.write("\n".join(linhas_traduzidas))