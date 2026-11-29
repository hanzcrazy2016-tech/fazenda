# Animações de todas as ações do jogo — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Dar animação própria a toda ação do jogo (locomoção, salto, aterrissagem, plantar, colher) com integração no Godot e verificação headless.

**Architecture:** Dois subagentes Blender trabalham em **cópias separadas** de `person_clean.blend` e exportam `.blend` com actions; um subagente Godot implementa o estado de ação e o feedback sem tocar nos modelos. O coordenador mescla as actions num `person.glb` único, ajusta `plot.gd` para devolver o nome da ação e valida tudo no Godot headless.

**Tech Stack:** Blender 5.3 headless (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`), Godot 4.7.2 headless (`D:\Godot\Godot_v4.7.2-stable_win64_console.exe`), GDScript, glTF/GLB.

**Spec:** `docs/superpowers/specs/2026-11-29-animacoes-acoes-jogo-design.md`

## Global Constraints

- Rig fixo: `Armature` / `Osso(s)`, 21 ossos; malha `tmpsepuknj1.ply`. Não trocar modelo nem rig.
- Nomes de clipe exatos e imutáveis: `Idle`, `Walk`, `Run`, `JumpStart`, `Jump`, `Fall`, `Land`, `Plant`, `Harvest`.
- Nenhum agente escreve em `assets/models/person.glb` — só o coordenador (Task 4).
- Nenhum agente escreve em `C:\Users\maico\Documents\person_clean.blend`; sempre copiar para `blender/work_*.blend` primeiro.
- Não reintroduzir pausa/windup na física do pulo; `JumpStart` é apenas visual (0.12 s de travamento).
- `player.gd` é `@tool`: toda lógica nova de gameplay protegida por `Engine.is_editor_hint()`.
- Sem AnimationTree; transições continuam diretas, com `action_timer` explícito.

## Review Focus

- **Pulo durante `Plant`/`Harvest`:** deve cancelar a ação e disparar `Jump`/`JumpStart` no mesmo frame — teste: Task 3, verificação de precedência no script headless.
- **`E` em canteiro `GROWING`:** não deve tocar `Plant`/`Harvest` nem virar o personagem — teste: Task 3 (retorno vazio de `interact()`).
- **Spawn no chão:** não deve tocar `Land` no primeiro frame — teste: Task 3 (`was_on_floor = true` em `_ready`).
- **Interação fora de alcance:** não deve animar nem virar — teste: Task 3 (`global_position.distance_to(plot) <= 2.2`).
- **One-shot travando locomoção:** qualquer input cancela; timer nunca passa de 0.7 s — teste: Task 3 + Task 4 (smoke headless).

---

### Task 1: Blender A — locomoção e salto

**Files:**
- Create: `blender/animate_locomotion.py`, `blender/out_locomotion.blend`, `blender/locomotion_report.txt`
- (Cópia de trabalho: `blender/work_locomotion.blend`)

**Interfaces:**
- Consumes: `C:\Users\maico\Documents\person_clean.blend` (cópia), rig `Armature` com 21 ossos.
- Produces: `blender/out_locomotion.blend` contendo actions `Idle`, `Walk`, `Run`, `JumpStart`, `Jump`, `Fall` com os nomes exatos do contrato.

- [ ] **Step 1: Copiar o `.blend` de origem**

```powershell
Copy-Item "C:\Users\maico\Documents\person_clean.blend" "D:\Opencode\Games\Fazenda\blender\work_locomotion.blend"
```

- [ ] **Step 2: Escrever `blender/animate_locomotion.py`**

Script headless que abre `work_locomotion.blend`, recria/melhora as 6 actions com keyframes nos ossos do rig (ciclos contínuos em Idle/Walk/Run/Jump/Fall; `JumpStart` com agachamento rápido em ~6 quadros a 30 fps), salva `out_locomotion.blend` e grava em `locomotion_report.txt` a lista de actions, número de quadros e número de ossos.

- [ ] **Step 3: Executar e verificar**

Run: `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python "D:\Opencode\Games\Fazenda\blender\animate_locomotion.py"`
Expected: exit 0 e `locomotion_report.txt` com os 6 nomes exatos.

- [ ] **Step 4: Commit**

```bash
git add blender/animate_locomotion.py blender/out_locomotion.blend blender/locomotion_report.txt
git commit -m "feat(anim): author locomotion and jump clips"
```

### Task 2: Blender B — ações de fazenda e aterrissagem

**Files:**
- Create: `blender/animate_actions.py`, `blender/out_actions.blend`, `blender/actions_report.txt`
- (Cópia de trabalho: `blender/work_actions.blend`)

**Interfaces:**
- Consumes: `C:\Users\maico\Documents\person_clean.blend` (cópia independente), mesmo rig.
- Produces: `blender/out_actions.blend` com actions `Plant` (~0.6 s), `Harvest` (~0.7 s), `Land` (~0.2 s) — nomes exatos.

- [ ] **Step 1: Copiar o `.blend` de origem**

```powershell
Copy-Item "C:\Users\maico\Documents\person_clean.blend" "D:\Opencode\Games\Fazenda\blender\work_actions.blend"
```

- [ ] **Step 2: Escrever `blender/animate_actions.py`**

Mesmo padrão da Task 1, mas criando apenas `Plant`, `Harvest` e `Land`. `Plant`: inclinar tronco/braços para frente como quem espalha semente. `Harvest`: agachar e puxar braços para trás. `Land`: flexão de joelhos curta. Gravar `actions_report.txt` com os 3 nomes e durações.

- [ ] **Step 3: Executar e verificar**

Run: `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python "D:\Opencode\Games\Fazenda\blender\animate_actions.py"`
Expected: exit 0 e `actions_report.txt` com os 3 nomes exatos.

- [ ] **Step 4: Commit**

```bash
git add blender/animate_actions.py blender/out_actions.blend blender/actions_report.txt
git commit -m "feat(anim): author plant harvest and land clips"
```

### Task 3: Godot — estado de ação, virar para o canteiro e feedback

**Files:**
- Modify: `scripts/player.gd`
- Create: `scripts/action_fx.gd`

**Interfaces:**
- Consumes: clipes do contrato (vão existir após Task 4); `plot.interact(self) -> String` devolvendo `"Plant"`, `"Harvest"` ou `""` (mudança em `plot.gd` aplicada pelo coordenador na Task 4).
- Produces: `play_action(name: String, duration: float) -> void`, `action_timer`, `acted_plot`, efeito de colheita em `action_fx.gd`.

- [ ] **Step 1: Escrever a lógica de estado em `player.gd`**

Adicionar constantes com os 9 nomes, `action_timer`, `action_name`, `acted_plot`, `has_airborne_frame`. `play_action()` toca o clipe com `LOOP_NONE`, seta o timer e registra o nome. `was_on_floor` começa `true` em `_ready`.

- [ ] **Step 2: Integrar aos gatilhos existentes**

- `jump` just pressed: tocar `JumpStart` (0.12 s de lock) sem atrasar `velocity.y`.
- transição airborne→chão: tocar `Land` (0.2 s).
- `E` bem-sucedido: guardar `acted_plot`, chamar `play_action()` com o retorno de `plot.interact(self)`, e pedir o efeito ao `action_fx.gd`.
- virar `visual.rotation.y` para `acted_plot` com `lerp_angle` quando não houver input de movimento.
- locomoção só escolhe clipe se `action_timer <= 0`; qualquer input de pulo/movimento/`E` zera o timer.

- [ ] **Step 3: Criar `scripts/action_fx.gd`**

`static func harvest_pop(at: Vector3) -> void`: cria um efeito leve e temporário (Tween de escala numa MeshInstance3D ou partículas simples) na posição do canteiro, sem alterar gameplay; remove o nó ao fim.

- [ ] **Step 4: Verificar**

Run: `& "D:\Godot\Godot_v4.7.2-stable_win64_console.exe" --headless --path "D:\Opencode\Games\Fazenda" --check-only --script res://scripts/player.gd`
Expected: exit 0, sem avisos de Variant.

- [ ] **Step 5: Commit**

```bash
git add scripts/player.gd scripts/action_fx.gd
git commit -m "feat(anim): add action state and harvest feedback"
```

### Task 4: Coordenador — merge, `plot.gd`, validação final

**Files:**
- Modify: `scripts/plot.gd`
- Create: `blender/merge_animations.py`, `scripts/test_animations.gd`
- Modify: `assets/models/person.glb`

**Interfaces:**
- Consumes: `blender/out_locomotion.blend`, `blender/out_actions.blend` (Tasks 1–2), `scripts/player.gd` (Task 3).
- Produces: `person.glb` com os 9 clipes; `plot.interact()` devolvendo `String`; teste headless passando.

- [ ] **Step 1: Ajustar `plot.gd`**

`interact(_player: Node = null) -> String`: em `EMPTY` configurar crescimento e devolver `"Plant"`; em `READY` colher, emitir `harvested` e devolver `"Harvest"`; caso contrário devolver `""`.

- [ ] **Step 2: Escrever `blender/merge_animations.py`**

Abre `out_locomotion.blend`, faz append/bind das actions `Plant`, `Harvest`, `Land` de `out_actions.blend` (mesmo rig, nomes de ossos idênticos), salva `person_final.blend` e exporta `assets/models/person.glb` com `export_animations=True, export_skins=True`. Falhar com erro se algum dos 9 nomes estiver ausente.

- [ ] **Step 3: Escrever `scripts/test_animations.gd`**

Script `SceneTree` que instancia `res://assets/models/person.glb`, obtém o `AnimationPlayer` e asserta: os 9 nomes existem; `Idle/Walk/Run/Jump/Fall` têm `LOOP_LINEAR` após `_play_anim`; `JumpStart/Land/Plant/Harvest` têm `LOOP_NONE`; `was_on_floor` começa `true`.

- [ ] **Step 4: Rodar o merge e o teste** (o teste também cobre os casos de Review Focus: sem `Land` no spawn, `interact()` vazio não dispara ação, one-shot cancela com input)

Run (merge): `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python "D:\Opencode\Games\Fazenda\blender\merge_animations.py"`
Run (Godot): `& "D:\Godot\Godot_v4.7.2-stable_win64_console.exe" --headless --path "D:\Opencode\Games\Fazenda" --script res://scripts/test_animations.gd`
Run (smoke): `& "D:\Godot\Godot_v4.7.2-stable_win64_console.exe" --headless --path "D:\Opencode\Games\Fazenda" --quit-after 120`
Expected: todos exit 0; teste sem asserts falhando.

- [ ] **Step 5: Commit**

```bash
git add scripts/plot.gd blender/merge_animations.py scripts/test_animations.gd assets/models/person.glb docs/superpowers/specs/2026-11-29-animacoes-acoes-jogo-design.md docs/superpowers/plans/2026-11-29-animacoes-acoes-jogo.md
git commit -m "feat(anim): merge all action clips and validate in Godot"
```

## Verificação manual obrigatória (F5)

- Andar/correr/parar: animações suaves, sem travamento após action.
- Pulo: imediato, com pose curta de antecipação e queda/aterrissagem animadas.
- `E` em canteiro vazio/pronto: personagem vira para o canteiro, anima plantar/colher, efeito de colheita aparece.
- `E` em canteiro crescendo ou fora de alcance: nada acontece.
- Pulo/movimento no meio de uma ação: cancela imediatamente.
