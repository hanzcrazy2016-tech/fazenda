import sys
path=r"D:\Opencode\Games\Fazenda\scripts\plot.gd"
text=open(path,encoding='utf-8').read()

old='''			# espiga amarela no topo
			_sphere(0.052 * s, p + Vector3(0.035 * s, h * 0.80, 0.0), Color(0.96, 0.86, 0.24), parent, Vector3(0.72, 1.7, 0.72), 7, 6)
			# palha da espiga
			_box(Vector3(0.028 * s, 0.12 * s, 0.012 * s), p + Vector3(0.055 * s, h * 0.88, 0.0), Color(0.52, 0.70, 0.28), parent, Vector3(0.0, 0.0, -0.35))
			_box(Vector3(0.028 * s, 0.10 * s, 0.012 * s), p + Vector3(0.015 * s, h * 0.90, 0.0), Color(0.48, 0.66, 0.26), parent, Vector3(0.0, 0.0, 0.20))'''
new='''			# espiga: verde e menor enquanto cresce, amarela e maior quando pronta para colher
			var cob_col := Color(0.42, 0.66, 0.26) if state == PlotState.GROWING else Color(0.97, 0.86, 0.22)
			var cob_r := 0.075 * s
			_sphere(cob_r, p + Vector3(0.04 * s, h * 0.78, 0.0), cob_col, parent, Vector3(0.85, 2.2, 0.85), 8, 6)
			# palha da espiga
			_box(Vector3(0.032 * s, 0.16 * s, 0.014 * s), p + Vector3(0.075 * s, h * 0.88, 0.0), Color(0.48, 0.68, 0.26), parent, Vector3(0.0, 0.0, -0.35))
			_box(Vector3(0.032 * s, 0.14 * s, 0.014 * s), p + Vector3(0.01 * s, h * 0.90, 0.0), Color(0.44, 0.64, 0.24), parent, Vector3(0.0, 0.0, 0.20))'''
if old not in text:
    print('missing corn'); sys.exit(1)
text=text.replace(old,new)

old_beans='''			# vagens: cascas verdes com graos (bagens) visiveis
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
					_sphere(0.012 * s, Vector3(center.x, gy, center.z), bean_col, parent, Vector3(0.9, 0.9, 0.9), 5, 4)'''
new_beans='''			# vagens BEM grandes (sem graos dentro), penduradas na haste
			var pod_col := Color(0.44, 0.70, 0.26)
			var pod_light := Color(0.56, 0.78, 0.32)
			var pods := [
				[Vector3(0.075, stem_h * 0.60, 0.03), 0.42],
				[Vector3(-0.075, stem_h * 0.42, -0.02), 0.38],
				[Vector3(0.03, stem_h * 0.28, -0.05), 0.34],
			]
			for pod in pods:
				var center: Vector3 = p + pod[0]
				var plen: float = pod[1] * s
				_sphere(0.05 * s, center, pod_col, parent, Vector3(0.62, 2.3, 0.62), 7, 5)
				_sphere(0.032 * s, center + Vector3(0.012 * s, plen * 0.08, 0.012 * s), pod_light, parent, Vector3(0.5, 2.1, 0.5), 6, 5)
				# pontinha da vagem
				_sphere(0.02 * s, center + Vector3(0, -plen * 0.55, 0), Color(0.38, 0.62, 0.24), parent, Vector3(0.6, 1.2, 0.6), 5, 4)'''
if old_beans not in text:
    print('missing beans'); sys.exit(1)
text=text.replace(old_beans,new_beans)

open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
