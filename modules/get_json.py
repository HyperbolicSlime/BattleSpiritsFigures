import json

def read_json(path):
    with open(path, 'r', encoding='utf-8') as file: #encodingで日本語読み込み対応
        dict_data = json.load(file)
    return dict_data

def write_json(path, dict_data:dict):
    print(dict_data)
    with open(path, 'w', encoding='utf-8') as file: #encodingで日本語読み込み対応
        json.dump(dict_data, file, ensure_ascii=False, indent=4)#ensure_asciiで日本語書き込み対応