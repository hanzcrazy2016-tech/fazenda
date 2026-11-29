# Personagem low-poly refinado — design curto

Data: 2026-11-28

## Intenção

Substituir a aparência de "boneco de bloco" do agricultor atual por um personagem low-poly com silhueta, proporções e rosto melhores, mantendo o estilo do jogo. O parceiro achou o personagem ruim **pelo visual de cubos empilhados**, não pela animação. Realismo anatômico está fora: o mundo (fazenda, galinhas, horta) continua blocky e o personagem não pode destoar dele.

## Objetivos

- Cabeça, tronco, braços e pernas com formas facetadas/arredondadas e chanfros, sem `BoxMesh` retos aparentes.
- Proporções mais humanas: cabeça menor que a atual (`0.36 x 0.34 x 0.32`), pernas relativamente mais longas, ombros e quadris definidos, mãos e pés com volume.
- Rosto legível de frente e de costas: olhos, sobrancelhas, nariz, cabelo com volume e penteado, chapéu de palha com aba.
- Manter a paleta atual (pele, camisa azul, macacão, botas, cabelo) e a altura aproximada, para não quebrar câmera e colisão.
- Manter a animação de caminhada/idle existente e o preview no editor (`@tool`).

## Não-objetivos / anti-objetivos

- Não virar realismo anatômico, nem adicionar texturas fotorrealistas.
- Não trocar o sistema de animação por rig/`AnimationTree`.
- Não depender de Blender ou de modelo de terceiros.

## Restrições

- Godot 4.7, GDScript, mudança concentrada em `scripts/player.gd`.
- Hierarquia e nomes preservados: `Visual/Body/Head/Hat/Backpack/LeftArm/RightArm/LeftLeg/RightLeg` — é isso que `_animate_walk()` e `_animate_idle_editor()` usam.
- `CapsuleShape3D` atual: raio `0.32`, altura `1.45` (`scenes/Main.tscn`). A silhueta nova deve continuar cabendo nela.
- Godot e Blender não estão no `PATH` desta máquina; a validação visual final acontece no editor do parceiro.

## Abordagens consideradas

1. **Geometria procedural em GDScript (escolhida).** Substituir os helpers `_box`, `_cyl` e `_sphere` por construtores de malha low-poly: caixa chanfrada, esfera facetada, conic/cápsula de poucos segmentos, fatias de cabelo. Reescrever `_build_character()` mantendo a hierarquia. Vantagens: um arquivo, animação intacta, resultado visível no editor na hora. Tradeoff: limitado ao que se gera por código; não há escultura manual.
2. **Modelo no Blender + GLB.** Acabamento melhor, mas exige Blender instalado, exportação/importação e reescrita da animação para `AnimationPlayer`/`AnimationTree`. Descartado pelo custo e por perder o preview `@tool` atual.
3. **Blockbench ou pack CC0 de terceiros.** Descartado: Blockbench é voxel (exatamente o problema) e um pack pronto não é o personagem do parceiro.

## Decisões do builder

- Normais facetados (vértices duplicados por face) para manter o look low-poly em vez de superfície lisa.
- Paleta e altura atuais preservadas; nenhum novo arquivo de cena.
- `_build_character()` continua com o mesmo nome e a mesma limpeza dos filhos de `visual`.
- Helpers privados novos ficam no próprio `scripts/player.gd`.

## A cargo da implementação

- Implementar os construtores de malha e a nova silhueta; validar sintaxe/GDScript com o que estiver disponível.
- Descrever ao parceiro como conferir o resultado no editor. Se o Godot não estiver disponível na máquina, avisar que a checagem visual depende dele abrir o projeto.
