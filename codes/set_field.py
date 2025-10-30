import os
import sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.pardir) #親ディレクトリを見れるようにする
from modules import inter as it
from modules import get_json

class spi_nex:
    def __init__(self, frame: it.Frame, parent:'set_of_category', key_category:str):
        self.frame = it.Frame(frame)
        self.parent = parent

        self.combobox_name = it.Combobox(frame=self.frame, values=list_cards, label = key_category, width= it.width.medium)
        self.combobox_state = it.Combobox(frame=self.frame, values=['回復', '疲労'], label = '状態', width= it.width.short)
        self.combobox_state.set('回復')
        self.core = core(frame=self.frame, label='コア')
        self.combobox_standby_state = it.Combobox(frame=self.frame, values=['', '破壊待機状態', '消滅待機状態', '移動待機状態', '魂状態'],
                                label='待機状態', width= it.width.short)
        self.combobox_effect = it.Combobox(frame=self.frame, values=['', '召喚時効果発揮', 'フラッシュ効果発揮', 'アタック時効果発揮', 'ブロック時効果発揮', 'アタック', 'ブロック', '効果発揮', '顕現', '真神託'], label='行動')
        self.button_delete = it.Button(frame=self.frame, label = '削除', command=self.delete)
        
    def set(self, dict_data:dict):
        self.combobox_name.set(dict_data['カード名'])
        self.combobox_state.set(dict_data['状態'])
        self.core.set(dict_data['コア'])
        self.combobox_standby_state.set(dict_data['待機状態'])
        self.combobox_effect.set(dict_data['効果'])

    def get(self):
        dict_data = {
            'カード名': self.combobox_name.get(),
            '状態': self.combobox_state.get(),
            'コア': self.core.get(),
            '待機状態': self.combobox_standby_state.get(),
            '効果': self.combobox_effect.get()
        }
        return dict_data

    def delete(self):
        self.frame.delete()
        self.combobox_state.delete()
        self.core.delete()
        self.combobox_name.delete()
        self.button_delete.delete()
        self.parent.remove_list(self)
        del self

class Card:
    def __init__(self, frame: it.Frame, parent: 'set_of_category', key_category:str):
        self.frame :it.Frame = frame
        self.parent = parent
        _frame = it.Frame(frame)
        self.combobox_name = it.Combobox(frame=_frame, values=list_cards, label = key_category, width= it.width.medium)
        self.combobox_effect = it.Combobox(frame=_frame, values=['',  'フラッシュ効果発揮', '効果発揮', '発揮不可','顕現'], label='行動')
        
        self.button_delete = it.Button(frame=_frame, label = '削除', command=self.delete)

    def set(self, dict_data:dict):
        self.combobox_name.set(dict_data['カード名'])
        if '効果' in dict_data:
            self.combobox_effect.set(dict_data['効果'])

    def get(self):
        dict_data = {
            'カード名': self.combobox_name.get(),
            '効果': self.combobox_effect.get()
        }
        return dict_data

    def delete(self):
        self.combobox_name.delete()
        self.button_delete.delete()
        self.combobox_effect.delete()
        self.parent.remove_list(self)
        del self

class brave:
    def __init__(self, frame: it.Frame, parent:'set_of_category', key_category):
        self.frame :it.Frame = frame
        self.parent = parent
        _frame = it.Frame(frame)

        self.combobox_name = it.Combobox(frame=_frame, values=list_cards, label = key_category, width= it.width.medium)
        self.set_of_spirits = set_of_category(self.frame, class_category= spi_nex, key_category='スピリット')
        self.connecting = it.Button(frame=_frame, label='スピリット', command=self.set_of_spirits.add)
        self.button_delete = it.Button(frame=_frame, label = '削除', command=self.delete)

    def set(self, dict_data:dict):
        self.combobox_name.set(dict_data['カード名'])
        for card in dict_data['合体']:
            self.set_of_spirits.add(card)

    def get(self):
        dict_data = {
            'カード名': self.combobox_name.get(),
            '合体': self.set_of_spirits.get()
        }
        return dict_data

    def delete(self):
        self.frame.delete()
        self.combobox_name.delete()
        for spirit in self.list_spirits:
            spirit.delete()
        self.button_delete.delete()
        self.parent.remove_list(self)
        del self

class set_of_category:
    def __init__(self, frame:it.Frame, class_category:spi_nex|brave|Card, key_category:str):
        self.class_category : spi_nex|brave|Card= class_category
        self.list_cards: list[spi_nex|brave|Card] = []
        self.frame = it.Frame(frame)
        self.key_category = key_category
        pass
    def add(self, dict_set = {}):
        card :spi_nex|brave|Card = self.class_category(self.frame, self, self.key_category)
        self.list_cards.append(card)
        if dict_set != {}:
            card.set(dict_set)
    def get(self):
        list_data = []
        for card in self.list_cards:
            list_data.append(card.get())
        return list_data
    def remove_list(self, card):
        self.list_cards.remove(card)


class Field:
    def __init__(self, frame: it.Frame, player :str):
        _frame = it.Frame(frame)
        label = it.Label(frame=_frame, label=player)
        frame_button = it.Frame(_frame, side=it.LEFT)
        frame_button_top = it.Frame(frame_button, side=it.TOP)
        label = it.Label(frame=frame_button_top, label='追加')
        frame_button_bottom = it.Frame(frame_button, side=it.TOP)
        self.dict_categories :dict[str,set_of_category]= {}
        self.dict_categories['スピリット'] = set_of_category(frame=frame_button_bottom, class_category=spi_nex, key_category='スピリット')
        self.dict_categories['ブレイヴ'] = set_of_category(frame=frame_button_bottom, class_category=brave, key_category='ブレイヴ')
        self.dict_categories['ネクサス'] = set_of_category(frame=frame_button_bottom, class_category=spi_nex, key_category='ネクサス')
        for key_category in ['手札', '手元', 'トラッシュカード', 'セット']:
            self.dict_categories[key_category] = set_of_category(frame=frame_button_bottom, class_category=Card, key_category=key_category)
        for key_category in self.dict_categories:
            button = it.Button(frame=frame_button_top, label=key_category, command=self.dict_categories[key_category].add)
        self.core :dict[str, core] = {}
        for key in ['リザーブ', 'トラッシュ', 'ライフ', 'カウント']:
            self.core[key] = core(frame=frame_button_top, label=key)

    def set(self, dict_data):
        for key_category in self.dict_categories:
            if key_category in dict_data:
                if  dict_data[key_category] !=0:
                    for data in dict_data[key_category]:
                        self.dict_categories[key_category].add(data)
        for key in ['リザーブ', 'トラッシュ', 'ライフ', 'カウント']:
            if key in dict_data:
                self.core[key].set(dict_data[key])
            else:
                self.core[key].set({
                    'コア数': 0,
                    'Sコア': False
                })

    def get(self):
        dict_data = {}
        for key_category in self.dict_categories:
            dict_data[key_category] = self.dict_categories[key_category].get()
        for key in ['リザーブ', 'トラッシュ', 'ライフ', 'カウント']:
            dict_data[key] = self.core[key].get()
        return dict_data
    
class core:
    def __init__(self, frame, label = ''):
        _frame = it.Frame(frame, side=it.LEFT)
        self.combobox_core = it.Combobox(frame=_frame, values=list(range(15)), label=label, width=it.width.short, side=it.TOP)
        self.radio_soul_core = it.Radio(frame=_frame, label='Sコア', side=it.TOP)
        self.combobox_core.set(0)
        self.radio_soul_core.set(False)

    def set(self, dict_core: dict):
        self.combobox_core.set(dict_core['コア数'])
        self.radio_soul_core.set(dict_core['Sコア'])
    
    def get(self) -> dict:
        dict_core = {
            'コア数' : self.combobox_core.get(),
            'Sコア' : self.radio_soul_core.get()
        }
        return dict_core

    def delete(self):
        self.combobox_core.delete()
        self.radio_soul_core.delete()

class of_all:
    def __init__(self, folder:str, index:int):
        self.ui = it.SubRoot('盤面', xy=[1300, 750], is_scroll=True)

        path_json = f'data/{folder}/field{index}.json'
        try:
            dict_data_all = get_json.read_json(path_json)
        except:
            dict_data_all = {}
            get_json.write_json(path_json, dict_data=dict_data_all)

        self.frame_parent = it.Frame(self.ui)
        frame_player_button = it.Frame(self.frame_parent)
        self.dict_player: dict[Field] = {}
        for key in ['自分', '相手']:
            button = it.Button(frame=frame_player_button, label=key, command= lambda key=key : self.player(key))
        self.load(dict_data_all=dict_data_all)
        frame_save = it.Frame(self.frame_parent)
        button_save = it.Button(frame=frame_save, label='保存', command= lambda path_json = path_json: self.save(path = path_json))
        self.ui.show()

    def player(self, key:str):
        if key == '自分' and key in self.dict_player:
            self.dict_player['自分2'] = Field(self.frame_parent, '自分2')
        else:
            self.dict_player[key] = Field(self.frame_parent, key)
        
    def load(self, dict_data_all:dict):
        for key in dict_data_all:
            if key in self.dict_player:
                pass
            else:
                self.player(key)
            self.dict_player[key].set(dict_data_all[key])
            
    def save(self, path:str):
        dict_data_all = {}
        for key in self.dict_player:
            dict_data_all[key] = self.dict_player[key].get()
        get_json.write_json(path=path, dict_data= dict_data_all)
        self.ui.delete()
        print('保存しました。', path)


def show_inter(folder:str, i):
    global list_cards
    list_cards = os.listdir(f'data/{folder}/card_picture/')
    of_all(folder, i)
