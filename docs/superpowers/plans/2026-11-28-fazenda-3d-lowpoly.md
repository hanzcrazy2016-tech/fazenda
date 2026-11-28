# Fazenda 3D Low-Poly — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a playable browser vertical slice of an immersive low-poly 3D farm game: walk in third person, order seeds by catalog with next-morning delivery, farm, raise two chickens, and live through spring into summer with save on sleep.

**Architecture:** Pure state rules live in `src/state.ts` with no Three.js or DOM dependency, so all game logic is unit-testable. A Three.js layer (`world.ts`, `player.ts`, `camera.ts`) renders that state, a DOM overlay (`ui.ts`) handles HUD/panels, and `interaction.ts` translates player proximity plus hotbar selection into calls on the state functions. One plan covers all subsystems because they share a single state object and one save; splitting would produce software that cannot run on its own.

**Tech Stack:** TypeScript, Vite, Three.js, Vitest, plain CSS, `localStorage`.

**Spec:** `docs/superpowers/specs/2026-11-28-fazenda-3d-lowpoly-design.md`

## Global Constraints

- Browser only; TypeScript + Vite + Three.js. Node 26/npm 11 available; no game engine installed.
- All 3D geometry is low-poly generated in code (`flatShading`), no external models or textures.
- Save key is `fazenda-save-v1`; save is versioned, and an invalid or old-version save is discarded with a short on-screen notice.
- One day is ~8 real minutes in spring and ~9 in summer, 06:00 → 22:00; reaching 22:00 auto-sleeps; interacting with the house door also sleeps.
- 7 days per season: days 1–7 spring, days 8–14 summer; after summer show a summary and continue in summer.
- Farm ~20×20 m; 6×6 = 36 plots; house and coop are exterior obstacles only this slice (no interiors).
- 2 chickens at start; 1 feed per chicken per day; 1 egg per fed chicken each morning; eggs appear at the coop entrance.
- Crop table (exact): cenoura spring / 3 watered days / seed 12 / sale 35; batata spring / 4 / 20 / 60; tomate summer / 5 / 30 / 90.
- Camera: third-person balanced framing, left-button drag on canvas to orbit, cursor always visible, `Esc` closes panels and is never captured by pointer lock.
- Hotbar: `1` hoe, `2` watering can, `3` selected seed; mouse wheel cycles seed type; feed is consumed by interacting with the trough and has no hotbar slot.
- Energy zero blocks tool actions only with a short message; walking, interacting, selling, collecting eggs and sleeping always remain available.
- Planting consumes the seed; harvesting yields one distinct sellable crop item, never a seed refund.
- Acceptance sequence: order seeds → sleep at door → collect package → till/plant/water → sleep to harvest → sell → feed/collect/sell eggs → reach summer → reload tab and confirm progress returned.

## Review Focus

These are the failures the spec implies but no single feature test covers; each is pinned by the named test in its owning task.

1. Reloading after a night with a pending order and a half-grown crop must not lose growth or delivery — `tests/loop.test.ts` in Task 10.
2. Energy zero must not strand the player away from home: tools stop, but sleep and egg collection still work — `tests/state.test.ts` in Task 4.
3. The day-8 season change must swap the catalog and the day-15 end-of-slice must show the summary without softlocking — `tests/state.test.ts` in Task 4.
4. An unfed coop must lay no eggs, a fed coop exactly one per chicken, and feeding must consume real inventory — `tests/state.test.ts` in Task 4.
5. An order is paid immediately but delivered only the next morning, and the package can be collected only once — `tests/state.test.ts` in Task 3.

## File Structure

| File | Responsibility |
|---|---|
| `package.json`, `tsconfig.json`, `index.html`, `.gitignore`, `vite.config.ts` | Scaffold, scripts, dependency pins, ignored build/save artifacts |
| `src/config.ts` | All exact constants from the spec (prices, timings, counts, ranges) |
| `src/state.ts` | State types, initial state, all pure game rules |
| `src/save.ts` | Versioned serialization and `localStorage` read/write |
| `src/world.ts` | Plot/anchor layout math and Three.js scene construction |
| `src/camera.ts` | Pure camera-follow, yaw clamping and collision math |
| `src/player.ts` | Player mesh, keyboard movement, procedural animation, camera input |
| `src/interaction.ts` | Nearest-target selection and action dispatch into `state.ts` |
| `src/ui.ts` | Pure view-model builders and DOM HUD/catalog/sell panel |
| `src/style.css` | Overlay styling |
| `src/main.ts` | Bootstrap, clock, render loop, wiring between all layers |
| `tests/*.test.ts` | Vitest tests for pure logic and layout helpers |

---

### Task 1: Scaffold, config and state model

**Files:**
- Create: `package.json`, `tsconfig.json`, `index.html`, `vite.config.ts`, `.gitignore`
- Create: `src/config.ts`, `src/state.ts`
- Test: `tests/state.test.ts`
- Modify: repository root (initialize git)

**Interfaces:**
- Consumes: nothing.
- Produces: `CROPS`, `FEED_PRICE`, `EGG_SALE_PRICE`, `STARTING_GOLD`, `MAX_ENERGY`, `TOOL_ENERGY_COST`, `DAY_START_MINUTE`, `DAY_END_MINUTE`, `DAY_LENGTH_REAL_SECONDS`, `SUMMER_DAY_LENGTH_REAL_SECONDS`, `MINUTES_PER_REAL_SECOND`, `minutesPerRealSecond(season: Season): number`, `SEASON_LENGTH_DAYS`, `PLOT_COUNT`, `PLOT_GRID`, `STARTING_CHICKENS`, `INTERACTION_RANGE`, `TOOL_RANGE`, `SAVE_KEY`, `SAVE_VERSION` from `config.ts`; types `Season` and `CropKind` defined in `config.ts` and re-exported from `state.ts`, plus `ItemKind`, `Tool`, `Plot`, `Inventory`, `GameState`, `ActionResult` and `createInitialState()` from `state.ts`.

- [ ] **Step 1: Write the failing test**

```ts
// tests/state.test.ts
import { describe, it, expect } from 'vitest';
import { createInitialState } from '../src/state';
import { CROPS, PLOT_COUNT, STARTING_CHICKENS, STARTING_GOLD, MAX_ENERGY } from '../src/config';

describe('createInitialState', () => {
  it('starts a fresh spring farm with 36 empty plots and two chickens', () => {
    const s = createInitialState();
    expect(s.day).toBe(1);
    expect(s.season).toBe('primavera');
    expect(s.minuteOfDay).toBe(6 * 60);
    expect(s.gold).toBe(STARTING_GOLD);
    expect(s.energy).toBe(MAX_ENERGY);
    expect(s.plots).toHaveLength(PLOT_COUNT);
    expect(s.plots.every(p => !p.tilled && p.crop === null && p.growth === 0 && !p.watered)).toBe(true);
    expect(s.chickens).toBe(STARTING_CHICKENS);
    expect(s.inventory).toEqual({ cenoura: 0, batata: 0, tomate: 0, ovo: 0, racao: 0 });
    expect(s.selectedTool).toBe('enxada');
    expect(s.selectedSeed).toBe('cenoura');
    expect(Object.keys(CROPS)).toEqual(['cenoura', 'batata', 'tomate']);
  });
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npm test -- tests/state.test.ts`
Expected: FAIL — cannot resolve `../src/state` / `vitest` not found.

- [ ] **Step 3: Scaffold project and install dependencies**

`package.json` scripts: `dev` = `vite`, `build` = `tsc --noEmit && vite build`, `test` = `vitest run`, `test:watch` = `vitest`. Dependencies: `three`, `vite`, `vitest`, `typescript`, `@types/three`. `tsconfig.json`: target ES2022, module ESNext, moduleResolution Bundler, strict true, types `vite/client`. `index.html`: root `<div id="app">` and `<script type="module" src="/src/main.ts">`. `vite.config.ts`: minimal `export default defineConfig({})`. `.gitignore`: `node_modules/`, `dist/`, `.superpowers/`. Run `npm install`, then `git init`.

- [ ] **Step 4: Implement config and state model**

In `config.ts`, define `Season = 'primavera' | 'verao'` and `CropKind = keyof typeof CROPS`, with each `CROPS` entry shaped `{ season, days, seedPrice, salePrice, label }` and labels `Cenoura`, `Batata`, `Tomate`; export the constants listed in Interfaces with exactly the spec values, and re-export both types from `state.ts`; set `STARTING_GOLD = 100`, `EGG_SALE_PRICE = 25`, `FEED_PRICE = 10`, `MAX_ENERGY = 100`, `TOOL_ENERGY_COST = 4`, `INTERACTION_RANGE = 2`, `TOOL_RANGE = 1.3`, `SUMMER_DAY_LENGTH_REAL_SECONDS = 540`, `MINUTES_PER_REAL_SECOND = (DAY_END_MINUTE - DAY_START_MINUTE) / DAY_LENGTH_REAL_SECONDS` (= 2), and `minutesPerRealSecond(season: Season): number` returning spring from `DAY_LENGTH_REAL_SECONDS` and summer from `SUMMER_DAY_LENGTH_REAL_SECONDS`. In `state.ts`, define `Plot` as `{ tilled: boolean; crop: CropKind | null; growth: number; watered: boolean }`, `Inventory` as `Record<ItemKind, number>`, `GameState` as `{ day, season, minuteOfDay, gold, energy, inventory, plots, chickens, feedInTrough, eggsAtCoop, deliveryBox, pendingOrders, selectedTool, selectedSeed, finishedSlice, notice }`, `ActionResult` as `{ ok: boolean; state: GameState; message: string | null }`, and `createInitialState(): GameState`. Do not add other rules yet.

- [ ] **Step 5: Run test to verify it passes**

Run: `npm test -- tests/state.test.ts`
Expected: PASS.

- [ ] **Step 6: Commit**

```bash
git add package.json package-lock.json tsconfig.json index.html vite.config.ts .gitignore src/config.ts src/state.ts tests/state.test.ts
git commit -m "feat: scaffold Vite/Three project with config and initial game state"
```

---

### Task 2: Farming actions and growth

**Files:**
- Modify: `src/state.ts`
- Test: `tests/state.test.ts`

**Interfaces:**
- Consumes: `GameState`, `ActionResult`, `Plot`, `CropKind`, `Inventory` from Task 1; `CROPS`, `TOOL_ENERGY_COST` from `config.ts`.
- Produces: `isToolUsable(state: GameState): boolean`; `growPlots(plots: Plot[]): Plot[]`; `tillPlot(state: GameState, index: number): ActionResult`; `plantSeed(state: GameState, index: number, crop: CropKind): ActionResult`; `waterPlot(state: GameState, index: number): ActionResult`; `harvestPlot(state: GameState, index: number): ActionResult`.

- [ ] **Step 1: Write failing tests**

```ts
it('tills an empty plot and spends energy', () => {
  const s = { ...createInitialState(), energy: 10 };
  const r = tillPlot(s, 0);
  expect(r.ok).toBe(true);
  expect(r.state.plots[0].tilled).toBe(true);
  expect(r.state.energy).toBe(10 - TOOL_ENERGY_COST);
});

it('plants only a seed owned in inventory and consumes it', () => {
  const s = { ...createInitialState(), inventory: { ...createInitialState().inventory, cenoura: 2 } };
  const tilled = tillPlot(s, 0).state;
  const r = plantSeed(tilled, 0, 'cenoura');
  expect(r.ok).toBe(true);
  expect(r.state.plots[0].crop).toBe('cenoura');
  expect(r.state.inventory.cenoura).toBe(1);
});

it('grows only watered plots by one stage per night', () => {
  const s = createInitialState();
  const planted = plantSeed(tillPlot(s, 0).state, 0, 'cenoura').state;
  const watered = waterPlot(planted, 0).state;
  const next = growPlots(watered.plots);
  expect(next[0].growth).toBe(1);
  expect(next[0].watered).toBe(false);
  expect(growPlots(next)[0].growth).toBe(2);
  expect(growPlots(planted.plots)[0].growth).toBe(0);
});

it('harvests a mature crop into a sellable item without refunding the seed', () => {
  const s = createInitialState();
  let p = plantSeed(tillPlot(s, 0).state, 0, 'cenoura').state;
  p = waterPlot(p, 0).state;
  const mature = { ...p, plots: p.plots.map((plot, i) => i === 0 ? { ...plot, growth: CROPS.cenoura.days } : plot) };
  const r = harvestPlot(mature, 0);
  expect(r.ok).toBe(true);
  expect(r.state.inventory.cenoura).toBe(1);
  expect(r.state.plots[0]).toEqual({ tilled: false, crop: null, growth: 0, watered: false });
});

it('blocks tools at zero energy but keeps state intact', () => {
  const s = { ...createInitialState(), energy: 0 };
  expect(isToolUsable(s)).toBe(false);
  const r = tillPlot(s, 0);
  expect(r.ok).toBe(false);
  expect(r.state.plots[0].tilled).toBe(false);
  expect(r.message).toBe('Sem energia. Vá dormir.');
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npm test -- tests/state.test.ts`
Expected: FAIL — `tillPlot` is not exported.

- [ ] **Step 3: Implement farming rules**

Each action returns a new state (never mutates input), checks `isToolUsable` for tool actions, spends `TOOL_ENERGY_COST`, and returns `message: 'Sem energia. Vá dormir.'` when blocked. `plantSeed` requires `tilled`, empty plot, owned seed, and current-season crop; `harvestPlot` requires `growth >= CROPS[crop].days` and works regardless of selected tool. `growPlots` increments growth only when `crop !== null && watered && growth < CROPS[crop].days`, then clears `watered`.

- [ ] **Step 4: Run test to verify it passes**

Run: `npm test -- tests/state.test.ts`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/state.ts tests/state.test.ts
git commit -m "feat: add farming actions, growth and energy rules"
```

---

### Task 3: Catalog, delivery and selling

**Files:**
- Modify: `src/state.ts`
- Test: `tests/state.test.ts`

**Interfaces:**
- Consumes: `ActionResult`, `GameState`, `Inventory`, `ItemKind` from Task 1; `CROPS`, `FEED_PRICE`, `EGG_SALE_PRICE` from `config.ts`.
- Produces: `itemPrice(item: ItemKind): number | null`; `placeOrder(state: GameState, item: ItemKind, quantity: number): ActionResult`; `deliverOrdersOnSleep(state: GameState): GameState`; `collectDelivery(state: GameState): ActionResult`; `sellItem(state: GameState, item: ItemKind, quantity: number): ActionResult`.

- [ ] **Step 1: Write failing tests**

```ts
it('order pays immediately, delivers on sleep, and collects once', () => {
  const s = createInitialState();
  const ordered = placeOrder(s, 'cenoura', 2);
  expect(ordered.ok).toBe(true);
  expect(ordered.state.gold).toBe(STARTING_GOLD - 2 * CROPS.cenoura.seedPrice);
  expect(ordered.state.pendingOrders).toEqual([{ item: 'cenoura', quantity: 2 }]);
  expect(ordered.state.deliveryBox.cenoura).toBe(0);

  const morning = deliverOrdersOnSleep(ordered.state);
  expect(morning.pendingOrders).toEqual([]);
  expect(morning.deliveryBox.cenoura).toBe(2);

  const collected = collectDelivery(morning);
  expect(collected.ok).toBe(true);
  expect(collected.state.inventory.cenoura).toBe(2);
  expect(collected.state.deliveryBox.cenoura).toBe(0);
  expect(collectDelivery(collected.state).ok).toBe(false);
});

it('rejects an order the player cannot afford', () => {
  const s = { ...createInitialState(), gold: 5 };
  const r = placeOrder(s, 'cenoura', 1);
  expect(r.ok).toBe(false);
  expect(r.state.gold).toBe(5);
});

it('sells crops and eggs but never feed', () => {
  const s = { ...createInitialState(), inventory: { ...createInitialState().inventory, cenoura: 2, ovo: 3, racao: 4 } };
  const sold = sellItem(s, 'cenoura', 2);
  expect(sold.ok).toBe(true);
  expect(sold.state.gold).toBe(STARTING_GOLD + 2 * CROPS.cenoura.salePrice);
  expect(sold.state.inventory.cenoura).toBe(0);
  expect(sellItem(s, 'ovo', 1).state.gold).toBe(STARTING_GOLD + EGG_SALE_PRICE);
  expect(sellItem(s, 'racao', 1).ok).toBe(false);
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npm test -- tests/state.test.ts`
Expected: FAIL — `placeOrder` is not exported.

- [ ] **Step 3: Implement economy rules**

`itemPrice` returns seed price for crops, `FEED_PRICE` for `racao`, `EGG_SALE_PRICE` for `ovo`. `placeOrder` requires `quantity > 0` and enough gold, deducts `price * quantity`, appends to `pendingOrders`. `deliverOrdersOnSleep` moves all pending quantities into `deliveryBox` and clears the list. `collectDelivery` moves all box contents into inventory and empties the box; returns `ok: false` with message `'Caixa vazia.'` when nothing is there. `sellItem` requires a crop or ovo, owned quantity, and adds `salePrice * quantity`.

- [ ] **Step 4: Run test to verify it passes**

Run: `npm test -- tests/state.test.ts`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/state.ts tests/state.test.ts
git commit -m "feat: add seed catalog, next-day delivery and selling"
```

---

### Task 4: Chickens, clock, seasons and sleep

**Files:**
- Modify: `src/state.ts`
- Test: `tests/state.test.ts`

**Interfaces:**
- Consumes: all Task 1–3 exports; `DAY_START_MINUTE`, `DAY_END_MINUTE`, `SEASON_LENGTH_DAYS`, `MINUTES_PER_REAL_SECOND` from `config.ts`.
- Produces: `seasonForDay(day: number): Season`; `feedChickens(state: GameState): ActionResult`; `collectEggs(state: GameState): ActionResult`; `sleep(state: GameState): ActionResult`; `advanceTime(state: GameState, minutes: number): ActionResult`; `catalogItems(state: GameState): Array<{ item: ItemKind; label: string; price: number }>`.

- [ ] **Step 1: Write failing tests**

```ts
it('feeds all chickens from inventory and lays one egg each on sleep', () => {
  const s = { ...createInitialState(), inventory: { ...createInitialState().inventory, racao: 3 } };
  const fed = feedChickens(s);
  expect(fed.ok).toBe(true);
  expect(fed.state.inventory.racao).toBe(1);
  expect(fed.state.feedInTrough).toBe(2);
  const morning = sleep(fed.state);
  expect(morning.state.eggsAtCoop).toBe(2);
  expect(morning.state.feedInTrough).toBe(0);
  expect(morning.state.day).toBe(2);
  expect(morning.state.minuteOfDay).toBe(6 * 60);
  expect(morning.state.energy).toBe(MAX_ENERGY);
});

it('unfed chickens lay no eggs', () => {
  const r = sleep(createInitialState());
  expect(r.state.eggsAtCoop).toBe(0);
});

it('zero energy blocks tools but sleep and egg collection still work', () => {
  const s = { ...createInitialState(), energy: 0, eggsAtCoop: 1 };
  expect(tillPlot(s, 0).ok).toBe(false);
  expect(collectEggs(s).ok).toBe(true);
  expect(sleep(s).ok).toBe(true);
  expect(sleep(s).state.energy).toBe(MAX_ENERGY);
});

it('day 8 switches season and swaps the catalog', () => {
  const summer = seasonForDay(8);
  expect(summer).toBe('verao');
  const rows = catalogItems({ ...createInitialState(), day: 8, season: summer });
  expect(rows.map(r => r.item)).toContain('tomate');
  expect(rows.map(r => r.item)).not.toContain('cenoura');
});

it('finishing summer shows the summary and continues without softlock', () => {
  const last = { ...createInitialState(), day: 14, season: 'verao' as const };
  const r = sleep(last);
  expect(r.state.day).toBe(15);
  expect(r.state.season).toBe('verao');
  expect(r.state.finishedSlice).toBe(true);
  expect(r.message).toMatch(/corte/i);
});

it('auto-sleeps at 22:00', () => {
  const s = { ...createInitialState(), minuteOfDay: 22 * 60 - 1 };
  const r = advanceTime(s, 2);
  expect(r.state.day).toBe(2);
  expect(r.state.minuteOfDay).toBe(6 * 60);
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npm test -- tests/state.test.ts`
Expected: FAIL — `feedChickens` / `sleep` are not exported.

- [ ] **Step 3: Implement clock, chickens, seasons and sleep**

`seasonForDay` returns `'primavera'` for `day <= SEASON_LENGTH_DAYS`, otherwise `'verao'`. `feedChickens` requires `inventory.racao >= chickens`, spends that many and sets `feedInTrough = chickens`. `collectEggs` moves `eggsAtCoop` into `inventory.ovo` and zeroes the counter. `sleep` composes existing rules in this order: `growPlots`, eggs from trough (consume trough), `deliverOrdersOnSleep`, day+1, `minuteOfDay = DAY_START_MINUTE`, `energy = MAX_ENERGY`, `season = seasonForDay(day)`, `finishedSlice = day > 2 * SEASON_LENGTH_DAYS`, notice when the slice ends. `advanceTime` adds minutes and calls `sleep` when `minuteOfDay >= DAY_END_MINUTE`. `catalogItems` lists crops whose `season` matches plus `racao`.

- [ ] **Step 4: Run test to verify it passes**

Run: `npm test -- tests/state.test.ts`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/state.ts tests/state.test.ts
git commit -m "feat: add day cycle, chickens, seasons and sleep transition"
```

---

### Task 5: Versioned save and load

**Files:**
- Create: `src/save.ts`, `tests/save.test.ts`

**Interfaces:**
- Consumes: `GameState` from Task 1; `SAVE_KEY`, `SAVE_VERSION` from `config.ts`.
- Produces: `serializeGame(state: GameState): string`; `deserializeGame(raw: string): GameState | null`; `saveGame(state: GameState, storage?: Storage): void`; `loadGame(storage?: Storage): GameState | null`.

- [ ] **Step 1: Write failing tests**

```ts
it('round-trips a game state', () => {
  const s = { ...createInitialState(), gold: 77, day: 4 };
  expect(deserializeGame(serializeGame(s))).toEqual(s);
});

it('rejects malformed JSON and old save versions', () => {
  expect(deserializeGame('{')).toBeNull();
  expect(deserializeGame(JSON.stringify({ version: SAVE_VERSION - 1, state: createInitialState() }))).toBeNull();
});

it('saves under the spec key and loads it back', () => {
  const storage = createMemoryStorage();
  const s = { ...createInitialState(), gold: 42 };
  saveGame(s, storage);
  expect(storage.getItem(SAVE_KEY)).not.toBeNull();
  expect(loadGame(storage)?.gold).toBe(42);
});
```

`createMemoryStorage()` is a small in-test `Storage` stub with `getItem/setItem/removeItem/clear/key/length`.

- [ ] **Step 2: Run test to verify it fails**

Run: `npm test -- tests/save.test.ts`
Expected: FAIL — cannot resolve `../src/save`.

- [ ] **Step 3: Implement save module**

Serialize as `{ version: SAVE_VERSION, state }`. `deserializeGame` parses, checks `version === SAVE_VERSION`, checks minimal shape (`day`, `season`, `plots` array of length 36, `inventory` object), and returns `null` otherwise. `saveGame`/`loadGame` default to `globalThis.localStorage`; `loadGame` returns `null` when no key exists.

- [ ] **Step 4: Run test to verify it passes**

Run: `npm test -- tests/save.test.ts`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/save.ts tests/save.test.ts
git commit -m "feat: add versioned localStorage save"
```

---

### Task 6: Low-poly world and layout helpers

**Files:**
- Create: `src/world.ts`, `tests/world.test.ts`

**Interfaces:**
- Consumes: `GameState` from Task 1; `CROPS` from `config.ts`.
- Produces: `PLOT_GRID`, `PLOT_COUNT` re-exported; `plotWorldPosition(index: number): { x: number; z: number }`; `INTERACTABLE_ANCHORS: Record<'houseDoor' | 'coopEntrance' | 'deliveryBox' | 'sellCrate' | 'trough', { x: number; z: number }>`; `seasonPalette(season: Season): { ground: number; sky: number; light: number }`; `createWorld(state: GameState): THREE.Group`; `updateWorldPlots(group: THREE.Group, state: GameState): void`; `applySeason(group: THREE.Group, season: Season): void`.

- [ ] **Step 1: Write failing tests**

```ts
it('lays out a 6x6 plot grid with distinct, evenly spaced positions', () => {
  const a = plotWorldPosition(0);
  const b = plotWorldPosition(1);
  const last = plotWorldPosition(PLOT_COUNT - 1);
  expect(a).not.toEqual(b);
  expect(b.x - a.x).toBeCloseTo(1.2);
  expect(last.z).toBeGreaterThan(a.z);
});

it('exposes five distinct interactable anchors', () => {
  const values = Object.values(INTERACTABLE_ANCHORS);
  expect(values).toHaveLength(5);
  expect(new Set(values.map(v => `${v.x},${v.z}`)).size).toBe(5);
});

it('gives spring and summer different palettes', () => {
  expect(seasonPalette('primavera')).not.toEqual(seasonPalette('verao'));
  expect(Object.keys(seasonPalette('verao'))).toEqual(['ground', 'sky', 'light']);
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npm test -- tests/world.test.ts`
Expected: FAIL — cannot resolve `../src/world`.

- [ ] **Step 3: Implement world layout and scene**

`plotWorldPosition` maps index to grid coordinates with `1.2` m spacing, centered in front of the house at `z = 0`. Anchors: house door at `(-4, 0)`, coop entrance at `(6, 2)`, delivery box at `(-3, 2)`, sell crate at `(3, 2)`, trough at `(7, 2)`. `createWorld` builds a 20×20 ground plane, house, coop, box, crate, trees, a directional light with soft shadows, fog, and 36 plot meshes using `MeshLambertMaterial({ flatShading: true })`. `updateWorldPlots` recolors/rebuilds crop meshes from `state.plots` (bare soil, sprout, growing, mature) using simple cones/cubes. `seasonPalette` returns hex colors per season; `applySeason` applies them to the ground, fog and directional light.

- [ ] **Step 4: Run test to verify it passes**

Run: `npm test -- tests/world.test.ts`
Expected: PASS.

- [ ] **Step 5: Verify visually**

Run: `npm run dev`, open the served URL, confirm ground/house/coop/plot grid are visible with a tilted third-person-ready view. Run `npm run build` and expect success.

- [ ] **Step 6: Commit**

```bash
git add src/world.ts tests/world.test.ts
git commit -m "feat: build low-poly farm scene and plot layout helpers"
```

---

### Task 7: Player, collision and follow camera

**Files:**
- Create: `src/camera.ts`, `src/player.ts`, `tests/camera.test.ts`

**Interfaces:**
- Consumes: `INTERACTABLE_ANCHORS` from `world.ts`; `Camera` and `Scene` from Three.js.
- Produces: `followCameraPosition(x: number, z: number, yaw: number, distance?: number, height?: number): { x: number; y: number; z: number }`; `clampCameraYaw(yaw: number): number`; `resolveCollision(x: number, z: number): { x: number; z: number }`; `createPlayer(scene: THREE.Scene): { group: THREE.Group; update(dt: number, keys: Set<string>, paused: boolean): void; position: THREE.Vector3 }`.

- [ ] **Step 1: Write failing tests**

```ts
it('places the camera behind the player at yaw zero', () => {
  const c = followCameraPosition(0, 0, 0, 5, 2.6);
  expect(c.x).toBeCloseTo(0);
  expect(c.y).toBeCloseTo(2.6);
  expect(c.z).toBeCloseTo(5);
});

it('keeps yaw in [-PI, PI]', () => {
  expect(clampCameraYaw(Math.PI * 3)).toBeCloseTo(Math.PI);
});

it('blocks walking into the house rectangle', () => {
  const p = resolveCollision(-4, 0);
  expect(Math.abs(p.x)).toBeGreaterThan(2);
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npm test -- tests/camera.test.ts`
Expected: FAIL — cannot resolve `../src/camera`.

- [ ] **Step 3: Implement camera math and player controller**

`followCameraPosition` uses `sin/cos(yaw)` with default distance `5` and height `2.6`; `clampCameraYaw` wraps with modulo. `resolveCollision` pushes the player out of two axis-aligned rectangles approximating the house and coop, plus the 20×20 boundary, moving along the axis of smallest penetration. `createPlayer` builds a low-poly humanoid (box torso, sphere head, straw hat cone, two legs) and moves at `3.5 m/s` with WASD, swings legs while walking, leans on tool use, and exposes mutable `position`. Left-button drag on the canvas adjusts yaw; no pointer lock.

- [ ] **Step 4: Run test to verify it passes**

Run: `npm test -- tests/camera.test.ts`
Expected: PASS.

- [ ] **Step 5: Verify visually**

Run `npm run dev`; confirm WASD moves the character, left-drag orbits smoothly, the cursor stays visible, and the house/coop cannot be entered. Run `npm run build` and expect success.

- [ ] **Step 6: Commit**

```bash
git add src/camera.ts src/player.ts tests/camera.test.ts
git commit -m "feat: add third-person movement, collision and follow camera"
```

---

### Task 8: Interaction targeting and dispatch

**Files:**
- Create: `src/interaction.ts`, `tests/interaction.test.ts`

**Interfaces:**
- Consumes: `GameState`, `ActionResult`, `Plot` from `state.ts`; `INTERACTABLE_ANCHORS` and `plotWorldPosition` from `world.ts`; state actions from Tasks 2–4.
- Produces: `type InteractionTarget = { kind: 'plot'; index: number } | { kind: 'object'; id: keyof typeof INTERACTABLE_ANCHORS }`; `nearestPlot(x: number, z: number): number | null`; `nearestObject(x: number, z: number): keyof typeof INTERACTABLE_ANCHORS | null`; `performInteraction(state: GameState, target: InteractionTarget): ActionResult`.

- [ ] **Step 1: Write failing tests**

```ts
it('finds the nearest plot only within tool range', () => {
  const a = plotWorldPosition(0);
  expect(nearestPlot(a.x, a.z)).toBe(0);
  expect(nearestPlot(a.x + 5, a.z + 5)).toBeNull();
});

it('finds the closest object anchor', () => {
  const door = INTERACTABLE_ANCHORS.houseDoor;
  expect(nearestObject(door.x, door.z + 0.5)).toBe('houseDoor');
});

it('dispatches plot actions based on selection, harvesting first', () => {
  const s = createInitialState();
  const plot = { kind: 'plot' as const, index: 0 };
  expect(performInteraction(s, plot).state.plots[0].tilled).toBe(true);
  const seeded = { ...tillPlot(s, 0).state, inventory: { ...s.inventory, cenoura: 1 }, selectedTool: 'semente' as const };
  const planted = performInteraction(seeded, plot);
  expect(planted.state.plots[0].crop).toBe('cenoura');
  expect(planted.state.inventory.cenoura).toBe(0);
});

it('dispatches object interactions', () => {
  const s = { ...createInitialState(), eggsAtCoop: 1 };
  const eggs = performInteraction(s, { kind: 'object', id: 'coopEntrance' });
  expect(eggs.state.inventory.ovo).toBe(1);
  expect(performInteraction(s, { kind: 'object', id: 'houseDoor' }).state.day).toBe(2);
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npm test -- tests/interaction.test.ts`
Expected: FAIL — cannot resolve `../src/interaction`.

- [ ] **Step 3: Implement targeting and dispatch**

`nearestPlot` uses squared distance and `TOOL_RANGE`; `nearestObject` uses `INTERACTION_RANGE`. `performInteraction` prioritizes harvest when the plot crop is mature; otherwise uses `state.selectedTool` (`enxada` → `tillPlot`, `regador` → `waterPlot`, `semente` → `plantSeed` with `selectedSeed`). Objects dispatch: `houseDoor` → `sleep`, `coopEntrance` → `collectEggs`, `deliveryBox` → `collectDelivery`, `trough` → `feedChickens`, `sellCrate` → returns `ok: true` with message `'sell'` so the UI can open the sell panel.

- [ ] **Step 4: Run test to verify it passes**

Run: `npm test -- tests/interaction.test.ts`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/interaction.ts tests/interaction.test.ts
git commit -m "feat: add proximity targeting and action dispatch"
```

---

### Task 9: HUD, catalog and sell panel

**Files:**
- Create: `src/ui.ts`, `src/style.css`, `tests/ui.test.ts`

**Interfaces:**
- Consumes: `GameState`, `Inventory`, `ItemKind` from `state.ts`; `catalogItems`, `itemPrice` from `state.ts`; `CROPS` from `config.ts`.
- Produces: `hudModel(state: GameState): { day: number; seasonLabel: string; clock: string; gold: number; energy: number; tool: string; seed: string; inventory: Inventory }`; `catalogRows(state: GameState): Array<{ item: ItemKind; label: string; price: number }>`; `sellRows(state: GameState): Array<{ item: ItemKind; label: string; quantity: number; unitPrice: number }>`; `createUI(root: HTMLElement, callbacks: { onOrder(item: ItemKind, quantity: number): void; onSell(item: ItemKind): void }): { render(state: GameState): void; openCatalog(state: GameState): void; openSell(state: GameState): void; closePanels(): void; notice(text: string): void }`.

- [ ] **Step 1: Write failing tests**

```ts
it('formats the HUD clock and labels', () => {
  const s = { ...createInitialState(), gold: 55, energy: 80, minuteOfDay: 6 * 60 + 30 };
  const m = hudModel(s);
  expect(m.day).toBe(1);
  expect(m.seasonLabel).toBe('Primavera');
  expect(m.clock).toBe('06:30');
  expect(m.gold).toBe(55);
  expect(m.energy).toBe(80);
});

it('lists only in-season seeds plus feed in the catalog', () => {
  expect(catalogRows(createInitialState()).map(r => r.item)).toEqual(['cenoura', 'batata', 'racao']);
  expect(catalogRows({ ...createInitialState(), season: 'verao' }).map(r => r.item)).toEqual(['tomate', 'racao']);
});

it('never offers feed for sale', () => {
  const s = { ...createInitialState(), inventory: { ...createInitialState().inventory, racao: 5, ovo: 2 } };
  expect(sellRows(s).map(r => r.item)).not.toContain('racao');
  expect(sellRows(s).map(r => r.item)).toContain('ovo');
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npm test -- tests/ui.test.ts`
Expected: FAIL — cannot resolve `../src/ui`.

- [ ] **Step 3: Implement view models and DOM overlay**

`clock` formats `minuteOfDay` as zero-padded `HH:MM`; `seasonLabel` maps `primavera`→`Primavera`, `verao`→`Verão`. `catalogRows` delegates to `catalogItems`. `sellRows` includes crops and eggs with quantity > 0 and their unit sale price. `createUI` builds a top HUD bar, a bottom hotbar, a catalog panel with buy buttons and quantity 1, a sell panel, and a transient notice line; `render` updates text from the model, and callbacks emit orders/sales.

- [ ] **Step 4: Run test to verify it passes**

Run: `npm test -- tests/ui.test.ts`
Expected: PASS.

- [ ] **Step 5: Verify visually**

Run `npm run dev`; confirm HUD shows day/season/clock/gold/energy, `B` opens a catalog with spring seeds and feed, and the sell panel lists only owned sellable items. Run `npm run build` and expect success.

- [ ] **Step 6: Commit**

```bash
git add src/ui.ts src/style.css tests/ui.test.ts
git commit -m "feat: add HUD, catalog and sell panel"
```

---

### Task 10: Wire the game loop and verify the full slice

**Files:**
- Create: `src/clock.ts`
- Modify: `src/main.ts` (create if absent)
- Create: `tests/loop.test.ts`

**Interfaces:**
- Consumes: `createWorld`, `updateWorldPlots`, `applySeason` from `world.ts`; `createPlayer` from `player.ts`; `followCameraPosition`, `resolveCollision` from `camera.ts`; `nearestPlot`, `nearestObject`, `performInteraction` from `interaction.ts`; `createUI` from `ui.ts`; `loadGame`, `saveGame` from `save.ts`; all state actions from Tasks 2–4; `minutesPerRealSecond` from `config.ts`.
- Produces: `tick(state: GameState, realSeconds: number, paused: boolean): ActionResult` from `clock.ts`; the runnable game.

- [ ] **Step 1: Write failing clock and end-to-end tests**

```ts
it('pauses the clock while a panel is open and advances it otherwise', () => {
  const s = createInitialState();
  expect(tick(s, 10, true).state.minuteOfDay).toBe(6 * 60);
  const running = tick(s, 10, false);
  expect(running.state.minuteOfDay).toBe(6 * 60 + 10 * minutesPerRealSecond('primavera'));
  const summer = tick({ ...s, season: 'verao' }, 10, false);
  expect(summer.state.minuteOfDay).toBeCloseTo(6 * 60 + 10 * minutesPerRealSecond('verao'));
});

it('completes order → delivery → harvest → sale → eggs → summer and survives reload', () => {
  let s = createInitialState();
  s = placeOrder(s, 'cenoura', 1).state;
  s = sleep(s).state;
  s = collectDelivery(s).state;
  s = tillPlot(s, 0).state;
  s = plantSeed(s, 0, 'cenoura').state;
  s = waterPlot(s, 0).state;
  for (let i = 0; i < CROPS.cenoura.days; i++) s = sleep(s).state;
  s = harvestPlot(s, 0).state;
  s = sellItem(s, 'cenoura', 1).state;

  s = placeOrder(s, 'racao', 2).state;
  s = sleep(s).state;
  s = collectDelivery(s).state;
  s = feedChickens(s).state;
  s = sleep(s).state;
  s = collectEggs(s).state;
  s = sellItem(s, 'ovo', 2).state;

  while (s.day < 8) s = sleep(s).state;
  expect(s.season).toBe('verao');
  expect(catalogItems(s).map(r => r.item)).toContain('tomate');
  expect(deserializeGame(serializeGame(s))).toEqual(s);
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npm test -- tests/loop.test.ts`
Expected: FAIL — cannot resolve `../src/clock`.

- [ ] **Step 3: Implement clock helper and wire bootstrap**

In `src/clock.ts`, `tick` returns the state unchanged when `paused`, otherwise calls `advanceTime(state, realSeconds * minutesPerRealSecond(state.season))`. In `src/main.ts`: create renderer, scene, perspective camera, `createWorld`, `createPlayer`, `createUI`. Load `loadGame()` at start, else `createInitialState()`; show a short notice if an invalid save was discarded. On each animation frame, call `tick(state, dt, panelOpen)`; update player, camera (`followCameraPosition`, then `lookAt`), world plots, `applySeason` when the season changes, and UI. On `E`, resolve `nearestPlot`/`nearestObject`, call `performInteraction`, and if message is `'sell'` open the sell panel; call `saveGame` after a successful order and after any resulting sleep. Bind `B`, `Esc`, `1`/`2`/`3`, wheel and left-drag. Ensure DOM panels capture pointer events so dragging over them does not orbit.

- [ ] **Step 4: Run all tests and build**

Run: `npm test && npm run build`
Expected: all tests PASS; build succeeds with no TypeScript errors.

- [ ] **Step 5: Manual acceptance in browser**

Run `npm run dev` and execute the spec's acceptance sequence verbatim: order seeds → sleep at door → collect package → till/plant/water → sleep to harvest → sell → feed/collect/sell eggs → reach summer → reload tab and confirm progress returned. Also confirm energy-zero message does not block walking or sleeping.

- [ ] **Step 6: Commit**

```bash
git add src/clock.ts src/main.ts tests/loop.test.ts
git commit -m "feat: wire game loop and verify full playable slice"
```
