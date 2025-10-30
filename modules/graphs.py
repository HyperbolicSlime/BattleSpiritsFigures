from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import pagesizes
from reportlab.lib.units import mm #pdf内のサイズをmm表示
from reportlab.graphics.shapes import Drawing,Polygon
from reportlab.graphics import renderPDF
import numpy as np
from reportlab.pdfgen.pathobject import PDFPathObject #そういうオブジェクト。型宣言用。
from dataclasses import dataclass
#from enum import Enum
import platform
import os
from matplotlib import pyplot as plt
from matplotlib import patheffects as pff
from svglib.svglib import svg2rlg
from io import BytesIO

dataclass(frozen=True)
class colors:
    black = 'black'
    white = 'white'
    red = 'red'
    green = 'green'
    blue = 'blue'
    purple = 'purple'
    yellow = 'yellow'
    orange = 'orange'


#region フォント
match platform.system():
    case 'Windows':
        alphfont = 'gadugib'
        alphfontpos = "C:\\windows\\Fonts\\arial.ttf"
        pdfmetrics.registerFont(TTFont(alphfont, alphfontpos))
        textfont = "BIZ-UDGothicR"
        textfontpos = "C:\\windows\\Fonts\\BIZ-UDGothicR.ttc"
        pdfmetrics.registerFont(TTFont(textfont, textfontpos))
    case 'Darwin':
        alphfont = 'gadugib'
        alphfontpos = "/System/Library/Fonts/Supplemental/Arial.ttf"
        pdfmetrics.registerFont(TTFont(alphfont, alphfontpos))
        textfont = "BIZ-UDGothicR"
        textfontpos = "/Library/Fonts/SourceHanSansJP-Bold.ttf"
        if not os.path.exists(textfontpos):
            raise FileNotFoundError(f"フォントファイルが見つかりません: {textfontpos}")
        pdfmetrics.registerFont(TTFont(textfont, textfontpos))
        

#endregion

default_line_width = 1.5

dataclass(frozen=True)
class page_size:
    A0 = pagesizes.A0
    A1 = pagesizes.A1
    A2 = pagesizes.A2
    A3 = pagesizes.A3
    A4 = pagesizes.A4
    A4_square = (210*mm, 170*mm)
    A5 = pagesizes.A5

dataclass(frozen=True)
class direction:
    portrait = 0
    right = -90
    left = 90
    upside_down = 180

dataclass(frozen=True)
class loc:
    upper_right = 'upper right'
    upper_center = 'upper center'
    upper_left = 'upper left'
    center = 'center'
    center_left = 'center left'
    center_right = 'center right'
    lower_left =  'lower left'
    lower_center = 'lower center'
    lower_right = 'lower right'

class pdf_graph:
    def __init__(self, path_fig, size: page_size, direction_page: direction = direction.portrait):
        self.path_fig = path_fig
        match direction_page:
            case direction.portrait:
                self.size_page = np.array(pagesizes.landscape(size))
            case direction.right| direction.left:
                self.size_page = np.array(pagesizes.portrait(size))
        self.cc = canvas.Canvas(path_fig, pagesize=self.size_page) #portrait:縦向き,landscape:横向き

    def center_change(self, anchor: np.ndarray):
        self.cc.translate(anchor[0], anchor[1])
        #self.debug_dot([0,0], 'red')

    def rotate(self, dir: direction = direction.upside_down):
        self.cc.rotate(dir)

    def image(self, path_fig, pos, size, direction_fig: direction = direction.portrait, anchor = loc.center):
        self.cc.saveState()
        size_v = np.array([0, size[1]]) #縦方向
        size_h = np.array([size[0], 0]) #横方向
        match anchor:
            case loc.upper_right:
                center = pos - size/2
            case loc.upper_center:
                center = pos - size_v/2
            case loc.upper_left:
                center = pos + size_h/2 - size_v/2
            case loc.center_right:
                center = pos - size_h/2
            case loc.center:
                center = pos
            case loc.center_left:
                center = pos + size_h/2
            case loc.lower_right:
                center = pos - size_h/2 + size_v/2
            case loc.lower_center:
                center = pos + size_v/2
            case loc.lower_left:
                center = pos + size/2
        self.cc.translate(center[0], center[1])#画像の中心を回転の中心にする。
        self.cc.rotate(direction_fig)
        draw = -0.5*size
        self.cc.drawImage(path_fig, draw[0], draw[1], size[0], size[1], mask='auto')
        self.cc.restoreState()#回転を元に戻す

    def save(self):
        self.cc.save()
        print('saveしました。', self.path_fig)

    def draw_line(self, xy_start, xy_end, width = default_line_width):
        self.cc.setStrokeColorRGB(0, 0, 0)
        self.cc.setDash([])
        x1 = xy_start[0] 
        x2 = xy_end[0] 
        y1 = xy_start[1] 
        y2 = xy_end[1] 
        self.cc.setLineWidth(width)
        self.cc.line(x1, y1, x2, y2)

    def draw_dash(self, xy_start, xy_end, width = default_line_width):
        self.cc.setStrokeColorRGB(0, 0, 0)
        self.cc.setDash([5,5])
        x1 = xy_start[0] 
        x2 = xy_end[0] 
        y1 = xy_start[1] 
        y2 = xy_end[1] 
        self.cc.setLineWidth(width)
        self.cc.line(x1, y1, x2, y2)

    def _polygon(self, list_xy):
        self.cc.setFillColorRGB(0, 0, 0)
        arrow_path :PDFPathObject = self.cc.beginPath()
        for i, xy in enumerate(list_xy):
            if i ==0:
                arrow_path.moveTo(xy[0], xy[1])
            else:
                arrow_path.lineTo(xy[0], xy[1])
        arrow_path.close()
        self.cc.drawPath(arrow_path, stroke=1, fill=1)  # 塗りつぶす   

    def draw_arrow(self, xy_start, xy_end, arrow_size=7, width = default_line_width):
        """
        矢印を描画する関数（直線 + 矢印の先端）
        
        :param c: canvas オブジェクト
        :param x1, y1: 矢印の始点
        :param x2, y2: 矢印の終点
        :param arrow_size: 矢印の大きさ
        """
        # メインの直線（矢印の軸）
        self.draw_line(xy_start, xy_end, width=width)

        # 矢印の角度を計算
        angle = np.arctan2(xy_end[1] - xy_start[1], xy_end[0] - xy_start[0])  # ラジアン単位
        arrow_angle1 = angle + np.pi / 6  # 左側の矢印
        arrow_angle2 = angle - np.pi / 6  # 右側の矢印

        # 矢印の先端の2点を計算
        x3 = xy_end[0] - arrow_size * np.cos(arrow_angle1)
        y3 = xy_end[1] - arrow_size * np.sin(arrow_angle1)

        x4 = xy_end[0] - arrow_size * np.cos(arrow_angle2)
        y4 = xy_end[1] - arrow_size * np.sin(arrow_angle2)

        self._polygon([xy_end, (x3, y3), (x4, y4)])

    def draw_string(self, text, xy:np.ndarray, font_size = 13, color_in :colors|tuple = colors.black, color_out:colors|tuple = colors.white):
        if text:
            drawing = plot_text(text, font_size, color_in=color_in, color_out=color_out)
            draw_size = np.array([drawing.width, drawing.height])
            xy -= draw_size/2
            renderPDF.draw(drawing, canvas=self.cc, x=xy[0], y=xy[1])

    def debug_dot(self, xy, color:str='red'):
        match color:
            case 'red':
                self.cc.setFillColorRGB(1, 0, 0)
            case 'green':
                self.cc.setFillColorRGB(0, 1, 0)
            case 'blue':
                self.cc.setFillColorRGB(0, 0, 1)
        self.cc.circle(xy[0], xy[1], 5, stroke=0, fill=1)

def plot_text(text:str, font_size:float, color_in:colors|tuple, color_out: colors|tuple) -> Drawing:
    fig, ax = plt.subplots()

    match platform.system():
        case 'Windows':
            font = 'Yu Gothic'
        case 'Darwin': #MacOS
            font = 'YuGothic'

    ax.set_xlim(-2,2)
    ax.set_ylim(-2,2)
    # 枠線(Spines)・XY軸(Axis)ラベル非表示
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.axes.get_xaxis().set_visible(False)
    ax.axes.get_yaxis().set_visible(False)

    ax.text(-0.05, 0.0, text, 
            ha = 'center', va = 'center', fontname = font, fontsize=font_size, color = color_in,
            path_effects = [pff.withStroke(linewidth = 3, foreground= color_out, capstyle='round')]
            )
    image_data = BytesIO()
    fig.savefig(image_data, dpi=300, transparent=True, format = 'svg')
    image_data.seek(0)
    drawing :Drawing= svg2rlg(image_data)
    plt.close()
    return drawing


