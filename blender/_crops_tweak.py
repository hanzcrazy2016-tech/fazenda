import sys
path=r"D:\Opencode\Games\Fazenda\scripts\plot.gd"
text=open(path,encoding='utf-8').read()

start = text.index('func _crop_corn(parent: Node3D, s: float) -> void:')
end = text.index('func _crop_lettuce(parent: Node3D, s: float) -> void:')
old = text[start:end]

new = '''func _crop_corn(parent: Node3D, s: float) -> void:
	# Milho realistico: caule alto (~75% do personagem), 2 folhas longas apontando para cima junto ao caule, espiga amarela no topo.
	for i in range(2):
		for j in range(2):
			var p := Vector3((i - 0.5) * 0.56, 0.12, (j - 0.5) * 0.56)
			var h := 1.15 * s
			# caule
			_cyl(0.016 * s, 0.028 * s, h, p + Vector3(0, h * 0.5, 0), Color(0.38, 0.58, 0.20), parent, 6)
			# duas folhas longas, rente ao caule, inclinadas para cima
			var leaf_len := 0.62 * s
			_box(Vector3(0.045 * s, leaf_len, 0.012 * s), p + Vector3(0.055 * s, h * 0.46, 0.0), Color(0.30, 0.62, 0.24), parent, Vector3(0.0, 0.0, -0.30))
			_box(Vector3(0.045 * s, leaf_len, 0.012 * s), p + Vector3(-0.055 * s, h * 0.60, 0.0), Color(0.27, 0.58, 0.22), parent, Vector3(0.0, 0.0, 0.30))
			# nervura central clara das folhas
			_box(Vector3(0.010 * s, leaf_len * 0.85, 0.008 * s), p + Vector3(0.052 * s, h * 0.47, 0.008 * s), Color(0.42, 0.72, 0.34), parent, Vector3(0.0, 0.0, -0.30))
			_box(Vector3(0.010 * s, leaf_len * 0.85, 0.008 * s), p + Vector3(-0.052 * s, h * 0.61, 0.008 * s), Color(0.38, 0.68, 0.30), parent, Vector3(0.0, 0.0, 0.30))
			# espiga amarela no topo
			_sphere(0.052 * s, p + Vector3(0.035 * s, h * 0.80, 0.0), Color(0.96, 0.86, 0.24), parent, Vector3(0.72, 1.7, 0.72), 7, 6)
			# palha da espiga
			_box(Vector3(0.028 * s, 0.12 * s, 0.012 * s), p + Vector3(0.055 * s, h * 0.88, 0.0), Color(0.52, 0.70, 0.28), parent, Vector3(0.0, 0.0, -0.35))
			_box(Vector3(0.028 * s, 0.10 * s, 0.012 * s), p + Vector3(0.015 * s, h * 0.90, 0.0), Color(0.48, 0.66, 0.26), parent, Vector3(0.0, 0.0, 0.20))
			# cabelo do milho no topo
			if s > 0.8:
				_cyl(0.004 * s, 0.004 * s, 0.10 * s, p + Vector3(0.03 * s, h + 0.03 * s, 0.0), Color(0.72, 0.56, 0.30), parent, 4, Vector3(0.2, 0, 0.2))

func _crop_beans(parent: Node3D, s: float) -> void:
	# Feijao: haste, folhas e vagens com graos aparentes (o feijao fica dentro das vagens).
	for i in range(4):
		for j in range(2):
			var p := Vector3((i - 1.5) * 0.34, 0.12, (j - 0.5) * 0.52)
			var stem_h := 0.46 * s
			_cyl(0.008 * s, 0.012 * s, stem_h, p + Vector3(0, stem_h * 0.5, 0), Color(0.32, 0.52, 0.24), parent, 5)
			# folhas
			_sphere(0.045 * s, p + Vector3(0.03, stem_h * 0.55, 0.0), Color(0.28, 0.62, 0.30), parent, Vector3(1.3, 0.55, 0.9), 6, 4)
			_sphere(0.042 * s, p + Vector3(-0.03, stem_h * 0.75, 0.02), Color(0.34, 0.70, 0.34), parent, Vector3(1.2, 0.55, 0.9), 6, 4)
			_sphere(0.038 * s, p + Vector3(0.0, stem_h * 0.95, -0.01), Color(0.30, 0.66, 0.32), parent, Vector3(1.1, 0.55, 0.9), 6, 4)
			# vagens: cascas verdes com graos (bagens) visiveis
			var pod_col := Color(0.46, 0.72, 0.28)
			var bean_col := Color(0.58, 0.78, 0.34)
			var pods := [
				[Vector3(0.055, stem_h * 0.62, 0.03), 0.24],
				[Vector3(-0.055, stem_h * 0.45, -0.02), 0.21],
				[Vector3(0.03, stem_h * 0.32, -0.045), 0.19],
			]
			for pod in pods:
				var center: Vector3 = p + pod[0]
				var plen: float = pod[1] * s
				_sphere(0.022 * s, center, pod_col, parent, Vector3(0.55, 1.9, 0.55), 6, 5)
				for k in range(3):
					var gy := center.y + (k - 1) * plen * 0.28
					_sphere(0.012 * s, Vector3(center.x, gy, center.z), bean_col, parent, Vector3(0.9, 0.9, 0.9), 5, 4)

'''
text = text[:start] + new + text[end:]
open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
