"""HyperOS 下一代软件架构子专项：三个建模课题的立项页，一课题一页（2026-12-10）。

  P1  模型云转端性能仿真
  P2  负载指令数-功耗建模
  P3  一生快设备老化-性能建模

版式（与汇报人对齐）：
  标题      「课题名：技术定位」，冒号前 24 号、冒号后 18 号，深红。
  目标      标题下面直接一句话，可以两行；指标用蓝色加粗。
  左栏      问题与痛点，分点，一点一个小框（标题一行 + 一段说明，关键数字深红）。
  右上      技术架构，占右栏大半：自上而下若干层，层间箭头写往下传的是什么，右侧一条回路。
            每层由专项卡片和小框组成，小框一个短词组、文字居中；红色圆形编号标出关键技术所在的层。
  右下      关键技术三项放在一个框里，三列并排，每项一行标题 + 一句说明。
  不放里程碑；只写技术，不写具体硬件平台，场景只出现在痛点里。

内容口径：
  - 痛点里的数字全部取自公开论文与官方文档，出处见同目录上一级的三份课题文档的参考文献。
  - 课题二只做 CPU，组件是进程 / 系统服务级；只承诺模型精度。
  - 课题三不写样机来源与数据量；老化因子按存储、内存、电池与温控、芯片、软件与数据五类纳入。

画法沿用《核心十一页》的能力建设页（层名列 + 浅灰底板 + 白底专项卡片 + 彩色小框），
复用 proposals/agentos-components/ppt 下的 lib.py 与十页脚本里的格式函数，不依赖任何已有 pptx。

运行（在 ppt_templates 的 uv 环境里）：
  cd ~/Projects/ppt_template && uv run python <本目录>/build.py [--preview]
"""

import argparse
import importlib.util
import sys
from pathlib import Path

from pptx.util import Emu, Pt

HERE = Path(__file__).resolve().parent
PPT = HERE.parents[1] / "agentos-components" / "ppt"
sys.path.insert(0, str(PPT))

import lib  # noqa: E402
from lib import badge, box, poly, rect, text  # noqa: E402
from ppt_templates.geometry import px_to_emu  # noqa: E402
from ppt_templates.preview import render_pngs  # noqa: E402

_spec = importlib.util.spec_from_file_location("ten_pages_build", PPT / "核心十页" / "build.py")
ten = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ten)

OUT = HERE / "HyperOS下一代架构-三课题立项.pptx"

# ---------------------------------------------------------------- 三页的内容
#
# layers：自上而下的层。每层 name（层名，\n 换行）、fill（小框底色）、mark（关键技术编号，可无）、rows。
# rows 里每一行是下面两种之一：
#   ("groups", [(专项标题, [小框词组…]), …], 每行几个小框[, 流向])   并排的专项卡片；
#       流向是相邻专项之间的箭头方向，如 [">", "<"]，不写则不画
#   ("chips", 行首小标题或 None, [小框词组…])                一行小框，不带卡片
# downs：相邻两层之间向下箭头旁的说明（往下传的是什么），个数 = 层数 - 1。
# loop：右侧回路上的竖排说明，从最后一层回到第一层。
# 富文本：!!深红加粗!!  @@蓝色加粗@@  **加粗**。

C_IN, C_ACQ, C_MODEL, C_CORE, C_OUT, C_OPT = "beige", "green_l", "blue_l", "purple_l", "bg", "peach_l"

T1 = {
    "title": "模型云转端性能仿真",
    "suffix": "：负载建模与精细化仿真，指导模型加载、推理优化与结构裁剪",
    "goal": "构建云侧模型入端的负载建模与精细化仿真能力，实现加载时延、首 Token 时延、Decode 速率与峰值内存的"
            "@@仿真精度不低于 85%@@，支撑模型加载优化、推理优化与结构裁剪决策",
    "pain_pt": 11.5,
    "pains": [
        ("模型入端性能依赖真机逐一适配实测",
         "公开实测中，算力!!为对方 1.5 倍!!的 GPU，Prefill 速率!!仅约其 1/10!!；"
         "更换模型或量化方案均需重新实测，选型周期长。"),
        ("模型加载冷启动时延长尾",
         "公开实测中，个别设备冷启动的内存映射阶段!!最长约 20 s!!，预热后约 1.2 s；首次唤起等待时间长，加载期间设备响应迟滞。"),
        ("推理速率受带宽约束且随系统状态波动",
         "视觉检测负载并发时 Decode 速率!!下降 90% 以上!!，连续推理后大核频率!!降至约一半!!；"
         "实际体验显著低于实验室单测结果。"),
        ("内存占用决定模型能否入端",
         "7B 规模 4bit 量化模型内存占用!!约 4 GB!!；内存不足时推理进程易被查杀，容纳后亦挤占前台内存，"
         "引发丢帧与后台查杀。"),
    ],
    "layers": [
        {"name": "输入", "fill": C_IN, "rows": [
            ("groups", [("云侧模型", ["模型结构", "权重规格", "量化方案"]),
                        ("负载场景", ["序列长度分布", "会话轮次", "并发前台负载"]),
                        ("终端硬件规格（参数化）", ["多 IP 算力", "内存带宽容量", "存储带宽"])], 3)]},
        {"name": "负载\n建模", "fill": C_MODEL, "mark": 1, "rows": [
            ("groups", [("推理负载建模", ["算子图解析", "计算量刻画", "访存量刻画", "权重访问分布"]),
                        ("序列状态建模", ["两阶段分相", "KV 增长轨迹", "专家路由分布", "序列长度采样"]),
                        ("加载负载建模", ["文件 IO 序列", "缺页行为", "权重解压重排", "图编译与初始化"])], 2)]},
        {"name": "性能\n仿真", "fill": C_CORE, "mark": 2, "rows": [
            ("groups", [("解析快仿", ["多 IP Roofline", "算力带宽瓶颈", "内存占用解析", "设计空间扫描"]),
                        ("事件级精细仿真", ["加载过程仿真", "算子调度仿真", "内存带宽争用", "调频温控降频"]),
                        ("真机校准", ["微基准标定", "模型参数回灌", "精度评估", "偏差归因"])], 2, [">", "<"]),
            ("chips", "终端硬件模型", ["CPU 多簇", "GPU", "NPU", "内存带宽", "闪存带宽", "调频温控"])]},
        {"name": "指标\n输出", "fill": C_OUT, "rows": [
            ("chips", None, ["加载时延", "首 Token 时延", "Prefill 速率", "Decode 速率", "峰值内存", "持续运行速率"])]},
        {"name": "寻优\n决策", "fill": C_OPT, "mark": 3, "rows": [
            ("groups", [("加载优化", ["权重布局", "预读与懒加载", "编译产物缓存"]),
                        ("推理优化", ["多 IP 切分", "KV 复用", "量化位宽"]),
                        ("模型裁剪", ["层数与宽度", "专家规模", "上下文长度"])], 3)]},
    ],
    "downs": ["模型、场景与硬件规格", "统一负载描述（与硬件解耦）", "端到端性能预测", "瓶颈定位与敏感度"],
    "loop": "候选方案迭代",
    "techs": [
        ("面向云转端的模型负载建模",
         "构建算子级计算与访存量模型，刻画 KV 增长、专家路由及加载阶段的 IO、缺页与编译行为"),
        ("多保真度端到端性能仿真",
         "以解析快仿覆盖设计空间，以事件级仿真还原带宽争用、缺页与调频温控效应，并基于真机微基准校准"),
        ("仿真驱动的加载、推理与裁剪寻优",
         "量化性能对加载策略、推理配置与结构参数的敏感度，在时延与内存约束下导出可入端的模型规格"),
    ],
}

T2 = {
    "title": "负载指令数-功耗建模",
    "suffix": "：量化组件指令数与 CPU 功耗的关系，牵引关键组件负载指令优化",
    "goal": "构建进程与系统服务级的指令数-CPU 功耗模型，实现典型场景下 CPU 功耗的@@预测精度不低于 90%@@，"
            "输出组件功耗敏感度排序与指令数优化基线，牵引关键组件负载指令优化",
    "pain_pt": 11.5,
    "pains": [
        ("指令数下降不等于功耗等比例下降",
         "单位指令能耗随核类型、频点与访存行为变化：公开数据中，同压同频下同一程序在大核上的能耗!!约为小核的 1.8 倍!!，"
         "服务器平台上访存密集程序较空转程序功耗!!高约 49%!!；指令优化的功耗收益无法直接折算。"),
        ("功耗无法归属到「组件 × 场景」",
         "现有手段按供电轨或按运行时间与频点归属功耗，未区分同核同频下由负载特征引起的功耗差异；"
         "优化对象的优先级缺乏量化依据，只能依赖逐项试验。"),
        ("缺少功耗优化基线与可分解的目标",
         "指令数稳定、可回归看护（公开实践中其波动!!多在 ±0.2% 以内!!、个别约 ±1%，时延个别波动达 ±9%），"
         "但缺少指令数到功耗的换算关系；"
         "功耗目标无法分解到组件，优化效果难以度量。"),
    ],
    "layers": [
        {"name": "输入", "fill": C_IN, "rows": [
            ("chips", None, ["典型业务负载", "操作序列回放", "使用频次与时长", "场景占空比", "系统服务进程", "多簇 CPU 平台"])]},
        {"name": "同步\n采集", "fill": C_ACQ, "rows": [
            ("groups", [("功耗采集", ["功耗板分路", "CPU 供电", "时间戳对齐"]),
                        ("PMU 采集", ["周期与指令数", "微架构事件", "分轮分组采集"]),
                        ("调度轨迹采集", ["核型频点驻留", "idle 状态", "唤醒事件"])], 3)]},
        {"name": "负载\n分解", "fill": C_MODEL, "mark": 1, "rows": [
            ("groups", [("任务级归属", ["线程级计数", "进程聚合", "系统服务聚合", "内核态分摊"]),
                        ("组件 × 场景负载矩阵", ["周期数", "指令数", "核频驻留分布", "唤醒次数"]),
                        ("关键组件圈定", ["负载占比排序", "累计贡献截断", "场景覆盖度", "组件清单输出"])], 2,
             [">", ">"]),
            ("chips", "归属口径", ["用户态", "内核态", "中断上下文", "跨进程调用", "空闲与唤醒"])]},
        {"name": "功耗\n建模", "fill": C_CORE, "mark": 2, "rows": [
            ("groups", [("指令 pattern 表征", ["IPC", "缓存缺失率", "分支误预测率", "前后端停顿", "访存指令占比",
                                          "SIMD 占比"]),
                        ("功耗模型", ["分簇分频点", "单位指令能耗", "唤醒空闲项", "静态功耗分离", "事件筛选",
                                  "共线性抑制"]),
                        ("模型校验", ["组件求和闭合", "留一场景验证", "隔离负载验证", "叠加一致性", "不确定度评估",
                                  "残差归因"])], 3, [">", ">"])]},
        {"name": "分析\n输出", "fill": C_OPT, "mark": 3, "rows": [
            ("groups", [("使用加权", ["使用模型加权", "日均耗电贡献", "场景贡献分解"]),
                        ("敏感度分析", ["功耗敏感度", "组件优先级", "优化收益预测"]),
                        ("基线与目标", ["指令数基线", "优化目标分解", "回归看护"])], 3, [">", ">"])]},
    ],
    "downs": ["场景回放与同步采集", "功耗、PMU 与调度轨迹", "组件 × 场景负载矩阵", "组件功耗与单位指令能耗"],
    "loop": "优化后复测",
    "techs": [
        ("组件级负载分解与归属",
         "基于调度轨迹与任务级 PMU 计数，将整机 CPU 负载分解至进程与系统服务，构建组件 × 场景负载矩阵"),
        ("融合微架构特征的指令数-功耗建模",
         "以指令数与周期数为主变量，以核类型、频点及 PMU 微架构特征为条件建立功耗模型，以组件求和闭合校验"),
        ("功耗敏感度分析与优化基线构建",
         "按场景使用频次与占空比加权量化组件耗电贡献，导出功耗敏感度排序与指令数优化基线"),
    ],
}

T3 = {
    "title": "一生快设备老化-性能建模",
    "suffix": "：建立老化因子到设备性能的映射，定位关键老化因素并牵引业务优化",
    "goal": "构建多维老化因子体系与老化-性能映射模型，实现老化态启动时延与丢帧的@@预测精度不低于 80%@@，"
            "识别 @@Top-3 关键老化因子@@并量化其贡献，牵引业务优化",
    "pain_pt": 12,
    "pains": [
        ("设备久用后启动变慢、丢帧增多",
         "公开研究抽测的使用半年以上的手机中，碎片化文件占 !!14%–33%!!；占用率 90% 时，"
         "某应用在碎片整理 7 天后启动时延即升至整理后的 !!2 倍!!，流畅度持续下降。"),
        ("老化因素多且相互耦合，主因难以定位",
         "存储占用与碎片、数据规模膨胀、内存压力、电池老化等因素同时发生且相互关联；"
         "性能劣化的主导因素无法定位，只能依赖经验逐项排查。"),
        ("老化对性能的影响缺少量化与预测手段",
         "公开可见的老化测评仅给出老化后的整体结果，无法回答各老化因素的贡献比例与后续衰减趋势；"
         "业务优化缺少量化目标与验收依据。"),
    ],
    "layers": [
        {"name": "输入", "fill": C_IN, "rows": [
            ("chips", None, ["启动时延测试", "流畅度测试", "多任务保活测试", "新机基准态", "老化态", "状态参数读取"])]},
        {"name": "老化\n因子", "fill": C_MODEL, "mark": 1, "rows": [
            ("groups", [("存储", ["占用率", "文件碎片", "空闲碎片", "磨损健康"]),
                        ("内存", ["常驻基线", "服务膨胀", "后台驻留", "交换占用"]),
                        ("电池与温控", ["电池健康", "电池内阻", "峰值供电", "散热能力"]),
                        ("芯片", ["累计时长", "高负载时长", "高温时长", "频率余量"]),
                        ("软件与数据", ["应用数量", "数据库体量", "媒体库规模", "系统版本"])], 2),
            ("chips", "因子表征与解耦", ["因子量化表征", "单因子扫描", "正交组合设计", "共线性诊断", "老化态构造"])]},
        {"name": "映射\n模型", "fill": C_CORE, "mark": 2, "rows": [
            ("groups", [("第一段：因子 → 资源层", ["碎片与 IO", "压力与回收", "供电与限频"]),
                        ("资源层中间量", ["IO 时延分布", "内存回收时延", "可用频点上限"]),
                        ("第二段：资源层 → 体验", ["启动时延模型", "丢帧模型", "保活模型"])], 3, [">", ">"]),
            ("chips", "建模与校验", ["机理约束", "数据拟合", "交叉验证", "新老机对照", "误差分解"])]},
        {"name": "体验\n指标", "fill": C_OUT, "rows": [
            ("chips", None, ["启动时延", "冷启动占比", "丢帧率", "卡顿时长", "后台存活数", "查杀次数"])]},
        {"name": "归因\n预测", "fill": C_OPT, "mark": 3, "rows": [
            ("groups", [("因子归因", ["贡献度分解", "关键因子排序", "交互效应识别"]),
                        ("老化指数", ["多因子融合", "分项健康度", "指数标定"]),
                        ("衰减预测", ["趋势外推", "优化收益评估", "业务优化牵引"])], 3, [">", ">"])]},
    ],
    "downs": ["设备状态参数与性能数据", "老化因子向量", "体验指标预测", "预测值与实测值"],
    "loop": "优化后复测",
    "techs": [
        ("老化因子体系构建与因子解耦",
         "构建存储、内存、电池与温控、数据规模等老化因子的量化表征，以单因子扫描与正交组合设计解除因子共线"),
        ("两段式老化-性能映射建模",
         "以 IO 时延、回收时延、可用频点等资源层中间量为桥梁，建立老化因子到体验指标的机理-数据混合模型"),
        ("关键老化因子归因与衰减预测",
         "基于可解释归因方法量化各因子的性能贡献并排序，构造综合老化指数，预测性能衰减趋势"),
    ],
}

PAGES = [T1, T2, T3]

# ---------------------------------------------------------------- 版面
#
# 画布 1280×720。标题 32–72；目标 80–130；正文 138–698。
# 左栏痛点 32–360；右栏 374–1248：分区竖签 374–394，层名列 398–432，通栏底板 438–1224，回路 x=1236。

PX = lib.PX_PER_PT
GOAL_Y, GOAL_H, GOAL_PT = 80, 50, 14
TOP, BOTTOM = 138, 698
PAIN_X, PAIN_W = 32, 328
RX, TAB_W = 374, 20
LX, LW = 398, 34
BX, BR = 438, 1224
RET_X = 1236
TECH_H = 110
DIAG_BOTTOM = BOTTOM - TECH_H - 8

PAD, ROW_GAP, GROUP_GAP = 5, 5, 6               # 层内上下边距、层内行距、专项卡片间距
TITLE_H, CHIP_H, CHIP_GAP, SIDE = 18, 22, 3, 4
LINK_GAP = 12                                    # 专项之间画流向箭头时的间距
CAP_W = 100                                      # 一行小框前面的小标题宽度


def _sized(s, pt, bold=None):
    """把刚加的那个形状里的文字统一成指定字号。"""
    shp = ten.last_shape(s)
    for p in shp.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(pt)
            if bold is not None:
                r.font.bold = bold
    return shp


def _lines(md, width, pt):
    return lib.lines_of(lib.plain(md), width, pt)


def _fit_pt(txt, width):
    """小框里的词组用 10 号，放不下退到 9 号；仍放不下就报警。"""
    for pt in (10, 9):
        if ten.yahei_px(txt, pt) * 1.04 <= width:
            return pt
    lib._warn(f"小框放不下：{txt}（宽 {width:.0f}px）")
    return 9


def _tab(s, b, label, vertical=True):
    """分区标签：深灰底白字。竖签一字一行。"""
    md = "\n".join(f"**{c}**" for c in label) if vertical else f"**{label}**"
    box(s, b, md, fill="grey_d", style="detail", color="on_primary", inset=0, gap_pt=0, check=False)
    _sized(s, 10.5)


# ---------------------------------------------------------------- 目标与痛点

def _goal(s, md):
    rect(s, (32, GOAL_Y - 2, 1216, GOAL_H + 4), "grey_l", kind="rounded", radius=8)
    text(s, (40, GOAL_Y, 1200, GOAL_H), f"!!目标：!!{md}", style="body", valign="middle", gap_pt=0, check=False,
         line=1.1)
    _sized(s, GOAL_PT)
    if _lines("目标：" + md, 1200 - 8, GOAL_PT) > 2:
        lib._warn("目标句超过两行")


def _pains(s, page):
    pains, pt = page["pains"], page["pain_pt"]
    _tab(s, (PAIN_X, TOP, PAIN_W, 22), "问题与痛点", vertical=False)
    top, gap = TOP + 28, 8
    h = (BOTTOM - top - gap * (len(pains) - 1)) / len(pains)
    title_pt, spacing = 12.5, 1.22
    inner = PAIN_W - 24
    for i, (title, body) in enumerate(pains):
        y = top + i * (h + gap)
        rect(s, (PAIN_X, y, PAIN_W, h), "bg", line="grey_line", kind="rounded", radius=8, line_width=0.75)
        rect(s, (PAIN_X, y + 10, 4, 22), "red")                               # 标题左侧一小段深红竖条
        n = _lines(body, inner - 4, pt)
        body_h = n * pt * PX * 1.32 * spacing
        free = h - 12 - 24 - body_h - 10
        if free < 0:
            lib._warn(f"痛点框排不下（差 {-free:.0f}px）：{title}")
        if ten.yahei_px(title, title_pt) > inner - 4:
            lib._warn(f"痛点标题一行放不下：{title}")
        ty = y + 9
        text(s, (PAIN_X + 12, ty, inner, 24), f"!!{title}!!", style="body", valign="middle", gap_pt=0, check=False)
        _sized(s, title_pt)
        text(s, (PAIN_X + 12, ty + 26 + min(max(free, 0) / 2, 10), inner, body_h + 6), body, style="body",
             gap_pt=0, check=False, line=spacing)
        _sized(s, pt)


# ---------------------------------------------------------------- 技术架构

def _card_h(n_rows):
    return 4 + TITLE_H + n_rows * CHIP_H + (n_rows - 1) * CHIP_GAP + 6


def _row_h(row):
    if row[0] == "chips":
        return CHIP_H
    groups, per_row = row[1], row[2]
    return _card_h(max(-(-len(chips) // per_row) for _, chips in groups))


def _layer_h(layer):
    rows = layer["rows"]
    extra = 2 if (len(rows) == 1 and rows[0][0] == "chips") else 0           # 只有一行小框的薄层，上下多留一点
    return 2 * (PAD + extra) + sum(_row_h(r) for r in rows) + (len(rows) - 1) * ROW_GAP


def _chip(s, b, txt, fill):
    shp = box(s, b, txt, fill=fill, line="grey_line", line_width=0.5, kind="rounded", radius=4, style="detail",
              inset=1, gap_pt=0, check=False)
    pt = _fit_pt(txt, b[2] - 4)
    for r in shp.text_frame.paragraphs[0].runs:
        r.font.size = Pt(pt)


def _group(s, b, title, chips, fill, per_row):
    """一个专项：白底圆角卡片，标题居中加粗，下面排若干小框。"""
    x, y, w, h = b
    rect(s, b, "bg", line="grey_line", kind="rounded", radius=6, line_width=0.75)
    text(s, (x + 2, y + 3, w - 4, TITLE_H), f"**{title}**", style="detail", align="center", valign="middle",
         check=False)
    _sized(s, 10.5)
    if ten.yahei_px(title, 10.5) > w - 8:
        lib._warn(f"专项标题放不下：{title}")
    cw = (w - 2 * SIDE - (per_row - 1) * CHIP_GAP) / per_row
    cy = y + 4 + TITLE_H
    for i, chip in enumerate(chips):
        r, c = divmod(i, per_row)
        _chip(s, (x + SIDE + c * (cw + CHIP_GAP), cy + r * (CHIP_H + CHIP_GAP), cw, CHIP_H), chip, fill)


def _chips_row(s, y, caption, chips, fill):
    """一行小框，不带卡片；caption 是行首的加粗小标题。"""
    x0, x1 = BX + PAD + 2, BR - PAD - 2
    if caption:
        text(s, (x0, y, CAP_W, CHIP_H), f"**{caption}**", style="detail", align="center", valign="middle",
             check=False)
        _sized(s, 10)
        x0 += CAP_W + 4
    cw = (x1 - x0 - (len(chips) - 1) * CHIP_GAP) / len(chips)
    for i, chip in enumerate(chips):
        _chip(s, (x0 + i * (cw + CHIP_GAP), y, cw, CHIP_H), chip, fill)


def _layer(s, y, layer):
    h = _layer_h(layer)
    name, mark = layer["name"], layer.get("mark")
    rect(s, (LX, y, LW, h), "grey_m")
    if mark:                                         # 编号在层名上方，层名相应下移
        badge(s, LX + LW / 2, y + 12, mark, d=17)
        for r in ten.last_shape(s).text_frame.paragraphs[0].runs:
            r.font.size = Pt(10)
        tb = (LX, y + 21, LW, h - 23)
    else:
        tb = (LX, y, LW, h)
    text(s, tb, "\n".join(f"**{ln}**" for ln in name.split("\n")), style="detail", align="center", valign="middle",
         gap_pt=0, check=False)
    _sized(s, 10)
    ten._band(s, (BX, y, BR - BX, h))
    rows = layer["rows"]
    cy = y + (h - sum(_row_h(r) for r in rows) - (len(rows) - 1) * ROW_GAP) / 2
    for row in rows:
        rh = _row_h(row)
        if row[0] == "chips":
            _chips_row(s, cy, row[1], row[2], layer["fill"])
        else:
            groups, per_row = row[1], row[2]
            links = row[3] if len(row) > 3 else None
            g = LINK_GAP if links else GROUP_GAP
            w = (BR - BX - 2 * PAD - (len(groups) - 1) * g) / len(groups)
            for i, (title, chips) in enumerate(groups):
                gx = BX + PAD + i * (w + g)
                _group(s, (gx, cy, w, rh), title, chips, layer["fill"], per_row)
                if links and i < len(groups) - 1:        # 相邻专项之间的流向
                    lib.block_arrow(s, (gx + w + 1.5, cy + rh / 2 - 6, g - 3, 12), fill="grey_d",
                                    direction="right" if links[i] == ">" else "left")
        cy += rh + ROW_GAP
    return h


def _down(s, y1, y2, label):
    """层间向下的箭头，右边写往下传的是什么。"""
    cx = (BX + BR) / 2
    lib.arrow(s, (cx, y1 + 2), (cx, y2 - 2), color="grey_d", width=1.25)
    text(s, (cx + 8, (y1 + y2) / 2 - 8, 320, 16), label, style="caption", color="dark", valign="middle", check=False)
    _sized(s, 9.5)


def _diagram(s, page):
    layers = page["layers"]
    heights = [_layer_h(ly) for ly in layers]
    gap = (DIAG_BOTTOM - TOP - sum(heights)) / (len(layers) - 1)
    if gap < 17:
        lib._warn(f"架构图排不下，层间只剩 {gap:.0f}px")
    _tab(s, (RX, TOP, TAB_W, DIAG_BOTTOM - TOP), "技术架构")
    y, spans = TOP, []
    for i, layer in enumerate(layers):
        h = _layer(s, y, layer)
        spans.append((y, h))
        if i < len(layers) - 1:
            _down(s, y + h, y + h + gap, page["downs"][i])
        y += h + gap
    # ---- 右侧回路：最后一层的结论回到第一层
    (y0, h0), (yn, hn) = spans[0], spans[-1]
    y_from, y_to = yn + hn / 2, y0 + h0 / 2
    poly(s, [(BR + 1, y_from), (RET_X, y_from), (RET_X, y_to), (BR + 2, y_to)], head=True, color="grey_d", width=1.25)
    label = page["loop"]
    lh = len(label) * 15 + 6
    box(s, (RET_X - 8, (y_from + y_to) / 2 - lh / 2, 16, lh), "\n".join(label), fill="bg", style="caption",
        color="dark", inset=0, gap_pt=0, check=False)
    _sized(s, 9.5)


# ---------------------------------------------------------------- 关键技术

TECH_TITLE_PT, TECH_DESC_PT = 11, 10.5


def _techs(s, techs):
    y = BOTTOM - TECH_H
    _tab(s, (RX, y, TAB_W, TECH_H), "关键技术")
    x, w = LX, 1248 - LX
    ten._card(s, (x, y, w, TECH_H))
    side, gap = 12, 14
    cw = (w - 2 * side - gap * (len(techs) - 1)) / len(techs)
    spacing = 1.18
    line_h = TECH_DESC_PT * PX * 1.32 * spacing
    for i, (title, desc) in enumerate(techs):
        cx = x + side + i * (cw + gap)
        if i:                                         # 列与列之间一条细竖线
            lib.arrow(s, (cx - gap / 2, y + 12), (cx - gap / 2, y + TECH_H - 12), color="grey_line", width=0.75,
                      head=False)
        badge(s, cx + 9, y + 21, i + 1, d=18)
        for r in ten.last_shape(s).text_frame.paragraphs[0].runs:
            r.font.size = Pt(10.5)
        text(s, (cx + 22, y + 9, cw - 22, 24), f"!!{title}!!", style="body", valign="middle", gap_pt=0, check=False)
        _sized(s, TECH_TITLE_PT)
        if ten.yahei_px(title, TECH_TITLE_PT) > cw - 22 - 6:
            lib._warn(f"关键技术标题一行放不下：{title}")
        n = _lines(desc, cw - 6, TECH_DESC_PT)
        if n > 3:
            lib._warn(f"关键技术说明超过三行（{n} 行）：{title}")
        text(s, (cx, y + 36, cw, 3 * line_h + 6), desc, style="body", gap_pt=0, check=False, line=spacing)
        _sized(s, TECH_DESC_PT)


# ---------------------------------------------------------------- 页面与入口

def add_page(prs, page):
    s = lib.new_slide(prs, page["title"], page["suffix"])
    for sh in list(s.shapes):                         # 去掉标题里框架自动加的全角空格；页码最后统一加
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text
        if t.startswith(page["title"]):
            for r in sh.text_frame.paragraphs[0].runs:
                if r.text.startswith("　"):
                    r.text = r.text[1:]
            sh.width = Emu(px_to_emu(1240))
        elif t.strip().isdigit():
            sh._element.getparent().remove(sh._element)
    _goal(s, page["goal"])
    _pains(s, page)
    _diagram(s, page)
    _techs(s, page["techs"])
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
        pdir = Path(args.preview_dir) if args.preview_dir else HERE / "preview"
        pdir.mkdir(parents=True, exist_ok=True)
        for old in pdir.glob("slide-*.png"):
            old.unlink()
        render_pngs(prs, pdir, width=1920)
        print(f"preview -> {pdir}")
