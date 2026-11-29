# Personagem Low-Poly Refinado — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Substituir o agricultor de cubos empilhados por um personagem low-poly com silhueta, proporções e rosto melhores, mantendo paleta, colisão, hierarquia de nós e animação atuais.

**Architecture:** Toda a mudança fica em `scripts/player.gd`. Helpers privados geram `ArrayMesh` com vértices duplicados por face e normais facetados; `_build_character()` passa a compor essas malhas em vez de `BoxMesh`/`CylinderMesh`/`SphereMesh`. `_animate_walk()` e `_animate_idle_editor()` não são alterados — ellos continuam achando os mesmos nós pelo nome. Como não há binário do Godot nesta máquina, um teste Python stdlib lê o código-fonte e fixa o contrato; a checagem visual final acontece no editor do parceiro.

**Tech Stack:** Godot 4.7 / GDScript (`ArrayMesh`, `MeshInstance3D`, `StandardMaterial3D`), Python 3.12 (`unittest`, `re`, `pathlib`), Git.

**Spec:** `docs/superpowers/specs/2026-11-28-fazenda-personagem-lowpoly-design.md`

## Global Constraints

- Arquivo de produção modificado: **apenas `scripts/player.gd`**. Nenhuma nova cena, nenhum asset externo, nenhuma dependência.
- Manter `@tool` em `player.gd` e a chamada a `_build_character()` em `_ready()`.
- Manter os nomes de nós usados pela animação: `Visual`, `Body`, `Head`, `Hat`, `Backpack`, `LeftArm`, `RightArm`, `LeftLeg`, `RightLeg`.
- Manter a colisão de `scenes/Main.tscn`: `CapsuleShape3D` com `radius = 0.32` e `height = 1.45`.
- Manter a paleta: pele `Color(0.96, 0.80, 0.67)`, camisa `Color(0.24, 0.52, 0.84)`, macacão `Color(0.38, 0.32, 0.44)`, botas `Color(0.42, 0.27, 0.17)`, chapéu `Color(0.80, 0.58, 0.28)`, cabelo `Color(0.34, 0.23, 0.15)`.
- Manter a altura aproximada do personagem e a câmera em terceira pessoa existente.
- Normais facetados (um normal por face), nunca normais suaves compartilhados.
- Testes locais: `python -m unittest discover -s tests -v`, rodados na raiz do repositório.

## Review Focus

- **Preview no editor:** se `@tool` ou a chamada em `_ready()` sumir, o personagem não aparece no editor — fixado por `test_animation_hooks_unchanged` na Task 1.
- **Nós da animação:** se `LeftArm`/`RightArm`/`LeftLeg`/`RightLeg`/`Body`/`Head` mudarem de nome, braços e pernas param de se mover — fixado por `test_animation_hooks_unchanged` na Task 1.
- **Colisão e câmera:** se a silhueta nova ultrapassar a cápsula de raio `0.32` e altura `1.45`, o jogador enricia em objetos e a câmera enquadra mal — fixado por `test_collision_shape_unchanged` na Task 1 e pelas dimensões explícitas na Task 3.
- **Acabamento low-poly:** se os helpers usarem normais suaves, o personagem fica com aspecto plástico em vez de facetado — fixado por `test_flat_normals_are_per_face` na Task 2.
- **Identidade do agricultor:** se a paleta mudar, o personagem deixa de ser o do spec — fixado por `test_palette_preserved` na Task 1.

---

### Task 1: Contrato e teste de regressão

**Files:**
- Create: `tests/test_character_geometry.py`

**Interfaces:**
- Consumes: `scripts/player.gd` e `scenes/Main.tscn` como texto.
- Produces: módulo `tests.test_character_geometry` com `function_body(name: str) -> str`, `REQUIRED_NODES`, `PALETTE` e as classes `ContractTests` e `MeshHelperTests`. As classes e os nomes de testes são importados pelas tasks seguintes apenas via `python -m unittest discover`.

- [ ] **Step 1: Criar o teste que falha**

```python
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = (ROOT / "scripts" / "player.gd").read_text(encoding="utf-8-sig")
MAIN = (ROOT / "scenes" / "Main.tscn").read_text(encoding="utf-8-sig")

REQUIRED_NODES = (
    "Body", "Head", "Hat", "Backpack",
    "LeftArm", "RightArm", "LeftLeg", "RightLeg",
)
PALETTE = (
    "Color(0.96, 0.80, 0.67",
    "Color(0.24, 0.52, 0.84",
    "Color(0.38, 0.32, 0.44",
    "Color(0.42, 0.27, 0.17",
    "Color(0.80, 0.58, 0.28",
    "Color(0.34, 0.23, 0.15",
)


def function_body(name: str) -> str:
    match = re.search(rf"func {re.escape(name)}\([^\n]*\):\n((?:\t.*\n|\n)*)", PLAYER)
    if match is None:
        raise AssertionError(f"função {name} não encontrada")
    return match.group(1)


class ContractTests(unittest.TestCase):
    def test_required_animation_nodes_exist(self):
        body = function_body("_build_character")
        for node in REQUIRED_NODES:
            self.assertIn(f'name = "{node}"', body)

    def test_animation_hooks_unchanged(self):
        self.assertIn("@tool", PLAYER)
        self.assertIn("_build_character()", function_body("_ready"))
        for func in ("_animate_walk", "_animate_idle_editor"):
            body = function_body(func)
            for node in ("Body", "Head", "LeftArm", "RightArm", "LeftLeg", "RightLeg"):
                self.assertIn(f'"{node}"', body)

    def test_palette_preserved(self):
        for color in PALETTE:
            self.assertIn(color, PLAYER)

    def test_collision_shape_unchanged(self):
        self.assertIn("radius = 0.32", MAIN)
        self.assertIn("height = 1.45", MAIN)

    def test_character_builder_uses_no_boxes(self):
        body = function_body("_build_character")
        for stale in (
            r"(?<!\w)BoxMesh\.new\(\)",
            r"(?<!\w)_box\(",
            r"(?<!\w)_cyl\(",
            r"(?<!\w)_sphere\(",
        ):
            self.assertNotRegex(body, stale)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Rodar o teste e confirmar a falha esperada**

Run: `python -m unittest discover -s tests -v`
Expected: `test_character_builder_uses_no_boxes` FAIL (`Regex did not match` invertido: encontrou `_box(`), os outros quatro PASS.

- [ ] **Step 3: Commitar o contrato**

```bash
git add tests/test_character_geometry.py
git commit -m "test: lock character hierarchy, palette and animation contract"
```

---

### Task 2: Helpers de malha facetada

**Files:**
- Modify: `scripts/player.gd` (logo após `_sphere`, antes de `_build_character`)

**Interfaces:**
- Consumes: `_mat(color: Color, roughness: float = 0.82) -> StandardMaterial3D` (já existente em `player.gd`).
- Produces (todos privados, em `scripts/player.gd`):
  - `_flat_mesh(vertices: PackedVector3Array, faces: PackedInt32Array, color: Color, parent: Node3D, roughness: float = 0.82) -> MeshInstance3D` — monta `ArrayMesh` com `Mesh.PRIMITIVE_TRIANGLES`, duplicando os vértices de cada triângulo e calculando o normal por `cross(...).normalized()`; aplica `_mat` e `cast_shadow` ligado.
  - `_beveled_box(size: Vector3, pos: Vector3, color: Color, parent: Node3D, bevel: float = 0.035, rot := Vector3.ZERO, roughness: float = 0.82) -> MeshInstance3D`
  - `_faceted_sphere(radius: float, pos: Vector3, color: Color, parent: Node3D, segments: int = 10, rings: int = 6, scale := Vector3.ONE, roughness: float = 0.82) -> MeshInstance3D`
  - `_tapered_cyl(top_r: float, bot_r: float, h: float, pos: Vector3, color: Color, parent: Node3D, segments: int = 8, rot := Vector3.ZERO, roughness: float = 0.82) -> MeshInstance3D`

- [ ] **Step 1: Adicionar os testes dos helpers**

```python
class MeshHelperTests(unittest.TestCase):
    def test_flat_mesh_helper_exists(self):
        self.assertRegex(PLAYER, r"func _flat_mesh\([^\n]*\) -> MeshInstance3D:")
        body = function_body("_flat_mesh")
        self.assertIn("ArrayMesh.new()", body)
        self.assertIn("add_surface_from_arrays", body)
        self.assertIn("PRIMITIVE_TRIANGLES", body)

    def test_shape_helpers_call_flat_mesh(self):
        for helper in ("_beveled_box", "_faceted_sphere", "_tapered_cyl"):
            self.assertIn("_flat_mesh(", function_body(helper))

    def test_flat_normals_are_per_face(self):
        body = function_body("_flat_mesh")
        self.assertIn("cross(", body)
        self.assertIn("normalized()", body)
```

- [ ] **Step 2: Rodar os testes e confirmar a falha**

Run: `python -m unittest discover -s tests -v`
Expected: `MeshHelperTests` FAIL com "função _flat_mesh não encontrada"; `ContractTests.test_character_builder_uses_no_boxes` continua FAIL.

- [ ] **Step 3: Implementar os quatro helpers em `scripts/player.gd`**

Seguir exatamente as assinaturas da seção Interfaces. `_beveled_box`, `_faceted_sphere` e `_tapered_cyl` apenas geram vértices/índices e delegam a `_flat_mesh`; nenhum deles chama `_box`, `_cyl` ou `_sphere`. Toda malha recebe `material_override` via `_mat` e `cast_shadow` ligado.

- [ ] **Step 4: Rodar os testes e confirmar que os helpers passam**

Run: `python -m unittest discover -s tests -v`
Expected: todos os `MeshHelperTests` PASS; `test_character_builder_uses_no_boxes` ainda FAIL.

- [ ] **Step 5: Commitar os helpers**

```bash
git add scripts/player.gd tests/test_character_geometry.py
git commit -m "feat: add flat-shaded low-poly mesh helpers"
```

---

### Task 3: Reconstruir a silhueta do agricultor

**Files:**
- Modify: `scripts/player.gd:162-273` (`_build_character`)

**Interfaces:**
- Consumes: `_beveled_box`, `_faceted_sphere`, `_tapered_cyl` da Task 2; `_mat` existente; paleta e nomes de `Global Constraints`.
- Produces: `_build_character()` reescrito, com a mesma hierarquia de nós e sem nenhuma chamada a `_box`, `_cyl`, `_sphere` ou `BoxMesh.new()`.

- [ ] **Step 1: Reescrever `_build_character()` com as novas formas**

Substituir cada primitiva antiga por geometria facetada, preservando a ordem da hierarquia e os nomes dos nós:
- `Body`: tronco em `_beveled_box` com chanfro visível; ombros e quadris mais definidos; alças do macacão e bolso em `_beveled_box` fino; mochila em `_beveled_box` com aba.
- `Head`: `_faceted_sphere` achatada (aprox. `0.32` de largura, `0.30` de altura, `0.30` de profundidade) em vez de caixa; orelhas, nariz e boca pequenos em `_beveled_box`; sobrancelhas e olhos com brilho; cabelo em duas ou três fatias de `_faceted_sphere` achatadas cobrindo a parte de cima e a nuca.
- `Hat`: aba em `_tapered_cyl` baixa e copa em `_tapered_cyl` mais alta, com faixa vermelha fina.
- Braços e pernas: mangas e calças em `_tapered_cyl` de 8 segmentos (afuniladas), mãos em `_faceted_sphere` pequena, botas em `_beveled_box` com bico saliente.
- Proporções: pernas começando em `y = 0.48` e terminando perto de `y = 0.02`; torso começa em `y = 0.74`; altura total dentro da capsula de `1.45`.
- Manter todos os nós `Node3D` com os mesmos nomes (`Body`, `Head`, `Hat`, `Backpack`, `LeftArm`, `RightArm`, `LeftLeg`, `RightLeg`) e a limpeza inicial dos filhos de `visual`.

- [ ] **Step 2: Rodar a suíte completa**

Run: `python -m unittest discover -s tests -v`
Expected: 8 testes PASS, incluindo `test_character_builder_uses_no_boxes`.

- [ ] **Step 3: Checar dimensionamento e documento de apoio**

Conferir por leitura que nenhum vértice excede o raio `0.32` da capsula em X/Z em relação ao centro do personagem e que a altura máxima não passa de `1.45`. Ajustar os valores das formas se necessário e repetir o Step 2.

- [ ] **Step 4: Commitar a silhueta nova**

```bash
git add scripts/player.gd
git commit -m "feat: rebuild farmer with rounded faceted low-poly geometry"
```

- [ ] **Step 5: Entregar para checagem visual**

Avisar o parceiro para abrir `scenes/Main.tscn` no Godot 4.7, entrar no modo de jogo e conferir frente/costas, caminhada e idle. Registrar o feedback dele como novo trabalho, não como alteração automática deste plano.
