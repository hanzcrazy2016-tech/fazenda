p = r"D:\Opencode\Games\Fazenda\scripts\player.gd"
t = open(p, encoding='utf-8').read()
old = '\t\tvar st := owner.get("state")'
new = '\t\tvar st: int = owner.get("state")'
assert old in t
open(p, 'w', encoding='utf-8', newline='\n').write(t.replace(old, new))
print('ok')
