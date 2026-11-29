t = open(r"D:\Opencode\Games\Fazenda\scripts\world.gd", encoding='utf-8').read()
for name in ["Casa", "Celeiro", "Moinho", "Cerca", "\u00c1rvore", "Po\u00e7o"]:
    print(name, 'sb.set_meta("display_name", "' + name + '")' in t)
