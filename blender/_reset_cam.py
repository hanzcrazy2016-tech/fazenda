import sys, re

# Fix Main.tscn - clean camera transforms
path = r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text = open(path, encoding='utf-8').read()
old = '''[node name="CameraPivot" type="Node3D" parent="Player" unique_id=2026714208]
transform = Transform3D(1, 0, 0, 0, 0.94942546, 0.31399244, 0, -0.31399244, 0.94942546, 0, 1.815, 3)

[node name="SpringArm3D" type="SpringArm3D" parent="Player/CameraPivot" unique_id=1220791089]
collision_mask = 0
spring_length = 3.8

[node name="Camera3D" type="Camera3D" parent="Player/CameraPivot/SpringArm3D" unique_id=182102196]
current = true
fov = 55.0'''
new = '''[node name="CameraPivot" type="Node3D" parent="Player" unique_id=2026714208]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1.5, 0)

[node name="SpringArm3D" type="SpringArm3D" parent="Player/CameraPivot" unique_id=1220791089]
collision_mask = 0
spring_length = 3.8

[node name="Camera3D" type="Camera3D" parent="Player/CameraPivot/SpringArm3D" unique_id=182102196]
current = true
fov = 55.0'''
if old in text:
    open(path, 'w', encoding='utf-8', newline='\n').write(text.replace(old, new))
    print('ok')
else:
    print('not found')
