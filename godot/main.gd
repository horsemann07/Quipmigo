extends Node3D
# Native importer/animation inspection only; not the desktop overlay.
var model: Node3D
var player: AnimationPlayer
var clips: OptionButton
var status: Label
var spin := false
func _ready() -> void:
	var scene := load("res://assets/spider_man_advanced.glb") as PackedScene
	if scene == null:
		push_error("GLB import missing; open project in editor and wait for import.")
		return
	model = scene.instantiate() as Node3D
	add_child(model)
	player = find_player(model)
	var camera := Camera3D.new()
	add_child(camera)
	camera.position = Vector3(0,1.15,4.6)
	camera.look_at(Vector3(0,1.1,0))
	camera.current = true
	var key := DirectionalLight3D.new()
	add_child(key)
	key.rotation_degrees = Vector3(-35,-25,0)
	key.light_energy = 2.0
	var fill := DirectionalLight3D.new()
	add_child(fill)
	fill.rotation_degrees = Vector3(-20,155,0)
	fill.light_energy = 0.8
	var layer := CanvasLayer.new()
	add_child(layer)
	var panel := VBoxContainer.new()
	layer.add_child(panel)
	panel.position = Vector2(18,18)
	status = Label.new()
	panel.add_child(status)
	status.text = "Quipmigo | Experimental connected skin (not final artwork)"
	clips = OptionButton.new()
	panel.add_child(clips)
	var play := Button.new()
	play.text = "Play selected clip"
	panel.add_child(play)
	play.pressed.connect(play_clip)
	var rotate := CheckButton.new()
	rotate.text = "Rotate model"
	panel.add_child(rotate)
	rotate.toggled.connect(func(v: bool): spin = v)
	if player == null:
		status.text += "\nNo AnimationPlayer found: inspect import settings."
		return
	for clip in player.get_animation_list():
		clips.add_item(clip)
	status.text += "\nImported clips: %d" % clips.item_count
	if clips.item_count > 0:
		clips.select(0)
		play_clip()
func find_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node as AnimationPlayer
	for child in node.get_children():
		var found := find_player(child)
		if found != null:
			return found
	return null
func play_clip() -> void:
	if player != null and clips.selected >= 0:
		player.play(StringName(clips.get_item_text(clips.selected)),0.18)
func _process(delta: float) -> void:
	if spin and model != null:
		model.rotate_y(delta * 0.6)
