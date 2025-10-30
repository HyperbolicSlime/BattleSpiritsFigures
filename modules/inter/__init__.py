import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext as tks
from dataclasses import dataclass
from typing import TypedDict, Callable, Union #引数の型を指定, [[引数型], 戻値型], 自身を型宣言
from functools import reduce #全体にandやorをやる

font_1 = ('Ricty Diminished', 12)
TOP = tk.TOP
LEFT = tk.LEFT
W = tk.W
N = tk.N
NW = tk.NW
NE = tk.NE

CENTER = tk.CENTER

@dataclass(frozen=True)
class width:
    short = 15
    medium = 35
    long = 80

@dataclass(frozen=False)
class constant:
    button_highlight_thickness :int = 5
    highlight_color="#0078d7"
    insert_width = 0.2

class arguments(TypedDict, total = False):
    label: str
    width: int

def focus_next(event:tk.Event):
    event.widget.tk_focusNext().focus_set()
    return "break"
def focus_previous(event:tk.Event):
    event.widget.tk_focusPrev().focus_set()
    return "break"
def disable_mousewheel(event: tk.Event):
    return "break"

def anchor(side):
    match side:
        case tk.TOP:
            return tk.N
        case tk.LEFT:
            return tk.W

#region frame

class Root:
    def __init__(self, str_title, xy : list[int] = [1100, 800], is_scroll = False):
        self.root = tk.Tk()
        
        self.root.title(str_title)
        self.root.geometry(f'{xy[0]}x{xy[1]}+0+0')#ウィンドウサイズ, ウィンドウ位置
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True)
        if is_scroll:
            canvas = tk.Canvas(frame)
            canvas.pack(side=LEFT, fill=tk.BOTH, expand=True)
            scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=canvas.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            canvas.configure(yscrollcommand=scrollbar.set)# Canvasにスクロールバーを設定
            self.frame = ttk.Frame(canvas)
            canvas.create_window((0, 0), window=self.frame, anchor='nw')# フレームをキャンバスにウィンドウとして埋め込む
            # サイズ変更時にスクロール領域を調整
            def on_frame_configure(event):
                canvas.configure(scrollregion=canvas.bbox('all'))
            self.frame.bind('<Configure>', on_frame_configure)
            def _on_mousewheel(event):
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            # Windows・Mac 共通（deltaは使える）
            canvas.bind_all("<MouseWheel>", _on_mousewheel)
        else:
            self.frame = frame

    def get(self):
        return self.frame
    
    def delete(self):
        self.frame.destroy()
        self.frame = None
        self.root.destroy()
        del self

    def show(self):
        self.root.mainloop()

class SubRoot:
    def __init__(self, str_title, xy : list[int] = [1100, 800], is_scroll = False):
        self.root = tk.Toplevel()
        self.root.focus_force()#フォーカスをこっちに持ってくる。
        print('サブウィンドウを起動しました。')
        
        self.root.title(str_title)
        self.root.geometry(f'{xy[0]}x{xy[1]}+0+0')#ウィンドウサイズ
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True)
        if is_scroll:
            canvas = tk.Canvas(frame)
            canvas.pack(side=LEFT, fill=tk.BOTH, expand=True)
            scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=canvas.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            canvas.configure(yscrollcommand=scrollbar.set)# Canvasにスクロールバーを設定
            self.frame = ttk.Frame(canvas)
            canvas.create_window((0, 0), window=self.frame, anchor='nw')# フレームをキャンバスにウィンドウとして埋め込む
            # サイズ変更時にスクロール領域を調整
            def on_frame_configure(event):
                canvas.configure(scrollregion=canvas.bbox('all'))
            self.frame.bind('<Configure>', on_frame_configure)
            def _on_mousewheel(event:tk.Event):
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            # Windows・Mac 共通（deltaは使える）
            canvas.bind_all("<MouseWheel>", _on_mousewheel)
        else:
            self.frame = frame

    def get(self):
        return self.frame
    
    def delete(self):
        self.frame.destroy()
        self.frame = None
        self.root.destroy()
        del self

    def show(self):
        #self.root.mainloop()
        pass

class Frame:
    def __init__(self, parent_frame: Union['Frame',Root], side = TOP, anchor=tk.NW):
        self.parent_frame = parent_frame
        self.frame = tk.Frame(parent_frame.get())
        # self.frame = tk.Frame(parent_frame.get(), relief='solid', borderwidth=0.5) #デバッグ用
        self.frame.pack(side=side, anchor=anchor)
        self.side = side
        self.is_hidden = False
    def get(self):
        return self.frame
    
    def delete(self):
        self.frame.destroy()
        self.frame = None
        del self

    def hide(self, is_hide: bool):
        if is_hide:
            if not hasattr(self, 'frame_dummy'): #ダミーフレームを入れることで、位置関係を保持。
                self.frame_dummy = tk.Frame(self.parent_frame.get())
                self.frame_dummy.pack(side=self.side)
            self.frame.pack_forget()
        else:
            self.frame.pack(side=self.side)
        self._propagate_size_update()

    def _propagate_size_update(self):
        """親フレーム群のサイズを順次更新"""
        current = self.parent_frame
        while current and hasattr(current, 'get'):
            widget = current.get()
            widget.pack_propagate(False)
            widget.update_idletasks()
            widget.pack_propagate(True)
            widget.update_idletasks()
            if hasattr(current, 'parent'):
                current = current.parent_frame
            else:
                break

#endregion

#region UI
class Label:
    def __init__(self, frame : Frame, label, side = LEFT, anchor = CENTER):
        match label:
            case str():
                self.stringvar = tk.StringVar()
                self.stringvar.set(label)
                self.label = tk.Label(frame.get(), textvariable=self.stringvar, font=font_1,)
                self.label.pack(side=side, anchor=anchor)
            case tk.StringVar() | tk.IntVar():
                self.label = tk.Label(frame.get(), textvariable=label, font=font_1)
                self.label.pack(side=side)
                self.stringvar = label
            case _:
                print('labelの型が間違っています。', type(label))
    def set(self, text:str):
        self.stringvar.set(text)
    def get(self):
        return self.stringvar.get()
    def clear(self):
        self.set('')
    def delete(self):
        self.label.destroy()
        del self.label
        del self.stringvar
        del self

class Entry: 
    def __init__(self, frame: Frame, label = '', width = width.medium):
        self.stringvar = tk.StringVar()
        self.stringvar.set('')
        if label:
            frame_child = tk.Frame(frame.get())
            frame_child.pack(side=tk.LEFT)
            label_name = ttk.Label(frame_child, text=label, font = font_1)
            label_name.pack(side=tk.TOP)
            self.entry = ttk.Entry(frame_child, width=width, textvariable=self.stringvar)
            self.entry.pack(side=tk.TOP)
        else:
            self.entry = ttk.Entry(frame.get(), width=width, textvariable=self.stringvar)
            self.entry.pack(side=tk.LEFT, anchor=tk.W)
    def get(self):
        return self.stringvar.get()
    
    def set(self, text):
        self.stringvar.set(text)
    def clear(self):
        self.stringvar.set('')

    def delete(self):
        try:
            next_widget = self.entry.tk_focusNext()
            if next_widget:
                next_widget.focus_set()
        except:
            pass  # フォーカス移動に失敗した場合は無視
        del self.stringvar
        self.entry.destroy()
        del self

class Entry_Medium: 
    hight = 2
    def __init__(self, frame: Frame, label = '', width = width.medium, side=LEFT):
        if label:
            frame_child = tk.Frame(frame.get())
            frame_child.pack(side=side)
            label_name = ttk.Label(frame_child, text=label, font = font_1)
            label_name.pack(side=tk.TOP)
            self.text = tks.ScrolledText(frame_child, width=width, height=self.hight, blockcursor=True, insertwidth = constant.insert_width)
            self.text.pack(side=tk.TOP)
        else:
            self.text = tks.ScrolledText(frame.get(), width=width, height=self.hight, blockcursor=True, insertwidth = constant.insert_width)
            self.text.pack(side=side)
        self.text.bind('<Tab>', focus_next)
        self.text.bind('<Shift-Tab>', focus_previous) 
    def get(self):
        return self.text.get("1.0", tk.END).rstrip('\n')
    def set(self, text):
        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, text)
    def clear(self):
        self.text.delete("1.0", tk.END)

class Entry_Long: 
    hight = 5
    def __init__(self, frame: Frame, label = '', width = width.long, side=TOP):
        if label:
            frame_child = tk.Frame(frame.get())
            frame_child.pack(side=side)
            label_name = ttk.Label(frame_child, text=label, font = font_1)
            label_name.pack(side=tk.TOP)
            self.text = tks.ScrolledText(frame_child, width=width, height=self.hight, blockcursor=True, insertwidth = constant.insert_width)
            self.text.pack(side=tk.TOP)
        else:
            self.text = tks.ScrolledText(frame.get(), width=width, height=self.hight, blockcursor=True, insertwidth = constant.insert_width)
            self.text.pack(side=side)
        self.text.bind('<Tab>', focus_next)
        self.text.bind('<Shift-Tab>', focus_previous)  
    def get(self):
        return self.text.get("1.0", tk.END).rstrip('\n')
    def set(self, text):
        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, text)
    def clear(self):
        self.text.delete("1.0", tk.END)

class Button: 
    def __init__(self, frame: Frame, label: str, command: Callable[[], None], side=LEFT):
        self.button = tk.Button(
            frame.get(), text=label, font=font_1, 
            command = lambda : command(), takefocus=True, 
            highlightthickness=constant.button_highlight_thickness,
            #highlightbackground="#011f38",  # ← 追加（青枠など）
            highlightcolor=constant.highlight_color)
        self.button.bind('<Return>', lambda *args: command())
        self.button.pack(side=side, anchor=anchor(side))
    
    def delete(self):
        try:
            next_widget = self.button.tk_focusNext()
            if next_widget:
                next_widget.focus_set()
        except:
            pass  # フォーカス移動に失敗した場合は無視
        self.button.destroy()
        del self

class Combobox:
    def __init__(self, frame: Frame, values: list, label: str ='', width = width.short, side = LEFT):
        if type(values) != list:
            print('valuesの型が間違っています。')
        self.stringvar = tk.StringVar()
        self.stringvar.set('')
        if not '' in values:
            values = [''] + values

        if label: #上に説明ラベルを付けるかどうか。
            frame_child = tk.Frame(frame.get())
            frame_child.pack(side=side)
            self.label = tk.Label(frame_child, text=label, font=font_1)
            self.label.pack(side=tk.TOP)
            self.combobox = ttk.Combobox(frame_child, textvariable= self.stringvar, values=values, width=width, font=font_1, state='readonly')
            self.combobox.pack(side=tk.TOP)
        else:
            self.combobox = ttk.Combobox(frame.get(), textvariable= self.stringvar, values=values, width=width, font=font_1, state='readonly')
            self.combobox.pack(side=side)
        self.combobox.bind('<MouseWheel>', disable_mousewheel) 

    def change_values(self, list_values: list):
        self.combobox['values'] = list_values

    def get(self):
        return self.stringvar.get()

    def set_values(self, values:list):
        self.combobox['values'] = values

    def bind(self, command: Callable[[], None]):
        self.combobox.bind('<<ComboboxSelected>>', command)

    def set(self, text):
        return self.stringvar.set(text)
    
    def clear(self):
        self.stringvar.set('')

    def delete(self):
        try:
            next_widget = self.combobox.tk_focusNext()
            if next_widget:
                next_widget.focus_set()
        except:
            pass  # フォーカス移動に失敗した場合は無視
        del self.stringvar
        self.combobox.destroy()
        del self

class Radio:
    def __init__(self, frame: Frame, label: str, width = width.medium, side = LEFT):
        self.stringvar_label = tk.StringVar()
        self.bool = False
        self.label = label
        self.set_stringvar()
        self.button = tk.Button(frame.get(), textvariable=self.stringvar_label, font=font_1, 
            command= lambda: self.change_bool(), 
            highlightthickness=constant.button_highlight_thickness,
            #highlightbackground="#011f38",  # ← 追加（青枠など）
            highlightcolor=constant.highlight_color)
        self.button.bind('<Return>', lambda *args: self.change_bool())
        self.button.pack(side=side)

    def set_stringvar(self):
        self.stringvar_label.set(self.label + ':' + str(self.bool))

    def change_bool(self):
        self.bool = not self.bool
        self.set_stringvar()

    def set(self, x:bool):
        self.bool = x
        self.set_stringvar()

    def get(self):
        return self.bool
    
    def delete(self):
        try:
            next_widget = self.button.tk_focusNext()
            if next_widget:
                next_widget.focus_set()
        except:
            pass  # フォーカス移動に失敗した場合は無視
        self.button.destroy()
        del self

class Enum:
    def __init__(self, frame: Frame, values:list[str], label: str,side = LEFT, command:None|Callable[[str], None]=None):
        self.stringvar_label = tk.StringVar()
        self.index = 0
        self.values = values
        self.label = label
        self.set_stringvar()
        self.button = tk.Button(frame.get(), textvariable=self.stringvar_label, font=font_1, 
            command= lambda: self.change_data(), 
            highlightthickness=constant.button_highlight_thickness,
            #highlightbackground="#011f38",  # ← 追加（青枠など）
            highlightcolor=constant.highlight_color)
        self.button.bind('<Return>', lambda *args: self.change_data())
        self.button.pack(side=side)
        self.command = command

    def set_stringvar(self):
        self.stringvar_label.set(self.label + ':' + str(self.values[self.index]))

    def change_data(self):
        self.index += 1
        if self.index == len(self.values):
            self.index = 0
        self.set_stringvar()
        if self.command:
            self.command(self.get())

    def set(self, value:str):
        self.index = self.values.index(value)
        self.set_stringvar()

    def get(self):
        return self.values[self.index]
    
    def delete(self):
        try:
            next_widget = self.button.tk_focusNext()
            if next_widget:
                next_widget.focus_set()
        except:
            pass  # フォーカス移動に失敗した場合は無視
        self.button.destroy()
        del self

#endregion
