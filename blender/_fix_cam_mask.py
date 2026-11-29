import sys
# Fix camera distance bug: SpringArm3D collides with world by default (mask=1)
# Set collision_mask = 0 in scene
path = r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text = open(path, encoding='utf-8').read()
old = '''[node name="SpringArm3D" type="SpringArm3D" parent="Player/CameraPivot" unique_id=1220791089]
spring_length = 3.8'''
new = '''[node name="SpringArm3D" type="SpringArm3D" parent="Player/CameraPivot" unique_id=1220791089]
collision_mask = 0
spring_length = 3.8'''
if old in text:
    open(path, 'w', encoding='utf-8', newline='\n').write(text.replace(old, new))
    print('scene ok')
else:
    print('scene not found')

# Also enforce in code
path = r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text = open(path, encoding='utf-8').read()
old2 = '''\tif spring_arm:
\t\tspring_arm.spring_length = 3.8'''
new2 = '''\tif spring_arm:
\t\tspring_arm.spring_length = 3.8
\t\tspring_arm.collision_mask = 0'''
if old2 in text:
    open(path, 'w', encoding='utf-8', newline='\n').write(text.replace(old2, new2))
    print('player ok')
else:
    print('player not found')
