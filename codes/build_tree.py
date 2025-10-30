import numpy as np #数学
import os, sys
from reportlab.lib.units import mm #pdf内のサイズをmm表示
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.pardir) #親ディレクトリを見れるようにする
from modules import graphs
from gc import collect #メモリの解放
from modules.get_json import read_json
from copy import deepcopy

card_size = np.array([59*mm, 86*mm]) * 0.3
card_width = np.array([card_size[0], 0])
card_tall = np.array([0, card_size[1]])
arrow_length = np.array([9*mm, 0])
text_high = np.array([0, 4*mm])
blank_width = np.array([1*mm,0])

def size(str_size: str) -> graphs.page_size:
    match str_size:
        case 'A0':
            return graphs.page_size.A0
        case 'A1':
            return graphs.page_size.A1
        case 'A2':
            return graphs.page_size.A2
        case 'A3':
            return graphs.page_size.A3
        case 'A4':
            return graphs.page_size.A4
        case 'A5':
            return graphs.page_size.A5

def start_position(str_size: str) -> np.ndarray:
    array_a0_size = np.array([20*mm, 765*mm])
    array_shift = np.array([0*mm, 25*mm])
    cexp_shift = np.array([0*mm, 10*mm])
    match str_size:
        case 'A0':
            return array_a0_size - array_shift
        case 'A1':
            return array_a0_size / np.sqrt(2) - array_shift
        case 'A2':
            return array_a0_size/ 2 - array_shift
        case 'A3':
            return array_a0_size / np.sqrt(8) - array_shift
        case 'A4':
            return array_a0_size / 4 - array_shift
        case 'A5':
            return array_a0_size / np.sqrt(32) - array_shift - cexp_shift

def switch_color(side:str) -> graphs.colors:
    match side:
        case '条件':
            return graphs.colors.black
        case '起点':
            return graphs.colors.orange
        case '対象':
            return graphs.colors.blue
        case '両方':
            return graphs.colors.green
        case '不発':
            return graphs.colors.purple
        case '待機状態':
            return graphs.colors.purple

class tree_graph:
    def __init__(self, position ,path_pdf, path_image, str_size):
        self.pg = graphs.pdf_graph(path_pdf, size=size(str_size=str_size))
        self.position = position
        self.path_image = path_image

    def big_arrow(self, xy_start, lst_point):
        xy_end = [self.position[0], xy_start[1]]
        self.pg.draw_arrow(xy_start, xy_end, arrow_size=20, width=15)
        self.pg.draw_string('処理順',xy_start + np.array([15*mm, 10*mm]), font_size=20)
        for i, key in enumerate(['条件' ,'起点', '対象', '両方', '不発', '待機状態']):
            shift = np.array([60, 0*mm])
            self.pg.draw_string(key, xy_start + lst_point + i*shift , font_size=15, color_out=graphs.colors.white ,color_in=switch_color(key))

    def image_string(self, file_name:str, list_text:list[str], side: str,position=False, index_sub = 0):
        match index_sub:
            case 0 | 1:
                if type(position) == bool:
                    position = deepcopy(self.position)
                    self.position += card_width + blank_width
                else:
                    position = deepcopy(position)
                    if abs(self.position[0] - position[0]) <= 1:#小数点誤差を無視。
                        self.position += card_width + blank_width
                    elif self.position[0] - position[0] < 0:
                        self.position += card_width + arrow_length + blank_width
                self.pg.image(self.path_image + file_name, position, card_size, anchor=graphs.loc.center_left)
                self.string(list_text, side=side, position=position)
                if side == '不発':
                    pos_shift = card_width/2
                    self.pg.draw_string('不発', xy=position + pos_shift, font_size=14,color_in=graphs.colors.black, color_out=graphs.colors.red)
                return position + card_width
            case _:
                position = self.position - card_width - (card_tall)*(index_sub-1)
                self.pg.image(self.path_image + file_name, position, card_size, anchor=graphs.loc.center_left)
                self.string(list_text, side=side, position= position)
                if side == '不発':
                    pos_shift = card_width/2
                    self.pg.draw_string('不発', xy=position + pos_shift, font_size=12,color_in=graphs.colors.black, color_out=graphs.colors.red)

    def arrow_string(self, list_text, index_sub = 2):
        print('arrow')
        start = self.position - card_size/2  - (card_tall)*(index_sub-2)
        end = self.position - card_size/2  - (card_tall)*(index_sub-1)
        self.pg.draw_arrow(start, end)
        self.pg.draw_string(list_text[0],end + card_tall/2, font_size=10)

    def string(self, list_text, side:str,position=False):
        total_text = ''
        for text in list_text:
            total_text += text
            total_text += '\n'
        self.pg.draw_string(total_text, position + card_width/2, color_out=graphs.colors.white, color_in=switch_color(side), font_size=9)
    def dash(self, position):
        dash_start = position
        dash_end = np.array([self.position[0], position[1]]) +arrow_length
        self.pg.draw_dash(dash_start, dash_end)
        self.position[0] = dash_end[0]

    def arrow_line(self):
        self.pg.draw_line(self.position, self.position + arrow_length/2)
        return self.position + arrow_length/2

    def arrow(self, position):
        start = position
        end = position + arrow_length/2
        self.pg.draw_arrow(start,end)
        self.position[0] = max(self.position[0], end[0])
        return end

    def arrow_long(self, position):
        start = position
        end = np.array([self.position[0], position[1]]) + arrow_length
        self.pg.draw_arrow(start, end)
        self.position[0] = end[0]
        return end

    def arrow_branch(self, position):
        down = card_tall * 1.5
        line_start = position
        line_end = np.array([position[0], self.position[1]]) - down
        self.pg.draw_line(line_start, line_end)
        self.position -= down
        return line_end

    def debug_1(self, position):
        self.pg.debug_dot(position)

    def debug_2(self):
        self.pg.debug_dot(self.position, color='green')

    def debug_3(self):
        self.pg.debug_dot(self.position, color='blue')

    def save(self):
        self.pg.save()

def draw_effect(dict_tree:dict, position = False, index_sub = 0):
    if type(position) == np.ndarray:
        tg.dash(position)
    key_action = dict_tree['事象']
    if dict_tree['カード名'] == 'arrow':
        tg.arrow_string(list_text= ['置換'], index_sub=index_sub)
    else:
        dict_setting_effects = get_dict('効果')
        tg.image_string(dict_tree['カード名'], dict_setting_effects[key_action], dict_tree['立場'],index_sub=index_sub)

def draw_trigger(dict_tree: dict, position:np.ndarray, switch_arrow = 'normal'):
    match switch_arrow:
        case 'normal':
            position = tg.arrow(position)
        case 'none':
            position = position + arrow_length/2
            pass
        case 'long':
            tg.position = np.array([tg.position[0], position[1]]) + arrow_length/2
            position = tg.arrow_long(position)

    file_card = dict_tree['カード名']
    key_action = dict_tree['事象']
    dict_setting_triggers = get_dict('誘発')
    position = tg.image_string(file_card, dict_setting_triggers[key_action], '条件',position=position)

    #効果
    dict_effects :dict[str, dict] = dict_tree['効果']
    for i, key in enumerate(dict_effects.keys()):
        dict_effect = dict_effects[key]
        index_main, index_sub = map(int, key.split('.'))
        print(index_main, index_sub)
        if i==0:
            draw_effect(dict_effects[key], position, index_sub=index_sub)
        else:
            draw_effect(dict_effects[key], index_sub=index_sub)
        del dict_effect
    del dict_effects

    #誘発
    dict_triggers:dict = dict_tree['誘発']
    i = 0
    for j, key in enumerate(dict_triggers.keys()):
        dict_trigger = dict_triggers[key]
        if i == 0:
            position_branch = tg.arrow_line()
        else:
            position_branch = tg.arrow_branch(position=position_branch)
        draw_trigger(dict_trigger, position_branch)
        del dict_trigger
        i += 1
    del dict_triggers

    #発揮後
    dict_triggers:dict = dict_tree['待機状態']
    for j, key in enumerate(dict_triggers.keys()):
        dict_trigger = dict_triggers[key]
        position_branch = tg.arrow_branch(position=position  + arrow_length/2)
        draw_standby_state(dict_trigger, position_branch)
        del dict_trigger
        i += 1

    #発揮後
    dict_triggers:dict = dict_tree['発揮後']
    for j, key in enumerate(dict_triggers.keys()):
        dict_trigger = dict_triggers[key]
        position_branch = tg.arrow_branch(position=position  + arrow_length/2)
        draw_trigger(dict_trigger, position_branch, 'long')
        del dict_trigger
        i += 1

    #バースト
    dict_triggers:dict = dict_tree['バースト']
    for j, key in enumerate(dict_triggers.keys()):
        dict_trigger = dict_triggers[key]
        if i == 0:
            position_branch = tg.arrow_line()
        else:
            position_branch = tg.arrow_branch(position=position_branch)
        list_tuple_burst_trigger.append(
            (dict_trigger, deepcopy(position_branch))
        )
        i += 1
        del dict_trigger

    del dict_triggers
    collect()

def draw_standby_state(dict_tree: dict, position:np.ndarray):
    file_card = dict_tree['カード名']
    position = tg.arrow(position)
    position = tg.image_string(file_card, [dict_tree['状態']], '待機状態',position=position)
    tg.dash(position)
    position = tg.image_string(file_card, [dict_tree['移動先']], '待機状態')



def get_dict(key: str):
    dict_act_data :dict= read_json(f'resources/actions.json')
    dict_setting :dict  = dict_act_data[key]
    return dict_setting
    
active: str

def show_inter(directory_active, index):
    global tg, list_tuple_burst_trigger, active
    active  = directory_active
    dict_tree_all :dict = read_json(f'data/{directory_active}/tree{index}.json')['tree']
    str_size :str = read_json(f'data/{directory_active}/tree{index}.json')['page_size']
    start_pos = start_position(str_size)
    tg = tree_graph(deepcopy(start_pos), f'outs/trees/{directory_active}_{index}.pdf', path_image=f'data/{directory_active}/card_picture/', str_size=str_size)

    list_tuple_burst_trigger = []
    start_trigger = start_pos + arrow_length/2

    draw_trigger(dict_tree_all, start_trigger, switch_arrow='none')

    while list_tuple_burst_trigger:
        list_tuple_burst_trigger_old = list_tuple_burst_trigger

        list_tuple_burst_trigger = []
        for tuple_burst_trigger in list_tuple_burst_trigger_old:
            draw_trigger(tuple_burst_trigger[0], tuple_burst_trigger[1], switch_arrow='long')
    if str_size == 'A5':
        tg.big_arrow(start_pos + np.array([0, 20 * mm]), lst_point = np.array([10*mm, 20*mm]))
    else:
        tg.big_arrow(start_pos + np.array([0, 20 * mm]), lst_point = np.array([80*mm, 10*mm]))

    tg.save()

