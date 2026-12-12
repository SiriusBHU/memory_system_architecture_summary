#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HyperOS 2027 高层 VOC 对标（研究院 → 业务部高层），两页：

    第 1 页  简化版：字号整体放大、正文 14 磅；左栏每个方向一句话写问题与诉求并配佐证，
             右栏按解决的问题点分段（一个问题一段，技术与目标合成一两句），底部一条时间轴
    第 2 页  详细版：每栏分仿真、优化、目标三项，配「现状 → 优化后」示意图，时间轴列出九个交付件

用法：
    python3 build.py [输出.pptx]          # 默认输出到本目录 HyperOS-2027-VOC对标.pptx
预览（本机没有微软雅黑时，用 VOC_FONT 换一个黑体另出一份只供渲染，成品仍用微软雅黑）：
    VOC_FONT="Hiragino Sans GB" python3 build.py /tmp/preview.pptx
    soffice --headless --convert-to pdf /tmp/preview.pptx && pdftoppm -r 130 -png preview.pdf preview/P

只依赖 python-pptx。文案集中在「文案」一节，改词只需改那里；版式坐标单位是英寸。
配色、字体沿用《立项材料.pptx》：微软雅黑、深红 A00000、蓝色强调、浅灰与浅桃底。

数字与技术说法的出处（均取自 proposals/agentos-components/ppt/立项材料.pptx，没有自拟数字）：
    叠加场景内存均值优化 ≥150M              P31、P14
    KV 冷热分层、MoE 专家缓存优化            P30（并入内存栏，不对应 ≥150M 这个数字）
    长序列 Decode ≥30 TPS                   P28、P14
    模型加载 IO 零拷贝                       P30（并入推理栏）；入端选型：P36（「裁剪」不在立项稿里，
                                             来自用户对云转端课题的口径：指导加载、推理优化与模型裁剪）
    指令生成精度 90%、性能仿真精度 80%       P26（P13、P25 另有 75% 的口径：游戏图形负载仿真精度、
                                             端侧能耗评估精度、性能仿真器校准精度，与 P26 的 80% 口径不同）
    神经材质类负载性能提升 5%                P26；3DGS 性能提升 5%：P27、P13（两个独立的 5%）
    导出芯片硬化需求                         P13、P26
    AI 超分 / 插帧数据传输能耗 19.3%         P3（源稿没有写分母）
交付节点由立项稿的内部里程碑改写为业务可接收的交付件，并统一到 06 / 09 / 12：
内存、推理两栏原为 03 / 06 / 09，各晚一个季度；图形栏原为 06 / 08 / 12。
"""
import os
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

# ---------------------------------------------------------------- 文案

TITLE_HEAD = "HyperOS 2027"
TITLE_BODY = "：以建模仿真牵引弹性内存、云转端推理、AI+图形创新，支撑 Agent 落地、整机流畅不降级"

RESULT_2026 = "!!2026 成果：!!~~（待补充，一句话）~~"

LEFT_HEAD = "业务痛点与诉求"
RIGHT_HEAD = "2027 关键动作与目标"
DELIVER_HEAD = "2027 交付节点与交付内容"

# 富文本标记：**加粗**  !!深红加粗!!  @@蓝色加粗@@  ~~灰色~~
PAINS = [
    {
        "title": "X+Agent 叠加内存争用",
        "pain": "**痛点：**Agent 权重、KV 与常驻服务叠加前台应用，回收压力增大，引起!!应用丢帧卡顿、冷启动变慢!!",
        "ask": "**诉求：**@@Agent 落地后，前台流畅与后台保活不劣化@@",
    },
    {
        "title": "云侧模型入端性能难预估",
        "pain": "**痛点：**模型入端的性能与内存占用依赖真机逐一实测，!!选型与裁剪周期长!!；长上下文推理慢、首字时延偏长",
        "ask": "**诉求：**@@入端前可量化评估，长序列交互达到可用速度@@",
    },
    {
        "title": "AI+图形能效低、迭代慢",
        "pain": "**痛点：**AI 超分、插帧在 GPU 与 NPU 间多次整帧交互，!!数据传输能耗 19.3%!!；算法调优依赖实测反复迭代",
        "ask": "**诉求：**@@帧率与功耗达标，芯片硬化需求有量化依据@@",
    },
]

COLS = [
    {
        "title": "X+Agent 弹性内存机制仿真与优化",
        "sim": "!!仿真：!!构建会话级统一内存账本与冷热感知的回收代价模型，回放 X+Agent 多前台叠加负载，量化换出与重算开销",
        "opt": "!!优化：!!MemCG 水线自适应与场景关联主动回收，匿名页冷热识别与意图预取，KV 冷热分层与 MoE 专家缓存优化",
        "goal": "**目标：**@@支撑叠加场景内存均值优化 ≥150M@@",
        "fig": "效果示意：前台有压力时 Agent 释放内存",
        "deliver": [
            ("2027.06", "内存仿真平台与回收代价评估报告"),
            ("2027.09", "弹性内存优化方案原型"),
            ("2027.12", "多前台叠加场景收益验证报告"),
        ],
    },
    {
        "title": "云转端模型推理性能仿真与优化",
        "sim": "!!仿真：!!基于多 IP Roofline 模型解析算力与带宽性能上界，入端前预测 TTFT、TPS 与内存，支撑入端选型与裁剪",
        "opt": "!!优化：!!KV 稀疏与上下文压缩，专家路由多级缓存复用，异构多 IP 融合调度，模型加载 IO 零拷贝",
        "goal": "**目标：**@@支撑端侧长序列 Decode ≥30 TPS@@",
        "fig": "效果示意：快仿给出上界，优化逼近上界",
        "deliver": [
            ("2027.06", "云转端快仿工具与入端评估报告"),
            ("2027.09", "长序列推理优化方案原型"),
            ("2027.12", "异构融合调度方案与收益验证报告"),
        ],
    },
    {
        "title": "AI+图形仿真与性能优化",
        "sim": "!!仿真：!!构建 GPU+NPU 异构计算仿真平台，统一校准 XPU、存储与传输，指令生成精度 90%、性能仿真精度 80%",
        "opt": "!!优化：!!算子调优与分图决策，存算协同数据通路寻优，量化算子硬化收益并导出下一代芯片硬化需求",
        "goal": "**目标：**@@支撑神经材质、3DGS 性能各提升 5%@@",
        "fig": "效果示意：AI 超分数据通路寻优",
        "deliver": [
            ("2027.06", "AI+图形异构计算仿真平台"),
            ("2027.09", "算子调优与分图策略分析报告"),
            ("2027.12", "算子硬化与数据通路寻优收益报告"),
        ],
    },
]

NOTES = (
    "数字出处（立项材料.pptx）：内存均值优化 ≥150M 见 P31、P14；长序列 Decode ≥30 TPS 见 P28、P14；"
    "指令生成精度 90%、性能仿真精度 80% 见 P26；神经材质类负载性能提升 5% 见 P26，3DGS 性能提升 5% 见 P27，是两个独立的 5%；"
    "AI 超分 / 插帧数据传输能耗 19.3% 见 P3。KV 冷热分层、MoE 专家缓存与模型加载零拷贝出自 P30，入端选型出自 P36。"
    "三张配图均为效果示意，不含实测数据。"
    "业务痛点与诉求由立项稿的「瓶颈与痛点」反推，待用业务部真实 VOC 替换。"
    "交付节点：内存、推理两栏比立项稿（03 / 06 / 09）各晚一个季度。"
)

# ---------------------------------------------------------------- 样式

FONT = os.environ.get("VOC_FONT", "微软雅黑")
RED, BLUE, BLACK, WHITE = "A00000", "0000FF", "000000", "FFFFFF"
GREY_L, GREY_LINE, GREY_D, DARK = "F2F2F2", "BFBFBF", "7F7F7F", "404040"
BLUE_L, PEACH_L, GREEN_L, FIG_BG = "DBEEF4", "FDEADA", "EBF1DE", "FAFAFA"
TL_LINE, TL_MARK, TL_TEXT = "E9002F", "7F0000", "1D1D1A"      # 时间轴：红线、深红三角、框内字色（取自立项稿 P20）

LEFT, CENTER, RIGHT = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
TOP, MIDDLE = MSO_ANCHOR.TOP, MSO_ANCHOR.MIDDLE
NO_MARGIN = (0, 0, 0, 0)

SL = None                 # 当前幻灯片
WARN: list[str] = []      # 估算出的溢出风险

_TOKEN = re.compile(r"(\*\*.+?\*\*|!!.+?!!|@@.+?@@|~~.+?~~)")


def _rgb(h):
    return RGBColor.from_string(h)


def parse(s):
    """把富文本标记拆成 [(文字, 样式)]。"""
    out = []
    for part in _TOKEN.split(s):
        if not part:
            continue
        head = part[:2]
        if head == "**":
            out.append((part[2:-2], {"bold": True}))
        elif head == "!!":
            out.append((part[2:-2], {"bold": True, "color": RED}))
        elif head == "@@":
            out.append((part[2:-2], {"bold": True, "color": BLUE}))
        elif head == "~~":
            out.append((part[2:-2], {"color": GREY_D}))
        else:
            out.append((part, {}))
    return out


def plain(s):
    return re.sub(r"\*\*|!!|@@|~~", "", s)


def em(s):
    """估算一段文字的宽度（单位 em），用于标题缩字与溢出预警。"""
    w = 0.0
    for ch in s:
        o = ord(ch)
        if o >= 0x2E80 or ch in "→←↑↓":
            w += 1.0
        elif ch == " ":
            w += 0.30
        elif ch.isupper():
            w += 0.68
        elif ch.isdigit():
            w += 0.56
        elif ch in "+≥%":
            w += 0.78
        elif ch in ".,/·:":
            w += 0.35
        else:
            w += 0.56
    return w


def check(tag, text, width_in, size, max_lines, slack=1.08):
    """按估算宽度检查行数，超过预算就记一条预警。多行文本折行会浪费行尾，默认留 8% 余量。"""
    per_line = width_in * 72 / size
    need = em(plain(text)) / per_line
    lines = int(need * slack) + 1
    if lines > max_lines:
        WARN.append(f"{tag}: 估算 {lines} 行 > 预算 {max_lines} 行（{plain(text)[:16]}…）")


def setfont(run):
    run.font.name = FONT
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = OxmlElement("a:ea")
        rpr.insert_element_before(ea, "a:cs", "a:sym", "a:hlinkClick", "a:hlinkMouseOver", "a:rtl", "a:extLst")
    ea.set("typeface", FONT)


def put(tf, paras, size=10.5, color=BLACK, bold=False, align=LEFT, anchor=TOP,
        lead=None, gap=0, margins=(0.05, 0.03, 0.05, 0.03), wrap=True, indent=0):
    """往文本框写段落。paras：字符串（带标记）或 [(文字, 样式)]，或它们的列表。
    indent：第一段首行缩进（英寸），用来给行首的编号圆让位。"""
    tf.word_wrap = wrap
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (Inches(m) for m in margins)
    tf.vertical_anchor = anchor
    if isinstance(paras, str) or (paras and isinstance(paras[0], tuple)):
        paras = [paras]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        if lead:
            para.line_spacing = Pt(lead)
        if gap and i:
            para.space_before = Pt(gap)
        if indent and i == 0:
            para._p.get_or_add_pPr().set("indent", str(int(Inches(indent))))
        for txt, st in (parse(p) if isinstance(p, str) else p):
            r = para.add_run()
            r.text = txt
            r.font.size = Pt(st.get("size", size))
            r.font.bold = st.get("bold", bold)
            r.font.color.rgb = _rgb(st.get("color", color))
            setfont(r)


def no_style(shape):
    """去掉对主题样式的引用，避免继承主题里的阴影与配色；填充、线条、字色全部显式给出。"""
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def rect(x, y, w, h, fill=None, line=None, lw=0.75, dash=False, shape=MSO_SHAPE.RECTANGLE, radius=None):
    s = SL.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    no_style(s)
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = _rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = _rgb(line)
        s.line.width = Pt(lw)
        if dash:
            s.line.dash_style = MSO_LINE.DASH
    else:
        s.line.fill.background()
    if radius is not None:
        s.adjustments[0] = radius
    return s


def box(x, y, w, h, text, fill=None, line=None, lw=0.75, dash=False, shape=MSO_SHAPE.RECTANGLE,
        radius=None, **kw):
    """带文字的形状，文字默认水平垂直居中。"""
    s = rect(x, y, w, h, fill, line, lw, dash, shape, radius)
    kw.setdefault("align", CENTER)
    kw.setdefault("anchor", MIDDLE)
    kw.setdefault("margins", (0.02, 0.01, 0.02, 0.01))
    put(s.text_frame, text, **kw)
    return s


def label(x, y, w, h, text, **kw):
    """无边框文本框。"""
    s = SL.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    put(s.text_frame, text, **kw)
    return s


def arrow(x1, y1, x2, y2, color=GREY_D, lw=1.0, end=True, start=False, dash=False):
    """直线；end / start 控制终点、起点是否带箭头。"""
    c = SL.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    no_style(c)
    c.line.color.rgb = _rgb(color)
    c.line.width = Pt(lw)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    ln = c.line._get_or_add_ln()
    for on, tag in ((start, "a:headEnd"), (end, "a:tailEnd")):     # headEnd 必须排在 tailEnd 前
        if on:
            e = OxmlElement(tag)
            e.set("type", "triangle")
            e.set("w", "med")
            e.set("len", "med")
            ln.append(e)
    return c


def num(cx, cy, n, d=0.26, size=10.5):
    """深红圆形编号，圆心 (cx, cy)。左右两侧同号表示痛点与动作一一对应。"""
    return box(cx - d / 2, cy - d / 2, d, d, str(n), fill=RED, line=WHITE, lw=1.0, shape=MSO_SHAPE.OVAL,
               size=size, bold=True, color=WHITE, margins=NO_MARGIN, wrap=False)


# ---------------------------------------------------------------- 版面坐标（英寸）

X0, X1 = 0.34, 13.00            # 左右版心
W = X1 - X0
LW = 2.92                       # 左栏宽（约四分之一）
RX = X0 + LW + 0.14             # 右区起点
RW = X1 - RX
CGAP = 0.12
CW = (RW - 2 * CGAP) / 3        # 子栏宽

Y_TITLE, Y_2026, Y_HEAD, Y_BODY = 0.28, 0.86, 1.36, 1.78
Y_CARD_END, Y_DELIVER, Y_END = 5.66, 5.76, 7.20
Y_FIG, H_FIG = 3.92, 1.66


def col_x(i):
    return RX + i * (CW + CGAP)


# ---------------------------------------------------------------- 三张效果示意图

def fig_frame(i):
    fx, fw = col_x(i) + 0.08, CW - 0.16
    rect(fx, Y_FIG, fw, H_FIG, fill=FIG_BG, line=GREY_LINE, lw=0.5)
    label(fx, Y_FIG + 0.03, fw, 0.22, COLS[i]["fig"], size=9, bold=True, color=DARK, align=CENTER,
          anchor=MIDDLE, margins=NO_MARGIN)
    return fx, Y_FIG, fw


def row_tag(x, y, h, text):
    label(x, y, 0.44, h, text, size=9, bold=True, color=DARK, align=CENTER, anchor=MIDDLE, margins=NO_MARGIN)


def seg_bar(bx, y, bw, h, segs, size=8.5):
    """按比例画一行内存占用条。segs: [(文字, 占比, 填充, 线色, 是否虚线, 字色)]。返回各段 (x, w)。"""
    out, x = [], bx
    for text, frac, fill, line, dash, color in segs:
        w = bw * frac
        box(x, y, w, h, text, fill=fill, line=line, lw=0.75, dash=dash, size=size, color=color,
            margins=NO_MARGIN, wrap=False)
        out.append((x, w))
        x += w
    return out


def fig_memory(i):
    """现状：Agent 与常驻服务占用固定，挤占前台；弹性：前台有压力时把冷数据换出到 zRAM / UFS，
    Agent 与常驻服务收缩，释放出的内存留给前台，切回时再预取。各段宽度只是示意，不按实测比例。"""
    fx, fy, fw = fig_frame(i)
    bx, bw, bh = fx + 0.50, fw - 0.58, 0.28
    y1, y2 = fy + 0.31, fy + 0.81

    row_tag(fx + 0.04, y1, bh, "现状")
    seg_bar(bx, y1, bw, bh, [
        ("前台应用 X", 0.38, BLUE_L, GREY_D, False, BLACK),
        ("Agent", 0.32, PEACH_L, RED, False, RED),
        ("常驻", 0.17, GREEN_L, GREY_D, False, BLACK),
        ("其余", 0.13, GREY_L, GREY_D, False, BLACK),
    ])
    label(bx, y1 + bh + 0.01, bw, 0.20, "叠加挤占，回收抖动引起!!丢帧卡顿!!", size=8.5, color=DARK,
          anchor=MIDDLE, margins=NO_MARGIN)

    row_tag(fx + 0.04, y2, bh, "弹性")
    segs = seg_bar(bx, y2, bw, bh, [
        ("前台应用 X", 0.38, BLUE_L, GREY_D, False, BLACK),
        ("释放", 0.14, WHITE, RED, True, RED),              # 紧挨前台：释放出的内存留给前台
        ("Agent", 0.22, PEACH_L, RED, False, RED),
        ("常驻", 0.13, GREEN_L, GREY_D, False, BLACK),
        ("其余", 0.13, GREY_L, GREY_D, False, BLACK),
    ])
    ax = segs[2][0] + segs[2][1] / 2                      # Agent 段中点
    zy = fy + 1.35
    arrow(ax, y2 + bh + 0.01, ax, zy - 0.01, color=RED, lw=1.0, end=True, start=True)
    box(bx, zy, bw, 0.26, "zRAM / UFS：冷数据换出，切回预取", fill=BLUE_L, line=GREY_D, size=8.5,
        margins=NO_MARGIN, wrap=False)


def fig_inference(i):
    """云侧模型经多 IP 快仿得到入端方案；快仿给出各 IP 的性能上界，优化把工作点向上界推近。"""
    fx, fy, fw = fig_frame(i)

    cw, ch, gap = 0.78, 0.24, 0.25
    x = fx + (fw - 3 * cw - 2 * gap) / 2
    y = fy + 0.31
    for k, (text, fill, line, color) in enumerate([
        ("云侧模型", WHITE, GREY_D, BLACK),
        ("多 IP 快仿", PEACH_L, RED, RED),
        ("入端方案", WHITE, GREY_D, BLACK),
    ]):
        box(x, y, cw, ch, text, fill=fill, line=line, size=8.5, color=color, bold=(k == 1),
            margins=NO_MARGIN, wrap=False)
        if k < 2:
            arrow(x + cw + 0.02, y + ch / 2, x + cw + gap - 0.02, y + ch / 2)
        x += cw + gap

    ox, oy = fx + 0.44, fy + 1.44                         # 坐标原点
    arrow(ox, oy, ox, fy + 0.66, color=GREY_D, lw=0.75)    # 纵轴
    arrow(ox, oy, fx + fw - 0.12, oy, color=GREY_D, lw=0.75)   # 横轴
    label(fx - 0.04, fy + 0.60, 0.40, 0.18, "性能", size=8, color=GREY_D, align=RIGHT, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)
    label(fx + fw - 0.82, oy + 0.01, 0.74, 0.18, "算术强度", size=8, color=GREY_D, align=RIGHT,
          anchor=MIDDLE, margins=NO_MARGIN, wrap=False)

    roof = oy - 0.68
    kx = ox + 1.30                                        # 拐点
    sx, sy = ox + 0.10, oy - 0.08                         # 斜线起点
    arrow(sx, sy, kx, roof, color=DARK, lw=1.5, end=False)
    arrow(kx, roof, ox + 2.24, roof, color=DARK, lw=1.5, end=False)
    label(ox + 0.30, roof + 0.07, 0.62, 0.18, "带宽上界", size=8, color=DARK, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)
    label(kx + 0.22, roof - 0.19, 0.62, 0.18, "算力上界", size=8, color=DARK, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)

    # 长序列 Decode 受带宽限制：工作点在拐点左侧、斜线（带宽上界）之下，优化后向斜线逼近
    px, d = ox + 0.95, 0.11
    slope_y = sy + (px - sx) / (kx - sx) * (roof - sy)
    y_now, y_opt = oy - 0.10, slope_y + 0.10
    rect(px - d / 2, y_now - d / 2, d, d, fill=GREY_D, shape=MSO_SHAPE.OVAL)
    rect(px - d / 2, y_opt - d / 2, d, d, fill=RED, shape=MSO_SHAPE.OVAL)
    arrow(px, y_now - d / 2 - 0.01, px, y_opt + d / 2 + 0.01, color=RED, lw=1.0)
    label(px + 0.10, y_now - 0.09, 0.50, 0.18, "现状", size=8, color=GREY_D, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)
    label(px + 0.10, y_opt - 0.09, 0.50, 0.18, "!!优化后!!", size=8, anchor=MIDDLE, margins=NO_MARGIN,
          wrap=False)


def fig_graphics(i):
    """现状：GPU 与远端 NPU 经 SLC 整帧往返（源稿 P3 的 AI 超分数据流）；
    寻优后：分图把算子放到 GPU 内的矩阵单元就近执行，去 NPU 的往返减少。"""
    fx, fy, fw = fig_frame(i)
    bx, bw, bh = fx + 0.50, fw - 0.58, 0.28
    y1, y2 = fy + 0.36, fy + 1.03

    row_tag(fx + 0.04, y1, bh, "现状")
    wa, wb = 0.72, 0.44
    gap = (bw - 2 * wa - wb) / 2
    xs = [bx, bx + wa + gap, bx + wa + gap + wb + gap]
    for x, w, text in ((xs[0], wa, "GPU 渲染"), (xs[1], wb, "SLC"), (xs[2], wa, "NPU 推理")):
        box(x, y1, w, bh, text, fill=WHITE, line=GREY_D, size=8.5, margins=NO_MARGIN, wrap=False)
    for xa, xb in ((xs[0] + wa, xs[1]), (xs[1] + wb, xs[2])):       # 一去一回两条箭头
        arrow(xa + 0.02, y1 + 0.09, xb - 0.02, y1 + 0.09, color=RED, lw=1.0)
        arrow(xb - 0.02, y1 + 0.19, xa + 0.02, y1 + 0.19, color=RED, lw=1.0)
    label(bx, y1 + bh + 0.02, bw, 0.20, "整帧多次往返，数据传输能耗 !!19.3%!!", size=8.5, color=DARK,
          anchor=MIDDLE, margins=NO_MARGIN)

    row_tag(fx + 0.04, y2, bh, "寻优后")
    gw = 1.46                                              # GPU 容器，内含渲染与矩阵单元两个子块
    rect(bx, y2 - 0.04, gw, bh + 0.08, fill=GREY_L, line=GREY_D)
    label(bx + 0.02, y2 - 0.04, 0.36, bh + 0.08, "GPU", size=8.5, bold=True, align=CENTER, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)
    box(bx + 0.40, y2, 0.42, bh, "渲染", fill=WHITE, line=GREY_D, size=8.5, margins=NO_MARGIN, wrap=False)
    box(bx + 0.84, y2, 0.58, bh, "矩阵单元", fill=PEACH_L, line=RED, size=8.5, color=RED, bold=True,
        margins=NO_MARGIN, wrap=False)
    box(bx + bw - wa, y2, wa, bh, "NPU 推理", fill=WHITE, line=GREY_D, size=8.5, margins=NO_MARGIN,
        wrap=False)
    arrow(bx + gw + 0.02, y2 + bh / 2, bx + bw - wa - 0.02, y2 + bh / 2, color=GREY_D, lw=0.75, dash=True)
    label(bx, y2 + bh + 0.06, bw, 0.20, "分图后算子就近执行，!!跨 IP 往返减少!!", size=8.5, color=DARK,
          anchor=MIDDLE, margins=NO_MARGIN)


FIGS = [fig_memory, fig_inference, fig_graphics]


# ---------------------------------------------------------------- 简化版（第 1 页）：文案

S_TITLE = "以建模仿真驱动 HyperOS 2027 三项创新，支撑 Agent 落地、整机流畅不降级"
S_LEFT_HEAD = "业务问题与诉求"

# ask   左栏：问题与诉求合成一句话
# ev_h  左栏佐证小图的高度，默认 0.52；带题注加两行数字的是 0.72，此时句子只能三行
# paras 右栏：按解决的问题点分段，一个问题一段；行首深红是问题点，蓝色是目标
# lines 右栏文字的行数预算（14 磅下一行约 14–15 个字），余下的高度给效果图
S_ITEMS = [
    {
        "ask": "Agent 挤占前台内存，引起!!丢帧卡顿、冷启动变慢!!，需保证 Agent 落地后流畅不劣化。",
        "title": "弹性内存机制仿真与优化",
        "paras": [
            "!!Agent 挤占前台内存：!!构建会话级内存账本与回收代价模型，仿真驱动水线自适应与冷热预取，"
            "@@支撑叠加场景内存均值优化 ≥150M@@。",
        ],
        "lines": 6,
        "fig": "效果示意：前台有压力时弹性释放",
    },
    {
        "ask": "云侧模型入端性能依赖真机逐一实测，!!长上下文推理慢!!，需入端前可评估、长序列可用。",
        "ev_h": 0.72,
        "title": "云转端推理性能仿真与优化",
        "paras": [
            "!!入端性能难预估：!!基于多 IP Roofline 快仿，入端前预测 TTFT、TPS 与内存，支撑入端选型与裁剪。",
            "!!长上下文推理慢：!!以 KV 稀疏压缩与专家路由多级缓存复用，@@支撑端侧长序列 Decode ≥30 TPS@@。",
        ],
        "lines": 8,
        "fig": "效果示意：优化使工作点逼近上界",
    },
    {
        "ask": "AI 超分、插帧在 GPU 与 NPU 间整帧往返，!!数据传输能耗 19.3%!!，需能效达标、硬化需求可量化。",
        "title": "AI+图形仿真与性能优化",
        "paras": [
            "!!跨 IP 传输能耗高：!!构建 GPU+NPU 异构仿真平台，寻优分图决策与数据通路，"
            "@@支撑神经材质、3DGS 性能各提升 5%@@。",
            "!!硬化缺量化依据：!!量化算子硬化收益，导出下一代芯片硬化需求。",
        ],
        "lines": 7,
        "fig": "效果示意：AI 超分数据通路寻优后",
    },
]

# 简化版时间轴：每个节点把三个方向合并成一句；九个具体交付件见详细版
S_DELIVER = [("2027.06", "仿真平台与评估报告"), ("2027.09", "优化方案原型"), ("2027.12", "收益验证报告")]

S_NOTES = (
    "本页是简化版，详细内容见下一页。数字出处（立项材料.pptx）：内存均值优化 ≥150M 见 P31、P14；"
    "长序列 Decode ≥30 TPS 见 P28、P14；神经材质类负载性能提升 5% 见 P26，3DGS 性能提升 5% 见 P27，是两个独立的 5%；"
    "AI 超分 / 插帧数据传输能耗 19.3% 见 P3；32K–128K 长上下文见 P28；KV 丢弃后重算需 6–14 秒见 P30。"
    "左栏三张小图是现状佐证，右栏三张是效果示意；图中数字取自立项稿，没有本页新测的数据。"
    "32K–128K 与 6–14 秒出自立项稿不同页、不同语境：前者是 Agent 长上下文的规模，后者是会话 KV 丢弃后的重算时间。"
    "Decode ≥30 TPS 在立项稿 P28 里对应专家路由多级缓存复用。"
    "问题与诉求由立项稿的「瓶颈与痛点」反推，待用业务部真实 VOC 替换。"
)

S_BODY, S_LEAD, S_FIG = 14, 18, 10          # 正文字号、行距（磅）、图内字号


# ---------------------------------------------------------------- 简化版：左栏三张佐证小图（高 0.52 英寸）

def s_caption(x, y, w, text):
    label(x, y, w, 0.20, text, size=S_FIG, color=GREY_D, anchor=MIDDLE, margins=NO_MARGIN, wrap=False)


def s_ev_memory(x, y, w):
    """现状内存占用：Agent 与常驻服务占用固定，挤占前台应用。各段宽度只是示意。"""
    s_caption(x, y, w, "现状内存占用（示意）")
    seg_bar(x, y + 0.22, w, 0.30, [
        ("前台应用 X", 0.36, BLUE_L, GREY_D, False, BLACK),
        ("Agent", 0.32, PEACH_L, RED, False, RED),
        ("常驻", 0.17, GREEN_L, GREY_D, False, BLACK),
        ("其余", 0.15, GREY_L, GREY_D, False, BLACK),
    ], size=S_FIG)


def s_ev_inference(x, y, w):
    """两条出自不同语境的数字，分两行写、各自写明主语：Agent 长上下文规模 32K–128K（立项稿 P28）；
    会话的 KV 丢弃后重算需 6–14 秒（P30，讲的是前缀缓存与会话切走切回，不是 32K–128K 下测的）。高 0.72。"""
    s_caption(x, y, w, "长上下文推理代价")
    for k, text in enumerate(("Agent 长上下文 !!32K–128K!!", "会话 KV 丢弃后重算 !!6–14 秒!!")):
        box(x, y + 0.22 + k * 0.26, w, 0.24, text, fill=WHITE, line=GREY_D, size=S_FIG, margins=NO_MARGIN,
            wrap=False)


def s_ev_graphics(x, y, w):
    """现状数据流：GPU 与远端 NPU 经 SLC 整帧往返（立项稿 P3 的 AI 超分数据流）。"""
    s_caption(x, y, w, "现状数据流（AI 超分）")
    wa, wb, h, yy = 0.82, 0.50, 0.30, y + 0.22
    gap = (w - 2 * wa - wb) / 2
    xs = [x, x + wa + gap, x + wa + gap + wb + gap]
    for bx, bw, text in ((xs[0], wa, "GPU 渲染"), (xs[1], wb, "SLC"), (xs[2], wa, "NPU 推理")):
        box(bx, yy, bw, h, text, fill=WHITE, line=GREY_D, size=S_FIG, margins=NO_MARGIN, wrap=False)
    for xa, xb in ((xs[0] + wa, xs[1]), (xs[1] + wb, xs[2])):       # 一去一回两条箭头
        arrow(xa + 0.02, yy + 0.10, xb - 0.02, yy + 0.10, color=RED, lw=1.0)
        arrow(xb - 0.02, yy + 0.20, xa + 0.02, yy + 0.20, color=RED, lw=1.0)


S_EVIDENCE = [s_ev_memory, s_ev_inference, s_ev_graphics]


# ---------------------------------------------------------------- 简化版：右栏三张效果图（只画优化后）

def s_fig_title(x, y, w, text, align=CENTER):
    label(x, y, w, 0.24, text, size=10.5, bold=True, color=DARK, align=align, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)


def s_fig_memory(fx, fy, fw, fh, title):
    """弹性释放后：冷数据换出到 zRAM / UFS，Agent 与常驻服务收缩，释放出的内存留给前台，切回时再预取。"""
    rect(fx, fy, fw, fh, fill=FIG_BG, line=GREY_LINE, lw=0.5)
    s_fig_title(fx, fy + 0.04, fw, title)
    bx, bw, bh, zh, gap = fx + 0.08, fw - 0.16, 0.34, 0.34, 0.28
    y0 = fy + 0.32 + max(0.0, (fh - 0.40 - (bh + gap + zh + 0.10 + 0.22)) / 2)
    segs = seg_bar(bx, y0, bw, bh, [
        ("前台应用 X", 0.36, BLUE_L, GREY_D, False, BLACK),
        ("释放", 0.15, WHITE, RED, True, RED),              # 紧挨前台：释放出的内存留给前台
        ("Agent", 0.23, PEACH_L, RED, False, RED),
        ("常驻", 0.13, GREEN_L, GREY_D, False, BLACK),
        ("其余", 0.13, GREY_L, GREY_D, False, BLACK),
    ], size=S_FIG)
    ax = segs[2][0] + segs[2][1] / 2                      # Agent 段中点
    zy = y0 + bh + gap
    arrow(ax, y0 + bh + 0.01, ax, zy - 0.01, color=RED, lw=1.0, end=True, start=True)
    box(bx, zy, bw, zh, "zRAM / UFS：冷数据换出，切回预取", fill=BLUE_L, line=GREY_D, size=S_FIG,
        margins=NO_MARGIN, wrap=False)
    label(bx, zy + zh + 0.10, bw, 0.22, "释放的内存留给前台，!!切回时预取恢复!!", size=S_FIG, color=DARK,
          align=CENTER, anchor=MIDDLE, margins=NO_MARGIN, wrap=False)


def s_fig_inference(fx, fy, fw, fh, title):
    """Roofline：长序列 Decode 受带宽限制，工作点在拐点左侧、带宽上界之下，优化后向上界逼近。"""
    rect(fx, fy, fw, fh, fill=FIG_BG, line=GREY_LINE, lw=0.5)
    s_fig_title(fx, fy + 0.04, fw, title)
    ox, oy = fx + 0.52, fy + fh - 0.24                    # 坐标原点
    arrow(ox, oy, ox, fy + 0.32, color=GREY_D, lw=0.75)    # 纵轴，从图题下面起
    arrow(ox, oy, fx + fw - 0.12, oy, color=GREY_D, lw=0.75)   # 横轴
    label(fx + 0.02, fy + 0.30, 0.44, 0.20, "性能", size=S_FIG, color=GREY_D, align=RIGHT, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)
    label(fx + fw - 0.96, oy + 0.02, 0.88, 0.20, "算术强度", size=S_FIG, color=GREY_D, align=RIGHT,
          anchor=MIDDLE, margins=NO_MARGIN, wrap=False)

    roof = fy + 0.46
    kx = ox + 1.30                                        # 拐点
    sx, sy = ox + 0.10, oy - 0.08                         # 斜线起点
    arrow(sx, sy, kx, roof, color=DARK, lw=1.5, end=False)
    arrow(kx, roof, fx + fw - 0.20, roof, color=DARK, lw=1.5, end=False)
    label(ox + 0.12, roof + 0.04, 0.70, 0.20, "带宽上界", size=S_FIG, color=DARK, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)
    label(ox + 1.72, roof + 0.03, 0.66, 0.20, "算力上界", size=S_FIG, color=DARK, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)

    px, d = ox + 1.05, 0.12
    slope_y = sy + (px - sx) / (kx - sx) * (roof - sy)
    y_now, y_opt = oy - 0.10, slope_y + 0.15            # 优化后的点贴近斜线但不压线
    rect(px - d / 2, y_now - d / 2, d, d, fill=GREY_D, shape=MSO_SHAPE.OVAL)
    rect(px - d / 2, y_opt - d / 2, d, d, fill=RED, shape=MSO_SHAPE.OVAL)
    arrow(px, y_now - d / 2 - 0.01, px, y_opt + d / 2 + 0.01, color=RED, lw=1.0)
    label(px + 0.12, y_now - 0.10, 0.50, 0.20, "现状", size=S_FIG, color=GREY_D, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)
    label(px + 0.12, y_opt - 0.10, 0.50, 0.20, "!!优化后!!", size=S_FIG, anchor=MIDDLE, margins=NO_MARGIN,
          wrap=False)


def s_fig_graphics(fx, fy, fw, fh, title):
    """寻优后：分图把算子放到 GPU 内的矩阵单元就近执行，去远端 NPU 的往返减少。"""
    rect(fx, fy, fw, fh, fill=FIG_BG, line=GREY_LINE, lw=0.5)
    s_fig_title(fx, fy + 0.04, fw, title)
    bx, bw, bh = fx + 0.08, fw - 0.16, 0.30
    y0 = fy + 0.36 + max(0.0, (fh - 0.44 - (bh + 0.08 + 0.10 + 0.22)) / 2)
    gw = 1.70                                              # GPU 容器，内含渲染与矩阵单元两个子块
    rect(bx, y0 - 0.04, gw, bh + 0.08, fill=GREY_L, line=GREY_D)
    label(bx + 0.03, y0 - 0.04, 0.40, bh + 0.08, "GPU", size=S_FIG, bold=True, align=CENTER, anchor=MIDDLE,
          margins=NO_MARGIN, wrap=False)
    box(bx + 0.45, y0, 0.46, bh, "渲染", fill=WHITE, line=GREY_D, size=S_FIG, margins=NO_MARGIN, wrap=False)
    box(bx + 0.95, y0, 0.71, bh, "矩阵单元", fill=PEACH_L, line=RED, size=S_FIG, color=RED, bold=True,
        margins=NO_MARGIN, wrap=False)
    nw = 0.80
    box(bx + bw - nw, y0, nw, bh, "NPU 推理", fill=WHITE, line=GREY_D, size=S_FIG, margins=NO_MARGIN,
        wrap=False)
    arrow(bx + gw + 0.03, y0 + bh / 2, bx + bw - nw - 0.03, y0 + bh / 2, color=GREY_D, lw=0.75, dash=True)
    label(bx, y0 + bh + 0.14, bw, 0.22, "分图后算子就近执行，!!跨 IP 往返减少!!", size=S_FIG, color=DARK,
          align=CENTER, anchor=MIDDLE, margins=NO_MARGIN, wrap=False)


S_FIGS = [s_fig_memory, s_fig_inference, s_fig_graphics]


# ---------------------------------------------------------------- 简化版（第 1 页）

def page_simple():
    lw = 3.00                                           # 左栏宽
    rx = X0 + lw + 0.14
    rw = X1 - rx
    cw = (rw - 2 * CGAP) / 3
    y_title, y_2026, y_head, y_body, y_card_end, y_deliver, y_end = 0.24, 0.84, 1.30, 1.72, 5.82, 5.92, 7.22

    def cx(i):
        return rx + i * (cw + CGAP)

    # 标题：以「建模仿真」开头，一行；三个方向的名字由栏标题承担
    size = 24.0
    while em(S_TITLE) * size / 72 > W - 0.6 and size > 20:
        size -= 0.5
    label(X0, y_title, W, 0.54, S_TITLE, size=size, bold=True, color=RED, anchor=MIDDLE, margins=NO_MARGIN)

    box(X0, y_2026, W, 0.36, RESULT_2026, fill=GREY_L, size=S_BODY, align=LEFT, margins=(0.12, 0, 0.12, 0))
    box(X0, y_head, lw, 0.34, S_LEFT_HEAD, fill=GREY_L, size=15, bold=True, color=RED)
    box(rx, y_head, rw, 0.34, RIGHT_HEAD, fill=GREY_L, size=15, bold=True, color=RED)

    # 左栏：每个方向一句话（问题 + 诉求），句子下面是现状佐证
    ph = (y_end - y_body - 2 * 0.10) / 3
    for i, it in enumerate(S_ITEMS):
        y = y_body + i * (ph + 0.10)
        rect(X0, y, lw, ph, fill=WHITE, line=GREY_LINE)
        num(X0 + 0.24, y + 0.235, i + 1, d=0.28, size=12)
        eh = it.get("ev_h", 0.52)
        label(X0 + 0.06, y + 0.08, lw - 0.12, ph - 0.08 - eh - 0.14, it["ask"], size=S_BODY, lead=S_LEAD,
              indent=0.34)
        check(f"简化版问题{i + 1}", "口口" + it["ask"], lw - 0.22, S_BODY, 4 if eh <= 0.52 else 3,
              slack=1.0)                                # 口口：首行缩进占两个字
        S_EVIDENCE[i](X0 + 0.10, y + ph - 0.08 - eh, lw - 0.20)

    # 右区：三个子栏，文字按问题点分段，余下高度给效果图
    for i, it in enumerate(S_ITEMS):
        x = cx(i)
        rect(x, y_body, cw, y_card_end - y_body, fill=WHITE, line=GREY_LINE)
        box(x, y_body, cw, 0.40, it["title"], fill=PEACH_L, line=RED, lw=1.25, size=S_BODY, bold=True, color=RED)
        if em(it["title"]) * S_BODY / 72 > cw - 2 * 0.19:
            WARN.append(f"简化版子栏{i + 1} 标题可能与编号圆重叠")
        ty = y_body + 0.44
        th = it["lines"] * S_LEAD / 72 + (len(it["paras"]) - 1) * 7 / 72 + 0.08
        label(x + 0.06, ty, cw - 0.12, th, it["paras"], size=S_BODY, lead=S_LEAD, gap=7)
        per_line = (cw - 0.22) * 72 / S_BODY
        est = sum(int(em(plain(t)) / per_line * 1.08) + 1 for t in it["paras"])
        if est > it["lines"]:
            WARN.append(f"简化版子栏{i + 1}: 估算 {est} 行 > 预算 {it['lines']} 行")
        fy = ty + th + 0.02
        S_FIGS[i](x + 0.08, fy, cw - 0.16, y_card_end - 0.08 - fy, it["fig"])
        num(x + 0.03, y_body + 0.03, i + 1, d=0.30, size=12)

    # 交付：一条时间轴，每个节点一句合并的话
    rect(rx, y_deliver, rw, y_end - y_deliver, fill=WHITE, line=GREY_LINE)
    box(rx, y_deliver, rw, 0.32, DELIVER_HEAD, fill=GREY_L, line=GREY_LINE, size=S_BODY, bold=True, color=RED)
    by, bh, bw = y_deliver + 0.39, 0.40, 2.40
    ly = by + bh + 0.11
    tw, th = 0.30, 0.09
    arrow(rx + 0.08, ly, rx + rw - 0.08, ly, color=TL_LINE, lw=3.5)
    for j, (date, text) in enumerate(S_DELIVER):
        mid = cx(j) + cw / 2
        box(mid - bw / 2, by, bw, bh, text, fill=GREY_L, line=BLACK, lw=1.0, size=S_BODY, color=TL_TEXT,
            margins=NO_MARGIN, wrap=False)
        rect(mid - tw / 2, ly - th, tw, th, fill=TL_MARK, shape=MSO_SHAPE.ISOSCELES_TRIANGLE)
        label(mid - bw / 2, ly + 0.03, bw, 0.28, date, size=S_BODY, bold=True, color=BLUE, align=CENTER,
              anchor=MIDDLE, margins=NO_MARGIN, wrap=False)

    SL.notes_slide.notes_text_frame.text = S_NOTES
    return size


# ---------------------------------------------------------------- 详细版（第 2 页）

def page_detail():
    # 标题：前标 24 磅，正文 16 磅。LibreOffice 在中西文交界处会自动加间距，实际比字宽之和多出约 0.3 英寸，
    # 16 磅在冬青黑体 W6 这种宽西文字体下也能一行放下；再按估算宽度兜底缩字
    s1, s2 = 24, 16.0
    while (em(TITLE_HEAD) * s1 + em(TITLE_BODY) * s2) / 72 > W - 0.15 and s2 > 14:
        s2 -= 0.5
    label(X0, Y_TITLE, W, 0.48, [(TITLE_HEAD, {"size": s1}), (TITLE_BODY, {"size": s2})], bold=True,
          color=RED, anchor=MIDDLE, margins=NO_MARGIN)

    # 2026 成果（占位）
    box(X0, Y_2026, W, 0.36, RESULT_2026, fill=GREY_L, size=12, align=LEFT, margins=(0.12, 0, 0.12, 0))

    # 左右两个区头
    box(X0, Y_HEAD, LW, 0.32, LEFT_HEAD, fill=GREY_L, size=13, bold=True, color=RED)
    box(RX, Y_HEAD, RW, 0.32, RIGHT_HEAD, fill=GREY_L, size=13, bold=True, color=RED)

    # 左栏：三条痛点与诉求，一点一个小框
    ph = (Y_END - Y_BODY - 2 * 0.10) / 3
    for i, p in enumerate(PAINS):
        y = Y_BODY + i * (ph + 0.10)
        rect(X0, y, LW, ph, fill=WHITE, line=GREY_LINE)
        label(X0 + 0.24, y + 0.08, LW - 0.30, 0.30, p["title"], size=12, bold=True, color=RED, anchor=MIDDLE)
        label(X0 + 0.06, y + 0.42, LW - 0.12, ph - 0.44, [p["pain"], p["ask"]], size=10.5, lead=14.5, gap=7)
        tw = LW - 0.12 - 0.10
        check(f"痛点{i + 1}", p["pain"], tw, 10.5, 3)
        check(f"诉求{i + 1}", p["ask"], tw, 10.5, 2)
        num(X0 + 0.03, y + 0.03, i + 1)

    # 右区：三个子栏
    for i, c in enumerate(COLS):
        x = col_x(i)
        rect(x, Y_BODY, CW, Y_CARD_END - Y_BODY, fill=WHITE, line=GREY_LINE)
        box(x, Y_BODY, CW, 0.34, c["title"], fill=PEACH_L, line=RED, lw=1.25, size=10.5, bold=True, color=RED)
        if em(c["title"]) * 10.5 / 72 > CW - 2 * 0.17:
            WARN.append(f"子栏{i + 1} 标题可能与编号圆重叠")
        label(x + 0.06, Y_BODY + 0.39, CW - 0.12, 1.33, [c["sim"], c["opt"]], size=10.5, lead=14.5, gap=5)
        tw = CW - 0.12 - 0.10
        check(f"仿真{i + 1}", c["sim"], tw, 10.5, 3)
        check(f"优化{i + 1}", c["opt"], tw, 10.5, 3)
        box(x + 0.06, Y_BODY + 1.76, CW - 0.12, 0.32, c["goal"], fill=BLUE_L, size=10, align=LEFT,
            margins=(0.05, 0, 0.02, 0), wrap=False)
        check(f"目标{i + 1}", c["goal"], CW - 0.12 - 0.07, 10, 1, slack=1.0)
        FIGS[i](i)
        num(x + 0.03, Y_BODY + 0.03, i + 1)

    # 交付节点与交付内容：整块只有一条时间轴（三个方向合并，不是每栏各画一条）。
    # 画法照立项稿 P20：浅灰黑边方框在上，红色箭头线上压深红三角，蓝色粗体日期在线下。
    # 每个日期节点一个框，框里三行，行首的 ①②③ 对应上面三个子栏。
    rect(RX, Y_DELIVER, RW, Y_END - Y_DELIVER, fill=WHITE, line=GREY_LINE)
    box(RX, Y_DELIVER, RW, 0.28, DELIVER_HEAD, fill=GREY_L, line=GREY_LINE, size=11, bold=True, color=RED)
    by, bh, bw = Y_DELIVER + 0.34, 0.62, 2.60           # 方框
    ly = by + bh + 0.11                                 # 红线
    tw, th = 0.30, 0.09                                 # 三角
    arrow(RX + 0.08, ly, RX + RW - 0.08, ly, color=TL_LINE, lw=3.5)
    marks = "①②③"
    for j, (date, _) in enumerate(COLS[0]["deliver"]):
        mid = col_x(j) + CW / 2
        lines = [f"!!{marks[i]}!! {c['deliver'][j][1]}" for i, c in enumerate(COLS)]
        assert all(c["deliver"][j][0] == date for c in COLS), "三个方向的交付日期必须一致"
        box(mid - bw / 2, by, bw, bh, lines, fill=GREY_L, line=BLACK, lw=1.0, size=9.5, color=TL_TEXT,
            align=LEFT, lead=12.5, margins=(0.14, 0, 0.04, 0), wrap=False)
        for t in lines:
            if em(plain(t)) * 9.5 / 72 > bw - 0.22:
                WARN.append(f"交付 {date}: 「{plain(t)}」一行放不下")
        rect(mid - tw / 2, ly - th, tw, th, fill=TL_MARK, shape=MSO_SHAPE.ISOSCELES_TRIANGLE)
        label(mid - bw / 2, ly + 0.04, bw, 0.24, date, size=10.5, bold=True, color=BLUE, align=CENTER,
              anchor=MIDDLE, margins=NO_MARGIN, wrap=False)

    SL.notes_slide.notes_text_frame.text = NOTES
    return s2


# ---------------------------------------------------------------- 两页合成

def build(out):
    global SL
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    SL = prs.slides.add_slide(prs.slide_layouts[6])
    s_size = page_simple()
    SL = prs.slides.add_slide(prs.slide_layouts[6])
    d_size = page_detail()
    prs.save(out)
    return s_size, d_size


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("HyperOS-2027-VOC对标.pptx")
    s_size, d_size = build(out)
    print(f"已生成 {out}（简化版标题 {s_size} 磅，详细版标题正文 {d_size} 磅）")
    for w in WARN:
        print("预警：", w)
