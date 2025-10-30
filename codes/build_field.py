import numpy as np #数学
import os, sys
from reportlab.lib.units import mm #pdf内のサイズをmm表示
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.pardir) #親ディレクトリを見れるようにする
from modules import graphs
from gc import collect #メモリの解放
from modules import get_json as gj
from copy import deepcopy

card_size = np.array([59*mm, 86*mm]) * 0.5
core_size = np.array([10*mm, 9*mm]) * 0.5


def field(gf: graphs.pdf_graph, dict_data_player: dict, folder:str) -> graphs.pdf_graph:
    size = np.array([210*mm, 148.5*mm])
    gf.image('resources/playsheet_w_countarea.png', pos=np.array([0,0]), size=size, anchor=graphs.loc.upper_center)
    gf = reserve(gf, dict_data_player['リザーブ'])
    gf = trash_core(gf, dict_data_player['トラッシュ'])
    gf = life(gf, dict_data_player['ライフ'])
    gf = count(gf, dict_data_player['カウント'])
    gf.image('resources/裏面.png', pos=np.array([80*mm, -47*mm]), size=card_size) #デッキ
    gf = spirit(gf, dict_data_player['スピリット'], folder)
    gf = nexus(gf, dict_data_player['ネクサス'], folder)
    gf = brave(gf, dict_data_player['ブレイヴ'], folder)
    gf = hand(gf, dict_data_player['手札'], folder)
    gf = trash_card(gf, dict_data_player['トラッシュカード'], folder)
    gf = set_card(gf, dict_data_player['セット'], folder)
    return gf

def spi_nex(gf: graphs.pdf_graph, card_data: dict, folder: str, pos: np.ndarray, direction: graphs.direction):
    path = f'data/{folder}/card_picture/{card_data['カード名']}'
    print(path, os.path.isfile(path))
    gf = card(gf,path, pos=pos, direction_fig=direction)
    gf = core_on_the_card(gf, pos=pos, dict_core=card_data['コア'])
    gf = standby_state(gf, pos=pos, text=card_data['待機状態'])
    gf = effect(gf, pos=pos, text=card_data['効果'])
    return gf

def spirit(gf: graphs.pdf_graph, list_data: list[dict], folder:str) -> graphs.pdf_graph:
    for index, card_data in enumerate(list_data):
        direction = state_direction(card_data['状態'])
        pos = np.array([-35*mm + 55*mm * index, -45*mm])
        gf = spi_nex(gf, card_data, folder, pos, direction)
    return gf

def nexus(gf: graphs.pdf_graph, list_data: list[dict], folder:str) -> graphs.pdf_graph:
    for index, card_data in enumerate(list_data):
        direction = state_direction(card_data['状態'])
        pos = np.array([30*mm - 35*mm * index, -95*mm])
        gf = spi_nex(gf, card_data, folder, pos, direction)
    return gf

def brave(gf: graphs.pdf_graph, list_data: list[dict], folder:str):
    distance_left = np.array([-20*mm, -20*mm])
    distance_right = np.array([20*mm, -20*mm])
    for index, card_data in enumerate(list_data):
        match len(card_data['合体']):
            case 1:
                direction = state_direction(card_data['合体'][0]['状態'])
                pos = np.array([25*mm - 55*mm* index, -35*mm]) + distance_left
                gf = spi_nex(gf, card_data['合体'][0], folder, pos, direction)
                path = f'data/{folder}/card_picture/{card_data['カード名']}'
                pos = np.array([25*mm -55*mm*index, -35*mm])
                gf = card(gf, path, pos, direction_fig=direction)
            case 2:
                direction = state_direction(card_data['合体'][0]['状態'])
                pos = np.array([25*mm - 55*mm* index, -35*mm]) + distance_left
                gf = spi_nex(gf, card_data['合体'][0], folder, pos, direction)
                direction = state_direction(card_data['合体'][1]['状態'])
                pos = np.array([25*mm - 55*mm* index, -35*mm]) + distance_right
                gf = spi_nex(gf, card_data['合体'][1], folder, pos, direction)
                path = f'data/{folder}/card_picture/{card_data['カード名']}'
                print('index:', index)
                pos = np.array([25*mm -55*mm*index, -35*mm])
                gf = card(gf, path, pos, direction_fig=graphs.direction.portrait)
    return gf

def card(gf: graphs.pdf_graph, path:str,pos: np.ndarray, direction_fig:graphs.direction) -> graphs.pdf_graph:
    #print('挿入します', path, os.path.isfile(path))
    print(path ,pos/mm)
    gf.image(path, pos=pos, size=card_size, direction_fig=direction_fig)
    return gf

def hand(gf:graphs.pdf_graph, list_data:list[dict], folder:str):
    for i, card_data in enumerate(list_data):
        path = f'data/{folder}/card_picture/{card_data['カード名']}'
        pos = np.array([-45*mm + 35*mm * i, -155*mm])
        gf = card(gf, path, pos=pos, direction_fig=graphs.direction.portrait)
        gf = effect(gf, pos, text=card_data['効果'])
    return gf

def trash_card(gf:graphs.pdf_graph, list_data:list[dict], folder:str):
    for i, card_data in enumerate(list_data):
        path = f'data/{folder}/card_picture/{card_data['カード名']}'
        if card_data['効果']:
            advance = np.array([0, 13*mm])
        else:
            advance = np.array([0,0])
        pos = np.array([75*mm + 5*mm * i, -103*mm]) + advance
        gf = card(gf, path, pos=pos, direction_fig=graphs.direction.portrait)
        gf = effect(gf, pos, text=card_data['効果'])
    return gf

def set_card(gf:graphs.pdf_graph, list_data:list[dict], folder:str):
    len_cards = len(list_data)
    for i, card_data in enumerate(list_data):
        path = f'data/{folder}/card_picture/{card_data['カード名']}'
        if card_data['効果']:
            advance = np.array([0, 13*mm])
        else:
            advance = np.array([0,0])
        pos = np.array([-80*mm + 10*mm * (i - len_cards/2), -47*mm]) + advance
        gf = card(gf, path, pos=pos, direction_fig=graphs.direction.portrait)
        gf = effect(gf, pos, text=card_data['効果'])
    return gf

def core(gf: graphs.pdf_graph, dict_core: dict, pos:np.ndarray, h:float, v:float, h_max = 4) ->graphs.pdf_graph:
    distance_h = np.array([h, 0])
    distance_v = np.array([0, v])
    i = 0
    for i in range(int(dict_core['コア数'])):
        gf.image('resources/core.png', pos=pos + (i%h_max)*distance_h - int(i/h_max) * distance_v, size=core_size)
    if dict_core['Sコア']:
        i += 1
        gf.image('resources/soul_core.png', pos + (i%h_max)*distance_h - int(i/h_max) * distance_v, size=core_size)

    return gf

def core_on_the_card(gf: graphs.pdf_graph,pos: np.ndarray, dict_core:dict) -> graphs.pdf_graph:
    anchor = np.array([card_size[0], 0]) * -0.3
    gf = core(gf, dict_core, pos=pos + anchor, h = 6*mm, v = 7*mm)
    return gf

def life(gf: graphs.pdf_graph, dict_core: dict):
    pos = np.array([-79*mm, -102*mm])
    anchor = np.array([-11*mm, 12*mm])
    gf = core(gf, dict_core, pos=pos+anchor, h=11*mm, v=12*mm, h_max=3)
    return gf

def count(gf: graphs.pdf_graph, dict_core: dict):
    pos = np.array([80*mm, -24*mm])
    anchor = np.array([-11*mm, 12*mm])
    gf = core(gf, dict_core, pos=pos+anchor, h=7*mm, v=5*mm)
    return gf

def reserve(gf: graphs.pdf_graph, dict_core: dict):
    pos = np.array([-79*mm, -135*mm])
    anchor = np.array([-11*mm, 12*mm])
    gf = core(gf, dict_core, pos=pos+anchor, h=7*mm, v=6*mm)
    return gf

def trash_core(gf: graphs.pdf_graph, dict_core: dict) -> graphs.pdf_graph:
    pos = np.array([+79*mm, -145*mm])
    anchor = np.array([-11*mm, 12*mm])
    gf = core(gf, dict_core, pos=pos+anchor, h=7*mm, v=5*mm)
    return gf

def standby_state(gf: graphs.pdf_graph, pos:np.ndarray, text: str) -> graphs.pdf_graph:
    anchor = np.array([0 * mm,  20*mm]) 
    gf.draw_string(text, xy=pos + anchor, color_in=graphs.colors.purple)
    return gf

def effect(gf: graphs.pdf_graph, pos:np.ndarray, text: str) -> graphs.pdf_graph:
    anchor = np.array([0 * mm,  14*mm]) 
    gf.draw_string(text, xy=pos + anchor, color_in=graphs.colors.green)
    return gf

def state_direction(state:str):
    match state:
        case '回復':
            direction = graphs.direction.portrait
        case '疲労':
            direction = graphs.direction.right
        case '重疲労':
            direction = graphs.direction.upside_down
    return direction

def build(folder, i):
    print(os.listdir())
    dict_data_all = gj.read_json(f'data/{folder}/field{i}.json')
    if '相手' in dict_data_all:
        gf :graphs.pdf_graph = graphs.pdf_graph(f'outs/fields/{folder}_{i}.pdf', graphs.page_size.A4, direction_page=graphs.direction.right)
        gf.center_change(gf.size_page/2)
        gf = field(gf, dict_data_all['自分'], folder)
        gf.rotate()
        gf = field(gf, dict_data_all['相手'], folder)
        gf.rotate()
    else:
        gf :graphs.pdf_graph = graphs.pdf_graph(f'outs/fields/fields/{folder}_{i}.pdf', graphs.page_size.A4_square, direction_page=graphs.direction.portrait)
        gf.center_change(np.array([gf.size_page[0] /2, gf.size_page[1]]))
        gf = field(gf, dict_data_all['自分'], folder)
    gf.save()

