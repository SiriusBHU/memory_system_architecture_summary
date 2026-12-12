"""HyperOS 下一代软件架构子专项：三课题立项页的精简版（2026-12-11）。

同目录的 build.py 是详细版；本脚本另出一份 PPT，不改详细版。标题与痛点直接取详细版的字典
（数字只有一个出处），目标句、技术架构和关键技术在本文件里重写。

本版依据的意见（2026-12-11）：
  - 技术部分不需要占三分之二，最多一半：整页左右对半，左半问题与痛点，右半技术。
  - 技术架构重点是讲清楚逻辑和流程，小框里的内容可以省略；版面不要挤，间距大一些。
  - 目标尽量写满两行，底框高一点。
  - 关键技术用列表呈现：第一列名称，第二列技术内涵。
  - 课题二的结果除了敏感性分析，还要体现指令数与功耗的映射。

版式：
  标题      同详细版。
  目标      写满两行（九成左右，给行尾换行留余量），底框高 64。只写能力与模型精度，不新增收益承诺。
  左半      问题与痛点：一点一个框，字号比详细版大。
  右半      上面是技术架构，只画主流程、每块只留名称；下面是关键技术表，两列（关键技术、技术内涵），
            三行，技术内涵各两行，编号与架构图上的红色圆形编号对应。三页的架构仍各用一种画法和一组颜色：
              P1  自上而下四层，右侧一条迭代回路；
              P2  左右四段流水线（灰 → 蓝 → 红），底部一条复测回路；
              P3  老化（橙）与负载膨胀（绿）两路汇入映射模型，再分到敏感性分析与趋势预测。

三页的内容在 B1 / B2 / B3 字典里，改词只改字典。

运行（在 ppt_templates 的 uv 环境里）：
  cd ~/Projects/ppt_template && uv run python <本目录>/build_brief.py [--preview]
"""

import argparse
import importlib.util
from pathlib import Path

from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

HERE = Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location("hyperos_next_arch_build", HERE / "build.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)                      # 详细版脚本：只取字典和画图小部件，不触发生成

lib, ten = base.lib, base.ten
from ppt_templates.geometry import px_to_emu  # noqa: E402
from ppt_templates.preview import render_pngs  # noqa: E402

rect, box, text, poly, badge, arrow, block_arrow = (lib.rect, lib.box, lib.text, lib.poly, lib.badge, lib.arrow,
                                                    lib.block_arrow)
_txt, _bar, _chip, _mark, _sized, _tab = base._txt, base._bar, base._chip, base._mark, base._sized, base._tab

OUT = HERE / "HyperOS下一代架构-三课题立项-精简版.pptx"

# ---------------------------------------------------------------- 三页的内容
#
# goal：目标句，写满两行。arch：技术架构，只有主流程。
# techs：关键技术表的三行，(名称, 技术内涵)；名称里的 \n 是换行位置，技术内涵写两行。
# 富文本：!!深红加粗!!  @@蓝色加粗@@  **加粗**。

B1 = {
    "base": base.T1,
    "goal": "构建云侧模型入端的负载建模与精细化仿真能力，覆盖加载与推理两个阶段，在真机适配之前即可预测加载时延、"
            "首 Token 时延、Decode 速率与峰值内存，@@仿真精度不低于 85%@@；定位算力、带宽与内存瓶颈，"
            "支撑模型加载优化、推理优化与结构裁剪决策",
    "diagram": "t1",
    "arch": {
        "layers": [
            {"name": "输入", "fill": "beige", "boxes": ["云侧模型", "负载场景", "终端硬件规格"]},
            {"name": "负载建模", "mark": 1, "fill": "blue_l", "boxes": ["推理负载建模", "序列状态建模", "加载负载建模"]},
            {"name": "性能仿真", "mark": 2, "fill": "purple_l", "boxes": ["解析快仿", "事件级精细仿真", "真机校准"],
             "links": [">", "<"]},
            {"name": "寻优决策", "mark": 3, "fill": "peach_l", "boxes": ["加载优化", "推理优化", "模型裁剪"]},
        ],
        "downs": ["模型、场景与硬件规格", "统一负载描述（与硬件解耦）", "时延、速率与峰值内存预测"],
        "loop": "候选方案迭代",
    },
    "techs": [
        ("面向云转端的\n模型负载建模",
         "逐算子刻画计算量与访存量及 KV 增长、专家路由与加载行为，形成与硬件解耦的**统一负载描述**"),
        ("多保真度\n端到端性能仿真",
         "以**解析快仿**覆盖设计空间，以**事件级仿真**还原带宽争用与调频温控效应，并以真机微基准校准"),
        ("仿真驱动的加载、\n推理与裁剪寻优",
         "量化性能对加载策略、推理配置与结构参数的**敏感度**，在时延与内存约束下导出**可入端的模型规格**"),
    ],
}

B2 = {
    "base": base.T2,
    "goal": "构建进程与线程级的指令数-CPU 功耗模型，建立各簇、各频点下指令数到功耗的映射关系，"
            "实现动态性能模型与 DOU 模型下 CPU 功耗的@@预测精度不低于 90%@@；定位功耗敏感的进程与线程，"
            "给出指令数优化基线与功耗换算关系，牵引关键组件负载指令优化",
    "diagram": "t2",
    "arch": {
        "inputs": [("场景输入", ["动态性能模型", "DOU 模型"]),
                   ("信息输入", ["调度 trace", "PMU 信息", "功耗 trace"])],
        "load": {"title": "负载表征",
                 # 每张小卡：(标题, 自上而下的小框, 一句说明或 None)
                 "cards": [("负载聚合", ["线程计数", "进程聚合"], None),
                           ("指令 pattern", ["PMU 事件"], "少量、易获取")]},
        "model": {"title": "分频点功耗模型",
                  "grid": {"title": "每簇每频点一条公式", "rows": ["小核", "中核", "大核"],
                           "cols": ["f_{1}", "f_{2}", "f_{3}", "…", "f_{n}"]},
                  "formula": ["频点功耗 =", "F(占空比, PMU 特征)"],
                  "fit": ["以功耗 trace 辨识系数", "加权求和得 CPU 功耗"]},
        "result": {"title": "映射与敏感性",
                   # lines：(名称, 颜色, 纵轴起点, 纵轴终点)，都是 0–1 的示意值
                   "map": {"title": "指令数-功耗映射", "axes": ("指令数", "功耗"),
                           "lines": [("大核", "red", 0.16, 0.95), ("小核", "blue_d", 0.1, 0.46)]},
                   "sens": {"title": "敏感性分析",
                            "bars": [("进程 A", 1.0, "red"), ("进程 B", 0.74, "red"), ("进程 C", 0.5, "pink_m"),
                                     ("进程 D", 0.3, "grey_m")]}},
        "loop": "指令优化后复测：更新模型系数与指令数基线",
    },
    "techs": [
        ("轻量化的\n进程级负载表征",
         "按线程计数、**按进程聚合**负载，仅以指令数、周期数等**少量易获取的 PMU 事件**表征指令 pattern"),
        ("分频点\n功耗公式建模",
         "对各簇的**每个频点建立功耗公式**，以占空比与 PMU 特征为输入，以功耗 trace 为标签辨识系数"),
        ("指令数-功耗映射\n与敏感性分析",
         "将指令数折算为占空比，得到**指令数到功耗的映射**；按 DOU 模型加权，定位**功耗敏感的进程与线程**"),
    ],
}

B3 = {
    "base": base.T3,
    "goal": "构建覆盖器件、系统状态与运行态的老化因子体系和负载膨胀因子体系，建立老化-性能映射模型，"
            "实现设备老化态下应用启动时延与丢帧率的@@预测精度不低于 80%@@；识别 @@Top-3 关键因子@@并量化其影响，"
            "预测设备长期使用后的性能衰减趋势，牵引业务优化",
    "diagram": "t3",
    "arch": {
        "inputs": [("测试模型", ["启动模型", "丢帧模型", "老化模型"])],
        "heads": ["因子体系", "映射模型", "分析与预测"],
        "aging": {"title": "老化：能力衰退", "note": "负载不变，处理能力下降", "chips": ["器件", "状态", "运行态"]},
        "bloat": {"title": "负载膨胀：需求增长", "note": "设备不变，负载需求上升", "chips": ["用户数据", "应用", "系统"]},
        # (名称, 包含哪些量, 变化方向)
        "supply": ("资源供给能力", "带宽、内存、频点", "↓ 随老化下降"),
        "demand": ("负载需求量", "IO、内存、指令数", "↑ 随膨胀上升"),
        # 主式画成分式：分项耗时 = 需求量 / 供给能力
        "result": {"head": "分项耗时 =", "num": "需求量", "den": "供给能力", "outs": ["启动时延", "丢帧率"]},
        "sens": {"title": "敏感性分析",
                 "bars": [("Top-1", 1.0, "peach_d"), ("Top-2", 0.74, "green_d"), ("Top-3", 0.55, "peach_d"),
                          ("其余", 0.24, "grey_m")],
                 "legend": [("peach_d", "老化"), ("green_d", "膨胀")]},
        "trend": {"title": "趋势预测", "axes": ("使用时长", "时延"),
                  "curves": [("预测", "red", 0.8)]},
    },
    "techs": [
        ("老化与负载膨胀\n因子体系构建",
         "**老化**覆盖存储、电池、芯片、屏幕、存储末端、碎片化、内存泄漏、连续不关机；**负载膨胀**单独表征"),
        ("需求-供给式\n老化-性能映射建模",
         "老化映射为**资源供给能力**，膨胀映射为**负载需求量**，由二者之比得到分项耗时，合成时延与丢帧率"),
        ("敏感性分析与\n性能衰减趋势预测",
         "按敏感度识别 **Top-3 关键因子**，量化其对时延与丢帧的影响；按因子演化规律预测**性能衰减趋势**"),
    ],
}

PAGES = [B1, B2, B3]

# ---------------------------------------------------------------- 版面
#
# 画布 1280×720。标题 32–72；目标 78–142；正文 152–698，左右各半（各宽 596，中间隔 24）。
# 两栏顶上各一条标题条；右半的架构图在上、关键技术表在下。

PX = lib.PX_PER_PT
GOAL_Y, GOAL_H, GOAL_PT, GOAL_LINE = 80, 60, 14, 1.2
TOP, BOTTOM = 152, 698
MID_GAP = 24
HALF_W = (1216 - MID_GAP) / 2
PX0, TX0 = 32, 32 + HALF_W + MID_GAP                 # 问题栏、技术栏的左边
HEAD_H = 24                                          # 栏标题条的高度
BODY_TOP = TOP + HEAD_H + 10
TABLE_H, TABLE_HEAD_H, NAME_W = 216, 28, 192         # 关键技术表：总高、表头高、名称列宽
ARCH_BOTTOM = BOTTOM - TABLE_H - 14
TABLE_PT, TABLE_LINE = 12, 1.15


def _head(s, x, title):
    _tab(s, (x, TOP, HALF_W, HEAD_H), title, vertical=False)
    _sized(s, 12)


# ---------------------------------------------------------------- 目标与痛点

def _goal(s, md):
    rect(s, (32, GOAL_Y - 2, 1216, GOAL_H + 4), "grey_l", kind="rounded", radius=8)
    text(s, (40, GOAL_Y, 1200, GOAL_H), f"!!目标：!!{md}", style="body", valign="middle", gap_pt=0, check=False,
         line=GOAL_LINE)
    _sized(s, GOAL_PT)
    full, room = "目标：" + lib.plain(md), 2 * (1200 - 8)
    tight = ten.yahei_px(full, GOAL_PT) / room                 # PowerPoint 里的宽度
    loose = lib.text_em(full) * GOAL_PT * PX / room            # 加上中西文间距，接近预览
    print(f"  目标句占两行的 {tight:.0%}（PowerPoint 估算）、{loose:.0%}（预览估算）")
    if loose > 1:
        lib._warn("目标句可能超过两行")
    if tight > 0.93:
        lib._warn(f"目标句余量偏小（{tight:.0%}），行尾换行不巧时可能折到第三行")
    if tight < 0.85:
        lib._warn(f"目标句没有写满两行（{tight:.0%}）")
    done = "目标："                                            # 蓝色短语不要被第一行的行尾切开
    for t, color, _ in lib.runs_of(md):
        if color == "primary_text":
            for where, est in (("PowerPoint", lambda v: ten.yahei_px(v, GOAL_PT)),
                               ("预览", lambda v: lib.text_em(v) * GOAL_PT * PX)):
                if est(done) < room / 2 - 4 and est(done + t) > room / 2 + 4:
                    lib._warn(f"目标句里的「{t}」在{where}里可能跨行")
        done += t


def _pains(s, page):
    """左半：一点一个框。框比详细版宽一倍，正文取各框都排得下的最大字号；各框标题落在同一高度。"""
    pains = page["pains"]
    _head(s, PX0, "问题与痛点")
    gap = 12
    h = (BOTTOM - BODY_TOP - gap * (len(pains) - 1)) / len(pains)
    inner = HALF_W - 44
    title_pt, title_h, spacing = 14, 28, 1.3

    def body_h(body, pt):
        return base._lines(body, inner - 4, pt) * pt * PX * 1.32 * spacing

    for pt in (13, 12.5, 12):
        if all(title_h + 6 + body_h(b, pt) + 26 <= h for _, b in pains):
            break
    else:
        lib._warn("痛点框排不下")
    top_pad = (h - title_h - 6 - max(body_h(b, pt) for _, b in pains)) / 2
    for i, (title, body) in enumerate(pains):
        y = BODY_TOP + i * (h + gap)
        rect(s, (PX0, y, HALF_W, h), "bg", line="grey_line", kind="rounded", radius=8, line_width=0.75)
        bh = body_h(body, pt)
        ty = y + top_pad
        rect(s, (PX0, ty + 3, 4, title_h - 6), "red")                        # 标题左侧一小段深红竖条
        if ten.yahei_px(title, title_pt) > inner - 4:
            lib._warn(f"痛点标题一行放不下：{title}")
        text(s, (PX0 + 22, ty, inner, title_h), f"!!{title}!!", style="body", valign="middle", gap_pt=0, check=False)
        _sized(s, title_pt)
        text(s, (PX0 + 22, ty + title_h + 6, inner, bh + 6), body, style="body", gap_pt=0, check=False, line=spacing)
        _sized(s, pt)


# ---------------------------------------------------------------- 架构图共用的小部件
#
# 架构图的区域由调用方给出：b = (x, y, w, h)。

def _block(s, b, title, bar_fill, line, mark=None):
    """区块：白底、彩色细边、顶上一条标题条。返回里面可用的区域。"""
    x, y, w, h = b
    rect(s, b, "bg", line=line, kind="rounded", radius=8, line_width=1)
    _bar(s, (x + 3, y + 3, w - 6, 22), title, bar_fill, mark=mark)
    return (x + 6, y + 31, w - 12, h - 37)


def _fits(txt, pt, width, what):
    if ten.yahei_px(lib.plain(txt), pt) > width:
        lib._warn(f"{what}放不下：{txt}")


def _down(s, x, y1, y2, label, w):
    """层间向下的箭头，右边写往下传的是什么。"""
    arrow(s, (x, y1 + 2), (x, y2 - 2), color="grey_d", width=1.25)
    _txt(s, (x + 9, (y1 + y2) / 2 - 9, w, 18), label, 10, align="left", color="dark", wrap=False)
    _fits(label, 10, w, "层间说明")


def _mini_axes(s, b, xl, yl):
    """示意小图的坐标轴：纵轴名在左上，横轴名在右下，左下角注「示意」。返回原点与横纵跨度。"""
    x, y, w, h = b
    ox, oy, top, right = x + 7, y + h - 16, y + 17, x + w - 5
    arrow(s, (ox, oy), (ox, top - 9), color="grey_d", width=0.75)
    arrow(s, (ox, oy), (right, oy), color="grey_d", width=0.75)
    _txt(s, (ox + 5, y + 2, 40, 13), yl, 9, align="left", color="dark", wrap=False)
    _txt(s, (right - 70, oy + 2, 60, 13), xl, 9, align="right", color="dark", wrap=False)
    _txt(s, (ox + 1, oy + 2, 30, 13), "示意", 9, align="left", color="grey_d", wrap=False)
    return ox, oy, right - 9 - ox, oy - top


# ---------------------------------------------------------------- P1：自上而下四层

def _diagram_t1(s, a, b):
    x0, y0, w, h = b
    layers = a["layers"]
    lab_w, bx, br, ret_x = 92, x0 + 100, x0 + w - 24, x0 + w - 8       # 层名列宽、底板左右边、回路的 x
    lh, side, g = 46, 10, 18
    gap = (h - len(layers) * lh) / (len(layers) - 1)
    cx = (bx + br) / 2
    tops = []
    for i, ly in enumerate(layers):
        y = y0 + i * (lh + gap)
        tops.append(y)
        rect(s, (x0, y, lab_w, lh), "grey_m", kind="rounded", radius=6)
        if ly.get("mark"):                                   # 编号在层名左边
            _mark(s, x0 + 17, y + lh / 2, ly["mark"], d=18)
            _txt(s, (x0 + 29, y, lab_w - 31, lh), f"**{ly['name']}**", 11, align="left", wrap=False)
        else:
            _txt(s, (x0, y, lab_w, lh), f"**{ly['name']}**", 11)
        ten._band(s, (bx, y, br - bx, lh))
        boxes, links = ly["boxes"], ly.get("links")
        bw = (br - bx - 2 * side - (len(boxes) - 1) * g) / len(boxes)
        for k, name in enumerate(boxes):
            gx = bx + side + k * (bw + g)
            box(s, (gx, y + 7, bw, lh - 14), f"**{name}**", fill=ly["fill"], line="grey_line", line_width=0.5,
                kind="rounded", radius=5, style="detail", inset=1, gap_pt=0, check=False)
            _sized(s, 11)
            _fits(name, 11, bw - 8, "层内的框")
            if links and k < len(boxes) - 1:                 # 相邻两块之间的流向
                block_arrow(s, (gx + bw + 3, y + lh / 2 - 7, g - 6, 14), fill="grey_d",
                            direction="right" if links[k] == ">" else "left")
        if i < len(layers) - 1:
            _down(s, cx, y + lh, y + lh + gap, a["downs"][i], br - cx - 14)
    # ---- 右侧回路：寻优给出的候选方案回到输入
    y_from, y_to = tops[-1] + lh / 2, tops[0] + lh / 2
    poly(s, [(br + 1, y_from), (ret_x, y_from), (ret_x, y_to), (br + 2, y_to)], head=True, color="grey_d", width=1.25)
    label = a["loop"]
    lh2 = len(label) * 15 + 6
    box(s, (ret_x - 8, (y_from + y_to) / 2 - lh2 / 2, 16, lh2), "\n".join(label), fill="bg", style="caption",
        color="dark", inset=0, gap_pt=0, check=False)
    _sized(s, 9.5)


# ---------------------------------------------------------------- P2：左右四段流水线

def _t2_inputs(s, b, groups):
    ix, iy, iw, ih = _block(s, b, "输入", "grey_m", "grey_d")
    ch, cg, gap = 24, 8, 10
    hs = [22 + len(chips) * ch + (len(chips) - 1) * cg + 7 for _, chips in groups]
    cy = iy + (ih - sum(hs) - gap * (len(groups) - 1)) / 2
    if cy < iy:
        lib._warn("输入一栏排不下")
    pt = base._row_pt([c for _, chips in groups for c in chips], iw - 10)
    for (title, chips), gh in zip(groups, hs):
        rect(s, (ix, cy, iw, gh), "grey_l", kind="rounded", radius=6)
        _txt(s, (ix, cy + 3, iw, 18), f"**{title}**", 10, wrap=False)
        for k, c in enumerate(chips):
            _chip(s, (ix + 5, cy + 23 + k * (ch + cg), iw - 10, ch), c, "bg", pt)
        cy += gh + gap


def _t2_load(s, b, d):
    ix, iy, iw, ih = _block(s, b, d["title"], "blue_m", "blue_d", mark=1)
    cards, gap = d["cards"], 10
    need = [26 + len(chips) * 26 + (len(chips) - 1) * 16 + (19 if cap else 0) + 8 for _, chips, cap in cards]
    spare = (ih - sum(need) - (len(cards) - 1) * gap) / len(cards)
    if spare < 0:
        lib._warn(f"负载表征排不下（差 {-spare:.0f}px）")
    cy = iy
    for (title, chips, cap), nd in zip(cards, need):
        rect(s, (ix, cy, iw, nd + spare), "blue_l", kind="rounded", radius=6)
        ty = cy + spare / 2
        _txt(s, (ix, ty + 4, iw, 18), f"**{title}**", 10, wrap=False)
        _fits(title, 10, iw - 4, "负载表征小卡标题")
        y = ty + 26
        for k, c in enumerate(chips):                        # 自上而下，相邻小框之间一个箭头
            _chip(s, (ix + 7, y, iw - 14, 26), c, "bg", 10)
            if k < len(chips) - 1:
                arrow(s, (ix + iw / 2, y + 27), (ix + iw / 2, y + 41), color="grey_d", width=1.25)
            y += 42
        if cap:
            _txt(s, (ix, y - 12, iw, 15), cap, 9.5, color="dark", wrap=False)
            _fits(cap, 9.5, iw - 4, "负载表征小卡说明")
        cy += nd + spare + gap


def _t2_model(s, b, d):
    ix, iy, iw, ih = _block(s, b, d["title"], "blue_m", "blue_d", mark=2)
    # ---- 簇 × 频点：每格一条公式
    g = d["grid"]
    lab, cw, hh, rh = 30, 22, 13, 16
    h1, g1 = 8 + 20 + hh + rh * len(g["rows"]) + 9, 14
    rect(s, (ix, iy, iw, h1), "blue_l", kind="rounded", radius=6)
    _txt(s, (ix, iy + 6, iw, 18), f"**{g['title']}**", 10, wrap=False)
    _fits(g["title"], 10, iw - 4, "网格标题")
    gx, gy = ix + (iw - lab - cw * len(g["cols"])) / 2 - 3, iy + 28
    for j, c in enumerate(g["cols"]):
        base._formula(s, (gx + lab + j * cw, gy, cw, hh), c, 9, align="center")
    for i, r in enumerate(g["rows"]):
        ry = gy + hh + i * rh
        _txt(s, (gx, ry, lab, rh), r, 9, wrap=False)
        for j, c in enumerate(g["cols"]):
            if c == "…":
                _txt(s, (gx + lab + j * cw, ry, cw, rh), "…", 9)
                continue
            rect(s, (gx + lab + j * cw + 1, ry + 1, cw - 2, rh - 2), "bg", line="blue_d", line_width=0.5)
    block_arrow(s, (ix + iw / 2 - 8, iy + h1 + 2, 16, g1 - 4), fill="grey_d", direction="down")
    # ---- 功耗公式：只写输入与输出的关系；系数怎么来、怎么汇成 CPU 功耗写在公式下面
    y2, h2 = iy + h1 + g1, ih - h1 - g1
    rect(s, (ix, y2, iw, h2), "blue_l", line="blue_d", kind="rounded", radius=6, line_width=0.75)
    f1, f2 = d["formula"]
    fit = d["fit"]
    fy = y2 + (h2 - 54 - len(fit) * 15) / 2
    _txt(s, (ix, fy, iw, 22), f"**{f1}**", 11, wrap=False)
    _txt(s, (ix, fy + 22, iw, 22), f"**{f2}**", 10, wrap=False)
    _fits(f2, 10, iw - 24, "功耗公式")
    for k, ln in enumerate(fit):
        _txt(s, (ix, fy + 54 + k * 15, iw, 15), ln, 9.5, color="dark", wrap=False)
        _fits(ln, 9.5, iw - 10, "公式下的说明")


def _t2_result(s, b, d):
    ix, iy, iw, ih = _block(s, b, d["title"], "pink_m", "red", mark=3)
    g = 12
    ch = (ih - g) / 2

    def card(k, c):
        """一张结果卡片：上面一行深红标题，下面一张白底示意小图。返回小图的区域。"""
        cy = iy + k * (ch + g)
        rect(s, (ix, cy, iw, ch), "pink_l", kind="rounded", radius=6)
        _txt(s, (ix, cy + 4, iw, 18), f"!!{c['title']}!!", 10.5, wrap=False)
        _fits(c["title"], 10.5, iw - 14, "结果卡片标题")
        cb = (ix + 5, cy + 25, iw - 10, ch - 30)
        rect(s, cb, "bg", line="grey_line", kind="rounded", radius=5, line_width=0.5)
        return cb

    # ---- 指令数-功耗映射：不同核型下，功耗随指令数变化的斜率不同
    m = d["map"]
    ox, oy, sx, sy = _mini_axes(s, card(0, m), *m["axes"])
    span = sx - 30                                           # 右边留出写名字的位置
    for name, color, v0, v1 in m["lines"]:
        arrow(s, (ox, oy - sy * v0), (ox + span, oy - sy * v1), color=color, width=1.5, head=False)
        _txt(s, (ox + span + 3, oy - sy * v1 - 7, 28, 13), name, 9, align="left", color="dark", wrap=False)
    block_arrow(s, (ix + iw / 2 - 8, iy + ch + 1, 16, g - 2), fill="grey_d", direction="down")
    # ---- 敏感性分析：按功耗敏感度给进程排序
    sn = d["sens"]
    x, y, w, h = card(1, sn)
    _txt(s, (x + w - 32, y + h - 16, 28, 13), "示意", 9, align="right", color="grey_d", wrap=False)
    base._hbars(s, (x + 2, y + 10, w - 10, h - 20), sn["bars"], 44, bar_h=8)


def _diagram_t2(s, a, b):
    x0, y0, w, h = b
    h -= 24                                                  # 底下留一条回路
    wa, wb, wd, gap = 112, 112, 136, 20
    wc = w - wa - wb - wd - 3 * gap
    xa = x0
    xb = xa + wa + gap
    xc = xb + wb + gap
    xd = xc + wc + gap
    _t2_inputs(s, (xa, y0, wa, h), a["inputs"])
    _t2_load(s, (xb, y0, wb, h), a["load"])
    _t2_model(s, (xc, y0, wc, h), a["model"])
    _t2_result(s, (xd, y0, wd, h), a["result"])
    for gx in (xa + wa, xb + wb, xc + wc):                   # 四段之间的流向
        block_arrow(s, (gx + 2, y0 + h / 2 - 9, gap - 4, 18), fill="grey_d")
    # ---- 回路：指令优化后复测，从结果回到输入
    yb = y0 + h
    yl, xs, xe = yb + 13, xd + wd / 2, xa + wa / 2
    poly(s, [(xs, yb + 1), (xs, yl), (xe, yl), (xe, yb + 2)], head=True, color="grey_d", width=1.25)
    lw = ten.yahei_px(a["loop"], 9.5) + 16
    box(s, ((xs + xe) / 2 - lw / 2, yl - 8, lw, 16), a["loop"], fill="bg", style="caption", color="dark", inset=0,
        gap_pt=0, check=False)
    _sized(s, 9.5)


# ---------------------------------------------------------------- P3：两路因子汇入映射模型，再分到两类结果

def _t3_panel(s, b, d, tint, line):
    """一路因子：着色面板，里面一行标题、一句说明、一行白底小框。"""
    x, y, w, h = b
    rect(s, b, tint, line=line, kind="rounded", radius=8, line_width=1)
    ty = y + (h - 72) / 2
    _txt(s, (x, ty, w, 20), f"**{d['title']}**", 10.5, wrap=False)
    _txt(s, (x, ty + 20, w, 17), d["note"], 9.5, color="dark", wrap=False)
    _fits(d["note"], 9.5, w - 8, "因子面板说明")
    chips = d["chips"]                                       # 小框按字数分宽，长的那个多占一点
    need = [ten.yahei_px(c, 10) for c in chips]
    padw = (w - 20 - (len(chips) - 1) * 5 - sum(need)) / len(chips)
    if padw < 8:
        lib._warn(f"因子小框放不下：{'、'.join(chips)}")
    cx = x + 10
    for c, nd in zip(chips, need):
        _chip(s, (cx, ty + 46, nd + padw, 26), c, "bg", 10)
        cx += nd + padw + 5


def _t3_map(s, b, a):
    """映射模型：左边上下两格是供给能力与需求量，右边一格用分式写「分项耗时 = 需求量 / 供给能力」并给出结果。
    返回左边两格的中线高度。"""
    x, y, w, h = b
    rect(s, b, "bg", line="grey_d", kind="rounded", radius=8, line_width=1)
    pad, wl, g, vg = 8, 122, 16, 10
    rh = (h - 2 * pad - vg) / 2
    mids = []
    for k, ((name, cap, trend), tint, line) in enumerate(((a["supply"], "peach_l", "peach_d"),
                                                          (a["demand"], "green_l", "green_d"))):
        ry = y + pad + k * (rh + vg)
        rect(s, (x + pad, ry, wl, rh), tint, line=line, kind="rounded", radius=6, line_width=0.5)
        ty = ry + (rh - 56) / 2
        _txt(s, (x + pad, ty, wl, 20), f"**{name}**", 10.5, wrap=False)
        _txt(s, (x + pad, ty + 20, wl, 16), cap, 9.5, color="dark", wrap=False)
        _fits(cap, 9.5, wl - 10, "供给 / 需求的说明")
        _txt(s, (x + pad, ty + 38, wl, 18), f"!!{trend}!!", 9.5, wrap=False)
        block_arrow(s, (x + pad + wl + 3, ry + rh / 2 - 7, g - 6, 14), fill="grey_d")
        mids.append(ry + rh / 2)
    # ---- 合成：分项耗时 = 需求量 / 供给能力，输出启动时延与丢帧率
    r = a["result"]
    xr = x + pad + wl + g
    wr = x + w - pad - xr
    rect(s, (xr, y + pad, wr, h - 2 * pad), "beige", line="grey_d", kind="rounded", radius=6, line_width=0.75)
    outs = r["outs"]
    total = 67 + 10 + 14 + 10 + len(outs) * 26 + (len(outs) - 1) * 5
    cy = y + pad + (h - 2 * pad - total) / 2
    _txt(s, (xr, cy, wr, 22), f"**{r['head']}**", 11, wrap=False)
    _txt(s, (xr, cy + 24, wr, 20), f"**{r['num']}**", 10.5, wrap=False)
    fw = max(ten.yahei_px(r["num"], 10.5), ten.yahei_px(r["den"], 10.5)) + 16
    arrow(s, (xr + wr / 2 - fw / 2, cy + 45.5), (xr + wr / 2 + fw / 2, cy + 45.5), color="dark", width=1, head=False)
    _txt(s, (xr, cy + 47, wr, 20), f"**{r['den']}**", 10.5, wrap=False)
    block_arrow(s, (xr + wr / 2 - 8, cy + 77, 16, 14), fill="grey_d", direction="down")
    for k, o in enumerate(outs):
        _chip(s, (xr + 8, cy + 101 + k * 31, wr - 16, 26), o, "bg", 10.5)
    return mids


def _t3_card(s, b, title):
    """结果卡片：上面一行深红标题，下面是示意小图的区域（返回）。"""
    x, y, w, h = b
    rect(s, b, "bg", line="grey_d", kind="rounded", radius=8, line_width=1)
    _txt(s, (x, y + 5, w, 18), f"!!{title}!!", 10.5, wrap=False)
    return (x + 6, y + 27, w - 12, h - 32)


def _t3_sens(s, b, d):
    x, y, w, h = _t3_card(s, b, d["title"])
    _txt(s, (x, y, 28, 13), "示意", 9, align="left", color="grey_d", wrap=False)
    lx = x + 30
    for fill, name in d["legend"]:                           # 条的颜色表示因子属于老化还是膨胀
        rect(s, (lx, y + 2, 9, 9), fill)
        _txt(s, (lx + 12, y, 28, 13), name, 9, align="left", wrap=False)
        lx += 41
    base._hbars(s, (x, y + 19, w - 2, h - 19 - 4), d["bars"], 38, bar_h=8)


def _t3_trend(s, b, d):
    ox, oy, sx, sy = _mini_axes(s, _t3_card(s, b, d["title"]), *d["axes"])
    n, span = 7, sx - 38                                     # 右边留出写名字的位置
    for name, color, rise in d["curves"]:                    # 随使用时长上升的曲线，用折线段逼近
        pts = [(ox + span * t / n, oy - sy * (0.1 + rise * (t / n) ** 1.7)) for t in range(n + 1)]
        for p, q in zip(pts, pts[1:]):
            arrow(s, p, q, color=color, width=1.5, head=False)
        _txt(s, (pts[-1][0] + 3, pts[-1][1] - 7, 40, 13), name, 9, align="left", color="dark", wrap=False)


def _diagram_t3(s, a, b):
    x0, y0, w, h = b
    base._t3_inputs(s, (x0, y0, w, 26), a["inputs"])
    w1, w3, gap = 168, 126, 18
    w2 = w - w1 - w3 - 2 * gap
    x1, x2, x3 = x0, x0 + w1 + gap, x0 + w - w3
    hy, ym = y0 + 36, y0 + 66
    for n, (hx, hw) in enumerate(((x1, w1), (x2, w2), (x3, w3)), 1):   # 三段的标题，编号对应三项关键技术
        _bar(s, (hx, hy, hw, 22), a["heads"][n - 1], "beige_m", mark=n)
    H, vg = y0 + h - ym, 12
    rh = (H - vg) / 2
    rows = [ym, ym + rh + vg]
    # ---- 一：两路因子。老化落到供给，负载膨胀落到需求
    _t3_panel(s, (x1, rows[0], w1, rh), a["aging"], "peach_l", "peach_d")
    _t3_panel(s, (x1, rows[1], w1, rh), a["bloat"], "green_l", "green_d")
    # ---- 二：映射模型
    for my in _t3_map(s, (x2, ym, w2, H), a):
        block_arrow(s, (x1 + w1 + 3, my - 8, gap - 6, 16), fill="grey_d")
    # ---- 三：两类结果
    _t3_sens(s, (x3, rows[0], w3, rh), a["sens"])
    _t3_trend(s, (x3, rows[1], w3, rh), a["trend"])
    for ry in rows:
        block_arrow(s, (x2 + w2 + 3, ry + rh / 2 - 8, gap - 6, 16), fill="grey_d")


DIAGRAMS = {"t1": _diagram_t1, "t2": _diagram_t2, "t3": _diagram_t3}


# ---------------------------------------------------------------- 关键技术表

def _cell(cell, md, fill, pt, align, color=None, bold=False, pad=(8, 3), line=None, border="grey_line"):
    lib._cell(cell, md, "body", fill, color=color, align=align, bold_all=bold, pad=pad)
    for p in cell.text_frame.paragraphs:
        if line:
            p.line_spacing = line
        for r in p.runs:
            r.font.size = Pt(pt)
    hex_ = lib.S["colors"][border].lstrip("#")
    for side in "LRTB":
        lib._border(cell, side, 0.75, hex_)


def _tech_table(s, b, techs):
    """两列的表：关键技术（名称，深红加粗，前面是红色圆形编号）与技术内涵（一句话，两行）。"""
    x, y, w, h = b
    t = s.shapes.add_table(len(techs) + 1, 2, *lib.emu_box(b)).table
    t.first_row = t.horz_banding = False
    t._tbl.tblPr.find(qn("a:tableStyleId")).text = lib.NO_STYLE
    t.columns[0].width, t.columns[1].width = Emu(px_to_emu(NAME_W)), Emu(px_to_emu(w - NAME_W))
    rh = (h - TABLE_HEAD_H) / len(techs)
    t.rows[0].height = Emu(px_to_emu(TABLE_HEAD_H))
    for head, c in zip(("关键技术", "技术内涵"), t.rows[0].cells):
        _cell(c, head, "grey_d", TABLE_PT, "center", color="on_primary", bold=True, border="grey_d")
    name_pad, desc_pad = 38, 12
    for i, (name, desc) in enumerate(techs, 1):
        t.rows[i].height = Emu(px_to_emu(rh))
        c = t.cell(i, 0)
        _cell(c, "\n".join(f"!!{ln}!!" for ln in name.split("\n")), "grey_l", TABLE_PT, "left", line=TABLE_LINE)
        c.margin_left, c.margin_right = Emu(px_to_emu(name_pad)), Emu(px_to_emu(4))
        for ln in name.split("\n"):                          # 预览里连字符两侧会多出间距，按宽的口径留余量
            if lib.text_em(ln) * TABLE_PT * PX + 6 > NAME_W - name_pad - 4:
                lib._warn(f"关键技术名称一行放不下：{ln}")
        _cell(t.cell(i, 1), desc, None, TABLE_PT, "left", pad=(desc_pad, 3), line=TABLE_LINE)
        flat, room = lib.plain(desc), w - NAME_W - 2 * desc_pad
        for where, px in (("PowerPoint", ten.yahei_px(flat, TABLE_PT)), ("预览", lib.text_em(flat) * TABLE_PT * PX)):
            n = px / room
            if n > 1.9:
                lib._warn(f"技术内涵在{where}里可能超过两行（{n:.2f} 行）：{name.splitlines()[0]}")
            elif n > 1 and n % 1 < 0.15:
                lib._warn(f"技术内涵在{where}里末行只剩几个字（{n:.2f} 行）：{name.splitlines()[0]}")
        badge(s, x + 20, y + TABLE_HEAD_H + (i - 0.5) * rh, i, d=20)  # 编号压在名称格左侧
        for r in ten.last_shape(s).text_frame.paragraphs[0].runs:
            r.font.size = Pt(11)


# ---------------------------------------------------------------- 页面与入口

def add_page(prs, page):
    b = page["base"]
    s = lib.new_slide(prs, b["title"], b["suffix"])
    for sh in list(s.shapes):                         # 去掉标题里框架自动加的全角空格；页码最后统一加
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text
        if t.startswith(b["title"]):
            for r in sh.text_frame.paragraphs[0].runs:
                if r.text.startswith("　"):
                    r.text = r.text[1:]
            sh.width = Emu(px_to_emu(1240))
        elif t.strip().isdigit():
            sh._element.getparent().remove(sh._element)
    print(b["title"])
    _goal(s, page["goal"])
    _pains(s, b)
    _head(s, TX0, "技术架构")
    DIAGRAMS[page["diagram"]](s, page["arch"], (TX0, BODY_TOP, HALF_W, ARCH_BOTTOM - BODY_TOP))
    _tech_table(s, (TX0, BOTTOM - TABLE_H, HALF_W, TABLE_H), page["techs"])
    return s


def build():
    prs = lib.base_presentation()
    for page in PAGES:
        add_page(prs, page)
    for s in prs.slides:
        ten.unify_colors(s)
        ten.unify_fonts(s)
    ten.page_numbers(prs)
    return prs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--preview-dir")
    args = ap.parse_args()
    prs = build()
    out = Path(args.out) if args.out else OUT
    prs.save(out)
    print(f"saved {out} ({len(prs.slides)} slides)")
    for w in lib.WARNINGS:
        print("WARN", w)
    if args.preview:
        pdir = Path(args.preview_dir) if args.preview_dir else HERE / "preview-brief"
        pdir.mkdir(parents=True, exist_ok=True)
        for old in pdir.glob("slide-*.png"):
            old.unlink()
        render_pngs(prs, pdir, width=1920)
        print(f"preview -> {pdir}")
