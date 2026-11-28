# Fazenda 3D low-poly — design do primeiro corte

Data: 2026-11-28

## Intenção e por quê

Fazer um jogo de fazenda com a alma do Stardew Valley, mas **vivido de dentro**: o jogador caminha em terceira pessoa num mundo 3D low-poly, com presença, gestos, luz e som do lugar. A motivação do parceiro é **imersão** — não é um tabuleiro 2D com gráficos 3D por cima. O que faz o jogo ser dele é a sensação de estar na fazenda, não a lista de sistemas.

O primeiro corte é um protótipo jogável e fiel a essa sensação, não o jogo completo.

## Objetivos

1. Andar livremente pela fazenda com uma câmera em terceira pessoa equilibrada: personagem visível de costas, caminho e horta à frente.
2. Trabalhar a terra **no mundo**, não por cliques em UI: preparar solo, plantar, regar e colher com uma ação contextual.
3. Pedir sementes por catálogo, pagar na hora e receber a entrega na manhã seguinte, numa caixa ao lado da casa.
4. Viver um ciclo de dia e noite com sono que avança o dia e salva o progresso.
5. Cuidar de galinhas: ração todo dia, ovos pela manhã, coleta e venda.
6. Ver a estação mudar (primavera → verão) em paleta, luz, sementes disponíveis e tempo de crescimento.
7. Fechar um loop completo e repetível: **pedir → receber → plantar → regar → colher → vender → cuidar das galinhas → dormir**.

## Não-objetivos

- Mineração, combate, casamento, romance, relacionamentos com vilarejos, festas.
- Interiores da casa e do galinheiro neste corte: a casa e o galinheiro são obstáculos externos; dormir acontece ao interagir com a porta da casa, e os ovos aparecem na entrada do galinheiro. Interiores ficam para a próxima etapa.
- Mais animais que galinhas; outono e inverno; multiplayer; celular; controle de gamepad.
- Exportar `.exe`, publicar em loja, backend ou contas online.
- Modelos 3D externos, texturas pintadas ou pipeline de assets pesado.

## Anti-objetivos (o que seria uma falha mesmo funcionando)

- O jogador sentir que está clicando em quadradinhos com um personagem 3D colado — câmera alta demais, ações por menu, sem peso nos movimentos.
- O jogador perder progresso, não entender por que uma cultura não cresceu ou ficar sem rumo depois da primeira colheita.
- O pedido de sementes ser confundido com missão de NPC: aqui é **loja com entrega**, não diálogo.

## Restrições

- Browser, TypeScript + Vite + Three.js. Node 26/npm 11 disponíveis; nenhum motor de jogo instalado.
- Toda a geometria é low-poly gerada por código (formas simples, `flatShading`), sem baixar modelos.
- Um único arquivo de save em `localStorage`, versionado; save corrompido ou de versão diferente é descartado com aviso.
- Cena pequena, alvo ~60 fps em notebook comum; usar poucos objetos e, se necessário, instâncias para plantações.
- Sem servidor: "entrega" é simulada pelo relógio do jogo.

## Abordagens consideradas

**A — Web com Three.js (escolhida).** O jogo roda no navegador e pode ser testado e ajustado em tempo real. Geometria procedural combinada com imersão; custo de teto de performance do browser e save local. É a única opção que permite iterar a sensação de câmera e movimento rapidamente, que é exatamente o ponto central do pedido.

**B — Godot 4 nativo.** Melhor para um produto distribuível (exporta Windows), mas exige instalar o motor, loop de iteração mais lento e preview menos direto. Fica como caminho futuro se o parceiro quiser um executável.

**C — Web primeiro, portar depois.** Valida o feeling e depois reescreve em Godot. Preserva o que deu certo, mas paga duas vezes pela implementação dos sistemas.

## Decisões já tomadas com o parceiro

- **Câmera:** opção B dos esboços — terceira pessoa equilibrada, seguindo atrás do personagem, com altura/distância moderadas. Ver o personagem e enxergar a horta ao mesmo tempo. Não é câmera de ombro, não é quase-top-down.
- **Estética:** low-poly, cores saturadas e acolhedoras, luz com sombras suaves e névoa leve para profundidade.
- **Pedidos de semente:** catálogo com compra e entrega. O pedido é pago imediatamente e chega numa caixa perto da casa na manhã seguinte; o jogador precisa buscar. Não há NPC de missão.
- **Galinhas:** por enquanto só galinhas, com ração, ovos e venda.
- **Corte:** primavera e verão primeiro; outono e inverno ficam para depois.

## Como o corte funciona

### Mundo e câmera

- Fazenda pequena, cerca de 20×20 m: casa, galinheiro, caixa de entrega, baú de venda e uma horta com 36 parcelas (grid 6×6) logo em frente à casa.
- O personagem anda livremente; as parcelas são superfícies no chão com as quais ele interage ao chegar perto.
- A câmera segue suavemente atrás. O jogador gira a câmera **arrastando o botão esquerdo do mouse sobre a cena**, com o cursor sempre visível; `Esc` fecha painéis e nunca é capturado pelo navegador. Colisão básica impede atravessar a casa/galinheiro.
- Movimento e ações têm animação procedural simples (balanço de pernas, inclinar do corpo ao usar ferramenta).

### Interação e tempo

- Ação contextual com `E` na parcela ou objeto mais próximo; a ferramenta/semente selecionada muda a ação.
- Um dia dura cerca de **8 minutos** reais, das 06:00 às 22:00. Ao chegar às 22:00, o jogador dorme automaticamente; interagir com a porta da casa antes disso também avança o dia.
- Dormir restaura energia, processa o crescimento das plantações regadas, gera ovos e aplica a entrega pendente.
- Há uma barra de energia simples: cada ação com ferramenta gasta um pouco; dormir restaura por completo. Comida fica de fora do corte.
- **Energia zero é um aviso, não uma armadilha:** ferramentas param de funcionar com uma mensagem curta, mas andar, interagir, vender, coletar ovos e dormir continuam disponíveis. Nunca é possível ficar preso longe da casa.

### Plantio

- Parcela vazia + enxada = solo preparado; solo preparado + semente = plantada, e **a semente é consumida**; planta + regador = regada no dia.
- A cada dormir, uma planta regada avança um estágio. Sem rega, não avança. No último estágio, `E` colhe e rende **um item de colheita vendável distinto** (cenoura, batata ou tomate), com o valor da tabela — não um reembolso de semente.
- Culturas iniciais (valores iniciais, ajustáveis):

| Cultura | Estação | Dias regados | Preço da semente | Venda |
|---|---|---|---|---|
| Cenoura | primavera | 3 | 12 | 35 |
| Batata | primavera | 4 | 20 | 60 |
| Tomate | verão | 5 | 30 | 90 |

### Catálogo e entrega

- Painel simples aberto com `B`: lista de sementes disponíveis na estação atual e de ração, com preço.
- Comprar debita o dinheiro na hora e cria um pedido pendente.
- No dormir seguinte, o pedido vira um pacote na caixa; `E` na caixa move os itens para o inventário.
- Venda acontece no baú: `E` abre uma lista de itens para vender, com confirmação e feedback de dinheiro.

### Galinhas

- Galinheiro com 2 galinhas no início. Cada galinha come 1 ração por dia.
- Interagir com o cocho com `E` consome ração do inventário e enche o cocho para o dia. Se houver ração suficiente ao dormir, cada galinha produz 1 ovo pela manhã; se não houver, não produz. A ração não ocupa slot da barra de ferramentas.
- Ovos aparecem na **entrada do galinheiro** (a porta é um objeto externo neste corte), são coletados com `E` e vendidos no baú.

### Estações

- 7 dias por estação neste corte. Dias 1–7: primavera; dias 8–14: verão.
- Ao terminar o verão, mostrar uma tela de resumo do corte e permitir continuar em verão (sem conteúdo de outono/inverno ainda).
- A virada de estação troca paleta do gramado/folhagem, cor e ângulo da luz, catálogo de sementes e duração do dia (verão um pouco mais longo).

### Save

- Chave `fazenda-save-v1`. Salvo ao dormir e ao confirmar um pedido.
- Estado salvo: dia, estação, hora, dinheiro, energia, inventário, estágio e rega de cada parcela, galinhas, ração, ovos no chão, pedidos pendentes.
- Carregar no arranque; se o save estiver inválido, começar jogo novo com aviso curto na tela.

### Controles previstos

`WASD` para andar · arrastar o botão esquerdo do mouse para girar a câmera · `E` para interagir · `1` enxada, `2` regador, `3` semente atual · roda do mouse para trocar o tipo de semente · `B` para abrir o catálogo · `Esc` para fechar painéis. Ração é consumida ao interagir com o cocho, sem slot próprio.

## O que fica para quem implementar

- Formas exatas, proporções, paletas, animações procedurais e acabamento da luz — o esboço fixou o enquadramento, não o visual final.
- Números finais de preços, dias de crescimento, duração do dia e quantidade de galinhas, dentro dos intervalos descritos.
- Estilo dos painéis de HUD/catálogo e os textos de interface.
- Áudio ambiente, passos e feedback de ações (desejável, mas não bloqueia o corte).
- Detalhes de performance (instanciamento, sombras seletivas) conforme a cena crescer.
- Conteúdo das próximas etapas: outono/inverno, mais animais, NPCs e vila.

## Como saber que o corte está pronto

Rodar `npm run dev`, abrir no navegador e completar sem travas: comprar sementes no catálogo → dormir na porta → buscar no pacote → preparar, plantar e regar uma parcela → dormir até colher → vender → dar ração no cocho, coletar e vender os ovos na entrada → virar para o verão → fechar e reabrir a aba e confirmar que o progresso voltou.
