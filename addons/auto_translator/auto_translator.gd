@tool
extends EditorPlugin

const PASTA_ADDON := "res://addons/auto_translator/"
const CAMINHO_PYTHON := PASTA_ADDON + "tradutor.py"
const CAMINHO_ENTRADA_JSON := PASTA_ADDON + "entrada.json"
const CAMINHO_SAIDA_JSON := PASTA_ADDON + "mapa.json"

# Coloque aqui o caminho exato do seu python.exe oficial (ou "python" se já arrumou o PATH)
const CAMINHO_PYTHON_EXE := "C:/Users/Dell/AppData/Local/Programs/Python/Python313/python.exe"

var dicionario_traducao: Dictionary = {}
var botao_traduzir: Button
var timer_verificacao: Timer
var pid_python: int = -1

func _enter_tree() -> void:
	# Evita duplicar botão se já existir algum
	if is_instance_valid(botao_traduzir):
		remove_control_from_container(CONTAINER_TOOLBAR, botao_traduzir)
		botao_traduzir.queue_free()

	botao_traduzir = Button.new()
	botao_traduzir.text = "Traduzir Projeto"
	botao_traduzir.pressed.connect(_executar_fluxo_completo)
	add_control_to_container(CONTAINER_TOOLBAR, botao_traduzir)

	# Timer para vigiar o Python sem congelar o editor do Godot
	timer_verificacao = Timer.new()
	timer_verificacao.wait_time = 1.0
	timer_verificacao.timeout.connect(_verificar_conclusao_python)
	add_child(timer_verificacao)

func _exit_tree() -> void:
	if is_instance_valid(timer_verificacao):
		timer_verificacao.queue_free()
	if is_instance_valid(botao_traduzir):
		remove_control_from_container(CONTAINER_TOOLBAR, botao_traduzir)
		botao_traduzir.queue_free()

# ==============================================================================
# FLUXO PRINCIPAL (SEM CONGELAR O EDITOR)
# ==============================================================================
func _executar_fluxo_completo() -> void:
	if pid_python != -1 and OS.is_process_running(pid_python):
		print("=== [Auto Translator] O tradutor já está rodando! Aguarde a janela abrir. ===")
		return

	print("=== [Auto Translator] Coletando nós e arquivos... ===")
	botao_traduzir.text = "Traduzindo... (Aguarde)"
	botao_traduzir.disabled = true

	var dados_entrada := {
		"projeto_path": ProjectSettings.globalize_path("res://"),
		"nos": _coletar_todos_os_nos(),
		"arquivos": _coletar_nomes_arquivos("res://")
	}

	var f_entrada := FileAccess.open(CAMINHO_ENTRADA_JSON, FileAccess.WRITE)
	if not f_entrada:
		push_error("Não foi possível criar " + CAMINHO_ENTRADA_JSON)
		_resetar_botao()
		return
	f_entrada.store_string(JSON.stringify(dados_entrada, "\t"))
	f_entrada.close()

	var py_global := ProjectSettings.globalize_path(CAMINHO_PYTHON)
	var entrada_global := ProjectSettings.globalize_path(CAMINHO_ENTRADA_JSON)
	var saida_global := ProjectSettings.globalize_path(CAMINHO_SAIDA_JSON)

	if FileAccess.file_exists(CAMINHO_SAIDA_JSON):
		DirAccess.remove_absolute(saida_global)

	# Inicia o Python em segundo plano sem travar o Godot
	pid_python = OS.create_process(CAMINHO_PYTHON_EXE, [py_global, entrada_global, saida_global])
	if pid_python == -1:
		push_error("Falha ao iniciar o Python em: " + CAMINHO_PYTHON_EXE)
		_resetar_botao()
		return

	print("=== [Auto Translator] Python iniciado (PID: " + str(pid_python) + "). Aguardando revisão... ===")
	timer_verificacao.start()

func _verificar_conclusao_python() -> void:
	# Enquanto o Python estiver aberto/traduzindo, não faz nada
	if OS.is_process_running(pid_python):
		return

	# O Python fechou! Para o timer e verifica se o mapa.json foi salvo
	timer_verificacao.stop()
	pid_python = -1
	_resetar_botao()

	if not FileAccess.file_exists(CAMINHO_SAIDA_JSON):
		print("=== [Auto Translator] Operação cancelada pelo usuário. ===")
		return

	var json_texto := FileAccess.get_file_as_string(CAMINHO_SAIDA_JSON)
	var resultado = JSON.parse_string(json_texto)
	if typeof(resultado) != TYPE_DICTIONARY:
		push_error("O arquivo mapa.json gerado pelo Python é inválido.")
		return

	dicionario_traducao = resultado
	print("=== [Auto Translator] Aplicando " + str(dicionario_traducao.size()) + " traduções... ===")

	_aplicar_nas_cenas()
	_aplicar_nos_scripts()
	_renomear_arquivos_recursivo("res://")

	EditorInterface.get_resource_filesystem().scan()
	print("=== [Auto Translator] Concluído com sucesso! ===")

func _resetar_botao() -> void:
	if is_instance_valid(botao_traduzir):
		botao_traduzir.text = "Traduzir Projeto"
		botao_traduzir.disabled = false

# ==============================================================================
# COLETA DE NÓS E ARQUIVOS
# ==============================================================================
func _coletar_todos_os_nos() -> Array[String]:
	var nomes: Array[String] = []
	var cenas := _listar_arquivos("res://", ".tscn")
	for caminho in cenas:
		var cena := load(caminho) as PackedScene
		if cena:
			var raiz := cena.instantiate()
			_extrair_nos_recursivo(raiz, raiz, nomes)
			raiz.queue_free()
	return nomes

func _extrair_nos_recursivo(no: Node, raiz: Node, lista: Array[String]) -> void:
	if (no == raiz or no.owner == raiz) and not lista.has(no.name):
		lista.append(no.name)
	for filho in no.get_children():
		_extrair_nos_recursivo(filho, raiz, lista)

func _coletar_nomes_arquivos(diretorio: String) -> Array[String]:
	var nomes: Array[String] = []
	var extensoes_ignoradas := ["uid", "import", "png", "jpg", "jpeg", "webp", "svg", "bmp", "tga", "ase", "aseprite"]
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
		elif not extensoes_ignoradas.has(item.get_extension().to_lower()):
			var base := item.get_basename()
			if not nomes.has(base):
				nomes.append(base)
		item = dir.get_next()
	return nomes


# ==============================================================================
# APLICAÇÃO NAS CENAS (.TSCN), SCRIPTS (.GD) E ARQUIVOS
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
		_renomear_nos_recursivo(raiz, raiz)
		var nova_cena := PackedScene.new()
		if nova_cena.pack(raiz) == OK:
			ResourceSaver.save(nova_cena, caminho)
		raiz.queue_free()

func _renomear_nos_recursivo(no: Node, raiz: Node) -> void:
	if no == raiz or no.owner == raiz:
		no.name = _traduzir(no.name)
	for filho in no.get_children():
		_renomear_nos_recursivo(filho, raiz)

func _aplicar_nos_scripts() -> void:
	var scripts := _listar_arquivos("res://", ".gd")
	for caminho in scripts:
		var conteudo := FileAccess.get_file_as_string(caminho)
		var alterado := false
		for antigo in dicionario_traducao.keys():
			var novo: String = dicionario_traducao[antigo]
			if antigo == novo or antigo.is_empty():
				continue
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
