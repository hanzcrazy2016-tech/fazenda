class_name Inventory
extends RefCounted

# 8 slots: 0-3 sementes, 4-7 colheitas. Ordem: milho, feijão, alface, tomate.
const CROP_NAMES := ["Milho", "Feijão", "Alface", "Tomate"]
const CROP_COLORS := [
	Color(0.96, 0.84, 0.26),
	Color(0.42, 0.70, 0.30),
	Color(0.62, 0.90, 0.50),
	Color(0.92, 0.28, 0.22),
]
const SLOT_COUNT := 8
const STARTING_SEEDS := 3

var slots: Array[int] = []
var selected: int = 0
var open: bool = false

func _init() -> void:
	reset()

func reset() -> void:
	slots.clear()
	for _i in range(SLOT_COUNT):
		slots.append(0)
	for i in range(4):
		slots[i] = STARTING_SEEDS

static func is_seed_slot(index: int) -> bool:
	return index >= 0 and index < 4

static func kind_of_slot(index: int) -> int:
	if index < 0 or index >= SLOT_COUNT:
		return -1
	return index % 4

static func slot_name(index: int) -> String:
	if index < 0 or index >= SLOT_COUNT:
		return ""
	var k := kind_of_slot(index)
	var label: String = CROP_NAMES[k]
	return ("Semente de " if is_seed_slot(index) else "") + label

static func slot_color(index: int) -> Color:
	if index < 0 or index >= SLOT_COUNT:
		return Color.BLACK
	var c: Color = CROP_COLORS[kind_of_slot(index)]
	if is_seed_slot(index):
		return c.darkened(0.35)
	return c

func count(index: int) -> int:
	if index < 0 or index >= SLOT_COUNT:
		return 0
	return slots[index]

func seed_count(kind: int) -> int:
	if kind < 0 or kind > 3:
		return 0
	return slots[kind]

func add_seed(kind: int, amount: int = 1) -> void:
	if kind < 0 or kind > 3 or amount <= 0:
		return
	slots[kind] += amount

func add_harvest(kind: int, amount: int = 1) -> void:
	if kind < 0 or kind > 3 or amount <= 0:
		return
	slots[4 + kind] += amount

func consume_seed(kind: int) -> bool:
	if kind < 0 or kind > 3 or slots[kind] <= 0:
		return false
	slots[kind] -= 1
	return true

func select_slot(index: int) -> void:
	if index >= 0 and index < SLOT_COUNT:
		selected = index

func toggle() -> void:
	open = not open

func close() -> void:
	open = false
