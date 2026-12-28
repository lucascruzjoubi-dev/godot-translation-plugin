@tool
extends EditorPlugin

const PASTA_ADDON := "res://addon/auto_translator/"
const CAMINHO_PYTHON := PASTA_ADDON + "tradutor.py"
const CAMINHO_ENTRADA_JSON := PASTA_ADDON + "entrada.json"
const CAMINHO_SAIDA_JSON := PASTA_ADDON + "mapa.json"



var dicionario_traducao: Dictionary = {}

func enter_tree() -> void:
	add_tool_menu_item("Traduzir Projeto (Python)", _executar_fluxo_completo)

func _exit_tree() -> void:
	remove_tool_menu_item("Traduzir Projeto (Python)")

# ==============================================================================
# FLUXO PRINCIPAL
# ==============================================================================

func _executar_fluxo_completo() -> void:
	print("=== [Auto Translator] Iniciando coleta de dados ===")
	
	# 1. Coleta todos os nós das cenas .tscn e nomes de arquivos do projeto	
	var dados_entrada := {
		"projeto_path": ProjectSettings.globalize_path("res://"),
		"nos": _coletar_todos_os_nos(),
		"arquivos": _coletar_nomes_arquivos("res://")
	}
 	
	# Salva o JSON de entrada para o Python ler
	var f_entrada := FileAccess.open(CAMINHO_ENTRADA_JSON, FileAccess.WRITE)
	if not f_entrada:
		push_error("Não foi possível criar " + CAMINHO_ENTRADA_JSON)
		return 
	f_entrada.store_string(JSON.stringify(dados_entrada, "\t"))
	f_entrada.close()
	
	# 2. Chama o script Python e aguarda você revisar/confirmar
	print("=== [Auto Translator] Abrindo interface Python... ===")
	var py_global := ProjectSettings.globalize_path(CAMINHO_PYTHON)
	var entrada_global := ProjectSettings.globalize_path(CAMINHO_ENTRADA_JSON)
	var saida_global := ProjectSettings.globalize_path(CAMINHO_SAIDA_JSON)  
	
	# Apaga mapa.json antigo se existir, para saber se você cancelou ou confirmou
	if FileAccess.file_exists(CAMINHO_SAIDA_JSON):
		DirAccess.remove_absolute(saida_global)
		
	var logs_python := []
	# Passa os caminhos de entrada e saída como argumentos (sys.argv[1] e sys.argv[2])
	var erro := OS.execute("python", [py_global, entrada_global, saida_global], logs_python, true)
	
	if erro != OK:
		push_error("Erro ao executar Python. Verifique se 'python' está no PATH do Windows. Logs: " + str(logs_python))
		return
	
	# 3. Verifica se o Python gerou o mapa.json (se não gerou, você fechou sem salvar)
	if not FileAccess.file_exists(CAMINHO_SAIDA_JSON):
		print("=== [Auto translator] Operação cancelada pelo usuário. ===")
	
	var json_texto := FileAccess.get_file_as_string(CAMINHO_SAIDA_JSON)
	var resultado = JSON.parse_string(json_texto)
	if typeof(resultado) != TYPE_DICTIONARY:
		push_error("O arquivo mapa.json gerado pelo python é invalido")
		return
		
	dicionario_traducao = resultado
	print("=== [Auto Translator] Aplicando " + str(dicionario_traducao.size()) + "traduções... ===")
	
	# 4. Aplica traduções nas cenas (.tscn), nos scripts (.gd) e nos arquivos
	_aplicar_nas_cenas()
	_aplicar_nos_scripts()
	_renomear_arquivos_recursivo("res://")
	
	# 5. Atualiza o editor do Godot
	EditorInterface.get_resource_filesystem().scan()
	print("=== [Auto Translator] Aplicando Concluído com sucesso! ===")
	
# ==============================================================================
# ETAPA 1: COLETA DE NÓS E ARQUIVOS
# ==============================================================================
func _coletar_todos_os_nos() -> Array[String]:
	var nomes: Array[String] = []
	var cenas := _listar_arquivos("res://", ".tscn")
	
	for caminho in cenas:
		var cena := load(caminho) as PackedScene
		if cena:
			var raiz := cena.instantiate() 
			_extrair_nos_recursivos(raiz, raiz, nomes)
			raiz.queue_free()
	return nomes
	
func _extrair_nos_recursivos(no: Node, raiz: Node, lista: Array[String]) -> void:
	if (no == raiz or no.owner == raiz) and not lista.has(no.name):
		lista.append(no.name)
	for filho in no.get_children():
		_extrair_nos_recursivos(filho, raiz, lista) 

func _coletar_nomes_arquivos(diretorio: String) -> Array[String]:
	var nomes: Array[String] = []
	var dir := DirAccess.open(diretorio)
	if not dir:
		return nomes
		
	dir.list_dir_begin()
	var item := dir.get_next()
	while item != "":
		if item.begins_with(".") or item == "addons":
			item = dir.get_next()
			continue 
		var caminho := diretorio.path_join(item)
		if dir.current_is_dir():
			nomes.append_array(_coletar_nomes_arquivos(caminho))
		elif not item.ends_with(".uid") and not item.ends_with(".import"):
			var base := item.get_basename()
			if not nomes.has(base):
				nomes.append(base)
		item = dir.get_next()
	return nomes

# ==============================================================================
# ETAPA 2: APLICAÇÃO NAS CENAS (.TSCN), SCRIPTS (.GD) E ARQUIVOS
# ==============================================================================

func _traduzir(texto: String) -> String:
	return dicionario_traducao.get(texto, texto)

func _aplicar_nas_cenas() -> void:
	var cenas := _listar_arquivos("res://", ".tscn")
	for caminho in cenas:
		var cena := load(caminho) as PackedScene
		if not cena:
			continue
		var raiz := cena.instantiate()
		_renomear_nos_recursivos(raiz, raiz)
		
		var nova_cena := PackedScene.new()
		if nova_cena.pack(raiz) == OK:
			ResourceSaver.save(nova_cena, caminho)
			raiz.queue_free()
			
func _renomear_nos_recursivos(no: Node, raiz: Node) -> void:
	if no == raiz or no.owner == raiz:
		no.name = _traduzir(no.name)
	for filho in no.get_children():
		_renomear_nos_recursivos(filho, raiz)
		
func _aplicar_nos_scripts() -> void:
	var scripts := _listar_arquivos("res://", ".gd")
	for caminho in scripts:
		var conteudo := FileAccess.get_file_as_string(caminho)
		var alterado := false
		
		for antigo in dicionario_traducao.keys():
			var novo: String = dicionario_traducao[antigo]
			if antigo == novo or antigo.is_empty():
				continue
			
			# Substitui referências de nós ($NoAntigo -> $NoNovo) e caminhos (/arquivo_antigo -> /arquivo_novo)
			if conteudo.contains("$" + antigo) or conteudo.contains("/" + antigo):
				conteudo = conteudo.replace("$" + antigo, "$" + novo)
				conteudo = conteudo.replace("/" + antigo, "/" + novo)
				alterado = true

		if alterado:
			var f := FileAccess.open(caminho, FileAccess.WRITE)
			f.store_string(conteudo)
			f.close()

func _renomear_arquivos_recursivo(diretorio: String) -> void:
	var dir := DirAccess.open(diretorio)
	if not dir:
		return
		
	dir.list_dir_begin()
	var item := dir.get_next()
	while item != "":
		if item.begins_with(".") or item == "addons":
			item = dir.get_next()
			continue
			
		var caminho_completo := diretorio.path_join(item)
		if dir.current_is_dir():
			_renomear_arquivos_recursivo(caminho_completo)
		else:
			var base := item.get_basename()
			var ext := item.get_extension()
			var novo_base := _traduzir(base)
			
			if novo_base != base:
				var novo_caminho := diretorio.path_join(novo_base + "." + ext)
				DirAccess.rename_absolute(
					ProjectSettings.globalize_path(caminho_completo),
					ProjectSettings.globalize_path(novo_caminho)
				)
		item = dir.get_next()

func _listar_arquivos(diretorio: String, extensao: String) -> Array[String]:
	var lista: Array[String] = []
	var dir := DirAccess.open(diretorio)
	if not dir:
		return lista
	dir.list_dir_begin()
	var item := dir.get_next()
	while item != "":
		if item.begins_with(".") or item == "addons":
			item = dir.get_next()
			continue
		var caminho := diretorio.path_join(item)
		if dir.current_is_dir():
			lista.append_array(_listar_arquivos(caminho, extensao))
		elif item.ends_with(extensao):
			lista.append(caminho)
		item = dir.get_next()
	return lista
