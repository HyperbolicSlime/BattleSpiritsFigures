import os
import sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.pardir) #親ディレクトリを見れるようにする
from modules import inter as it
from modules import get_json as gj

class Actions:
    def __init__(self, frame: it.Frame ,key_switch, path_json:str):
        self.frame = it.Frame(frame, side=it.LEFT)
        self.key_switch = key_switch
        frame_button = it.Frame(self.frame)
        label = it.Label(frame_button, key_switch, side=it.LEFT)
        button = it.Button(frame_button, '追加', command=self.add_action)
        button = it.Button(frame_button, '保存', command=self.save)
        aad = AddActionData(self.frame, key_switch)
        self.frame_action = it.Frame(self.frame,anchor=it.N)
        self.path_json = path_json
        self.load(dict_actions=gj.read_json(self.path_json))
        frame_button = it.Frame(self.frame)
        label = it.Label(frame_button, key_switch, side=it.LEFT)
        button = it.Button(frame_button, '追加', command=self.add_action)
        button = it.Button(frame_button, '保存', command=self.save)

    def load(self, dict_actions:dict[list]):
        self.list_actions :list[Action]= []
        for key in dict_actions[self.key_switch]:
            action = Action(self.frame_action, actions=self)
            action.set(key)
            self.list_actions.append(action)

    def clear(self):
        action: Action
        for action in self.list_actions:
            action.delete()

    def add_action(self):
        action = Action(self.frame_action, self)
        self.list_actions.append(action)

    def save(self):
        dict_actions = self.get_actions()
        self.write_json(dict_actions)

    def pos_up(self, action):
        try:
            index = self.list_actions.index(action)
            if index == 0:
                print("最初の要素とは入れ替えできません")
            else:
                _a = self.list_actions[index - 1]
                self.list_actions[index - 1], self.list_actions[index] = self.list_actions[index], self.list_actions[index - 1]
        except ValueError:
            print(f"{action} はリストに存在しません")
        dict_actions = self.get_actions()
        self.clear()
        self.load(dict_actions)
    
    def get_actions(self):
        dict_actions :dict= gj.read_json(self.path_json)
        list_action = []
        for action in self.list_actions:
            try:
                key = action.get()
                list_action.append(key)
            except:
                print('削除されていたようです。')
        dict_actions[self.key_switch] = list_action
        return dict_actions

    def write_json(self, dict_actions):
        gj.write_json(self.path_json ,dict_actions)
        print('保存しました。', self.key_switch)

class AddActionData:
    def __init__(self, frame:it.Frame, key_switch:str):
        self.frame = it.Frame(frame)
        self.entry_key = it.Entry(self.frame,width=it.width.short, label='key')
        self.entry_1 = it.Entry(self.frame,width=it.width.short, label='1')
        self.entry_2 = it.Entry(self.frame,width=it.width.short, label='2')
        button = it.Button(self.frame, label='追加', command=self.save)
        self.key_switch = key_switch
    def save(self):
        key = self.entry_key.get()
        entry_1 = self.entry_1.get()
        entry_2 = self.entry_2.get()
        dict_data = gj.read_json('resources/actions.json')
        if key and entry_1:
            dict_data[self.key_switch][key] = [entry_1, entry_2]
            self.entry_key.clear()
            self.entry_1.clear()
            self.entry_2.clear()
        gj.write_json('resources/actions.json', dict_data)

class Action:
    def __init__(self, frame: it.Frame, actions:Actions):
        self.frame = it.Frame(frame, anchor=it.NE)
        self.action_key = it.Entry(self.frame, width=it.width.short)
        label_colon = it.Label(self.frame, label=': ')
        self.action_1 = it.Label(self.frame, label='')
        label_comma = it.Label(self.frame, label=', ')
        self.action_2 = it.Label(self.frame, label='')
        # self.label = it.Label(self.frame, 'aaaa')
        button = it.Button(self.frame, '削除', command=self.delete)
        button_up = it.Button(self.frame, '↑', command= lambda action=self: actions.pos_up(action))
        self.key_switch = actions.key_switch

    def change_contents(self): #必要以上に重たいかも
        key = self.action_key.get()
        dict_actions :dict[str, list] = gj.read_json('resources/actions.json')
        if key in dict_actions[self.key_switch]:
            self.action_1.set(dict_actions[self.key_switch][key][0])
            try:
                self.action_2.set(dict_actions[self.key_switch][key][1])
            except:
                pass
        else:
            self.action_1.clear()
            self.action_2.clear()
    def hide(self, mode:str):
        match mode:
            case 'true':
                # key = self.action_key.get()
                # self.label.set(key)
                pass
            case 'false':
                pass

    def get(self):
        action_key = self.action_key.get()
        action_1 = self.action_1.get()
        action_2 = self.action_2.get()

        list_action = [action_1, action_2]

        return action_key #, list_action
    
    def set(self, action_key):
        self.action_key.set(action_key)
        self.change_contents()

    def delete(self):
        self.action_key.delete()
        self.action_1.delete()
        self.action_2.delete()
        self.frame.delete()
        del self
    
    def __str__(self):
        return self.action_key.get()

def show_inter(directory_active):
    global ui
    path_json = f'data/{directory_active}/actions.json'
    ui = it.SubRoot('処理データ編集', is_scroll=True)
    frame = it.Frame(ui, anchor=it.N)
    triggers = Actions(frame, '誘発', path_json=path_json)
    effects = Actions(frame, '効果', path_json=path_json)
    afters = Actions(frame, '発揮後', path_json=path_json)
