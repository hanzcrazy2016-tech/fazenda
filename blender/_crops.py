import sys
path=r"D:\Opencode\Games\Fazenda\scripts\plot.gd"
text=open(path,encoding='utf-8').read()

old_build='''func _build_crop(parent: Node3D) -> void:
	if state == PlotState.EMPTY:
		return
	var scale_factor := 0.55 if state == PlotState.GROWING else 1.0
	if kind == 0:
		_crop_leafy(parent, scale_factor)
	elif kind == 1:
		_crop_tall(parent, scale_factor)
	else:
		_crop_sprouts(parent, scale_factor)

func _crop_sprouts(parent: Node3D, s: float) -> void:
	for i in range(4):
		for j in range(3):
			var p := Vector3((i - 1.5) * 0.32, 0.15, (j - 1.0) * 0.38)
			_cyl(0.0, 0.045 * s, 0.12 * s, p + Vector3(0, 0.06 * s, 0), Color(0.30, 0.68, 0.32), parent, 5)
			_sphere(0.045 * s, p + Vector3(0, 0.12 * s, 0), Color(0.46, 0.84, 0.44), parent, Vector3.ONE, 5, 4)

func _crop_leafy(parent: Node3D, s: float) -> void:
	for i in range(3):
		for j in range(2):
			var p := Vector3((i - 1) * 0.42, 0.16, (j - 0.5) * 0.52)
			_cyl(0.018 * s, 0.035 * s, 0.1 * s, p + Vector3(0, 0.05 * s, 0), Color(0.28, 0.52, 0.25), parent, 5)
			_sphere(0.11 * s, p + Vector3(0, 0.09 * s, 0), Color(0.22, 0.60, 0.27), parent, Vector3(1.15, 0.65, 1.15), 7, 5)
			_sphere(0.08 * s, p + Vector3(0.05, 0.12, 0.03) * s, Color(0.32, 0.72, 0.34), parent, Vector3(1, 0.7, 1), 6, 4)

func _crop_tall(parent: Node3D, s: float) -> void:
	for i in range(2):
		for j in range(2):
			var p := Vector3((i - 0.5) * 0.58, 0.1, (j - 0.5) * 0.58)
			_cyl(0.018 * s, 0.03 * s, 0.55 * s, p + Vector3(0, 0.27 * s, 0), Color(0.50, 0.70, 0.28), parent, 5)
			_box(Vector3(0.08, 0.22, 0.02) * s, p + Vector3(0.05, 0.28, 0) * s, Color(0.40, 0.66, 0.30), parent, Vector3(0, 0, 0.4))
			_box(Vector3(0.08, 0.22, 0.02) * s, p + Vector3(-0.05, 0.38, 0) * s, Color(0.40, 0.66, 0.30), parent, Vector3(0, 0, -0.4))
			_sphere(0.065 * s, p + Vector3(0, 0.58 * s, 0), Color(0.88, 0.80, 0.30), parent, Vector3(0.75, 1.3, 0.75), 6, 5)'''
new_build='''func get_crop_name() -> String:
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
if old_build not in text:
    print('missing'); sys.exit(1)
open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old_build,new_build))
print('ok')
