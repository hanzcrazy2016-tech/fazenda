import sys
p=r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text=open(p,encoding='utf-8').read()
old='[ext_resource type="Script" uid="uid://clwcb30u8h2sa" path="res://scripts/world.gd" id="1_world"]\n[ext_resource type="Script" uid="uid://dfo8cf0m25whp" path="res://scripts/player.gd" id="2_player"]'
new='[ext_resource type="Script" uid="uid://clwcb30u8h2sa" path="res://scripts/world.gd" id="1_world"]\n[ext_resource type="Script" uid="uid://dfo8cf0m25whp" path="res://scripts/player.gd" id="2_player"]\n[ext_resource type="Script" path="res://scripts/hud.gd" id="3_hud"]'
if old in text and 'id="3_hud"' not in text:
    text=text.replace(old,new)
    open(p,'w',encoding='utf-8',newline='\n').write(text)
    print('fixed')
else:
    print('already or missing')
