import sys
path=r"D:\Opencode\Games\Fazenda\scripts\plot.gd"
text=open(path,encoding='utf-8').read()

old_corn='''			# espiga: verde e menor enquanto cresce, amarela e maior quando pronta para colher
			var cob_col := Color(0.42, 0.66, 0.26) if state == PlotState.GROWING else Color(0.97, 0.86, 0.22)
			var cob_r := 0.075 * s
			_sphere(cob_r, p + Vector3(0.04 * s, h * 0.78, 0.0), cob_col, parent, Vector3(0.85, 2.2, 0.85), 8, 6)
			# palha da espiga
			_box(Vector3(0.032 * s, 0.16 * s, 0.014 * s), p + Vector3(0.075 * s, h * 0.88, 0.0), Color(0.48, 0.68, 0.26), parent, Vector3(0.0, 0.0, -0.35))
			_box(Vector3(0.032 * s, 0.14 * s, 0.014 * s), p + Vector3(0.01 * s, h * 0.90, 0.0), Color(0.44, 0.64, 0.24), parent, Vector3(0.0, 0.0, 0.20))
			# cabelo do milho no topo
			if s > 0.8:
				_cyl(0.004 * s, 0.004 * s, 0.10 * s, p + Vector3(0.03 * s, h + 0.03 * s, 0.0), Color(0.72, 0.56, 0.30), parent, 4, Vector3(0.2, 0, 0.2))'''

new_corn='''			# espiga: aparece so no ultimo estagio (pronta para colher)
			if s > 0.8:
				var cob_pos := p + Vector3(0.04 * s, h * 0.78, 0.0)
				var cob_r := 0.075 * s
				_sphere(cob_r, cob_pos, Color(0.97, 0.86, 0.22), parent, Vector3(0.85, 2.2, 0.85), 8, 6)
				# palhas enroladas em volta da espiga, deixando so uma parte amarela a mostra
				for k in range(5):
					var a := k * TAU / 5.0
					var husk_pos := cob_pos + Vector3(cos(a) * 0.062 * s, -0.055 * s, sin(a) * 0.062 * s)
					var husk_rot := Vector3(0.10 + float(k % 2) * 0.05, PI * 0.5 - a, 0.0)
					var husk_col := Color(0.36, 0.62, 0.24) if k % 2 == 0 else Color(0.42, 0.68, 0.28)
					_box(Vector3(0.078 * s, 0.30 * s, 0.012 * s), husk_pos, husk_col, parent, husk_rot)
					_box(Vector3(0.012 * s, 0.26 * s, 0.010 * s), husk_pos + Vector3(cos(a) * 0.008 * s, 0.01 * s, sin(a) * 0.008 * s), Color(0.50, 0.74, 0.32), parent, husk_rot)
				# cabelo do milho no topo
				_cyl(0.004 * s, 0.004 * s, 0.10 * s, cob_pos + Vector3(0.0, cob_r * 2.2, 0.0), Color(0.72, 0.56, 0.30), parent, 4, Vector3(0.2, 0, 0.2))'''
if old_corn not in text:
    print('missing corn'); sys.exit(1)
text=text.replace(old_corn,new_corn)

old_beans='''			# vagens BEM grandes (sem graos dentro), penduradas na haste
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

new_beans='''			# vagens aparecem so no ultimo estagio (prontas para colher)
			if s > 0.8:
				var pod_col := Color(0.44, 0.70, 0.26)
				var pod_light := Color(0.56, 0.78, 0.32)
				var pods := [
					[Vector3(0.060, stem_h * 0.60, 0.03), 0.30],
					[Vector3(-0.060, stem_h * 0.42, -0.02), 0.27],
					[Vector3(0.025, stem_h * 0.28, -0.045), 0.24],
				]
				for pod in pods:
					var center: Vector3 = p + pod[0]
					var plen: float = pod[1] * s
					_sphere(0.032 * s, center, pod_col, parent, Vector3(0.60, 2.1, 0.60), 7, 5)
					_sphere(0.020 * s, center + Vector3(0.008 * s, plen * 0.08, 0.008 * s), pod_light, parent, Vector3(0.5, 2.0, 0.5), 6, 5)
					_sphere(0.013 * s, center + Vector3(0, -plen * 0.55, 0), Color(0.38, 0.62, 0.24), parent, Vector3(0.6, 1.2, 0.6), 5, 4)'''
if old_beans not in text:
    print('missing beans'); sys.exit(1)
text=text.replace(old_beans,new_beans)

open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
