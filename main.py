import os
import sys
import shutil
from modules import inter as it
from modules import get_json
from codes import set_field as sf, build_field as bf
from codes import set_action as sa, set_tree as st, build_tree as bt

os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.pardir) #親ディレクトリを見れるようにする

def open_set_field(folder:str, i):
    sf.show_inter(folder, i)
    
def open_build_field(folder: str, i):
    bf.build(folder,i)

def open_set_action(folder:str):
    sa.show_inter(folder)

def open_set_tree(folder: str, i):
    st.show_inter(folder,i)

def open_build_tree(folder: str,i):
    bt.show_inter(folder,i)

class Field:
    def __init__(self, frame: it.Frame, fields: 'Fields',folder:str, i:int):
        _frame = it.Frame(frame, side=it.TOP)
        button = it.Button(_frame, label= f'盤面{i}', command= lambda folder = folder, i=i: open_set_field(folder,i), side=it.LEFT)
        button = it.Button(_frame, label= f'ビルド{i}', command= lambda folder = folder, i=i: open_build_field(folder,i), side=it.LEFT)
        button = it.Button(_frame, label= f'コピー{i}', command= lambda i=i: fields.copy(i))


class Fields:
    def __init__(self, frame: it.Frame, folder: str):
        frame_top = it.Frame(frame)
        self.frame = it.Frame(frame)
        self.folder = folder
        label = it.Label(frame_top, label='盤面', side=it.LEFT)
        button = it.Button(frame_top, label='追加', 
            command= lambda frame_x=self.frame, folder =  folder: self.new_field()
            )
        self.set_buttons()
    def set_buttons(self):
        list_json = os.listdir(f'data/{self.folder}/')
        i= 1
        while True:
            if f'field{i}.json' in list_json:
                Field(self.frame, self, self.folder, i)
                i += 1
            else:
                break

    def new_field(self):
        list_json = os.listdir(f'data/{self.folder}/')
        i = 1
        while True:
            if f'field{i}.json' in list_json:
                i += 1
            else:
                break
        dict_new = {}
        get_json.write_json(f'data/{self.folder}/field{i}.json', dict_new)
        Field(self.frame, self, self.folder, i)

    def copy(self, i:int):
        # 指定した field{i}.json をコピーして新しい番号のファイルを作成し、UIに追加する
        src = f'data/{self.folder}/field{i}.json'
        if not os.path.exists(src):
            print(f'コピー元が存在しません: {src}')
            return

        list_json = os.listdir(f'data/{self.folder}/')
        j = 1
        while f'field{j}.json' in list_json:
            j += 1
        dst = f'data/{self.folder}/field{j}.json'
        try:
            shutil.copy2(src, dst)
        except Exception as e:
            print('ファイルコピーに失敗しました:', e)
            return

        # UI に新しいボタン等を追加
        Field(self.frame, self, self.folder, j)

class Tree:
    def __init__(self, frame: it.Frame, trees: 'Trees',folder:str, i:int):
        _frame = it.Frame(frame, side=it.LEFT)
        button = it.Button(_frame, label= f'分岐{i}', command= lambda folder = folder, i=i: open_set_tree(folder,i), side=it.TOP)
        button = it.Button(_frame, label= f'ビルド{i}', command= lambda 
            folder = folder, i=i: open_build_tree(folder,i), side=it.TOP)

class Trees:
    def __init__(self, frame: it.Frame, folder:str):
        frame_top = it.Frame(frame)
        self.frame_main = it.Frame(frame)
        self.folder = folder
        label = it.Label(frame_top, label='効果樹形図', side=it.LEFT)
        button = it.Button(frame_top, label= 'アクション', command= lambda folder = self.folder: open_set_action(folder))
        button = it.Button(frame_top, label='追加', command= self.new_tree)
                
        i = 1
        list_json = os.listdir(f'data/{self.folder}/')
        while True:
            if f'tree{i}.json' in list_json:
                self.set_buttons(i)
                i += 1
            else:
                break
    def set_buttons(self, i):
        Tree(self.frame_main, self, self.folder, i)
    def new_tree(self):
        list_json = os.listdir(f'data/{self.folder}/')
        i = 1
        while True:
            if f'tree{i}.json' in list_json:
                i += 1
            else:
                break
        dict_new = {
            'tree': {},
            'page_size': 'A0'
        }
        get_json.write_json(f'data/{self.folder}/tree{i}.json', dict_new)
        self.set_buttons(i)

class Sub_Page:
    def __init__(self, folder:str):
        sub_page = it.SubRoot(folder)
        _frame = it.Frame(sub_page, anchor=it.N)
        fields = Fields(_frame, folder)
        trees = Trees(_frame, folder)

class FolderButton:
    def __init__(self, frame:it.Frame, folder:str):
        frame_main = it.Frame(frame, anchor=it.NE)
        label = it.Label(frame_main, folder)
        button = it.Button(frame_main, label='開く', command=self.open)
        self.folder = folder
    def open(self):
        sp= Sub_Page(folder=self.folder)

class MainPage:
    def __init__(self):
        main_page = it.Root('メイン')
        _frame = it.Frame(main_page, anchor=it.N)
        frame_top = it.Frame(_frame)
        self.frame_main = it.Frame(_frame)
        self.entry = it.Entry(frame_top)
        button = it.Button(frame_top, '追加', self.new_folder)
        self.set_folder()
        main_page.show()
    def new_folder(self):
        list_folder = os.listdir('data/')
        folder = self.entry.get()
        if not folder in list_folder:
            os.makedirs(f'data/{folder}')
            os.makedirs(f'data/{folder}/card_picture')
            blank_actions = {
                '誘発': [],
                '効果': [],
                '発揮後': [
                    'この効果発揮後'
                ]
            }
            get_json.write_json(f'data/{folder}/actions.json', blank_actions)
            self.add_button(folder)
            print('フォルダーを作成しました。', folder)
            self.entry.clear()
    def set_folder(self):
        list_folder = os.listdir('data/')
        for folder in list_folder:
            self.add_button(folder)
    def add_button(self, folder:str):
        FolderButton(self.frame_main, folder)

mp = MainPage()
