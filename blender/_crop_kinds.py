import sys
path=r"D:\Opencode\Games\Fazenda\scripts\world.gd"
text=open(path,encoding='utf-8').read()
old='''	for row in range(3):
		for col in range(4):
			var pos := base + Vector3(col * 1.75, 0, row * 1.85)
			_spawn_plot(pos, (row + col) % 3)'''
new='''	var kinds := [0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3] # 0 milho, 1 feijão, 2 alface, 3 tomate
	for row in range(3):
		for col in range(4):
			var idx := row * 4 + col
			var pos := base + Vector3(col * 1.75, 0, row * 1.85)
			_spawn_plot(pos, kinds[idx])'''
if old not in text:
    print('missing'); sys.exit(1)
open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
print('ok')
