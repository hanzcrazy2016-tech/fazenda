import sys
p=r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text=open(p,encoding='utf-8').read()
old='[gd_scene format=3 uid="uid://bt4pw074s2lbc"]\n\n[ext_resource type="Script" uid="uid://clwcb30u8h2sa" path="res://scripts/world.gd" id="1_world"]\n[ext_resource type="Script" uid="uid://dfo8cf0m25whp" path="res://scripts/player.gd" id="2_player"]'
new='[gd_scene format=3 uid="uid://bt4pw074s2lbc"]\n\n[ext_resource type="Script" uid="uid://clwcb30u8h2sa" path="res://scripts/world.gd" id="1_world"]\n[ext_resource type="Script" uid="uid://dfo8cf0m25whp" path="res://scripts/player.gd" id="2_player"]\n[ext_resource type="Script" path="res://scripts/hud.gd" id="3_hud"]'
if old not in text:
    print('missing'); sys.exit(1)
text=text.replace(old,new)
old_canvas='[node name="CanvasLayer" type="CanvasLayer" parent="." unique_id=944756355]'
new_canvas='[node name="CanvasLayer" type="CanvasLayer" parent="." unique_id=944756355]\nscript = ExtResource("3_hud")'
if old_canvas not in text:
    print('missing canvas'); sys.exit(1)
text=text.replace(old_canvas,new_canvas)
open(p,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
