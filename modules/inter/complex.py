import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import inter as it
from typing import TypedDict, Callable, Union #引数の型を指定, [[引数型], 戻値型], 自身を型宣言

class _Label:
    def __init__(self, frame, label:str):
        self.frame = it.Frame(frame)
        self.label = it.Label(self.frame, label=label, side=it.LEFT)
        self.button = it.Button(self.frame, label='削除', command=self.delete)
    def delete(self):
        self.label.delete()
        self.button.delete()
        self.frame.delete()
        self.delete()
    def get(self):
        return self.label.get()

class _ListLabels:
    def __init__(self, frame:it.Frame):
        self.frame = it.Frame(frame)
        self.list_label :list[_Label] = []
    def add(self, label:str):
        _label = _Label(self.frame, label)
        self.list_label.append(_label)
    def get(self):
        list_label = []
        for label in self.list_label:
            try:
                list_label.append(label.get())
            except:
                pass
        print(list_label)
        return list_label

class ListLabelsEntry:
    def __init__(self, frame:it.Frame, label: str=''):
        _frame = it.Frame(frame)
        frame_top = it.Frame(_frame)
        if label:
            _label = it.Label(frame_top, label=label)
        self.entry = it.Entry(frame_top)
        button = it.Button(frame_top, label='追加', command=self.add)
        button = it.Button(frame_top, label='非表示', command=self.hide)
        self.frame_main = it.Frame(_frame)
        self.bool_hide :bool = False
        self.list_labels = _ListLabels(self.frame_main)
    def add(self):
        key_get = self.entry.get()
        self.list_labels.add(key_get)
        self.entry.clear()
    def set(self, list_data:list[str]):
        for str_data in list_data:
            self.list_labels.add(str_data)
    def get(self):
        return self.list_labels.get()
    def hide(self):
        self.bool_hide = not self.bool_hide
        self.frame_main.hide(self.bool_hide)

class ListLabelsCombobox:
    def __init__(self, frame:it.Frame, values: list[str],label: str=''):
        _frame = it.Frame(frame)
        frame_top = it.Frame(_frame)
        if label:
            _label = it.Label(frame_top, label=label)
        self.combobox = it.Combobox(frame_top, values=values, label='')
        button = it.Button(frame_top, label='追加', command=self.add)
        button = it.Button(frame_top, label='非表示', command=self.hide)
        self.frame_main = it.Frame(_frame)
        self.bool_hide :bool = False
        self.list_labels = _ListLabels(self.frame_main)
    def add(self):
        key_get = self.combobox.get()
        self.list_labels.add(key_get)
        self.combobox.clear()
    def set(self, list_data:list[str]):
        for str_data in list_data:
            self.list_labels.add(str_data)
    def get(self):
        return self.list_labels.get()
    def hide(self):
        self.bool_hide = not self.bool_hide
        self.frame_main.hide(self.bool_hide)

class series2_combobox: #直列
    def __init__(self, frame: it.Frame, dict_values: dict[str, list], label = ''):
        self.dict_values :dict[str, list] = dict_values
        if label:
            frame_top = it.Frame(frame)
            label = it.Label(frame_top, label=label)
        frame_main = it.Frame(frame)
        self.combobox1 = it.Combobox(frame_main, values=dict_values.keys(), label='')
        self.combobox2 = it.Combobox(frame_main, values=[''], label='')
    def _combo_update(self):
        key_get = self.combobox1.get()
        if key_get:
            self.combobox2.set_values(self.dict_values[key_get])
        else:
            self.combobox2.set_values(self.dict_values[''])
    def clear(self):
        self.combobox1.clear()
        self.combobox2.clear()
        self.combobox2.set_values([''])
    def get(self):
        return self.combobox1.get(), self.combobox2.get()



