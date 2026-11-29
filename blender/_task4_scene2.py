import sys
p=r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text=open(p,encoding='utf-8').read()
text=text.replace('[node name="CanvasLayer" type="CanvasLayer" parent="." unique_id=1353281016]',
                  '[node name="CanvasLayer" type="CanvasLayer" parent="." unique_id=1353281016]\nscript = ExtResource("3_hud")',1)
open(p,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
