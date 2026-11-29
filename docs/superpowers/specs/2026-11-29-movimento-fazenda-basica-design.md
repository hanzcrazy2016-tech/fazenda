# Movimento Básico e Ciclo de Fazenda - Design

**Data:** 2026-11-29  
**Status:** Aprovado pelo usuário  
**Escopo:** Pequeno projeto / melhoria de protótipo Godot 4 low-poly

## Objetivo

Melhorar o “game feel” do personagem e adicionar um loop básico de fazenda para que o protótipo já seja jogável: andar, correr, pular com resposta melhor, interagir com canteiros, colher e ver progresso em HUD.

## Contexto atual

- Projeto: `D:\Opencode\Games\Fazenda`, Godot 4.7.2, GDScript.
- `scripts/player.gd`: CharacterBody3D com WASD relativo à câmera, corrida (Shift), pulo imediato, gravidade padrão, animações `Idle/Walk/Run/Jump/Fall`.
- `scripts/world.gd`: mundo procedural `@tool` com canteiros visuais, cerca com colisão, árvores com colisão, props e limites visuais não completos.
- `scenes/Main.tscn`: cena principal com WorldEnvironment, luzes, Player e Label de hint.
- `project.godot`: actions de movimento/corrida/pulo; sem action `interact`.

## Abordagem escolhida

**Opção 2 - Ciclo de fazenda pequeno**: polimento de movimento (A) + canteiros com estado/crescimento + interação por proximidade + HUD simples + limite de mapa.

Alternativas consideradas:
- **Opção 1 (mínimo jogável)**: toggle instantâneo plantar/colher, sem crescimento/stamina. Mais rápido, mas loop fraco. Rejeitada porque o usuário quer que o jogo melhore.
- **Opção 3 (inventário)**: sementes/inventário/objetivos em etapas. Mais completa, mas escopo maior que o pedido.

## Design

### 1. Movimento (player.gd)

Adicionar exports ajustáveis:

| Propriedade | Default | Propósito |
|---|---:|---|
| `acceleration` | 14.0 | Aceleração no chão |
| `deceleration` | 16.0 | Desaceleração no chão |
| `air_control` | 0.55 | Multiplicador de controle no ar |
| `coyote_time` | 0.12 | Janela após sair do chão |
| `jump_buffer_time` | 0.12 | Janela antes de aterrissar |
| `fall_gravity_multiplier` | 1.8 | Gravidade extra ao cair |
| `max_stamina` | 100.0 | Stamina máxima |
| `stamina_run_drain` | 18.0 | Dreno por segundo correndo |
| `stamina_jump_cost` | 20.0 | Custo do pulo |
| `stamina_recover` | 22.0 | Recuperação por segundo |

Comportamento:
- **Chão**: `velocity.x/z` usa `move_toward` para alvo com `acceleration/deceleration * delta`, removendo mudança instantânea.
- **Coyote time**: ao sair do chão sem pular, mantém permissão por 0.12s.
- **Jump buffer**: ao pressionar pulo, guarda timer por 0.12s; consome ao ficar elegível.
- **Gravidade**: subida usa `gravity`; queda (`velocity.y < 0`) usa `gravity * fall_gravity_multiplier`.
- **Ar**: aplica aceleração reduzida por `air_control`.
- **Stamina**: correr drena; pular drena se houver stamina mínima; recuperar quando não correndo. Sem stamina suficiente, Shift não aumenta velocidade. HUD expõe valor atual/máximo.

### 2. Canteiros interativos (world.gd / plot.gd)

Cada canteiro vira um `Node3D` com script `scripts/plot.gd` (ou classe interna clara) contendo:
- `state`: `EMPTY | GROWING | READY`
- `grow_time = 20.0`
- `timer`
- Área/proximidade: `Area3D` para detectar player próximo.
- API: `can_interact()`, `interact()`, `get_prompt()`, `is_ready()`

Estados visuais:
- **EMPTY**: terra/sulcos/base.
- **GROWING**: brotos pequenos; pode escalar levemente com progresso.
- **READY**: cultura cheia (reaproveitar variações visuais existentes por kind).

Interação (`E` / `interact`):
- vazio -> planta, inicia timer 20s.
- plantado -> sem ação, prompt “Crescendo...”.
- pronto -> colhe, incrementa contador global, volta a vazio.

### 3. HUD / Prompt (Main.tscn + script UI simples)

CanvasLayer com:
- **PromptLabel** (centro inferior): mostra prompt do plot mais próximo; oculto quando não houver.
- **HUD** (topo esquerdo): “Colheitas: X/3”, barra de stamina, mensagem “Objetivo concluído!” ao atingir 3.

Hint atualizado: incluir `E: interagir`.

### 4. Limites de mapa

Adicionar colisão invisível nas bordas da área jogável em `world.gd` (caixas/StaticBody3D finas), alinhada ao espaço útil do cenário. O jogador não deve sair facilmente para o vazio.

## Arquivos afetados

- `scripts/player.gd` - movimento polido, stamina, timers coyote/buffer, interação com plot próximo.
- `scripts/world.gd` - criar plots interativos, limite do mapa, sinal/consulta para HUD.
- `scripts/plot.gd` - novo; estado/crescimento/visual/prompt de cada canteiro.
- `scenes/Main.tscn` - HUD e prompt.
- `project.godot` - input action `interact` (E).

## Critérios de aceitação

- Pulo sai imediatamente (sem pausa).
- Apertar pulo pouco antes de aterrissar resulta em pulo (buffer).
- Apertar pulo logo após sair da borda resulta em pulo (coyote).
- Movimento acelera/desacelera suavemente.
- Cair parece mais pesado que subir.
- Shift drena stamina; stamina baixa impede correr.
- E planta em canteiro vazio, mostra crescendo, e colhe quando pronto.
- HUD mostra colheitas 0/3 até 3/3 e stamina.
- Jogador não consegue sair facilmente da área do mapa.

## Fora de escopo

Inventário, sementes, economia, save/load, som, NPCs, missões múltiplas, menu, combate.

## Riscos / notas

- `world.gd` é `@tool`; lógica de runtime (timer de crescimento) deve ser protegida para não bagunçar editor.
- Reaproveitar meshes dos canteiros exige cuidado ao limpar/reconstruir filhos.
- Stamina e interação devem usar nomes claros de actions do Input Map.