import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()

old_vars='''var walk_t: float = 0.0
var idle_t: float = 0.0
var stamina: float = 100.0
var coyote_timer: float = 0.0
var jump_buffer_timer: float = 0.0
var was_on_floor: bool = false
var _model: Node3D
var _anim: AnimationPlayer'''
new_vars='''var walk_t: float = 0.0
var idle_t: float = 0.0
var stamina: float = 100.0
var coyote_timer: float = 0.0
var jump_buffer_timer: float = 0.0
var was_on_floor: bool = false
var current_prompt: String = ""
var _model: Node3D
var _anim: AnimationPlayer'''
if old_vars not in text:
    print('vars missing'); sys.exit(1)
text=text.replace(old_vars,new_vars)

old_get='''func get_stamina() -> float:
	return stamina

func get_max_stamina() -> float:
	return max_stamina'''
new_get='''func get_stamina() -> float:
	return stamina

func get_max_stamina() -> float:
	return max_stamina

func get_interaction_prompt() -> String:
	return current_prompt'''
if old_get not in text:
    print('get missing'); sys.exit(1)
text=text.replace(old_get,new_get)

old_phys_end='''	was_on_floor = on_floor
	move_and_slide()'''
new_phys_end='''	_update_interaction()
	was_on_floor = on_floor
	move_and_slide()

func _update_interaction() -> void:
	current_prompt = ""
	var world := get_parent().get_node_or_null("World")
	if world == null or not world.has_method("get_nearest_interactable_plot"):
		return
	var plot = world.get_nearest_interactable_plot(global_position, 2.2)
	if plot and is_instance_valid(plot) and plot.has_method("get_prompt"):
		current_prompt = plot.get_prompt()
		if Input.is_action_just_pressed("interact") and plot.has_method("can_interact") and plot.can_interact():
			plot.interact(self)
			current_prompt = plot.get_prompt()'''
if old_phys_end not in text:
    print('phys end missing'); sys.exit(1)
text=text.replace(old_phys_end,new_phys_end)

open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
