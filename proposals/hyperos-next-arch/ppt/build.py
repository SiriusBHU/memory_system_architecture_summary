"""HyperOS 下一代软件架构子专项：三个建模课题的立项页，一课题一页（2026-12-10）。

  P1  模型云转端性能仿真
  P2  负载指令数-功耗建模
  P3  一生快设备老化-性能建模

版式（与汇报人对齐）：
  标题      「课题名：技术定位」，冒号前 24 号、冒号后 18 号，深红。
  目标      标题下面直接一句话，可以两行；指标用蓝色加粗。
  左栏      问题与痛点，分点，一点一个小框（标题一行 + 一段说明，关键数字深红）。
  右上      技术架构，占右栏大半；红色圆形编号标出关键技术所在的位置。三页各用一种画法和一组颜色：
              P1  自上而下五层（层名列 + 浅灰底板 + 白底专项卡片 + 彩色小框），右侧一条回路；
              P2  左右流水线：输入（灰）→ 负载表征与分频点功耗公式（蓝）→ 校验与敏感性分析（红），公式居中；
              P3  双侧汇聚：老化（橙）与负载膨胀（绿）分列两侧，在映射模型里分别落到供给与需求，
                  下面是敏感性分析与趋势预测（各带一张示意小图）。
  右下      关键技术三项放在一个框里，三列并排，每项一行标题 + 一句说明。
  不放里程碑；只写技术，不写具体硬件平台，场景只出现在痛点里。

内容口径：
  - 痛点里的数字全部取自公开论文与官方文档，出处见同目录上一级的三份课题文档的参考文献。
  - 课题二只做 CPU；只承诺模型精度。2026-12-10 评审意见：输入分场景输入（动态性能模型、DOU 模型）
    与信息输入（调度 trace、PMU、功耗 trace），架构里不出现采集；负载只做线程计数、进程聚合；
    指令 pattern 只取少量易获取的 PMU 事件；功耗模型用分频点公式表达；校验从简，重点是敏感性分析，
    最终归因到功耗敏感的进程与线程。
  - 课题三不写样机来源与数据量。2026-12-10 评审意见：输入的测试模型是启动模型、丢帧模型、老化模型；
    老化（设备能力衰退）与负载膨胀（业务需求增长）分开写；映射模型是全页重点；
    最后一层只做敏感性分析与趋势预测。

P1 的三层内容在 T1 字典的 layers 里；P2、P3 的架构内容在 T2、T3 字典的 arch 里，改词只改字典。
复用 proposals/agentos-components/ppt 下的 lib.py 与十页脚本里的格式函数，不依赖任何已有 pptx。

运行（在 ppt_templates 的 uv 环境里）：
  cd ~/Projects/ppt_template && uv run python <本目录>/build.py [--preview]
"""

import argparse
import importlib.util
import re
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
    "goal": "构建进程与线程级的指令数-CPU 功耗模型，实现动态性能模型与 DOU 模型下 CPU 功耗的@@预测精度不低于 90%@@，"
            "定位功耗敏感的进程与线程并给出指令数优化基线，牵引关键组件负载指令优化",
    "pain_pt": 11.5,
    "pains": [
        ("指令数下降不等于功耗等比例下降",
         "单位指令能耗随核类型、频点与访存行为变化：公开数据中，同压同频下同一程序在大核上的能耗!!约为小核的 1.8 倍!!，"
         "服务器平台上访存密集程序较空转程序功耗!!高约 49%!!；指令优化的功耗收益无法直接折算。"),
        ("功耗无法归属到进程与线程",
         "现有手段按供电轨或按运行时间与频点归属功耗，未区分同核同频下由负载特征引起的功耗差异；"
         "优化对象的优先级缺乏量化依据，只能依赖逐项试验。"),
        ("缺少功耗优化基线与可分解的目标",
         "指令数稳定、可回归看护（公开实践中其波动!!多在 ±0.2% 以内!!、个别约 ±1%，时延个别波动达 ±9%），"
         "但缺少指令数到功耗的换算关系；"
         "功耗目标无法分解到组件，优化效果难以度量。"),
    ],
    "diagram": "t2",
    # 公式里 _{…} 是下标、^{…} 是上标。k：簇，f：频点，p：进程，s：DOU 模型里的场景，i：PMU 特征序号。
    "arch": {
        "inputs": [
            ("场景输入（测试模型）", [("动态性能模型", "覆盖各簇各频点的样本"),
                                   ("DOU 模型", "日常使用的场景权重")]),
            ("信息输入", [("调度 trace", "运行片段、核型与频点"),
                         ("PMU 信息", "指令数、周期数等计数"),
                         ("功耗 trace", "CPU 供电功耗时序")]),
        ],
        "load": {
            "title": "负载表征", "note": "线程计数、进程聚合，少量 PMU 事件表征指令 pattern",
            "agg": {"title": "负载聚合", "chips": ["线程计数", "进程聚合"], "cap": "口径：线程级、进程级"},
            "pattern": {"title": "指令 pattern 表征", "chips": ["指令数", "周期数", "缓存缺失", "分支误预测"],
                        "cap": "四项通用 PMU 事件，关键且易获取\n折算为特征 x：IPC、缓存缺失率、分支误预测率"},
        },
        "down": "各进程在各簇、各频点的运行时长 t、指令数 N 与特征 x",
        "model": {
            "title": "分频点功耗模型", "note": "每簇每频点一条公式，输入为占空比与 PMU 特征",
            "cards": [
                ("分频点\n功耗公式",
                 [("P_{act,k,f} = a_{k,f} + Σ_{i} b_{i,k,f} · x_{i}", "单核活跃功率"),
                  ("P_{k,f} = n_{k} · [D_{k,f} · P_{act,k,f} + (1 − D_{k,f}) · P_{idle,k,f}]", None),
                  ("P_{CPU} = Σ_{k} Σ_{f} τ_{k,f} · P_{k,f}", "按频点驻留占比加权")],
                 None),
                ("指令数\n到占空比",
                 [("t_{p,k,f} = N_{p,k,f} / (IPC_{p,k,f} · F_{f})", "指令数折算运行时长"),
                  ("D_{k,f} = Σ_{p} t_{p,k,f} / (n_{k} · τ_{k,f} · T)", "时长汇成占空比")],
                 "指令数下降 → 运行时长缩短 → 占空比下降 → 功耗下降"),
            ],
            "legend": ["**D** 占空比　**x** PMU 特征　**τ** 簇内频点驻留占比　**n** 簇内核数　**F** 频率",
                       "**t** 运行时长　**N** 指令数　**T** 统计时长　**a、b** 待辨识系数　**P_{idle}** 空闲功耗",
                       "**k、f、p、i、s** 簇、频点、进程、PMU 特征、场景"],
            "grid": {"rows": ["小核", "中核", "大核"], "cols": ["f_{1}", "f_{2}", "f_{3}", "f_{4}", "…", "f_{n}"]},
            "fit": ("系数辨识", "以功耗 trace 为标签，按簇按频点回归，每格一组系数"),
        },
        "sens": {
            "title": "校验与敏感性分析",
            "check": ("模型校验", ["整机功耗闭合", "预测精度评估"]),
            "name": "敏感性分析",
            "formulas": ["S_{p} = ∂ln P_{DOU} / ∂ln N_{p}", "P_{DOU} = Σ_{s} w_{s} · P_{CPU,s}"],
            "cap": "指令数降 1% 的 DOU 功耗降幅\nw 为 DOU 模型的场景权重\n线程级同式；IPC 与调频不变",
            "bars_title": "功耗敏感进程排序（示意）",
            "bars": [("进程 A", 1.0, "red"), ("进程 B", 0.78, "red"), ("进程 C", 0.52, "pink_m"),
                     ("进程 D", 0.33, "grey_m"), ("进程 E", 0.2, "grey_m")],
            "drill_title": "线程级下钻（进程 A）",
            "drill": [("线程 1", 0.5, "red"), ("线程 2", 0.3, "pink_m"), ("其余", 0.2, "grey_m")],
            "outs": ["功耗敏感进程与线程清单", "指令数优化基线", "优化收益预估"],
        },
    },
    "loop": "指令优化后复测：更新模型系数与指令数基线",
    "techs": [
        ("轻量化的进程级负载表征",
         "按线程计数、按进程聚合负载，以指令数、周期数、缓存缺失、分支误预测四项易获取的 PMU 事件表征指令 pattern"),
        ("分频点功耗公式建模",
         "对各簇各频点，以占空比与 PMU 特征为输入建立功耗公式，以功耗 trace 为标签辨识系数，并将指令数折算为占空比"),
        ("功耗敏感性分析与归因",
         "以 DOU 模型加权，量化进程与线程的指令数变化对功耗的影响，定位功耗敏感的进程与线程，给出指令数优化基线"),
    ],
}

T3 = {
    "title": "一生快设备老化-性能建模",
    "suffix": "：建立老化因子到设备性能的映射，定位关键老化因素并牵引业务优化",
    "goal": "构建老化与负载膨胀因子体系及老化-性能映射模型，实现老化态启动时延与丢帧的@@预测精度不低于 80%@@，"
            "识别 @@Top-3 关键因子@@并预测性能衰减趋势，牵引业务优化",
    "pain_pt": 12,
    "pains": [
        ("设备久用后启动变慢、丢帧增多",
         "公开研究抽测的使用半年以上的手机中，碎片化文件占 !!14%–33%!!；占用率 90% 时，"
         "某应用在碎片整理 7 天后启动时延即升至整理后的 !!2 倍!!，流畅度持续下降。"),
        ("老化与负载膨胀叠加，主因难以定位",
         "器件老化、系统状态劣化与负载膨胀同时发生且相互关联，设备能力下降与业务需求增长混在一起；"
         "性能劣化的主导因素无法定位，只能依赖经验逐项排查。"),
        ("老化对性能的影响缺少量化与预测手段",
         "公开可见的老化测评仅给出老化后的整体结果，无法回答各老化因素的贡献比例与后续衰减趋势；"
         "业务优化缺少量化目标与验收依据。"),
    ],
    "diagram": "t3",
    # 公式里 _{…} 是下标、^{…} 是上标（(·)^{+} 表示取正部）。a：老化因子，e：膨胀因子，z：全部因子，y：体验指标。
    "arch": {
        "inputs": [("测试模型", ["启动模型", "丢帧模型", "老化模型"]),
                   ("状态信息", ["器件健康状态", "存储与内存状态", "运行与使用数据"])],
        "aging": {
            "title": "老化：能力衰退", "note": "同样的负载，处理变慢",
            "rows": [("器件老化", "多年 · 不可逆", ["存储器件磨损", "电池老化", "芯片老化", "屏幕老化"]),
                     ("状态老化", "数月 · 整理可恢复", ["存储末端", "文件系统碎片", "空闲空间碎片"]),
                     ("运行态老化", "数天 · 重启可恢复", ["内存泄漏", "内存碎片", "连续不关机"])],
        },
        "bloat": {
            "title": "负载膨胀：需求增长", "note": "同样的设备，负载变重",
            "rows": [("用户数据膨胀", None, ["媒体库规模", "数据库体量"]),
                     ("应用膨胀", None, ["应用数量", "包体与代码量"]),
                     ("系统膨胀", None, ["系统版本升级", "常驻服务增多"])],
        },
        "downs": ["老化因子 a", "膨胀因子 e"],
        "map": {
            "title": "映射模型：体验时延 = 负载需求量 ÷ 资源供给能力",
            "note": "供给侧机理建模、实测标定，需求侧由测试模型统计",
            "heads": ["资源供给能力（老化使其下降）", "分项耗时 = 需求量 ÷ 供给能力", "负载需求量（膨胀使其上升）"],
            "rows": [
                (("存储子模型", "器件磨损、存储末端、碎片", "IO 带宽 B_{io}"),
                 ("IO 耗时", "T_{io} = W_{io} / B_{io}"),
                 ("IO 需求量 W_{io}", "读写数据量", "随用户数据、包体增长")),
                (("内存子模型", "内存泄漏、内存碎片、连续不关机", "可用内存 M_{avail}\n回收速率 B_{rec}"),
                 ("内存回收等待（缺口 ÷ 回收速率）", "T_{rec} = (W_{mem} − M_{avail})^{+} / B_{rec}"),
                 ("内存需求量 W_{mem}", "内存占用量", "随应用数量、常驻服务增长")),
                (("供电温控子模型", "电池供电、芯片余量、屏幕温升", "可用频点 f_{max}"),
                 ("计算耗时", "T_{cpu} = W_{cpu} / (IPC · f_{max})"),
                 ("计算需求量 W_{cpu}", "指令数", "随包体代码量、系统版本增长")),
            ],
            "sums": [("启动时延", "T_{launch} = T_{io} + T_{rec} + T_{cpu} + 其余项"),
                     ("丢帧率", "P_{drop} = P(帧耗时 > 刷新周期)，帧耗时由分项耗时逐帧合成")],
        },
        "down": "启动时延与丢帧率预测",
        "sens": {
            "title": "敏感性分析",
            "formula": "S_{i} = (∂y / ∂z_{i}) · (z_{i} / y)",
            "cap": "因子 z 变化 1% 引起的时延、丢帧率变化",
            "chips": ["关键因子 Top-3", "老化 / 膨胀分类对比"],
            "bars": [("Top-1", 1.0, "peach_d"), ("Top-2", 0.74, "green_d"), ("Top-3", 0.55, "peach_d"),
                     ("其余", 0.24, "grey_m")],
            "legend": [("peach_d", "老化"), ("green_d", "膨胀")],
        },
        "trend": {
            "title": "趋势预测",
            "formula": "y(t) = F(a(t), e(t))",
            "cap": "因子随使用时长演化，代入映射模型外推",
            "chips": ["性能衰减趋势", "优化收益评估"],
            "axes": ("使用时长 t", "时延 y"),
            "curves": [("预测", "red", 0.72), ("优化后", "green_d", 0.36)],
        },
    },
    "techs": [
        ("老化与负载膨胀因子体系构建",
         "区分设备能力衰退与业务需求增长：老化按器件、状态、运行态三档，膨胀按数据、应用、系统三类，分别建立量化表征"),
        ("需求-供给式老化-性能映射建模",
         "老化因子经存储、内存、供电温控子模型映射为资源供给能力，膨胀因子映射为负载需求量，二者之比决定时延与丢帧"),
        ("敏感性分析与性能衰减趋势预测",
         "量化启动时延与丢帧对各因子的敏感度，识别关键因子；结合因子随使用时长的演化，预测性能衰减趋势与优化收益"),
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


def _chip(s, b, txt, fill, pt=None):
    """pt 不给时按宽度取 10 号或 9 号；同一行的小框要统一字号时由调用方先用 _row_pt 算好传进来。"""
    shp = box(s, b, txt, fill=fill, line="grey_line", line_width=0.5, kind="rounded", radius=4, style="detail",
              inset=1, gap_pt=0, check=False)
    pt = pt or _fit_pt(txt, b[2] - 4)
    for r in shp.text_frame.paragraphs[0].runs:
        r.font.size = Pt(pt)


def _row_pt(chips, cw):
    """一行等宽小框共用的字号：有一个要退到 9 号，整行都用 9 号。"""
    return min(_fit_pt(c, cw - 4) for c in chips)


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


# ---------------------------------------------------------------- P2 / P3 共用的小部件
#
# 这两页不用 P1 的层叠画法。架构区 x 为 A0–A1，y 为 TOP–DIAG_BOTTOM。
# 区块是白底加一圈彩色细边，顶上一条浅色标题条；里面的小卡片着色，小框白底（与 P1 的「白卡片 + 彩色小框」相反）。

A0, A1 = LX, 1248

lib.S["colors"].update({"blue_d": "#31859C", "peach_d": "#E46C0A", "green_d": "#77933C"})

_SUB = re.compile(r"([_^])\{(.*?)\}")


def _txt(s, b, md, pt=10, align="center", valign="middle", color=None, line=None, pts=None, wrap=True):
    """一个文字框；pts 给出时按段落分别设字号；wrap=False 时不折行（单行标签，略超出也不换行）。"""
    text(s, b, md, style="detail", color=color, align=align, valign=valign, gap_pt=0, check=False, line=line)
    shp = _sized(s, pt)
    shp.text_frame.word_wrap = wrap
    if pts:
        for p, q in zip(shp.text_frame.paragraphs, pts):
            for r in p.runs:
                r.font.size = Pt(q)
    return shp


def _mark(s, cx, cy, n, d=17):
    """关键技术编号：红色实心圆。"""
    badge(s, cx, cy, n, d=d)
    for r in ten.last_shape(s).text_frame.paragraphs[0].runs:
        r.font.size = Pt(10)


def _bar(s, b, title, fill, mark=None, note=None, pt=10.5):
    """区块顶上的标题条：浅色底、黑色加粗标题；mark 是关键技术编号，note 是标题后面的小字说明。"""
    x, y, w, h = b
    rect(s, b, fill, kind="rounded", radius=5)
    tx = x + 6
    if mark:
        _mark(s, x + 13, y + h / 2, mark)
        tx = x + 26
    tw = x + w - tx - 4
    md = f"**{title}**" + (f"　{note}" if note else "")
    text(s, (tx, y, tw, h), md, style="detail", align="left" if (mark or note) else "center", valign="middle",
         gap_pt=0, check=False)
    shp = _sized(s, pt)
    shp.text_frame.word_wrap = False
    if note:
        shp.text_frame.paragraphs[0].runs[-1].font.size = Pt(9.5)
    if ten.yahei_px(title, pt) + (ten.yahei_px("　" + note, 9.5) if note else 0) > tw:
        lib._warn(f"标题条放不下：{title}")
    return shp


def _item(s, b, name, cap, fill, name_pt=10.5, cap_pt=9):
    """两行的条目框：第一行加粗的名称，第二行一句小字说明。"""
    shp = box(s, b, f"**{name}**\n{cap}", fill=fill, line="grey_line", line_width=0.5, kind="rounded", radius=5,
              style="detail", inset=3, gap_pt=1, check=False)
    paras = shp.text_frame.paragraphs
    for r in paras[0].runs:
        r.font.size = Pt(name_pt)
    for p in paras[1:]:
        for r in p.runs:
            r.font.size = Pt(cap_pt)
    if ten.yahei_px(name, name_pt) > b[2] - 8:
        lib._warn(f"条目名称放不下：{name}")
    return shp


def _formula_px(tex, pt):
    w, pos, tex = 0.0, 0, tex.replace("**", "")
    for m in _SUB.finditer(tex):
        w += ten.yahei_px(tex[pos:m.start()], pt) + ten.yahei_px(m.group(2), pt * 0.66)
        pos = m.end()
    return w + ten.yahei_px(tex[pos:], pt)


def _formula(s, b, tex, pt=12, align="left", bold=False, color=None):
    """一行公式：_{…} 写成下标、^{…} 写成上标，**…** 加粗，其余照原样；不折行。"""
    tb = s.shapes.add_textbox(*lib.emu_box(b))
    lib._setup_frame(tb.text_frame, "middle", 0)
    tb.text_frame.word_wrap = False
    p = tb.text_frame.paragraphs[0]
    p.alignment = lib.ALIGN[align]

    def run(t, strong, shift=None):
        if not t:
            return
        lib.add_run(p, lib.S, t, "detail", color, bool(bold or strong))
        r = p.runs[-1]
        r.font.size = Pt(pt)
        if shift:
            r._r.get_or_add_rPr().set("baseline", shift)

    for k, part in enumerate(tex.split("**")):                    # 奇数段是 **…** 里面的
        pos = 0
        for m in _SUB.finditer(part):
            run(part[pos:m.start()], k % 2)
            run(m.group(2), k % 2, "-25000" if m.group(1) == "_" else "30000")
            pos = m.end()
        run(part[pos:], k % 2)
    if _formula_px(tex, pt) > b[2]:
        lib._warn(f"公式放不下（约 {_formula_px(tex, pt):.0f}>{b[2]:.0f}px）：{tex[:24]}")
    return tb


def _hbars(s, b, rows, label_w, bar_h=11, pt=9):
    """示意用的横向条形图：rows 是 (标签, 0–1 的长度, 颜色)，自上而下均匀排开。"""
    x, y, w, h = b
    step = (h - bar_h) / (len(rows) - 1) if len(rows) > 1 else 0
    for i, (label, frac, fill) in enumerate(rows):
        by = y + i * step
        if label:
            _txt(s, (x, by - 3, label_w - 5, bar_h + 6), label, pt, align="right", wrap=False)
        rect(s, (x + label_w, by, max(3, (w - label_w) * frac), bar_h), fill)


def _flow_down(s, x, y1, y2, label=None, side="right", w=330):
    """区块之间向下的箭头，旁边一行小字写往下传的是什么。"""
    lib.arrow(s, (x, y1 + 1), (x, y2 - 1), color="grey_d", width=1.25)
    if label:
        bx = x + 7 if side == "right" else x - 7 - w
        _txt(s, (bx, (y1 + y2) / 2 - 8, w, 16), label, 9.5, align="left" if side == "right" else "right", color="dark")


# ---------------------------------------------------------------- P2：左右流水线，公式居中

def _t2_inputs(s, b, groups):
    x, y, w, h = b
    rect(s, b, "bg", line="grey_d", kind="rounded", radius=8, line_width=1)
    _bar(s, (x + 3, y + 3, w - 6, 20), "输入", "grey_m")
    n = sum(len(items) for _, items in groups)
    free = h - 27 - 5 - (len(groups) - 1) * 6 - len(groups) * 27 - (n - len(groups)) * 4
    ih = min(62, free / n)
    cy = y + 27
    for title, items in groups:
        gh = 22 + len(items) * ih + (len(items) - 1) * 4 + 5
        rect(s, (x + 4, cy, w - 8, gh), "grey_l", kind="rounded", radius=6)
        _txt(s, (x + 4, cy + 2, w - 8, 19), f"**{title}**", 10)
        iy = cy + 22
        for name, cap in items:
            _item(s, (x + 8, iy, w - 16, ih), name, cap, "bg")
            iy += ih + 4
        cy += gh + 6


def _t2_sub(s, b, title, chips, cap, links=False):
    """负载表征里的一张小卡片：标题、一行白底小框（links 为真时相邻小框之间画箭头）、一两行说明。"""
    x, y, w, h = b
    rect(s, b, "blue_l", kind="rounded", radius=6)
    caps = cap.split("\n")
    body = 22 + 4 + len(caps) * 14
    cy = y + 20 + max(0, (h - 20 - 4 - body) / 2)
    _txt(s, (x, y + 2, w, 18), f"**{title}**", 10)
    g = 14 if links else 3
    cw = (w - 12 - (len(chips) - 1) * g) / len(chips)
    pt = _row_pt(chips, cw)
    for i, c in enumerate(chips):
        cx = x + 6 + i * (cw + g)
        _chip(s, (cx, cy, cw, 22), c, "bg", pt)
        if links and i < len(chips) - 1:
            lib.block_arrow(s, (cx + cw + 2, cy + 6, g - 4, 10), fill="grey_d")
    for i, ln in enumerate(caps):
        _txt(s, (x + 4, cy + 26 + i * 14, w - 8, 14), ln, 9)
        if ten.yahei_px(ln, 9) > w - 8:
            lib._warn(f"说明一行放不下：{ln}")


def _t2_load(s, b, d):
    x, y, w, h = b
    rect(s, b, "bg", line="blue_d", kind="rounded", radius=8, line_width=1)
    _bar(s, (x + 3, y + 3, w - 6, 20), d["title"], "blue_m", mark=1, note=d["note"])
    cy, ch = y + 27, h - 27 - 5
    w1 = round((w - 10 - 5) * 0.34)
    w2 = w - 10 - 5 - w1
    a, pt = d["agg"], d["pattern"]
    _t2_sub(s, (x + 5, cy, w1, ch), a["title"], a["chips"], a["cap"], links=True)
    _t2_sub(s, (x + 5 + w1 + 5, cy, w2, ch), pt["title"], pt["chips"], pt["cap"])


def _t2_model(s, b, d):
    x, y, w, h = b
    rect(s, b, "bg", line="blue_d", kind="rounded", radius=8, line_width=1)
    _bar(s, (x + 3, y + 3, w - 6, 20), d["title"], "blue_m", mark=2, note=d["note"])
    ix, iw = x + 5, w - 10
    cy = y + 27
    row, tag_w = 22, 62
    for tag, rows, foot in d["cards"]:
        ch = len(rows) * row + (16 if foot else 0) + 8
        rect(s, (ix, cy, iw, ch), "blue_l", kind="rounded", radius=6)
        _txt(s, (ix + 2, cy, tag_w, ch), "\n".join(f"**{ln}**" for ln in tag.split("\n")), 10)
        lib.arrow(s, (ix + tag_w + 5, cy + 6), (ix + tag_w + 5, cy + ch - 6), color="blue_d", width=0.75, head=False)
        fx, fw = ix + tag_w + 13, iw - tag_w - 20
        for i, (tex, note) in enumerate(rows):
            ry = cy + 4 + i * row
            _formula(s, (fx, ry, fw, row), tex, 11.5)
            if note:
                _txt(s, (fx, ry, fw, row), note, 9, align="right", color="dark")
                if _formula_px(tex, 11.5) + ten.yahei_px(note, 9) + 10 > fw:
                    lib._warn(f"公式与旁注重叠：{note}")
        if foot:
            _txt(s, (fx, cy + 4 + len(rows) * row, fw, 16), f"!!{foot}!!", 9.5, align="left")
        cy += ch + 4
    for ln in d["legend"]:                                    # 符号说明
        _formula(s, (ix + 4, cy, iw - 8, 14), ln, 9, color="dark")
        cy += 14
    cy += 4
    # ---- 簇 × 频点系数表（示意）与系数辨识
    gh = y + h - 5 - cy
    g, gw, lab, hh = d["grid"], 204, 30, 13
    cw, rh = (gw - lab) / len(g["cols"]), (gh - hh) / len(g["rows"])
    hot = (len(g["rows"]) // 2, len(g["cols"]) - 1)              # 标红的一格，引到右边的说明
    for j, c in enumerate(g["cols"]):
        _formula(s, (ix + lab + j * cw, cy, cw, hh), c, 9, align="center")
    for i, r in enumerate(g["rows"]):
        ry = cy + hh + i * rh
        _txt(s, (ix, ry, lab, rh), r, 9)
        for j, c in enumerate(g["cols"]):
            if c == "…":
                _txt(s, (ix + lab + j * cw, ry, cw, rh), "…", 9)
                continue
            rect(s, (ix + lab + j * cw + 1, ry + 1, cw - 2, rh - 2), "pink_m" if (i, j) == hot else "blue_l",
                 line="red" if (i, j) == hot else "blue_d", line_width=1 if (i, j) == hot else 0.5)
    tx = ix + gw + 16
    hy = cy + hh + (hot[0] + 0.5) * rh
    lib.arrow(s, (ix + gw + 1, hy), (tx - 1, hy), color="red", width=1)
    rect(s, (tx, cy, ix + iw - tx, gh), "grey_l", kind="rounded", radius=6)
    title, body = d["fit"]
    _txt(s, (tx + 7, cy, ix + iw - tx - 14, gh), f"**{title}**\n{body}", 9.5, align="left", pts=(10, 9.5))


def _t2_sens(s, b, d):
    x, y, w, h = b
    rect(s, b, "bg", line="red", kind="rounded", radius=8, line_width=1)
    _bar(s, (x + 3, y + 3, w - 6, 20), d["title"], "pink_m", mark=3)
    ix, iw = x + 5, w - 10
    cy = y + 27
    # ---- 模型校验：只留一小块
    name, chips = d["check"]
    rect(s, (ix, cy, iw, 46), "grey_l", kind="rounded", radius=6)
    _txt(s, (ix, cy + 2, iw, 17), f"**{name}**", 10)
    cw = (iw - 10 - 3) / len(chips)
    for i, c in enumerate(chips):
        _chip(s, (ix + 5 + i * (cw + 3), cy + 20, cw, 21), c, "bg")
    cy += 46 + 5
    # ---- 敏感性分析：主体
    sh = y + h - 5 - cy
    rect(s, (ix, cy, iw, sh), "pink_l", kind="rounded", radius=6)
    _txt(s, (ix, cy + 2, iw, 18), f"!!{d['name']}!!", 10.5)
    fy = cy + 21
    for tex in d["formulas"]:
        _formula(s, (ix + 4, fy, iw - 8, 20), tex, 12, align="center")
        fy += 20
    _txt(s, (ix + 4, fy, iw - 8, 44), d["cap"], 9, valign="top", wrap=False)
    fy += 50
    outs_h = len(d["outs"]) * 21 + (len(d["outs"]) - 1) * 3
    ph = cy + sh - 5 - outs_h - 5 - fy                           # 白底小图区的高度
    rect(s, (ix + 4, fy, iw - 8, ph), "bg", line="grey_line", kind="rounded", radius=5, line_width=0.5)
    _txt(s, (ix + 4, fy + 1, iw - 8, 15), f"**{d['bars_title']}**", 9)
    bars_h = ph - 16 - 36 - 5
    _hbars(s, (ix + 8, fy + 19, iw - 20, bars_h - 10), d["bars"], 48)
    dy = fy + 16 + bars_h
    _txt(s, (ix + 4, dy, iw - 8, 15), f"**{d['drill_title']}**", 9)
    dx, dw = ix + 10, iw - 20
    for label, frac, fill in d["drill"]:                         # 一条分段的横条：进程拆到线程
        seg = dw * frac
        box(s, (dx, dy + 16, seg - 1, 16), label, fill=fill, style="detail", color="on_primary" if fill == "red" else None,
            inset=0, gap_pt=0, check=False)
        _sized(s, 9)
        dx += seg
    oy = cy + sh - 5 - outs_h
    for i, o in enumerate(d["outs"]):
        _chip(s, (ix + 5, oy + i * 24, iw - 10, 21), o, "bg")


def _diagram_t2(s, page):
    a = page["arch"]
    _tab(s, (RX, TOP, TAB_W, DIAG_BOTTOM - TOP), "技术架构")
    y0, y1 = TOP, DIAG_BOTTOM - 24                               # 底下留一条回路
    wa, wc, gap = 156, 212, 14
    xa, xb, xc = A0, A0 + wa + gap, A1 - wc
    wb = xc - gap - xb
    _t2_inputs(s, (xa, y0, wa, y1 - y0), a["inputs"])
    h2 = 27 + sum(len(rows) * 22 + (16 if foot else 0) + 12 for _, rows, foot in a["model"]["cards"]) \
        + len(a["model"]["legend"]) * 14 + 4 + 52 + 5
    g12 = 18
    h1 = y1 - y0 - g12 - h2
    if h1 < 112:
        lib._warn(f"负载表征区块只剩 {h1:.0f}px")
    _t2_load(s, (xb, y0, wb, h1), a["load"])
    _flow_down(s, xb + 60, y0 + h1, y0 + h1 + g12, a["down"], w=wb - 70)
    _t2_model(s, (xb, y0 + h1 + g12, wb, h2), a["model"])
    _t2_sens(s, (xc, y0, wc, y1 - y0), a["sens"])
    ym = (y0 + y1) / 2
    for gx in (xa + wa, xb + wb):                                # 三栏之间的流向
        lib.block_arrow(s, (gx + 1.5, ym - 9, gap - 3, 18), fill="grey_d")
    # ---- 回路：优化后复测，从分析回到输入
    yb, xs, xe = y1 + 13, xc + wc / 2, xa + wa / 2
    poly(s, [(xs, y1 + 1), (xs, yb), (xe, yb), (xe, y1 + 2)], head=True, color="grey_d", width=1.25)
    lw = ten.yahei_px(page["loop"], 9.5) + 16
    box(s, ((xs + xe) / 2 - lw / 2, yb - 8, lw, 16), page["loop"], fill="bg", style="caption", color="dark", inset=0,
        gap_pt=0, check=False)
    _sized(s, 9.5)


# ---------------------------------------------------------------- P3：老化与负载膨胀两侧汇聚到映射模型

def _t3_inputs(s, b, groups):
    x, y, w, h = b
    rect(s, b, "grey_l", kind="rounded", radius=6)
    box(s, (x, y, 40, h), "**输入**", fill="grey_m", kind="rounded", radius=6, style="detail", inset=0, gap_pt=0,
        check=False)
    _sized(s, 10.5)
    gw = (w - 46 - 6 - (len(groups) - 1) * 12) / len(groups)
    for k, (title, chips) in enumerate(groups):
        gx = x + 46 + k * (gw + 12)
        cap_w = ten.yahei_px(title, 10) + 10
        _txt(s, (gx, y, cap_w, h), f"**{title}**", 10)
        cw = (gw - cap_w - (len(chips) - 1) * 3) / len(chips)
        for i, c in enumerate(chips):
            _chip(s, (gx + cap_w + i * (cw + 3), y + 3, cw, h - 6), c, "bg")


def _t3_factors(s, b, d, head, tint, line, label_w):
    """一侧的因子面板：标题条下面若干行，每行左边是类别（加粗）和一句小字，右边是白底小框。"""
    x, y, w, h = b
    rect(s, b, "bg", line=line, kind="rounded", radius=8, line_width=1)
    _bar(s, (x + 3, y + 3, w - 6, 20), d["title"], head, note=d["note"])
    rows = d["rows"]
    rh = (h - 27 - 4 - (len(rows) - 1) * 3) / len(rows)
    for i, (name, cap, chips) in enumerate(rows):
        ry = y + 27 + i * (rh + 3)
        rect(s, (x + 4, ry, w - 8, rh), tint, kind="rounded", radius=5)
        text(s, (x + 10, ry, label_w, rh), f"**{name}**" + (f"　{cap}" if cap else ""), style="detail", align="left",
             valign="middle", gap_pt=0, check=False)
        shp = _sized(s, 10)
        shp.text_frame.word_wrap = False
        if cap:
            shp.text_frame.paragraphs[0].runs[-1].font.size = Pt(9)
        if ten.yahei_px(name, 10) + (ten.yahei_px("　" + cap, 9) if cap else 0) > label_w:
            lib._warn(f"因子类别放不下：{name}")
        cx0 = x + 10 + label_w + 2
        cw = (x + w - 8 - cx0 - (len(chips) - 1) * 3) / len(chips)
        pt = _row_pt(chips, cw)
        for j, c in enumerate(chips):
            _chip(s, (cx0 + j * (cw + 3), ry + 3, cw, rh - 6), c, "bg", pt)


def _t3_map(s, b, d):
    """映射模型：左列供给（老化使其下降），右列需求（膨胀使其上升），中间一列是「需求 ÷ 供给」的分项耗时。"""
    x, y, w, h = b
    rect(s, b, "bg", line="grey_d", kind="rounded", radius=8, line_width=1)
    _bar(s, (x + 3, y + 3, w - 6, 20), d["title"], "beige_m", mark=2, note=d["note"])
    ws, wm, g = 289, 224, 16
    xs, xm = x + 7, x + 7 + ws + g
    xd = xm + wm + g
    wd = x + w - 7 - xd
    hy = y + 26
    for hx, hw, t in ((xs, ws, d["heads"][0]), (xm, wm, d["heads"][1]), (xd, wd, d["heads"][2])):
        _txt(s, (hx, hy, hw, 16), f"**{t}**", 9.5)
    rows = d["rows"]
    y_sum = y + h - 5 - 26
    ry0 = hy + 18
    rh = (y_sum - 4 - ry0 - (len(rows) - 1) * 4) / len(rows)
    for i, (sup, mid, dem) in enumerate(rows):
        ry = ry0 + i * (rh + 4)
        # 供给：子模型名 + 进入它的老化因子，右边是它输出的中间量
        rect(s, (xs, ry, ws, rh), "peach_l", line="peach_d", kind="rounded", radius=5, line_width=0.5)
        _txt(s, (xs + 7, ry, ws - 104, rh), f"**{sup[0]}**\n{sup[1]}", 9, align="left", pts=(10, 9), wrap=False)
        if ten.yahei_px(sup[1], 9) > ws - 104:
            lib._warn(f"供给侧因子一行放不下：{sup[1]}")
        rect(s, (xs + ws - 94, ry + 3, 90, rh - 6), "bg", line="grey_line", kind="rounded", radius=4, line_width=0.5)
        outs = sup[2].split("\n")                                 # 子模型输出的中间量，一行一个
        oh = min(13, (rh - 9) / len(outs))
        oy = ry + rh / 2 - oh * len(outs) / 2
        for k, o in enumerate(outs):
            _formula(s, (xs + ws - 94, oy + k * oh, 90, oh), o, 9, align="center")
        lib.block_arrow(s, (xs + ws + 2, ry + rh / 2 - 6, g - 4, 12), fill="grey_d")
        # 中间：分项耗时
        rect(s, (xm, ry, wm, rh), "beige", line="grey_d", kind="rounded", radius=5, line_width=0.75)
        _txt(s, (xm, ry + 3, wm, 12), mid[0], 9, color="dark", wrap=False)
        _formula(s, (xm, ry + 15, wm, rh - 17), mid[1], 11.5, align="center", bold=True)
        lib.block_arrow(s, (xm + wm + 2, ry + rh / 2 - 6, g - 4, 12), fill="grey_d", direction="left")
        # 需求：左边是需求量，右边是它的含义与增长来源
        rect(s, (xd, ry, wd, rh), "green_l", line="green_d", kind="rounded", radius=5, line_width=0.5)
        rect(s, (xd + 4, ry + 4, 112, rh - 8), "bg", line="grey_line", kind="rounded", radius=4, line_width=0.5)
        _formula(s, (xd + 4, ry + 4, 112, rh - 8), dem[0], 9.5, align="center")
        _txt(s, (xd + 122, ry, wd - 126, rh), f"**{dem[1]}**\n{dem[2]}", 9, align="left", pts=(10, 9), wrap=False)
        if ten.yahei_px(dem[2], 9) > wd - 126:
            lib._warn(f"需求侧说明一行放不下：{dem[2]}")
    # ---- 合成：启动时延与丢帧率
    rect(s, (xs, y_sum, x + w - 7 - xs, 26), "grey_l", kind="rounded", radius=5)
    need = [ten.yahei_px(name, 10) + 10 + _formula_px(tex, 11.5) for name, tex in d["sums"]]
    spare = (x + w - 14 - xs - 8 - sum(need)) / len(need)          # 余下的宽度平分给每一条
    if spare < 6:
        lib._warn(f"合成行放不下（余 {spare:.0f}px）")
    sx = xs + 8
    for k, ((name, tex), nd) in enumerate(zip(d["sums"], need)):
        if k:                                                     # 两条之间一道细竖线
            lib.arrow(s, (sx - 10, y_sum + 5), (sx - 10, y_sum + 21), color="grey_line", width=0.75, head=False)
        nw = ten.yahei_px(name, 10) + 10
        _txt(s, (sx, y_sum, nw, 26), f"!!{name}!!", 10, align="left", wrap=False)
        _formula(s, (sx + nw, y_sum, nd - nw + spare - 14, 26), tex, 11.5)
        sx += nd + spare
    return (xs + ws / 2, xd + wd / 2)                            # 供给列、需求列的中线，上面的箭头落在这里


def _t3_card(s, b, d, cw=136):
    """敏感性分析 / 趋势预测卡片的左半边文字：标题、一条公式、一句说明、两个产出小框。
    cw 是右边小图的宽度，返回小图的区域。"""
    x, y, w, h = b
    rect(s, b, "bg", line="grey_d", kind="rounded", radius=8, line_width=1)
    tw = w - cw - 22
    _txt(s, (x + 10, y + 2, tw, 16), f"!!{d['title']}!!", 10.5, align="left")
    _formula(s, (x + 10, y + 18, tw, 20), d["formula"], 12, bold=True)
    _txt(s, (x + 10, y + 38, tw, 14), d["cap"], 9, align="left", color="dark", wrap=False)
    if ten.yahei_px(d["cap"], 9) > tw:
        lib._warn(f"卡片说明一行放不下：{d['cap']}")
    chips = d["chips"]
    ws = [ten.yahei_px(c, 9) + 16 for c in chips]
    cx = x + 10
    for c, wc in zip(chips, ws):
        _chip(s, (cx, y + h - 5 - 19, wc, 19), c, "grey_l")
        cx += wc + 4
    return (x + w - cw - 8, y + 7, cw, h - 14)


def _t3_sens(s, b, d):
    cx, cy, cw, ch = _t3_card(s, b, d)
    lx = cx + 42
    for fill, name in d["legend"]:                                # 图例在小图上方：条的颜色表示因子属于老化还是膨胀
        rect(s, (lx, cy, 9, 9), fill)
        _txt(s, (lx + 12, cy - 3, 30, 14), name, 9, align="left", wrap=False)
        lx += 46
    _txt(s, (cx, cy - 3, 36, 14), "示意", 9, align="left", color="grey_d", wrap=False)
    _hbars(s, (cx, cy + 15, cw, ch - 14), d["bars"], 42, bar_h=8)


def _t3_trend(s, b, d):
    cx, cy, cw, ch = _t3_card(s, b, d, cw=152)
    ox, oy = cx + 4, cy + ch - 13                                 # 坐标原点
    top, right = cy + 15, cx + cw - 2
    lib.arrow(s, (ox, oy), (ox, top - 11), color="grey_d", width=0.75)
    lib.arrow(s, (ox, oy), (right, oy), color="grey_d", width=0.75)
    xl, yl = d["axes"]
    yw = ten.yahei_px(yl, 9) + 8
    _txt(s, (ox + 5, cy - 3, yw, 13), yl, 9, align="left", color="dark", wrap=False)
    _txt(s, (right - 70, oy + 1, 70, 13), xl, 9, align="right", color="dark", wrap=False)
    _txt(s, (ox + 2, oy + 1, 30, 13), "示意", 9, align="left", color="grey_d", wrap=False)
    span_x, span_y, n = right - 10 - ox, oy - top, 7
    lx = ox + 5 + yw + 6                                          # 图例接在纵轴名后面，在曲线上方
    for name, color, rise in d["curves"]:                         # 随使用时长上升的曲线，用折线段逼近
        pts = [(ox + span_x * t / n, oy - span_y * (0.12 + rise * (t / n) ** 1.7)) for t in range(n + 1)]
        for p, q in zip(pts, pts[1:]):
            lib.arrow(s, p, q, color=color, width=1.5, head=False)
        lib.arrow(s, (lx, cy + 4), (lx + 10, cy + 4), color=color, width=1.5, head=False)
        nw = ten.yahei_px(name, 9) + 6
        _txt(s, (lx + 12, cy - 3, nw, 13), name, 9, align="left", color="dark", wrap=False)
        lx += 12 + nw + 3


def _diagram_t3(s, page):
    a = page["arch"]
    _tab(s, (RX, TOP, TAB_W, DIAG_BOTTOM - TOP), "技术架构")
    W = A1 - A0
    h_in, g0, h_f, g1, h_map, g2 = 24, 6, 113, 14, 193, 16
    h_out = DIAG_BOTTOM - TOP - h_in - g0 - h_f - g1 - h_map - g2
    if h_out < 76:
        lib._warn(f"敏感性与趋势预测只剩 {h_out:.0f}px")
    y = TOP
    _t3_inputs(s, (A0, y, W, h_in), a["inputs"])
    y += h_in + g0
    # ---- 关键技术一：因子体系。老化在左，负载膨胀在右，编号放在两块之间
    mid, wl = 22, 530
    wr = W - wl - mid
    _t3_factors(s, (A0, y, wl, h_f), a["aging"], "peach_m", "peach_l", "peach_d", 184)
    _t3_factors(s, (A1 - wr, y, wr, h_f), a["bloat"], "green_m", "green_l", "green_d", 84)
    _mark(s, A0 + wl + mid / 2, y + 13, 1, d=18)
    y += h_f
    # ---- 关键技术二：映射模型
    xs_mid, xd_mid = _t3_map(s, (A0, y + g1, W, h_map), a["map"])
    _flow_down(s, xs_mid, y, y + g1, a["downs"][0], w=120)
    _flow_down(s, xd_mid, y, y + g1, a["downs"][1], side="left", w=120)
    y += g1 + h_map
    # ---- 关键技术三：敏感性分析与趋势预测，编号放在两张卡片之间
    cwid = (W - mid) / 2
    _flow_down(s, A0 + W / 2, y, y + g2 - 1)
    _txt(s, (A0 + W / 2 + 28, y, 200, g2), a["down"], 9.5, align="left", color="dark", wrap=False)
    y += g2
    _t3_sens(s, (A0, y, cwid, h_out), a["sens"])
    _t3_trend(s, (A1 - cwid, y, cwid, h_out), a["trend"])
    _mark(s, A0 + W / 2, y + 12, 3, d=18)


DIAGRAMS = {"t2": _diagram_t2, "t3": _diagram_t3}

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
    DIAGRAMS.get(page.get("diagram"), _diagram)(s, page)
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
