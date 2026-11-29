# Movimento Básico e Ciclo de Fazenda Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Melhorar o controle do personagem e adicionar um loop básico de fazenda com plantar/crescer/colher, HUD e limites de mapa.

**Architecture:** Manter o protótipo Godot 4/GDScript simples: `player.gd` continua dono do movimento/stamina/input; `plot.gd` encapsula estado/crescimento/interação de cada canteiro; `world.gd` instancia plots e limites e expõe progresso; `Main.tscn` recebe uma camada UI simples atualizada por script. Sem inventário, save ou sistemas extras.

**Tech Stack:** Godot 4.7.2, GDScript, cenas `.tscn`, Input Map em `project.godot`.

**Spec:** `docs/superpowers/specs/2026-11-29-movimento-fazenda-basica-design.md`

## Global Constraints

- Godot 4.7.2 + GDScript; não introduzir dependências externas.
- Preservar estilo low-poly/procedural existente; mudanças visuais devem ser simples e coerentes.
- `world.gd` é `@tool`; lógica de runtime (timers/crescimento/objetivo) deve ser segura no editor (`Engine.is_editor_hint()` onde necessário).
- Não adicionar inventário, sementes, economia, save/load, som, NPCs ou menu.
- Usar Input Map action `interact` para tecla `E`.
- Manter cena principal em `res://scenes/Main.tscn`.

## Review Focus

- **Pulo buffer em borda/aterrissagem**: apertar `jump` pouco antes de tocar o chão deve disparar pulo ao aterrissar; não deve consumir pulo no ar.
- **Coyote time**: apertar `jump` até ~0.12s após sair do chão deve pular; após a janela, não.
- **Stamina zerada**: com stamina insuficiente, Shift não deve dar corrida e HUD deve refletir 0/x sem valores negativos.
- **Plot no estado errado**: interagir em `GROWING` não deve colher nem resetar; prompt deve indicar crescimento.
- **Reconstrução no editor**: abrir cena com scripts `@tool` não deve iniciar timers de gameplay nem causar erros por nós ausentes.

---

### Task 1: Input e HUD base

**Files:**
- Modify: `project.godot`
- Modify: `scenes/Main.tscn`
- Modify: `scripts/player.gd` (apenas exposição de estado, se necessário)

**Interfaces:**
- Produces: Input action `interact` mapeada para `E`.
- Produces: nós de UI em `Main.tscn`: `CanvasLayer/HUD`, `ObjectiveLabel`, `StaminaBar`, `PromptLabel`.
- Produces: hint atualizado mencionando `E: interagir`.

- [ ] **Step 1: Adicionar action `interact`**

Editar `project.godot` adicionando:

```ini
interact={
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":69,"key_label":0,"unicode":101,"location":0,"echo":false,"script":null)
]
}
```

- [ ] **Step 2: Criar nós de HUD na cena**

Em `scenes/Main.tscn`, adicionar sob `CanvasLayer`:
- `HUD` (`Control`) ancorado ao topo esquerdo.
- `ObjectiveLabel` (`Label`) texto inicial `Colheitas: 0/3`.
- `StaminaBar` (`ProgressBar`) `min=0`, `max=100`, `value=100`.
- `PromptLabel` (`Label`) central inferior, `visible=false`, texto vazio.
- Atualizar `Hint` para incluir `E: interagir`.

- [ ] **Step 3: Verificar carregamento**

Run: `& "D:\Godot\Godot_v4.7.2-stable_win64_console.exe" --headless --path "D:\Opencode\Games\Fazenda" --import --quit`  
Expected: exit 0 / import finalizado sem erros de parse.

- [ ] **Step 4: Commit**

```bash
git add project.godot scenes/Main.tscn
git commit -m "feat: add interact input and base HUD"
```

### Task 2: Movimento polido e stamina

**Files:**
- Modify: `scripts/player.gd`

**Interfaces:**
- Produces: exports `acceleration`, `deceleration`, `air_control`, `coyote_time`, `jump_buffer_time`, `fall_gravity_multiplier`, `max_stamina`, `stamina_run_drain`, `stamina_jump_cost`, `stamina_recover`.
- Produces: estado lido pela UI: `get_stamina() -> float`, `get_max_stamina() -> float`.
- Consumes: actions `move_*`, `run`, `jump`.

- [ ] **Step 1: Implementar estado de movimento**

Adicionar variáveis: `stamina`, `coyote_timer`, `jump_buffer_timer`, `was_on_floor`. Inicializar stamina em `_ready`.

- [ ] **Step 2: Implementar buffer/coyote/gravidade**

No `_physics_process`:
- atualizar `coyote_timer` quando no chão; decrementar quando sair.
- ao `jump` just pressed, setar `jump_buffer_timer`.
- permitir pulo se `(is_on_floor() or coyote_timer > 0) and jump_buffer_timer > 0 and stamina >= stamina_jump_cost`; consumir timers e stamina.
- aplicar gravidade normal na subida e `gravity * fall_gravity_multiplier` na queda.

- [ ] **Step 3: Implementar aceleração/desaceleração e controle de ar**

Calcular direção desejada como hoje. Se houver input, `target = direction * current_speed`; caso contrário `target = Vector3.ZERO`. Aplicar `move_toward` em X/Z com taxa baseada em chão/ar e aceleração/desaceleração. Manter rotação do visual e animações.

- [ ] **Step 4: Implementar stamina**

- Correr só se `is_running_input and stamina > 0.1 and moving_on_floor`.
- Drenar ao correr; drenar custo no pulo.
- Recuperar quando não correndo; `clamp(stamina, 0, max_stamina)`.
- Expor `get_stamina()/get_max_stamina()`.

- [ ] **Step 5: Verificar script**

Run: `& "D:\Godot\Godot_v4.7.2-stable_win64_console.exe" --headless --path "D:\Opencode\Games\Fazenda" --check-only --script res://scripts/player.gd` (se suportado na versão; caso contrário usar `--import --quit` e smoke test manual).  
Expected: sem erro de parse.

- [ ] **Step 6: Commit**

```bash
git add scripts/player.gd
git commit -m "feat: polish player movement and stamina"
```

### Task 3: Canteiros interativos

**Files:**
- Create: `scripts/plot.gd`
- Modify: `scripts/world.gd`

**Interfaces:**
- Produces: `Plot` (`Node3D`) com `state`, `interact(player)`, `get_prompt() -> String`, `is_player_near() -> bool`.
- Produces: `World.get_nearest_plot(player_pos: Vector3) -> Node3D/null`.
- Produces: sinal/callback de progresso: `harvest_count_changed(count:int, goal:int)` ou propriedade lida pela UI.

- [ ] **Step 1: Criar `plot.gd`**

Script com enum/const states `EMPTY,GROWING,READY`, `grow_time=20.0`, timer interno, refs para nós visuais. Em `_ready`, configurar `Area3D`/`CollisionShape3D` para detecção. Em `_process(delta)`, só rodar crescimento se não `Engine.is_editor_hint()`.

- [ ] **Step 2: Implementar estados e prompts**

- `EMPTY`: prompt `"E: Plantar"`.
- `GROWING`: prompt `"Crescendo..."`; sem interação.
- `READY`: prompt `"E: Colher"`.
- `interact()` planta ou colhe conforme estado; ao colher, emitir sinal `harvested`.

- [ ] **Step 3: Integrar plots no `world.gd`**

Substituir canteiros puramente visuais por instâncias com `plot.gd` mantendo posicionamento/variações. Registrar plots em array. Adicionar contadores `harvest_count=0`, `harvest_goal=3`.

- [ ] **Step 4: Adicionar API para player/UI**

Implementar `get_nearest_interactable_plot(global_pos: Vector3, max_dist: float)` e `get_harvest_progress()`. Garantir que limpeza/rebuild do `@tool` não duplique plots.

- [ ] **Step 5: Verificar**

Run: `& "D:\Godot\Godot_v4.7.2-stable_win64_console.exe" --headless --path "D:\Opencode\Games\Fazenda" --import --quit`  
Expected: exit 0.

- [ ] **Step 6: Commit**

```bash
git add scripts/plot.gd scripts/world.gd
git commit -m "feat: add interactive farm plots"
```

### Task 4: Interação do player e HUD dinâmica

**Files:**
- Modify: `scripts/player.gd`
- Modify: `scenes/Main.tscn`
- Create: `scripts/hud.gd` (ou script pequeno anexado ao CanvasLayer)

**Interfaces:**
- Consumes: `World.get_nearest_interactable_plot`, `World.get_harvest_progress`.
- Consumes: `Player.get_stamina()`, `get_max_stamina()`.
- Produces: prompt visível ao próximo de plot; HUD de stamina e colheitas.

- [ ] **Step 1: Adicionar detecção de interação no player**

No `_physics_process`/`_unhandled_input`, localizar World/plots. Se `interact` pressionado e houver plot interagível próximo, chamar `interact()`. Expor `current_prompt` ou permitir UI consultar.

- [ ] **Step 2: Implementar HUD script**

`hud.gd` atualiza labels/barra a cada frame: stamina, `Colheitas: x/3`, prompt visível/oculto, e “Objetivo concluído!” quando `x >= 3`.

- [ ] **Step 3: Ligar nós na cena**

Anexar script ao `CanvasLayer` ou `HUD`, conectar refs via `@onready`/NodePath. Garantir que funcione ao rodar cena principal.

- [ ] **Step 4: Verificar**

Run: `& "D:\Godot\Godot_v4.7.2-stable_win64_console.exe" --headless --path "D:\Opencode\Games\Fazenda" --import --quit`  
Expected: exit 0.

- [ ] **Step 5: Commit**

```bash
git add scripts/player.gd scripts/hud.gd scenes/Main.tscn
git commit -m "feat: wire plot interaction and HUD"
```

### Task 5: Limites do mapa e smoke test final

**Files:**
- Modify: `scripts/world.gd`
- Modify: `scenes/Main.tscn` (se hint final precisar ajuste)

**Interfaces:**
- Produces: limites invisíveis de colisão na borda da área jogável.

- [ ] **Step 1: Adicionar limites**

Em `world.gd`, criar `_build_bounds()` com `StaticBody3D`/`BoxShape3D` finos nos 4 lados, altura suficiente para bloquear o player. Chamar no `_rebuild()`.

- [ ] **Step 2: Smoke test headless**

Run: `& "D:\Godot\Godot_v4.7.2-stable_win64_console.exe" --headless --path "D:\Opencode\Games\Fazenda" --import --quit`  
Expected: exit 0.

- [ ] **Step 3: Smoke test runtime curto (se possível)**

Run: `& "D:\Godot\Godot_v4.7.2-stable_win64_console.exe" --headless --path "D:\Opencode\Games\Fazenda" --quit-after 120` (ou equivalente suportado; se indisponível, documentar verificação manual no Godot).  
Expected: sem erros fatais.

- [ ] **Step 4: Commit**

```bash
git add scripts/world.gd scenes/Main.tscn
git commit -m "feat: add map bounds and finalize basic farm loop"
```

## Notas de verificação manual (obrigatória)

- Abrir `scenes/Main.tscn` e rodar F5.
- Confirmar: pulo imediato, buffer, coyote, queda mais pesada, aceleração/desaceleração, stamina.
- Confirmar: E planta/cresce/colhe; HUD atualiza; limite bloqueia saída do mapa.