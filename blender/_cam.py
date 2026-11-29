import sys
# player.gd
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()
old='		cam_pitch = clamp(cam_pitch, -1.05, -0.12)'
new='		cam_pitch = clamp(cam_pitch, -1.55, 1.2)'
if old in text:
    open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
    print('player ok')
else:
    print('player not found')
# Main.tscn
path=r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text=open(path,encoding='utf-8').read()
old2='spring_length = 6.2'
new2='spring_length = 3.8'
if old2 in text:
    open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old2,new2))
    print('scene ok')
else:
    print('scene not found')
