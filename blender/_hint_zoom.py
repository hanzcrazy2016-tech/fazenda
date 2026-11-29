import sys
p=r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text=open(p,encoding='utf-8').read()
old='text = "WASD: andar | Shift: correr | Espaço: pular | E: interagir | R: câmera | Esc: mouse\nFazenda low-poly - colha 3 cultivos"'
new='text = "WASD: andar | Shift: correr | Espaço: pular | E: interagir | Rodinha: zoom | Esc: mouse\nFazenda low-poly - colha 3 cultivos"'
if old not in text:
    print('missing')
else:
    open(p,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
    print('ok')
