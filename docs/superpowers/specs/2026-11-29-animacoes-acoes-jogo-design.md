# Animações de todas as ações do jogo — Design

**Data:** 2026-11-29
**Status:** aguardando aprovação

## Intenção

O personagem já tem animações de locomoção e salto (`Idle`, `Walk`, `Run`, `Jump`, `Fall`, `JumpStart`), mas `JumpStart` nunca é disparado, não há animação de aterrissagem, e as ações de plantar/colher não animam nada. Além disso, a transição entre estados é seca e o personagem não olha para o canteiro ao interagir. Queremos que **toda ação jogável** tenha animação própria e feedback visual, mantendo a resposta imediata do pulo que o usuário pediu antes.

## Goals

- Clipes para: `Idle`, `Walk`, `Run`, `JumpStart`, `Jump`, `Fall`, `Land`, `Plant`, `Harvest`.
- Melhorar a qualidade dos clipes existentes (contato de pé, ciclo sem salto no loop, postura restrained).
- `JumpStart` como pose visual de antecipação **sem introduzir atraso no pulo**.
- `Plant` e `Harvest` disparados no `E` bem-sucedido, com o personagem virando-se para o canteiro.
- `Land` disparado na transição ar→chão.
- Feedback de colheita visível (ex.: leve "pop" do personagem + efeito simples no canteiro via Godot).
- Verificação headless de que os clipes existem, têm os nomes certos e os loops corretos.

## Non-goals

- Não mudar a física de movimento (velocidade, coyote time, jump buffer, stamina, gravidade).
- Não reintroduzir pausa/windup antes do salto.
- Não trocar o modelo, o rig ou o esqueleto de 21 ossos.
- Não usar `farmer.glb` (rig incompatível).
- Não criar AnimationTree/blend tree completo; transições continuam simples, com estado de ação explícito.

## Constraints

- Rig: `Armature` / `Osso(s)`, 21 ossos (`root`, `spine`, `head`, `hat`, `L/R_shoulder`, `L/R_upperarm`, `L/R_lowerarm`, `L/R_hand`, `L/R_hip`, `L/R_upperleg`, `L/R_lowerleg`, `L/R_foot`), malha `tmpsepuknj1.ply`.
- Fonte externa: `C:\Users\maico\Documents\person_clean.blend`. Vários scripts antigos sobrescrevem clipes; a ordem de execução importa.
- `scripts/player.gd` é `@tool`: nada de lógica de gameplay pode rodar no editor; novos estados devem ser guardados com `Engine.is_editor_hint()`.
- Três subagentes trabalham em paralelo, então **cada um é dono de um conjunto de arquivos distinto** (ver abaixo). Nenhum agente mexe em `assets/models/person.glb`.
- `_play_anim` hoje força `LOOP_LINEAR` em tudo exceto nomes contendo `jumpstart`; clipes one-shot precisam de tratamento explícito.

## Abordagens consideradas

1. **Três subagentes com contrato de nomes (escolhida).** Dois agentes Blender em cópias separadas do `.blend`, um agente Godot implementando o estado de ação; eu faço o merge dos clipes e a validação final. É paralelo e evita conflito de arquivo; o custo é uma etapa de merge sob minha responsabilidade.
2. **Um Blender sequencial + um Godot.** Menos risco de merge, mas mais lento e menos paralelo do que o usuário pediu.
3. **Animação procedural em GDScript.** Rápido e sem export, mas qualidade inferior e não atende "os subagentes animarem" via Blender.

## Decisões de implementação (contrato entre agentes)

### Nomes e durações (contrato fixo)

| Clipe | Duração alvo | Loop | Gatilho |
|---|---|---|---|
| `Idle` | 1.0 s | sim | parado no chão, sem ação |
| `Walk` | 0.8 s | sim | andando no chão |
| `Run` | 0.53 s | sim | correndo no chão |
| `JumpStart` | 0.2 s (clipe); 0.12 s de travamento visual | não | no input de pulo (visual, sem atraso) |
| `Jump` | 0.3 s | sim | subindo |
| `Fall` | 0.3 s | sim | descendo |
| `Land` | 0.2 s | não | transição ar→chão |
| `Plant` | 0.6 s | não | `E` em canteiro `EMPTY` |
| `Harvest` | 0.7 s | não | `E` em canteiro `READY` |

### Donos de arquivo

- **Agente Blender A (locomoção):** cria `blender/work_locomotion.blend` (cópia de `person_clean.blend`), melhora `Idle`/`Walk`/`Run`/`Jump`/`Fall`/`JumpStart`, salva `blender/out_locomotion.blend`. Não toca em `assets/`, `scripts/` nem no `.blend` original.
- **Agente Blender B (ações):** cria `blender/work_actions.blend` (cópia independente), cria `Plant`/`Harvest`/`Land`, salva `blender/out_actions.blend`. Mesmas restrições.
- **Agente Godot C (integração):** edita somente `scripts/player.gd` e, se necessário, um novo `scripts/action_fx.gd`. Implementa o estado de ação, os nomes constantes, one-shot correto, virar para o canteiro e o feedback de colheita. Não edita `world.gd`, `plot.gd` nem modelos. Usa os nomes do contrato mesmo antes de os clipes existirem.
- **Coordenador (eu):** escreve `blender/merge_animations.py` que abre `out_locomotion.blend`, faz append das actions de `out_actions.blend`, resolve nomes e exporta `assets/models/person.glb`. Depois roda Godot headless e valida.

### Estado de ação no `player.gd`

- Novo `var action_timer: float` e `var action_name: String`.
- `play_action(name, duration)` seta `action_timer`, `action_name`, toca o clipe com `LOOP_NONE` e **não** deixa a locomoção substituí-lo enquanto o timer estiver ativo.
- No `_physics_process`, a seleção de `Idle/Walk/Run/Jump/Fall` só corre se `action_timer <= 0`.
- `JumpStart`: disparado no `just_pressed` de `jump` com duração curta (~0.12 s), mas **a velocidade de pulo continua sendo aplicada no mesmo frame**.
- `Land`: disparado quando `was_on_floor == false` e `on_floor == true`, antes de escolher a locomoção.
- `Plant`/`Harvest`: disparados pelo retorno de `plot.interact(self)` (o agente C pode assumir que `interact()` passa a retornar `String` com o nome da ação; se mudar `plot.gd` for necessário, o agente C deve apenas documentar a mudança e eu aplico).
- Virar para o canteiro: quando `targeted_plot` existe e o jogador não está se movendo, `visual.rotation.y` faz `lerp_angle` para o alvo, com a mesma `rotation_speed`.
- Feedback de colheita: ao concluir `Harvest`, o agente C dispara um efeito leve (ex.: escala temporária do `visual` com `Tween`, e/ou partículas simples) — nada que altere gameplay.

## Verificação (obrigatória)

1. Cada agente Blender valida que o `.blend` abre no Blender 5.3 headless e que as actions esperadas existem com os nomes exatos; salva um log curto em `blender/<nome>_report.txt`.
2. Coordenador roda `blender/merge_animations.py` e valida a lista final de clipes.
3. Godot headless: `--import --quit` e `--check-only --script res://scripts/player.gd` com exit 0.
4. Teste headless curto: instanciar `Main.tscn` com `--quit-after 120`, sem erros fatais.
5. Verificação manual (F5): todos os clipes disparam nas ações certas, pulo continua imediato, `E` planta/colhe com animação e viagem para o canteiro, sem travar a locomoção depois.

## Resoluções do builder check (decisões do coordenador)

1. **`JumpStart`:** o clipe é autorado com 0.2 s (6 quadros a 30 fps), mas o travamento da locomoção é de apenas 0.12 s. O clipe pode continuar visível após a liberação da locomoção; o que não pode é atrasar a física do pulo.
2. **Direção ao interagir:** virar para o canteiro que **realmente recebeu o `E`**, não para `targeted_plot`. O `player.gd` deve gravar `acted_plot` no momento da interação e usar esse nó na rotação. `targeted_plot` continua servindo apenas ao olhar idle/HUD.
3. **Cancelamento de one-shot:** qualquer input de pulo, sair do chão, input de movimento ou outro `E` cancela o one-shot atual e libera a locomoção na hora. O timer nunca segura a resposta do jogador.
4. **`Land` no spawn:** `was_on_floor` começa `true` em `_ready` (o personagem nasce no chão), então não dispara aterrissagem no primeiro frame. `Land` só toca após um frame realmente airborne.
5. **Estado do canteiro:** a mudança lógica/visual continua **síncrona no `E`**, como hoje. A animação e o efeito cobrem a transição; não vamos atrasar o estado do `plot.gd` (fora da propriedade do agente C).
6. **Feedback de colheita:** dispara **imediatamente no `E` bem-sucedido**, na posição do canteiro, via `scripts/action_fx.gd` (arquivo permitido ao agente C), complementando a animação `Harvest`. É obrigatório, não só exemplo.
7. **"Loops corretos" na verificação:** significa o comportamento em runtime (`_play_anim` aplicando `LOOP_LINEAR` a Idle/Walk/Run/Jump/Fall e `LOOP_NONE` a JumpStart/Land/Plant/Harvest), não flags de export. O teste headless checa nomes e `loop_mode` no `AnimationPlayer` instanciado.

## Aberto para o builder

Nada mais fica em aberto: nomes, durações, donos de arquivo, pipeline de merge, precedência de cancelamento e critérios de verificação estão fixados acima. Escolhas pequenas (curvas exatas de keyframe, cor/quantidade do efeito de colheita) ficam a critério de quem implementa, desde que os nomes e os gatilhos continuem iguais.
