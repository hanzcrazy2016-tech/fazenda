import sys
path=r"D:\Opencode\Games\Fazenda\scripts\plot.gd"
text=open(path,encoding='utf-8').read()

old='''func get_crop_name() -> String:
	match kind:
		0:
			return "Milho"
		1:
			return "Feijão"
		2:
			return "Alface"
		3:
			return "Tomate"
	return "Cultivo"

func _build_crop(parent: Node3D) -> void:
	if state == PlotState.EMPTY:
		return
	var scale_factor := 0.55 if state == PlotState.GROWING else 1.0
	match kind:
		0:
			_crop_corn(parent, scale_factor)
		1:
			_crop_beans(parent, scale_factor)
		2:
			_crop_lettuce(parent, scale_factor)
		3:
			_crop_tomato(parent, scale_factor)
		_:
			_crop_lettuce(parent, scale_factor)

func _crop_corn(parent: Node3D, s: float) -> void:
	for i in range(2):
		for j in range(2):
			var p := Vector3((i - 0.5) * 0.58, 0.1, (j - 0.5) * 0.58)
			_cyl(0.02 * s, 0.035 * s, 0.72 * s, p + Vector3(0, 0.36 * s, 0), Color(0.45, 0.68, 0.24), parent, 6)
			_box(Vector3(0.09, 0.28, 0.02) * s, p + Vector3(0.06, 0.28, 0) * s, Color(0.38, 0.62, 0.28), parent, Vector3(0, 0, 0.45))
			_box(Vector3(0.09, 0.28, 0.02) * s, p + Vector3(-0.06, 0.40, 0) * s, Color(0.38, 0.62, 0.28), parent, Vector3(0, 0, -0.45))
			_box(Vector3(0.08, 0.24, 0.02) * s, p + Vector3(0.05, 0.50, 0.02) * s, Color(0.42, 0.66, 0.30), parent, Vector3(0.2, 0, 0.35))
			_sphere(0.055 * s, p + Vector3(0.03, 0.52 * s, 0.0), Color(0.93, 0.84, 0.30), parent, Vector3(0.75, 1.5, 0.75), 6, 5)
			if s > 0.8:
				_sphere(0.03 * s, p + Vector3(0, 0.74 * s, 0), Color(0.78, 0.60, 0.28), parent, Vector3(0.8, 1.4, 0.8), 5, 4)

func _crop_beans(parent: Node3D, s: float) -> void:
	for i in range(4):
		for j in range(2):
			var p := Vector3((i - 1.5) * 0.34, 0.1, (j - 0.5) * 0.52)
			_cyl(0.012 * s, 0.02 * s, 0.34 * s, p + Vector3(0, 0.17 * s, 0), Color(0.34, 0.58, 0.28), parent, 5)
			_sphere(0.055 * s, p + Vector3(0.03, 0.22 * s, 0), Color(0.30, 0.68, 0.34), parent, Vector3(1.1, 0.7, 1.0), 6, 4)
			_sphere(0.05 * s, p + Vector3(-0.03, 0.30 * s, 0.02), Color(0.36, 0.74, 0.38), parent, Vector3(1.0, 0.7, 1.0), 6, 4)
			if s > 0.8:
				_sphere(0.028 * s, p + Vector3(0.05, 0.27 * s, -0.02), Color(0.46, 0.72, 0.30), parent, Vector3(0.7, 1.4, 0.7), 5, 4)
				_sphere(0.028 * s, p + Vector3(-0.05, 0.18 * s, 0.03), Color(0.46, 0.72, 0.30), parent, Vector3(0.7, 1.4, 0.7), 5, 4)

func _crop_lettuce(parent: Node3D, s: float) -> void:
	for i in range(3):
		for j in range(2):
			var p := Vector3((i - 1) * 0.42, 0.16, (j - 0.5) * 0.52)
			_sphere(0.12 * s, p + Vector3(0, 0.07 * s, 0), Color(0.34, 0.70, 0.34), parent, Vector3(1.2, 0.65, 1.2), 7, 5)
			_sphere(0.095 * s, p + Vector3(0.04, 0.10 * s, 0.03), Color(0.46, 0.82, 0.42), parent, Vector3(1.1, 0.7, 1.1), 6, 4)
			_sphere(0.085 * s, p + Vector3(-0.04, 0.11 * s, -0.03), Color(0.54, 0.88, 0.48), parent, Vector3(1.0, 0.7, 1.0), 6, 4)
			_sphere(0.06 * s, p + Vector3(0, 0.13 * s, 0), Color(0.70, 0.92, 0.58), parent, Vector3(0.9, 0.65, 0.9), 5, 4)

func _crop_tomato(parent: Node3D, s: float) -> void:
	for i in range(3):
		for j in range(2):
			var p := Vector3((i - 1) * 0.42, 0.12, (j - 0.5) * 0.52)
			_cyl(0.015 * s, 0.025 * s, 0.34 * s, p + Vector3(0, 0.17 * s, 0), Color(0.30, 0.52, 0.24), parent, 5)
			_sphere(0.07 * s, p + Vector3(0.04, 0.28 * s, 0.0), Color(0.34, 0.70, 0.32), parent, Vector3(1.2, 0.7, 1.0), 6, 4)
			_sphere(0.07 * s, p + Vector3(-0.04, 0.22 * s, 0.02), Color(0.30, 0.64, 0.30), parent, Vector3(1.2, 0.7, 1.0), 6, 4)
			if s > 0.8:
				var fruit_col := Color(0.92, 0.28, 0.22)
				_sphere(0.045 * s, p + Vector3(0.05, 0.20 * s, 0.04), fruit_col, parent, Vector3.ONE, 6, 4)
				_sphere(0.045 * s, p + Vector3(-0.03, 0.30 * s, -0.03), fruit_col, parent, Vector3.ONE, 6, 4)
				_sphere(0.038 * s, p + Vector3(0.0, 0.25 * s, -0.05), Color(0.95, 0.35, 0.25), parent, Vector3.ONE, 6, 4)'''

new='''func get_crop_name() -> String:
	match kind:
		0:
			return "Milho"
		1:
			return "Feijão"
		2:
			return "Alface"
		3:
			return "Tomate"
	return "Cultivo"

func _build_crop(parent: Node3D) -> void:
	if state == PlotState.EMPTY:
		return
	var scale_factor := 0.55 if state == PlotState.GROWING else 1.0
	match kind:
		0:
			_crop_corn(parent, scale_factor)
		1:
			_crop_beans(parent, scale_factor)
		2:
			_crop_lettuce(parent, scale_factor)
		3:
			_crop_tomato(parent, scale_factor)
		_:
			_crop_lettuce(parent, scale_factor)

func _crop_corn(parent: Node3D, s: float) -> void:
	# Milho: ~75% da altura do personagem (1.7m * 0.75 ~= 1.28m), caule alto, 2 folhas longas, espiga amarela no topo.
	for i in range(2):
		for j in range(2):
			var p := Vector3((i - 0.5) * 0.56, 0.12, (j - 0.5) * 0.56)
			var h := 1.15 * s
			# caule
			_cyl(0.016 * s, 0.028 * s, h, p + Vector3(0, h * 0.5, 0), Color(0.38, 0.58, 0.20), parent, 6)
			# duas folhas longas
			_box(Vector3(0.055 * s, 0.62 * s, 0.014 * s), p + Vector3(0.11 * s, h * 0.42, 0.0), Color(0.30, 0.62, 0.24), parent, Vector3(0.12, 0.0, 0.62))
			_box(Vector3(0.055 * s, 0.62 * s, 0.014 * s), p + Vector3(-0.11 * s, h * 0.58, 0.0), Color(0.27, 0.58, 0.22), parent, Vector3(-0.10, 0.0, -0.62))
			# espiga amarela no topo
			_sphere(0.052 * s, p + Vector3(0.035 * s, h * 0.80, 0.0), Color(0.96, 0.86, 0.24), parent, Vector3(0.72, 1.7, 0.72), 7, 6)
			# palha da espiga
			_box(Vector3(0.028 * s, 0.12 * s, 0.012 * s), p + Vector3(0.055 * s, h * 0.88, 0.0), Color(0.52, 0.70, 0.28), parent, Vector3(0.0, 0.0, 0.35))
			_box(Vector3(0.028 * s, 0.10 * s, 0.012 * s), p + Vector3(0.015 * s, h * 0.90, 0.0), Color(0.48, 0.66, 0.26), parent, Vector3(0.0, 0.0, -0.20))
			# cabelo do milho no topo
			if s > 0.8:
				_cyl(0.004 * s, 0.004 * s, 0.10 * s, p + Vector3(0.03 * s, h + 0.03 * s, 0.0), Color(0.72, 0.56, 0.30), parent, 4, Vector3(0.2, 0, 0.2))

func _crop_beans(parent: Node3D, s: float) -> void:
	# Feijão: haste fina, folhas e vagens verdes pendentes.
	for i in range(4):
		for j in range(2):
			var p := Vector3((i - 1.5) * 0.34, 0.12, (j - 0.5) * 0.52)
			var stem_h := 0.42 * s
			_cyl(0.008 * s, 0.012 * s, stem_h, p + Vector3(0, stem_h * 0.5, 0), Color(0.32, 0.52, 0.24), parent, 5)
			# folhas
			_sphere(0.045 * s, p + Vector3(0.03, stem_h * 0.55, 0.0), Color(0.28, 0.62, 0.30), parent, Vector3(1.3, 0.55, 0.9), 6, 4)
			_sphere(0.042 * s, p + Vector3(-0.03, stem_h * 0.75, 0.02), Color(0.34, 0.70, 0.34), parent, Vector3(1.2, 0.55, 0.9), 6, 4)
			_sphere(0.038 * s, p + Vector3(0.0, stem_h * 0.95, -0.01), Color(0.30, 0.66, 0.32), parent, Vector3(1.1, 0.55, 0.9), 6, 4)
			# vagens
			if s > 0.8:
				_sphere(0.018 * s, p + Vector3(0.045, stem_h * 0.62, 0.03), Color(0.48, 0.74, 0.30), parent, Vector3(0.55, 1.8, 0.55), 5, 4)
				_sphere(0.018 * s, p + Vector3(-0.045, stem_h * 0.45, -0.02), Color(0.44, 0.70, 0.28), parent, Vector3(0.55, 1.8, 0.55), 5, 4)
				_sphere(0.016 * s, p + Vector3(0.02, stem_h * 0.35, -0.04), Color(0.46, 0.72, 0.30), parent, Vector3(0.55, 1.7, 0.55), 5, 4)

func _crop_lettuce(parent: Node3D, s: float) -> void:
	# Alface: roseta em camadas, mais volumosa e natural.
	for i in range(3):
		for j in range(2):
			var p := Vector3((i - 1) * 0.42, 0.12, (j - 0.5) * 0.52)
			var base_col := Color(0.30, 0.62, 0.30)
			var mid_col := Color(0.42, 0.76, 0.38)
			var light_col := Color(0.62, 0.88, 0.50)
			# folhas externas
			for k in range(6):
				var a := k * TAU / 6.0
				var r := 0.085 * s
				_sphere(0.055 * s, p + Vector3(cos(a) * r, 0.05 * s, sin(a) * r), base_col, parent, Vector3(1.25, 0.45, 0.95), 6, 4)
			# miolo
			_sphere(0.075 * s, p + Vector3(0, 0.075 * s, 0), mid_col, parent, Vector3(1.15, 0.7, 1.15), 7, 5)
			_sphere(0.055 * s, p + Vector3(0.015 * s, 0.10 * s, 0.0), light_col, parent, Vector3(1.0, 0.75, 1.0), 6, 4)
			_sphere(0.038 * s, p + Vector3(-0.01 * s, 0.12 * s, 0.01 * s), Color(0.72, 0.93, 0.60), parent, Vector3(0.95, 0.7, 0.95), 5, 4)

func _crop_tomato(parent: Node3D, s: float) -> void:
	# Tomate: caule, folhas e frutos vermelhos, com apoio simples.
	for i in range(3):
		for j in range(2):
			var p := Vector3((i - 1) * 0.42, 0.12, (j - 0.5) * 0.52)
			var stem_h := 0.58 * s
			# estaca
			_cyl(0.008 * s, 0.01 * s, 0.62 * s, p + Vector3(0.03 * s, 0.31 * s, 0), Color(0.46, 0.34, 0.22), parent, 5)
			# caule
			_cyl(0.012 * s, 0.018 * s, stem_h, p + Vector3(0, stem_h * 0.5, 0), Color(0.28, 0.50, 0.24), parent, 5)
			# folhas
			_sphere(0.055 * s, p + Vector3(0.05, stem_h * 0.45, 0.0), Color(0.30, 0.62, 0.30), parent, Vector3(1.3, 0.55, 1.0), 6, 4)
			_sphere(0.05 * s, p + Vector3(-0.05, stem_h * 0.65, 0.02), Color(0.34, 0.68, 0.32), parent, Vector3(1.3, 0.55, 1.0), 6, 4)
			_sphere(0.045 * s, p + Vector3(0.02, stem_h * 0.85, -0.02), Color(0.28, 0.58, 0.28), parent, Vector3(1.2, 0.55, 1.0), 6, 4)
			if s > 0.8:
				var fruit := Color(0.90, 0.22, 0.18)
				var fruit2 := Color(0.96, 0.34, 0.24)
				_sphere(0.042 * s, p + Vector3(0.055, stem_h * 0.52, 0.03), fruit, parent, Vector3.ONE, 7, 5)
				_sphere(0.042 * s, p + Vector3(-0.045, stem_h * 0.72, -0.02), fruit2, parent, Vector3.ONE, 7, 5)
				_sphere(0.038 * s, p + Vector3(0.02, stem_h * 0.35, -0.045), fruit, parent, Vector3.ONE, 7, 5)
				# cálice verde
				_sphere(0.012 * s, p + Vector3(0.055, stem_h * 0.555, 0.03), Color(0.34, 0.62, 0.28), parent, Vector3(1.4, 0.5, 1.4), 5, 4)
				_sphere(0.012 * s, p + Vector3(-0.045, stem_h * 0.755, -0.02), Color(0.34, 0.62, 0.28), parent, Vector3(1.4, 0.5, 1.4), 5, 4)'''
if old not in text:
    print('missing')
    sys.exit(1)
open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
print('ok')
