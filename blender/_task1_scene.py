import sys
p=r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text=open(p,encoding='utf-8').read()
# replace hint
text=text.replace(
'text = "WASD: andar | Shift: correr | EspaÃ§o: pular | Mouse: cÃ¢mera | Esc: soltar mouse\nFazenda low-poly - qualidade melhorada"',
'text = "WASD: andar | Shift: correr | Espaço: pular | E: interagir | R: câmera | Esc: mouse\nFazenda low-poly - colha 3 cultivos"',
1
)
old_end='''text = "WASD: andar | Shift: correr | Espaço: pular | E: interagir | R: câmera | Esc: mouse
Fazenda low-poly - colha 3 cultivos"
'''
new_end='''text = "WASD: andar | Shift: correr | Espaço: pular | E: interagir | R: câmera | Esc: mouse
Fazenda low-poly - colha 3 cultivos"

[node name="HUD" type="Control" parent="CanvasLayer" unique_id=300000001]
layout_mode = 3
anchors_preset = 0
offset_left = 16.0
offset_top = 56.0
offset_right = 320.0
offset_bottom = 130.0

[node name="ObjectiveLabel" type="Label" parent="CanvasLayer/HUD" unique_id=300000002]
layout_mode = 0
offset_right = 300.0
offset_bottom = 26.0
theme_override_colors/font_outline_color = Color(0, 0, 0, 0.75)
theme_override_constants/outline_size = 4
text = "Colheitas: 0/3"

[node name="StaminaBar" type="ProgressBar" parent="CanvasLayer/HUD" unique_id=300000003]
layout_mode = 0
offset_top = 30.0
offset_right = 220.0
offset_bottom = 52.0
min_value = 0.0
max_value = 100.0
value = 100.0
show_percentage = false

[node name="PromptLabel" type="Label" parent="CanvasLayer" unique_id=300000004]
visible = false
anchors_preset = 7
anchor_left = 0.5
anchor_top = 1.0
anchor_right = 0.5
anchor_bottom = 1.0
offset_left = -160.0
offset_top = -80.0
offset_right = 160.0
offset_bottom = -50.0
grow_horizontal = 2
grow_vertical = 0
theme_override_colors/font_outline_color = Color(0, 0, 0, 0.8)
theme_override_constants/outline_size = 4
horizontal_alignment = 1
text = ""
'''
if old_end not in text:
    print('not found')
    sys.exit(1)
open(p,'w',encoding='utf-8',newline='\n').write(text.replace(old_end,new_end))
print('ok')
