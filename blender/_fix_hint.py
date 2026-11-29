import sys, io
p=r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text=open(p,encoding='utf-8').read()
bad='text = "WASD: andar | Shift: correr | Espa�o: pular | E: interagir | R: c�mera | Esc: mouse\nFazenda low-poly - colha 3 cultivos"'
good='text = "WASD: andar | Shift: correr | Espaço: pular | E: interagir | R: câmera | Esc: mouse\nFazenda low-poly - colha 3 cultivos"'
if bad in text:
    text=text.replace(bad,good)
    open(p,'w',encoding='utf-8',newline='\n').write(text)
    print('fixed')
elif good in text:
    print('already ok')
else:
    print('not found')
