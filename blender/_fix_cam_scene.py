import sys, re
path=r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text=open(path,encoding='utf-8').read()
old='''[node name="CameraPivot" type="Node3D" parent="Player" unique_id=2026714208]
transform = Transform3D(1, 0, 0, 0, 0.99074787, 0.13571557, 0, -0.13571557, 0.99074787, -0.1, 1.53, 0.23)

[node name="SpringArm3D" type="SpringArm3D" parent="Player/CameraPivot" unique_id=1220791089]
transform = Transform3D(1, 0, 0, 0, 0.939693, 0.34202, 0, -0.34202, 0.939693, 0, 0, 0)
spring_length = 3.8'''
new='''[node name="CameraPivot" type="Node3D" parent="Player" unique_id=2026714208]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1.5, 0)

[node name="SpringArm3D" type="SpringArm3D" parent="Player/CameraPivot" unique_id=1220791089]
spring_length = 3.8'''
if old in text:
    open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
    print('ok')
else:
    print('not found')
