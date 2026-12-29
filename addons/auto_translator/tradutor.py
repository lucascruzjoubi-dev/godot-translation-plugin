# # import os
# # import re
# # import time
# # import unicodedata
# # from deep_translator import GoogleTranslator, MyMemoryTranslator

# # IGNORAR_PALAVRAS = {
# #     "if", "elif", "else", "for", "while", "match", "break", "continue", "pass",
# #     "return", "class", "class_name", "extends", "is", "in", "as", "self", "signal",
# #     "func", "static", "const", "enum", "var", "onready", "export", "setget", "tool",
# #     "yield", "assert", "await", "preload", "load", "true", "false", "null", "PI", "TAU", "INF", "NAN",
# #     "and", "or", "not", "void",
# #     "bool", "int", "float", "String", "Vector2", "Vector2i", "Rect2", "Vector3", "Transform2D",
# #     "Plane", "Quat", "AABB", "Basis", "Transform3D", "Color", "NodePath", "RID", "Object",
# #     "Array", "Dictionary", "PackedByteArray", "PackedInt32Array", "PackedFloat32Array", "PackedStringArray",
# #     "_init", "_ready", "_process", "_physics_process", "_input", "_unhandled_input",
# #     "_enter_tree", "_exit_tree", "print", "prints", "printt", "push_error", "push_warning",
# #     "str", "int", "float", "abs", "sign", "floor", "ceil", "round", "clamp", "lerp", "move_toward",
# #     "min", "max", "randi", "randf", "randf_range", "randi_range", "randomize",
# #     "move_and_slide", "move_and_collide", "is_on_floor", "is_on_wall", "is_on_ceiling",
# #     "get_node", "has_node", "add_child", "remove_child", "queue_free", "instantiate",
# #     "connect", "disconnect", "emit_signal", "get_tree", "get_parent", "get_children",
# #     "play", "stop", "is_playing", "set_process", "set_physics_process",
# #     "position", "global_position", "rotation", "scale", "velocity", "visible", "modulate",
# #     "name", "text", "disabled", "monitoring", "monitorable", "flip_h", "flip_v", "animation",
# #     "delta", "event", "body", "area"
# # }

# # class TradutorGDScript:
# #     def __init__(self, idioma_destino='en'):
# #         self.idioma_destino = idioma_destino
# #         self.cache_traducoes = {}
# #         self.mapa_identificadores = {}

# #     def _traduzir_em_lote(self, lista_textos):
# #         # Filtra apenas textos únicos que ainda não foram traduzidos
# #         unicos = []
# #         for t in lista_textos:
# #             t_limpo = t.strip()
# #             if t_limpo and not t_limpo.isnumeric() and t_limpo not in self.cache_traducoes and t_limpo not in unicos:
# #                 unicos.append(t_limpo)

# #         if not unicos:
# #             return

# #         print(f"Enviando {len(unicos)} itens para tradução em lote...")

# #         # Tenta primeiro via GoogleTranslator em lote (1 única requisição para tudo!)
# #         try:
# #             tradutor_google = GoogleTranslator(source='pt', target=self.idioma_destino)
# #             resultados = tradutor_google.translate_batch(unicos)
# #             for orig, trad in zip(unicos, resultados):
# #                 self.cache_traducoes[orig] = trad if trad else orig
# #             return
# #         except Exception as e:
# #             print(f"Google bloqueou o lote ({e}). Ativando tradutor reserva (MyMemory)...")

# #         # Plano B: MyMemoryTranslator (caso o IP esteja temporariamente bloqueado no Google)
# #         tradutor_reserva = MyMemoryTranslator(source='pt-BR', target='en-US')
# #         for item in unicos:
# #             try:
# #                 time.sleep(0.5)
# #                 trad = tradutor_reserva.translate(item)
# #                 self.cache_traducoes[item] = trad if trad else item
# #             except Exception as e2:
# #                 print(f"Falha também no reserva para '{item}': {e2}")
# #                 self.cache_traducoes[item] = item

# #     def _formatar_identificador(self, texto_traduzido):
# #         sem_acento = ''.join(
# #             c for c in unicodedata.normalize('NFD', texto_traduzido)
# #             if unicodedata.category(c) != 'Mn'
# #         )
# #         limpo = re.sub(r'[^a-zA-Z0-9_]', '_', sem_acento.lower())
# #         limpo = re.sub(r'_+', '_', limpo).strip('_')
# #         return limpo if limpo else "translated_var"

# #     def _coletar_identificadores(self, codigo):
# #         nomes = set()

# #         padrao_decl = re.compile(r'\b(?:var|func|signal|const)\s+([a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*)')
# #         for match in padrao_decl.finditer(codigo):
# #             nomes.add(match.group(1))

# #         padrao_func = re.compile(r'\bfunc\s+[a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*\s*\(([^)]*)\)')
# #         for match in padrao_func.finditer(codigo):
# #             for param in match.group(1).split(','):
# #                 nome_param = re.split(r'[:=]', param)[0].strip()
# #                 if re.match(r'^[a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*$', nome_param):
# #                     nomes.add(nome_param)

# #         return [n for n in nomes if n not in IGNORAR_PALAVRAS and not n.startswith("_") and len(n) > 1]

# #     def traduzir_script(self, codigo):
# #         identificadores_brutos = self._coletar_identificadores(codigo)
# #         mapa_frases_identificadores = {}
# #         textos_para_traduzir = []

# #         # 1. Prepara frases dos identificadores
# #         for nome in identificadores_brutos:
# #             frase = re.sub(r'([a-z])([A-Z])', r'\1 \2', nome).replace("_", " ").strip()
# #             mapa_frases_identificadores[nome] = frase
# #             textos_para_traduzir.append(frase)

# #         # 2. Prepara comentários e strings do código
# #         for linha in codigo.splitlines():
# #             if "#" in linha:
# #                 partes = re.split(r'(#(?=(?:[^"]*"[^"]*")*[^"]*$)(?=(?:[^\']*\'[^\']*\')*[^\']*$))', linha, maxsplit=1)
# #                 if len(partes) == 3 and partes[2].strip():
# #                     textos_para_traduzir.append(partes[2].strip())
# #                     linha_sem_coment = partes[0]
# #                 else:
# #                     linha_sem_coment = linha
# #             else:
# #                 linha_sem_coment = linha

# #             for match in re.finditer(r'(["\'])(.*?)\1', linha_sem_coment):
# #                 conteudo = match.group(2)
# #                 if not conteudo.startswith(("res://", "user://", "$", "%", "/")) and not ("_" in conteudo and " " not in conteudo):
# #                     if conteudo.strip():
# #                         textos_para_traduzir.append(conteudo.strip())

# #         # 3. Traduz TUDO de uma vez só!
# #         self._traduzir_em_lote(textos_para_traduzir)

# #         # 4. Monta o dicionário final de variáveis/funções
# #         for nome, frase in mapa_frases_identificadores.items():
# #             traducao_bruta = self.cache_traducoes.get(frase, frase)
# #             novo_nome = self._formatar_identificador(traducao_bruta)
# #             if novo_nome in IGNORAR_PALAVRAS:
# #                 novo_nome = f"{novo_nome}_custom"
# #             self.mapa_identificadores[nome] = novo_nome
# #             print(f"  [Mapeado] {nome} -> {novo_nome}")

# #         identificadores_ordenados = sorted(
# #             self.mapa_identificadores.items(),
# #             key=lambda item: len(item[0]),
# #             reverse=True
# #         )

# #         # 5. Aplica as traduções no código
# #         linhas_traduzidas = []
# #         for linha in codigo.splitlines():
# #             comentario = ""
# #             if "#" in linha:
# #                 partes = re.split(r'(#(?=(?:[^"]*"[^"]*")*[^"]*$)(?=(?:[^\']*\'[^\']*\')*[^\']*$))', linha, maxsplit=1)
# #                 if len(partes) == 3:
# #                     linha_codigo = partes[0]
# #                     texto_comentario = partes[2].strip()
# #                     trad_coment = self.cache_traducoes.get(texto_comentario, texto_comentario)
# #                     comentario = f" # {trad_coment}" if texto_comentario else " #"
# #                 else:
# #                     linha_codigo = linha
# #             else:
# #                 linha_codigo = linha

# #             strings_salvas = []
# #             def substituir_string(match):
# #                 aspas = match.group(1)
# #                 conteudo = match.group(2)
# #                 if conteudo.startswith(("res://", "user://", "$", "%", "/")) or ("_" in conteudo and " " not in conteudo):
# #                     traduzida = conteudo
# #                 else:
# #                     traduzida = self.cache_traducoes.get(conteudo.strip(), conteudo)
# #                 placeholder = f"__STR_{len(strings_salvas)}__"
# #                 strings_salvas.append(f"{aspas}{traduzida}{aspas}")
# #                 return placeholder

# #             linha_sem_strings = re.sub(r'(["\'])(.*?)\1', substituir_string, linha_codigo)

# #             for original, traduzido in identificadores_ordenados:
# #                 padrao = rf'(?<![a-zA-ZÀ-ÿ0-9_.]){re.escape(original)}(?![a-zA-ZÀ-ÿ0-9_])'
# #                 linha_sem_strings = re.sub(padrao, traduzido, linha_sem_strings)

# #             for idx, str_original in enumerate(strings_salvas):
# #                 linha_sem_strings = linha_sem_strings.replace(f"__STR_{idx}__", str_original)

# #             linhas_traduzidas.append(linha_sem_strings + comentario)

# #         return "\n".join(linhas_traduzidas)

# #     def traduzir_arquivo(self, caminho_entrada, caminho_saida=None):
# #         if not os.path.exists(caminho_entrada):
# #             print(f"Erro: O arquivo '{caminho_entrada}' não foi encontrado.")
# #             return

# #         if caminho_saida is None:
# #             nome_base, extensao = os.path.splitext(caminho_entrada)
# #             caminho_saida = f"{nome_base}_en{extensao}"

# #         print(f"Lendo '{caminho_entrada}'...")
# #         with open(caminho_entrada, 'r', encoding='utf-8') as arquivo:
# #             codigo_original = arquivo.read()

# #         codigo_traduzido = self.traduzir_script(codigo_original)

# #         with open(caminho_saida, 'w', encoding='utf-8') as arquivo:
# #             arquivo.write(codigo_traduzido)

# #         print(f"\nConcluído! Arquivo salvo em: '{caminho_saida}'")


# # if __name__ == "__main__":
# #     tradutor = TradutorGDScript(idioma_destino='en')
# #     arquivo_para_traduzir = r"C:\Users\Dell\Documents\platformer-godot-2d\Scripts\character_body_2d.gd"
# #     tradutor.traduzir_arquivo(arquivo_para_traduzir)

# import os
# import re
# import time
# import unicodedata
# from deep_translator import GoogleTranslator, MyMemoryTranslator

# IGNORAR_PALAVRAS = {
#     "if", "elif", "else", "for", "while", "match", "break", "continue", "pass",
#     "return", "class", "class_name", "extends", "is", "in", "as", "self", "signal",
#     "func", "static", "const", "enum", "var", "onready", "export", "setget", "tool",
#     "yield", "assert", "await", "preload", "load", "true", "false", "null", "PI", "TAU", "INF", "NAN",
#     "and", "or", "not", "void",
#     "bool", "int", "float", "String", "Vector2", "Vector2i", "Rect2", "Vector3", "Transform2D",
#     "Plane", "Quat", "AABB", "Basis", "Transform3D", "Color", "NodePath", "RID", "Object",
#     "Array", "Dictionary", "PackedByteArray", "PackedInt32Array", "PackedFloat32Array", "PackedStringArray",
#     "_init", "_ready", "_process", "_physics_process", "_input", "_unhandled_input",
#     "_enter_tree", "_exit_tree", "print", "prints", "printt", "push_error", "push_warning",
#     "str", "int", "float", "abs", "sign", "floor", "ceil", "round", "clamp", "lerp", "move_toward",
#     "min", "max", "randi", "randf", "randf_range", "randi_range", "randomize",
#     "move_and_slide", "move_and_collide", "is_on_floor", "is_on_wall", "is_on_ceiling",
#     "get_node", "has_node", "add_child", "remove_child", "queue_free", "instantiate",
#     "connect", "disconnect", "emit_signal", "get_tree", "get_parent", "get_children",
#     "play", "stop", "is_playing", "set_process", "set_physics_process",
#     "position", "global_position", "rotation", "scale", "velocity", "visible", "modulate",
#     "name", "text", "disabled", "monitoring", "monitorable", "flip_h", "flip_v", "animation",
#     "delta", "event", "body", "area", "x", "y", "z", "w"
# }

# class TradutorPastaGDScript:
#     def __init__(self, idioma_destino='en'):
#         self.idioma_destino = idioma_destino
#         self.cache_traducoes = {}
#         self.mapa_global_identificadores = {}

#     def _traduzir_em_lote(self, lista_textos):
#         unicos = []
#         for t in lista_textos:
#             t_limpo = t.strip()
#             if t_limpo and not t_limpo.isnumeric() and t_limpo not in self.cache_traducoes and t_limpo not in unicos:
#                 unicos.append(t_limpo)

#         if not unicos:
#             return

#         print(f"Enviando {len(unicos)} itens únicos para tradução...")

#         tamanho_bloco = 50
#         for i in range(0, len(unicos), tamanho_bloco):
#             bloco = unicos[i:i + tamanho_bloco]
#             try:
#                 tradutor_google = GoogleTranslator(source='pt', target=self.idioma_destino)
#                 resultados = tradutor_google.translate_batch(bloco)
#                 for orig, trad in zip(bloco, resultados):
#                     self.cache_traducoes[orig] = trad if trad else orig
#                 time.sleep(0.5)
#             except Exception as e:
#                 print(f"Google bloqueou ({e}). Usando tradutor reserva (MyMemory)...")
#                 tradutor_reserva = MyMemoryTranslator(source='pt-BR', target='en-US')
#                 for item in bloco:
#                     try:
#                         time.sleep(0.5)
#                         trad = tradutor_reserva.translate(item)
#                         self.cache_traducoes[item] = trad if trad else item
#                     except Exception:
#                         self.cache_traducoes[item] = item

#     def _formatar_identificador(self, texto_traduzido):
#         sem_acento = ''.join(
#             c for c in unicodedata.normalize('NFD', texto_traduzido)
#             if unicodedata.category(c) != 'Mn'
#         )
#         limpo = re.sub(r'[^a-zA-Z0-9_]', '_', sem_acento.lower())
#         limpo = re.sub(r'_+', '_', limpo).strip('_')
#         return limpo if limpo else "translated_var"

#     def _extrair_itens_do_codigo(self, codigo):
#         nomes = set()
#         textos = []

#         padrao_decl = re.compile(r'\b(?:var|func|signal|const)\s+([a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*)')
#         for match in padrao_decl.finditer(codigo):
#             nomes.add(match.group(1))

#         padrao_func = re.compile(r'\bfunc\s+[a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*\s*\(([^)]*)\)')
#         for match in padrao_func.finditer(codigo):
#             for param in match.group(1).split(','):
#                 nome_param = re.split(r'[:=]', param)[0].strip()
#                 if re.match(r'^[a-zA-ZÀ-ÿ_][a-zA-ZÀ-ÿ0-9_]*$', nome_param):
#                     nomes.add(nome_param)

#         for linha in codigo.splitlines():
#             if "#" in linha:
#                 partes = re.split(r'(#(?=(?:[^"]*"[^"]*")*[^"]*$)(?=(?:[^\']*\'[^\']*\')*[^\']*$))', linha, maxsplit=1)
#                 if len(partes) == 3 and partes[2].strip():
#                     textos.append(partes[2].strip())
#                     linha_sem_coment = partes[0]
#                 else:
#                     linha_sem_coment = linha
#             else:
#                 linha_sem_coment = linha

#             for match in re.finditer(r'(["\'])(.*?)\1', linha_sem_coment):
#                 conteudo = match.group(2)
#                # Só traduz strings se tiverem pelo menos um espaço (frases reais) e não forem caminhos
#                 if " " in conteudo.strip() and not conteudo.startswith(("res://", "user://", "$", "%", "/")):
#                     textos.append(conteudo.strip())

#         nomes_filtrados = [n for n in nomes if n not in IGNORAR_PALAVRAS and not n.startswith("_") and len(n) > 1]
#         return nomes_filtrados, textos

#     def _aplicar_traducao_no_codigo(self, codigo, identificadores_ordenados):
#         linhas_traduzidas = []
#         for linha in codigo.splitlines():
#             comentario = ""
#             if "#" in linha:
#                 partes = re.split(r'(#(?=(?:[^"]*"[^"]*")*[^"]*$)(?=(?:[^\']*\'[^\']*\')*[^\']*$))', linha, maxsplit=1)
#                 if len(partes) == 3:
#                     linha_codigo = partes[0]
#                     texto_comentario = partes[2].strip()
#                     trad_coment = self.cache_traducoes.get(texto_comentario, texto_comentario)
#                     comentario = f" # {trad_coment}" if texto_comentario else " #"
#                 else:
#                     linha_codigo = linha
#             else:
#                 linha_codigo = linha

#             strings_salvas = []
#             def substituir_string(match):
#                 aspas = match.group(1)
#                 conteudo = match.group(2)
#                 if conteudo.startswith(("res://", "user://", "$", "%", "/")) or ("_" in conteudo and " " not in conteudo):
#                     traduzida = conteudo
#                 else:
#                     traduzida = self.cache_traducoes.get(conteudo.strip(), conteudo)
#                 marcador = f"TOKENSTR{len(strings_salvas)}END"
#                 strings_salvas.append(f"{aspas}{traduzida}{aspas}")
#                 return marcador

#             linha_sem_strings = re.sub(r'(["\'])(.*?)\1', substituir_string, linha_codigo)

#             for original, traduzido in identificadores_ordenados:
#                 padrao = rf'(?<![a-zA-ZÀ-ÿ0-9_]){re.escape(original)}(?![a-zA-ZÀ-ÿ0-9_])'
#                 linha_sem_strings = re.sub(padrao, traduzido, linha_sem_strings)

#             for idx, str_original in enumerate(strings_salvas):
#                 linha_sem_strings = linha_sem_strings.replace(f"TOKENSTR{idx}END", str_original)

#             linhas_traduzidas.append(linha_sem_strings + comentario)

#         return "\n".join(linhas_traduzidas)

#     def traduzir_pasta(self, caminho_pasta, incluir_subpastas=False):
#         if not os.path.isdir(caminho_pasta):
#             print(f"Erro: A pasta '{caminho_pasta}' não existe.")
#             return

#         arquivos_gd = []
#         if incluir_subpastas:
#             for raiz, _, arquivos in os.walk(caminho_pasta):
#                 if "traduzidos_en" in raiz:
#                     continue
#                 for arq in arquivos:
#                     if arq.endswith(".gd"):
#                         arquivos_gd.append(os.path.join(raiz, arq))
#         else:
#             for arq in os.listdir(caminho_pasta):
#                 caminho_completo = os.path.join(caminho_pasta, arq)
#                 if os.path.isfile(caminho_completo) and arq.endswith(".gd"):
#                     arquivos_gd.append(caminho_completo)

#         if not arquivos_gd:
#             print("Nenhum arquivo .gd encontrado nessa pasta.")
#             return

#         print(f"Encontrados {len(arquivos_gd)} arquivos .gd. Analisando...")

#         conteudos_arquivos = {}
#         todos_identificadores = set()
#         todos_textos = []

#         for caminho in arquivos_gd:
#             with open(caminho, 'r', encoding='utf-8') as f:
#                 codigo = f.read()
#                 conteudos_arquivos[caminho] = codigo
#                 nomes, textos = self._extrair_itens_do_codigo(codigo)
#                 todos_identificadores.update(nomes)
#                 todos_textos.extend(textos)

#         mapa_frases = {}
#         for nome in todos_identificadores:
#             frase = re.sub(r'([a-z])([A-Z])', r'\1 \2', nome).replace("_", " ").strip()
#             mapa_frases[nome] = frase
#             todos_textos.append(frase)

#         self._traduzir_em_lote(todos_textos)

#         print("\nDicionário Global de Tradução:")
#         for nome, frase in sorted(mapa_frases.items()):
#             traducao_bruta = self.cache_traducoes.get(frase, frase)
#             novo_nome = self._formatar_identificador(traducao_bruta)
#             if novo_nome in IGNORAR_PALAVRAS:
#                 novo_nome = f"{novo_nome}_custom"
#             self.mapa_global_identificadores[nome] = novo_nome
#             print(f"  {nome} -> {novo_nome}")

#         identificadores_ordenados = sorted(
#             self.mapa_global_identificadores.items(),
#             key=lambda item: len(item[0]),
#             reverse=True
#         )

#         pasta_saida = os.path.join(caminho_pasta, "traduzidos_en")
#         os.makedirs(pasta_saida, exist_ok=True)

#         print(f"\nSalvando arquivos traduzidos em '{pasta_saida}'...")
#         for caminho_orig, codigo_orig in conteudos_arquivos.items():
#             codigo_novo = self._aplicar_traducao_no_codigo(codigo_orig, identificadores_ordenados)

#             relativo = os.path.relpath(caminho_orig, caminho_pasta)
#             destino = os.path.join(pasta_saida, relativo)
#             os.makedirs(os.path.dirname(destino), exist_ok=True)

#             with open(destino, 'w', encoding='utf-8') as f:
#                 f.write(codigo_novo)
#             print(f"  [Salvo] {relativo}")

#         print("\nProcesso finalizado com sucesso!")

#     def preparar_traducao(self, caminho_pasta, incluir_subpastas=False):
#         if not os.path.isdir(caminho_pasta):
#             raise FileNotFoundError(f"A pasta '{caminho_pasta}' não existe.")

#         arquivos_gd = []
#         if incluir_subpastas:
#             for raiz, _, arquivos in os.walk(caminho_pasta):
#                 if "traduzidos_en" in raiz:
#                     continue
#                 for arq in arquivos:
#                     if arq.endswith(".gd"):
#                         arquivos_gd.append(os.path.join(raiz, arq))
#         else:
#             for arq in os.listdir(caminho_pasta):
#                 caminho_completo = os.path.join(caminho_pasta, arq)
#                 if os.path.isfile(caminho_completo) and arq.endswith(".gd"):
#                     arquivos_gd.append(caminho_completo)

#         if not arquivos_gd:
#             raise ValueError("Nenhum arquivo .gd encontrado nessa pasta.")

#         self.conteudos_arquivos = {}
#         todos_identificadores = set()
#         todos_textos = []

#         for caminho in arquivos_gd:
#             with open(caminho, 'r', encoding='utf-8') as f:
#                 codigo = f.read()
#                 self.conteudos_arquivos[caminho] = codigo
#                 nomes, textos = self._extrair_itens_do_codigo(codigo)
#                 todos_identificadores.update(nomes)
#                 todos_textos.extend(textos)

#         mapa_frases = {}
#         for nome in todos_identificadores:
#             frase = re.sub(r'([a-z])([A-Z])', r'\1 \2', nome).replace("_", " ").strip()
#             mapa_frases[nome] = frase
#             todos_textos.append(frase)

#         self._traduzir_em_lote(todos_textos)

#         self.mapa_global_identificadores = {}
#         for nome, frase in sorted(mapa_frases.items()):
#             traducao_bruta = self.cache_traducoes.get(frase, frase)
#             novo_nome = self._formatar_identificador(traducao_bruta)
#             if novo_nome in IGNORAR_PALAVRAS:
#                 novo_nome = f"{novo_nome}_custom"
#             self.mapa_global_identificadores[nome] = novo_nome

#         return self.mapa_global_identificadores

#     def salvar_arquivos_editados(self, caminho_pasta, mapa_final):
#         identificadores_ordenados = sorted(
#             mapa_final.items(),
#             key=lambda item: len(item[0]),
#             reverse=True
#         )

#         pasta_saida = os.path.join(caminho_pasta, f"traduzidos_{self.idioma_destino}")
#         os.makedirs(pasta_saida, exist_ok=True)

#         for caminho_orig, codigo_orig in self.conteudos_arquivos.items():
#             codigo_novo = self._aplicar_traducao_no_codigo(codigo_orig, identificadores_ordenados)
#             relativo = os.path.relpath(caminho_orig, caminho_pasta)
#             destino = os.path.join(pasta_saida, relativo)
#             os.makedirs(os.path.dirname(destino), exist_ok=True)

#             with open(destino, 'w', encoding='utf-8') as f:
#                 f.write(codigo_novo)

#         return pasta_saida


# tradutor = TradutorPastaGDScript(idioma_destino='en')
# pasta_dos_scripts = r"C:\Users\Dell\Documents\platformer-godot-2d\Scripts"
# tradutor.traduzir_pasta(pasta_dos_scripts, incluir_subpastas=False)



import os
import re
import sys
import json
import time
import unicodedata
import tkinter as tk
from tkinter import ttk
from deep_translator import GoogleTranslator, MyMemoryTranslator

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

    def _traduzir_em_lote(self, lista_textos):
        from concurrent.futures import ThreadPoolExecutor

        # Filtra apenas textos inéditos que ainda não estão no cache local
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

        if not unicos:
            print("Tudo já estava no cache! 0 segundos na rede.", flush=True)
            return

        print(f"Traduzindo {len(unicos)} itens inéditos em paralelo...", flush=True)

        # Divide em blocos de 40 linhas e dispara todos ao mesmo tempo
        tamanho_bloco = 40
        blocos = [unicos[i:i + tamanho_bloco] for i in range(0, len(unicos), tamanho_bloco)]

        def processar_bloco(bloco):
            texto_junto = "\n".join(bloco)
            try:
                tradutor = GoogleTranslator(source='pt', target=self.idioma_destino)
                resposta = tradutor.translate(texto_junto)
                linhas = resposta.split("\n")
                if len(linhas) == len(bloco):
                    return list(zip(bloco, [l.strip() if l.strip() else o for o, l in zip(bloco, linhas)]))
            except Exception:
                pass

            # Fallback rápido item por item se o bloco desalinhar
            resultados = []
            tradutor = GoogleTranslator(source='pt', target=self.idioma_destino)
            for item in bloco:
                try:
                    t = tradutor.translate(item)
                    resultados.append((item, t.strip() if t else item))
                except Exception:
                    resultados.append((item, item))
            return resultados

        with ThreadPoolExecutor(max_workers=6) as executor:
            for pares in executor.map(processar_bloco, blocos):
                for orig, trad in pares:
                    self.cache_traducoes[orig] = trad

        # Salva no disco para as próximas execuções serem instantâneas
        self._salvar_cache()
        print("Tradução concluída e salva no cache!", flush=True)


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

    def processar_projeto(self, dados_entrada):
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
            # Ignora nomes padrão de classes do Godot (ex: Sprite2D, Area2D, Node2D)
            if no.endswith(("2D", "3D")) and "_" not in no and no[0].isupper() and len(no.split()) == 1:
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


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(1)

    caminho_entrada = sys.argv[1]
    caminho_saida = sys.argv[2]
    pasta_do_addon = os.path.dirname(os.path.abspath(__file__))

    with open(caminho_entrada, 'r', encoding='utf-8') as f:
        dados = json.load(f)

    tradutor = TradutorProjetoGodot(idioma_destino='en', pasta_addon=pasta_do_addon)
    itens = tradutor.processar_projeto(dados)
    abrir_interface_revisao(tradutor, itens, caminho_saida)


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