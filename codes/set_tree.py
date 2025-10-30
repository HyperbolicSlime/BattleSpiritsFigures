import os
import sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.pardir) #親ディレクトリを見れるようにする
from modules import inter as it
from modules import get_json as gj

class HideRadio(it.Radio):
    def __init__(self, frame, label, list_frame_hide: list[it.Frame], frame_hide_2: it.Frame = None, width=it.width.medium):
        super().__init__(frame, label, width)
        self.list_frame_hide = list_frame_hide

    def change_bool(self):
        super().change_bool()
        for frame in self.list_frame_hide:
            frame.hide(self.bool)
    def set(self, x:bool):
        super().set(x)
        for frame in self.list_frame_hide:
            frame.hide(self.bool)

class Trigger:
    list_key_trigger = ['発揮後', '誘発', '待機状態', 'バースト']
    def __init__(self, frame: it.Frame, label = ' ■'):
        frame_top = it.Frame(frame)
        _frame = it.Frame(frame)
        blank = it.Label(_frame, label='  ', side=it.LEFT)
        self.effects = Effects(_frame) 
        self.frame = it.Frame(_frame, side=it.LEFT)
        label = it.Label(frame_top, label=label, side=it.LEFT)
        self.combobox_card = it.Combobox(frame=frame_top, values=list_cards, label = '', width= it.width.medium)
        if label == '発揮後':
            global list_afters
            self.combobox_action = it.Combobox(frame=frame_top, values=list_afters, label = '', width= it.width.short)
        else:
            global list_triggers
            self.combobox_action = it.Combobox(frame=frame_top, values=list_triggers, label = '', width= it.width.short)
        self.button_effects = it.Button(frame=frame_top, label = '同時処理', command=self.effects.same_time_effects)
        self.button_effect = it.Button(frame=frame_top, label = '単一効果', command=self.effects.effect)
        self.list_button :list[it.Button] = []
        for key_trigger in self.list_key_trigger:
            button = it.Button(frame=frame_top, label = key_trigger, command=lambda a=key_trigger: self.child(a, False))
            self.list_button.append(button)
        self.button_delete = it.Button(frame=frame_top, label = '削除', command=self.delete)
        button = it.Button(frame=frame_top, label='配置変更', command=lambda a = self: SubPage_PositionChange(a))
        # frame_effect_pos = it.Frame(self.frame)
        # self.frame_effect :it.Frame = it.Frame(frame_effect_pos)
        self.dict_frame:dict[str, it.Frame] = {}
        for key in self.list_key_trigger:
            self.dict_frame[key] = it.Frame(self.frame)
        self.button_hide = HideRadio(frame=frame_top, label='非表示', list_frame_hide=[self.effects.frame])
        self.effects.button_hide = self.button_hide
        self.dict_dict_trigger: dict[str, dict[str, Trigger|StandbyState]] = {key: {} for key in self.list_key_trigger}
        self.button_hide.change_bool()

    def pos_up(self, trigger:'Trigger', dict_parent:dict[str, 'Trigger']):
        past = None, None
        dict_data = {}
        for key in dict_parent:
            if trigger == dict_parent[key]:
                if past[1]:
                    dict_data[key] = dict_parent[key]
                    dict_data[past[0]] = past[1]
                    past = None, None
            else:
                if past[1]:
                    dict_data[past[0]] = past[1]
                past = key, dict_parent[key]
            if past[1]:
                dict_data[past[0]] = past[1]
        return dict_data

    def child(self, key_trigger, do_return):
        _frame = it.Frame(self.dict_frame[key_trigger])
        new_frame = it.Frame(_frame, it.LEFT)
        #label = it.Label(_frame, '    ', side=it.LEFT)
        if key_trigger == '待機状態':
            new_trigger = StandbyState(frame=new_frame)
        else:
            new_trigger = Trigger(frame=new_frame, label=key_trigger)
        global index_trigger 
        index_trigger += 1
        self.dict_dict_trigger[key_trigger][str(index_trigger)] = new_trigger
        print(index_trigger)
        if do_return:
            return new_trigger

    def get(self):
        dict_dict_trigger = {}
        for key_trigger in self.list_key_trigger:
            dict_trigger = {}
            for key in self.dict_dict_trigger[key_trigger]:
                try:
                    trigger :Trigger= self.dict_dict_trigger[key_trigger][key]
                    try:
                        dict_trigger[key] = trigger.get()
                    except:
                        print(trigger)
                except:
                    print('スキップします。', key)
            dict_dict_trigger[key_trigger] = dict_trigger
        
        dict_data = {
            'カード名': self.combobox_card.get(),
            '事象': self.combobox_action.get(),
            '効果': self.effects.get(),
            '発揮後': dict_dict_trigger['発揮後'],
            '誘発': dict_dict_trigger['誘発'],
            '待機状態': dict_dict_trigger['待機状態'],
            'バースト': dict_dict_trigger['バースト']
        }
        return dict_data
    
    def load(self,dict_data :dict[str, dict[str, dict]]):
        if not dict_data:
            return
        self.set(dict_data)
        self.effects.load(dict_data['効果'])

        for key_trigger in self.list_key_trigger:
            try:
                for key in dict_data[key_trigger]:
                    child_trigger = self.child(key_trigger, do_return=True)
                    if type(child_trigger) is Trigger:
                        child_trigger.load(dict_data[key_trigger][key])
                    else:
                        child_trigger.set(dict_data[key_trigger][key])
            except:
                pass
        
    def set(self, dict_data):
        self.combobox_card.set(dict_data['カード名'])
        self.combobox_action.set(dict_data['事象'])

    def delete(self):
        self.frame.delete()
        self.combobox_card.delete()
        self.combobox_action.delete()
        for button in self.list_button:
            button.delete()
        self.button_effect.delete()
        self.button_delete.delete()
        for key in self.dict_frame:
            self.dict_frame[key].delete()
        del self

class Effects:
    def __init__(self, frame: it.Frame):
        _frame = it.Frame(frame) #Hide用
        self.frame = it.Frame(_frame)
        self.dict_effect = {}
        self.button_hide: HideRadio

    def effect(self, do_return = False):
        _frame = it.Frame(self.frame)
        new_frame = it.Frame(_frame, it.LEFT)
        new_effect = Effect(frame=new_frame)
        global index_effect
        index_effect += 1
        self.dict_effect[f'{index_effect}.0'] = new_effect
        if do_return:
            return new_effect
        else:
            self.button_hide.set(False)

    def same_time_effects(self, do_return = False):
        _frame = it.Frame(self.frame)
        label = it.Label(_frame, ' ', side=it.LEFT)
        global index_effect
        index_effect += 1
        new_effects = SameTimeEffects(frame=_frame, main_index=index_effect, dict_effect=self.dict_effect)
        if do_return:
            return new_effects
        else:
            self.button_hide.set(False)

    def load(self, dict_data: dict[str, dict]):
        list_key_effect:list[tuple] = []
        for key in dict_data:
            key_main, key_sub = map(int, key.split('.'))
            list_key_effect.append((key_main, key_sub))
        list_key_effect.sort()
        for key_main, key_sub in list_key_effect:
            key = f'{key_main}.{key_sub}'
            match key_sub:
                case 0:
                    child_effect = self.effect(do_return=True)
                    child_effect.set(dict_data[key])
                case 1:
                    new_effects = self.same_time_effects(do_return=True)
                    child_effect = new_effects.child_effect(do_return=True)
                    child_effect.set(dict_data[key])
                case key_sub if key_sub >= 2:
                    if dict_data[key]['カード名'] == 'arrow':
                        print('arrow')
                        child_effect = new_effects.child_arrow(do_return=True)
                    else:
                        child_effect = new_effects.child_effect(do_return=True)
                    child_effect.set(dict_data[key])
                case _:
                    print('Error: key_subの値が不正')

    def get(self):
        dict_effect = {}
        for key in self.dict_effect:
            try:
                effect :Effect= self.dict_effect[key]
                try:
                    dict_effect[key] = effect.get()
                except:
                    print(effect)
            except:
                print('スキップします。', key)
        return dict_effect

class Effect:
    def __init__(self, frame: it.Frame):
        self.frame :it.Frame = frame
        global list_effects
        self.label = it.Label(frame=self.frame, label='効果')
        self.card = it.Combobox(frame=self.frame, values=list_cards, label = '', width= it.width.medium)
        self.action = it.Combobox(frame=self.frame, values=list_effects, label = '', width= it.width.short)
        self.side = it.Enum(frame=self.frame, values=['起点', '対象', '両方', '不発'], label= '立場')
        self.button_delete = it.Button(frame=self.frame, label = '削除', command=self.delete)
    
    def get(self):
        dict_data = {
            'カード名': self.card.get(),
            '事象': self.action.get(),
            '立場': self.side.get()
        }
        return dict_data
    
    def set(self, dict_data:dict):
        self.card.set(dict_data['カード名'])
        self.action.set(dict_data['事象'])
        self.side.set(dict_data['立場'])

    def delete(self):
        self.frame.delete()
        self.label.delete()
        self.card.delete()
        self.action.delete()
        self.side.delete()
        self.button_delete.delete()
        del self

class StandbyState:
    def __init__(self, frame: it.Frame):
        self.frame = it.Frame(frame)
        label = it.Label(self.frame, label='待機状態')
        self.combobox_card = it.Combobox(frame=self.frame, values=list_cards, label = '', width= it.width.medium)
        self.combobox_state = it.Combobox(frame=self.frame, values=['破壊待機状態', '消滅待機状態', '移動待機状態'])
        self.combobox_go = it.Combobox(frame=self.frame, values=['トラッシュへ', '手札へ', 'デッキ下へ', 'デッキ上へ', '手元へ', '除外へ'])
        self.button_delete = it.Button(frame=self.frame, label='削除', command=self.delete)
    def get(self):
        dict_data = {
            'カード名': self.combobox_card.get(),
            '状態': self.combobox_state.get(),
            '移動先': self.combobox_go.get()
        }
        return dict_data
    def set(self, dict_data: dict[str, str]):
        self.combobox_card.set(dict_data['カード名'])
        self.combobox_state.set(dict_data['状態'])
        self.combobox_go.set(dict_data['移動先'])
    def delete(self):
        self.combobox_card.delete()
        self.combobox_state.delete()
        self.combobox_go.delete()
        self.button_delete.delete()
        self.frame.delete()
        del self

class Arrow:
    def __init__(self, frame:it.Frame):
        self.frame :it.Frame = frame

        _frame = it.Frame(frame)
        self.card = it.Label(frame=_frame, label = 'arrow', side=it.LEFT)
        self.action = it.Label(frame=_frame, label = '置換', side=it.LEFT)
        self.button_delete = it.Button(frame=_frame, label = '削除', command=self.delete)

    def set(self, dict_data):
        pass #やることが決まっているから要らない。

    def get(self):
        dict_data = {
            'カード名': 'arrow',
            '事象': '置換'
        }
        return dict_data
    
    def delete(self):
        self.frame.delete()
        self.card.delete()
        self.action.delete()
        self.button_delete.delete()
        del self

class SameTimeEffects:
    def __init__(self, frame: it.Frame, main_index: int, dict_effect):
        self.frame = frame
        _frame = it.Frame(frame)
        label = it.Label(_frame, label='同時処理', side=it.LEFT)
        button_effect = it.Button(_frame, label='効果追加', command=self.child_effect)
        button_arrow = it.Button(_frame, label='置換矢印', command=self.child_arrow)

        self.main_index = main_index
        self.sub_index = 0
        self.frame_trigger = it.Frame(frame)
        self.dict_effect :dict[str, Effect|Arrow] = dict_effect
        button_hide = HideRadio(frame=_frame, label='非表示', list_frame_hide=[self.frame_trigger])
        button_hide.change_bool()

    def child_effect(self, do_return = False):
        _frame = it.Frame(self.frame_trigger)
        label = it.Label(_frame, ' ', side=it.LEFT)
        new_frame = it.Frame(_frame, it.LEFT)
        new_effect = Effect(frame=new_frame)
        self.sub_index += 1
        self.dict_effect[f'{self.main_index}.{self.sub_index}'] = new_effect
        if do_return:
            return new_effect

    def child_arrow(self, do_return = False):
        _frame = it.Frame(self.frame_trigger)
        label = it.Label(_frame, '  ', side=it.LEFT)
        new_frame = it.Frame(_frame, it.LEFT)
        new_arrow = Arrow(frame=new_frame)
        self.sub_index += 1
        self.dict_effect[f'{self.main_index}.{self.sub_index}'] = new_arrow
        if do_return:
            return new_arrow

    def get(self): #多分使わない
        dict_effect = {}
        for key in self.dict_effect:
            try:
                effect :Effect= self.dict_effect[key]
                try:
                    dict_effect[f'{self.main_index}.{key}'] = effect.get()
                except:
                    print(effect)
            except:
                print('スキップします。', key)
        return dict_effect

class trigger_label:
    def __init__(self, frame:it.Frame, trigger: Trigger, n: int):
        frame_main = it.Frame(frame)
        self.trigger = trigger
        label = it.Label(frame_main, trigger.combobox_card.get())
        label = it.Label(frame_main, trigger.combobox_action.get())
        self.cb = it.Combobox(frame_main, values=list(range(10)), label='')
        self.cb.set(n)
    def get_n(self):
        return int(self.cb.get())
    def get(self):
        return self.trigger

class SubPage_PositionChange:
    def __init__(self, trigger:Trigger):
        self.trigger = trigger
        self.page = it.SubRoot('順番変更')
        frame_all = it.Frame(self.page)
        frame_main = it.Frame(frame_all)
        self.dict_dict_tl :dict[str, dict[str, trigger_label]] = {}
        for key_trigger in trigger.list_key_trigger:
            frame = it.Frame(frame_main)
            frame_left = it.Frame(frame, side=it.LEFT)
            frame_right = it.Frame(frame, side=it.LEFT)
            label = it.Label(frame_left, key_trigger)
            self.dict_dict_tl[key_trigger] = {}
            for i, key in enumerate(trigger.dict_dict_trigger[key_trigger]):
                tl = trigger_label(frame_right, trigger.dict_dict_trigger[key_trigger][key], i)
                self.dict_dict_tl[key_trigger][key] = tl
        frame_bottom = it.Frame(frame_all)
        button = it.Button(frame_bottom, label='保存', command=self.save)

    def save(self):
        dict_dict_tri :dict[str, dict[str, Trigger]] = {}
        for key_trigger in self.dict_dict_tl:
            list_tuple :list[tuple[int,str,Trigger]] = []
            for key in self.dict_dict_tl[key_trigger]:
                tl = self.dict_dict_tl[key_trigger][key]
                tp = (tl.get_n(), key, tl.get())
                list_tuple.append(tp)
            st_list_tuple = sorted(list_tuple, key=lambda x : x[0])
            dict_dict_tri[key_trigger] = {tp[1]: tp[2] for tp in st_list_tuple}
        self.trigger.dict_dict_trigger = dict_dict_tri
        self.page.delete()
        pst.save()

class Page_set_tree:
    def __init__(self,directory_active, index):
        global list_cards, path_json
        list_cards = os.listdir('data/' + directory_active + '/card_picture/')
        path_json = f'data/{directory_active}/tree{index}.json'
        self.ui = it.SubRoot('効果樹形図', xy=[1300, 750], is_scroll=True)
        frame_parent = it.Frame(self.ui)
        self.parent_trigger = Trigger(frame=it.Frame(frame_parent, it.LEFT))
        self.parent_trigger.load(gj.read_json(path_json)['tree'])

        print('load完了')
        frame_save = it.Frame(self.ui)
        self.combobox_size = it.Combobox(frame_save, values=['A0', 'A1', 'A2', 'A3', 'A4', 'A5'], label='')
        self.combobox_size.set(gj.read_json(path_json)['page_size'])
        save_button = it.Button(frame_save, label='保存', command= self.save)
        self.ui.show()

    def save(self):
        dict_save = {
            'tree': self.parent_trigger.get(),
            'page_size': self.combobox_size.get()
        }
        gj.write_json(path_json, dict_save)
        self.ui.delete()
        print('保存しました。')

index_trigger = 0
index_effect = 0
path_json: str
pst: Page_set_tree
list_triggers: list
list_effects: list
list_afters: list

def get_lists(directory_active:str):
    dict_act_data :dict[str, dict]= gj.read_json(f'data/{directory_active}/actions.json')
    global list_triggers, list_effects, list_afters
    list_triggers  = list(dict_act_data['誘発'])
    list_effects = list(dict_act_data['効果'])
    list_afters = list(dict_act_data['発揮後'])

def show_inter(directory_active, index):
    global pst
    get_lists(directory_active)
    pst = Page_set_tree(directory_active, index)
