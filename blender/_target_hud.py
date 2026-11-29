import sys
# ---------- Main.tscn ----------
p = r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
t = open(p, encoding='utf-8').read()
addition = '''
[node name="Crosshair" type="Label" parent="CanvasLayer" unique_id=300000005]
anchors_preset = 8
anchor_left = 0.5
anchor_top = 0.5
anchor_right = 0.5
anchor_bottom = 0.5
offset_left = -14.0
offset_top = -14.0
offset_right = 14.0
offset_bottom = 14.0
grow_horizontal = 2
grow_vertical = 2
theme_override_colors/font_color = Color(1, 1, 1, 0.95)
theme_override_colors/font_outline_color = Color(0, 0, 0, 0.85)
theme_override_constants/outline_size = 3
theme_override_font_sizes/font_size = 22
horizontal_alignment = 1
vertical_alignment = 1
text = "•"

[node name="TargetLabel" type="Label" parent="CanvasLayer" unique_id=300000006]
visible = false
anchors_preset = 8
anchor_left = 0.5
anchor_top = 0.5
anchor_right = 0.5
anchor_bottom = 0.5
offset_left = -230.0
offset_top = 20.0
offset_right = 230.0
offset_bottom = 115.0
grow_horizontal = 2
grow_vertical = 0
theme_override_colors/font_color = Color(1, 1, 1, 1)
theme_override_colors/font_outline_color = Color(0, 0, 0, 0.9)
theme_override_constants/outline_size = 4
theme_override_font_sizes/font_size = 16
horizontal_alignment = 1
vertical_alignment = 0
text = ""
'''
assert 'name="Crosshair"' not in t
if not t.endswith('\n'):
    t += '\n'
t += addition
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('scene ok')

# ---------- hud.gd ----------
p = r"D:\Opencode\Games\Fazenda\scripts\hud.gd"
t = open(p, encoding='utf-8').read()
old = '''@onready var prompt_label: Label = $PromptLabel'''
new = '''@onready var prompt_label: Label = $PromptLabel
@onready var target_label: Label = $TargetLabel'''
assert old in t, 'hud onready'
t = t.replace(old, new)

old = '''	prompt_label.visible = prompt != ""
	prompt_label.text = prompt

func _resolve_nodes'''
new = '''	prompt_label.visible = prompt != ""
	prompt_label.text = prompt

	var info := {}
	if _player.has_method("get_target_info"):
		info = _player.get_target_info()
	if info.is_empty():
		target_label.visible = false
	else:
		var lines: Array[String] = []
		if info.has("name"):
			lines.append(str(info["name"]))
		if info.has("status"):
			lines.append(str(info["status"]))
		if info.has("action"):
			lines.append(str(info["action"]))
		target_label.text = "\\n".join(lines)
		target_label.visible = true

func _resolve_nodes'''
assert old in t, 'hud process'
t = t.replace(old, new)
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('hud ok')
