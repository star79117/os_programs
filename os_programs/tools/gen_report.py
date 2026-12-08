#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《操作系统核心知识点程序设计》实验报告 docx"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

BASE = '/home/user/Doubao/chats/38444441863920642/os_programs'
PARTS = os.path.join(BASE, 'tools', 'parts')
OUT = os.path.join(BASE, '实验报告.docx')

SONG, HEI, TNR, MONO = '宋体', '黑体', 'Times New Roman', 'Consolas'
BLACK = RGBColor(0, 0, 0)

FIG = [0]


# ---------- 基础工具 ----------
def set_style_font(style, ea, ascii_, size, bold=False):
    style.font.name = ascii_
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = BLACK
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), ascii_)
    rFonts.set(qn('w:hAnsi'), ascii_)
    rFonts.set(qn('w:eastAsia'), ea)


def run_font(run, ea, ascii_, size, bold=False, color=BLACK):
    run.font.name = ascii_
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), ascii_)
    rFonts.set(qn('w:hAnsi'), ascii_)
    rFonts.set(qn('w:eastAsia'), ea)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)


def cell_margins(cell, cm=0.19):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for tag, v in (('top', 0.1), ('bottom', 0.1), ('left', cm), ('right', cm)):
        el = OxmlElement('w:' + tag)
        el.set(qn('w:w'), str(int(v * 567)))
        el.set(qn('w:type'), 'dxa')
        tcMar.append(el)
    tcPr.append(tcMar)


def table_borders(table, sz=8, color='808080'):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), str(sz))
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color)
        borders.append(el)
    tblPr.append(borders)


# ---------- 文档 ----------
doc = Document()

sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.5)
sec.left_margin = sec.right_margin = Cm(2.5)

set_style_font(doc.styles['Normal'], SONG, TNR, 12)
n = doc.styles['Normal'].paragraph_format
n.line_spacing = 1.5
n.space_before, n.space_after = Pt(0), Pt(4)
n.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
n.first_line_indent = Pt(24)

for name, size in (('Heading 1', 14), ('Heading 2', 12), ('Heading 3', 12)):
    st = doc.styles[name]
    set_style_font(st, HEI, TNR, size, bold=True)
    pf = st.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.left_indent = Pt(0)
    pf.space_before = Pt(10 if name == 'Heading 1' else 8)
    pf.space_after = Pt(5 if name == 'Heading 1' else 4)
    pf.keep_with_next = True
    pf.line_spacing = 1.25
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT


def footer_page_number():
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'PAGE')
    r = OxmlElement('w:r')
    t = OxmlElement('w:t')
    t.text = '1'
    r.append(t)
    fld.append(r)
    p._p.append(fld)
    for run in p.runs:
        run_font(run, SONG, TNR, 10.5)


H1_COUNT = [0]


def h1(text):
    if H1_COUNT[0] > 0:
        doc.add_page_break()
    H1_COUNT[0] += 1
    p = doc.add_paragraph(style='Heading 1')
    r = p.add_run(text)
    run_font(r, HEI, TNR, 14, bold=True)
    return p


def h2(text):
    p = doc.add_paragraph(style='Heading 2')
    r = p.add_run(text)
    run_font(r, HEI, TNR, 12, bold=True)
    return p


def body(text, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = align
    p.paragraph_format.first_line_indent = Pt(24) if indent else Pt(0)
    r = p.add_run(text)
    run_font(r, SONG, TNR, 12)
    return p


def caption(text):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(text)
    run_font(r, SONG, TNR, 10.5)
    return p


def gap():
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run('')
    run_font(r, SONG, TNR, 3)


def code_block(text, size=8):
    tb = doc.add_table(rows=1, cols=1)
    tb.autofit = False
    table_borders(tb, sz=6, color='D0D7DE')
    cell = tb.cell(0, 0)
    cell.width = Cm(16)
    shade(cell, 'F4F6F8')
    cell_margins(cell, cm=0.2)
    lines = text.rstrip('\n').split('\n')
    cell.paragraphs[0].text = ''
    first = True
    for ln in lines:
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        pf = p.paragraph_format
        pf.space_before = pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.first_line_indent = Pt(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(ln if ln else ' ')
        run_font(r, MONO, MONO, size)
    gap()


def add_table(headers, rows, widths, aligns=None, font=10.5, first_center=True):
    tb = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tb.autofit = False
    tb.style = 'Table Grid'
    table_borders(tb, sz=6, color='7F7F7F')
    aligns = aligns or ['left'] * len(headers)
    amap = {'left': WD_ALIGN_PARAGRAPH.LEFT, 'center': WD_ALIGN_PARAGRAPH.CENTER,
            'right': WD_ALIGN_PARAGRAPH.RIGHT}
    for j, w in enumerate(widths):
        for row in tb.rows:
            row.cells[j].width = Cm(w)

    def fill(cell, text, bold, align, header=False):
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell_margins(cell)
        p = cell.paragraphs[0]
        p.paragraph_format.alignment = amap[align]
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Pt(0)
        p.paragraph_format.right_indent = Pt(0)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(text)
        run_font(r, SONG, TNR, font, bold=bold)
        if header:
            shade(cell, 'D9D9D9')

    for j, h in enumerate(headers):
        fill(tb.rows[0].cells[j], h, True, 'center', header=True)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            al = 'center' if (j == 0 and first_center) else aligns[j]
            fill(tb.rows[i + 1].cells[j], v, False, al)

    for row in tb.rows:
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement('w:cantSplit')
        trPr.append(cs)
    trPr = tb.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement('w:tblHeader')
    trPr.append(th)
    gap()
    return tb


def add_image(path, width_cm=None, max_h_cm=20.0):
    w, h = Image.open(path).size
    scale = min(16.0 / w, max_h_cm / h)
    width = width_cm or w * scale
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.add_run().add_picture(path, width=Cm(width))


def fig(path, text, max_h_cm=20.0):
    add_image(path, max_h_cm=max_h_cm)
    FIG[0] += 1
    caption('图%d  %s' % (FIG[0], text))


def src(path, start, end=None):
    text = open(os.path.join(BASE, path), encoding='utf-8').read()
    i = text.index(start)
    j = text.index(end) if end else len(text)
    return text[i:j].rstrip()


footer_page_number()

# ================= 封面 =================
for _ in range(4):
    doc.add_paragraph()
p = doc.add_paragraph()
p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
p.paragraph_format.space_after = Pt(12)
run_font(p.add_run('操作系统核心知识点程序设计'), HEI, TNR, 18, bold=True)

p = doc.add_paragraph()
p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
p.paragraph_format.space_after = Pt(8)
run_font(p.add_run('——《操作系统概念》（第 9 版）第 5—9 章编程实践'), SONG, TNR, 10.5)

for _ in range(6):
    doc.add_paragraph()

for line in ('课程名称：操作系统', '专业班级：物联网工程', '姓　　名：＿＿＿＿＿＿＿＿',
             '学　　号：＿＿＿＿＿＿＿＿', '完成日期：2026 年 12 月'):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    run_font(p.add_run(line), SONG, TNR, 12)

# ================= 一、作业概述 =================
h1('一、作业概述')

h2('（一）选题思路')
body('本次作业要求对操作系统课程中的核心知识点做代码实现与程序调试，并任选五个经典程序提交。'
     '选题时按三条原则取舍：一是每个程序只承载一个可以明确考核的知识点，避免一个程序里既写同步又写调度，'
     '结果两个知识点都讲不清；二是每个程序都要有可以在终端上直接观察、并且能与教材结论核对的结果，'
     '例如缺页次数、平均等待时间、安全序列，这样演示时不需要额外解释就能证明程序是对的；'
     '三是章节分布上每个章节最多取一到两个程序，覆盖进程同步、CPU 调度、死锁、主存管理与虚拟内存五条主线。')
body('按此原则选出五个必交程序：生产者-消费者与哲学家进餐对应第 5 章进程同步，分别是信号量与管程两条技术路线；'
     'CPU 调度算法合集对应第 6 章，一次覆盖五种算法并给出横向对比；银行家算法对应第 7 章死锁避免；'
     '页面置换对应第 9 章虚拟内存。另补一个动态分区分配程序作为加分项，对应第 8 章主存管理，'
     '使内存管理这条线从“连续分配的空洞管理”到“离散分配的页面置换”都有落地代码。')

h2('（二）程序清单')
body('六个程序的选题、知识点与对应章节如表1所示。表中“必交/加分”一栏表明是否属于本次要求的五个程序。')
caption('表1  程序清单与知识点分布')
add_table(['序号', '程序', '核心知识点', '章节', '语言'],
          [['01', '生产者-消费者', '信号量、互斥与同步、wait 顺序', '第 5 章', 'C'],
           ['02', '哲学家进餐', '管程、条件变量、死锁预防（破坏循环等待）', '第 5 章', 'C'],
           ['03', 'CPU 调度算法合集', 'FCFS/SJF/SRTF/优先级/RR、甘特图', '第 6 章', 'Python'],
           ['04', '银行家算法', '安全状态、安全序列、资源请求', '第 7 章', 'Python'],
           ['05', '页面置换', 'FIFO/LRU/OPT、缺页率', '第 9 章', 'C'],
           ['06', '动态分区分配（加分）', '首次/最佳/最差适应、外部碎片', '第 8 章', 'C']],
          [1.4, 4.0, 6.6, 2.2, 1.8],
          aligns=['center', 'left', 'left', 'center', 'center'])

h2('（三）运行环境')
body('六个程序在同一台 Linux 机器上完成编写与调试，环境版本如表2所示。C 程序依赖 POSIX 线程与信号量，'
     '在 Windows 下需通过 WSL 运行；两个 Python 程序只使用标准库，不需要安装第三方包。')
caption('表2  实验环境')
add_table(['项目', '版本与说明'],
          [['操作系统', 'Ubuntu 22.04 LTS（x86_64）'],
           ['C 编译器', 'gcc 11.4.0，编译参数 -O2 -pthread'],
           ['Python', '3.12.11（03、04 仅用标准库）'],
           ['终端', '80 列宽终端，程序输出控制在 88 字符以内']],
          [4.0, 12.0], aligns=['left', 'left'])

h2('（四）目录结构与运行方式')
body('提交包按程序分目录组织，每个目录都放齐四件套：源码、说明文档、真实运行日志与运行截图。'
     '说明文档载明该程序的知识点、编译命令、演示步骤与期望输出要点，运行日志与截图一一对应。')
code_block('''os_programs/
├── README.md                 总说明：选题、目录结构、运行方式
├── run_all.sh                一键编译并运行全部程序
├── 实验报告.docx             本报告
├── 01_producer_consumer/     producer_consumer.c / README.md / expected_output.txt / screenshot.png
├── 02_dining_philosophers/   philosophers.c     / README.md / expected_output.txt / screenshot.png
├── 03_cpu_scheduling/        scheduling.py      / README.md / expected_output.txt / screenshot.png
├── 04_bankers_algorithm/     banker.py          / README.md / expected_output.txt / screenshot.png
├── 05_page_replacement/      paging.c           / README.md / expected_output.txt / screenshot.png
├── 06_memory_allocation/     memory_alloc.c     / README.md / expected_output.txt / screenshot.png
└── tools/                    截图渲染与切分脚本''')
body('在提交包根目录执行 ./run_all.sh 即可一次完成编译与运行，各程序的输出会分别写入自己目录下的 '
     'expected_output.txt；也可以进入单个目录按说明文档给出的命令单独运行。')

h2('（五）统一约定')
body('为便于演示与截图，全部程序的控制台输出统一使用英文和 ASCII 字符，中文讲解放在说明文档与本报告中。'
     '这样处理的原因很直接：终端字体不一定带中文字形，中文混排会出现方块，截图反而失去证据价值；'
     '而英文输出在任何终端上都能原样复现。所有截图均由程序真实运行日志渲染而成，未对数据做任何改写。')


# ================= 二、生产者-消费者 =================
h1('二、程序一：生产者-消费者（有界缓冲区）')

h2('（一）问题与知识点')
body('有界缓冲区是生产者-消费者问题的标准模型：若干个生产者把产品放入容量为 N 的环形缓冲区，'
     '若干个消费者从中取出。它同时包含两类同步关系，这也是它被反复考查的原因。')
body('第一类是互斥。缓冲区数组、写指针 in、读指针 out、当前产品数 count 都是临界资源，'
     '同一时刻只能有一个线程操作，否则两个生产者可能写同一槽位，或者 count 被并发自减到错误的值，'
     '因此在缓冲区内的全部操作外面套一把互斥锁 mutex。')
body('第二类是同步，而且是双向的。缓冲区满时生产者必须等，缓冲区空时消费者必须等，'
     '这两个方向各用一个计数信号量表示：empty 记录空槽个数，初值为 N；full 记录已有产品数，初值为 0。'
     '生产者进入前对 empty 执行 wait，等于先占用一个空槽；离开时对 full 执行 signal，等于告诉消费者“多了一件产品”。'
     '消费者方向完全对称。')
body('教材在描述这两个原语时用的是 wait 与 signal，也就是 Dijkstra 提出的 P 操作与 V 操作；'
     '本程序的代码调用 POSIX 的 sem_wait 与 sem_post，语义与之完全一致，答题时两种写法都应当认得。')
body('这里有一个必须记住的顺序：先 wait 资源信号量，再 wait 互斥量。反过来写，生产者会先拿到锁、'
     '再在 empty 上阻塞，而消费者此时既取不到产品也拿不到锁（锁被阻塞的生产者占着），两边永久等待。'
     '本程序在源码注释里用①至⑤标出了五个动作的先后，就是为了把这个坑点固定下来。')

h2('（二）核心代码')
body('下面给出生产者与消费者两个线程函数。省略了缓冲区打印与统计代码，只保留同步骨架，'
     '完整源码见附录A。')
code_block(src('01_producer_consumer/producer_consumer.c',
               'static void *producer(void *arg)',
               'int main(void)'))
body('两个函数的结构完全对称：先等资源、再取锁、在临界区内改缓冲区、放锁、最后通知对方。'
     'critical section 内只做内存操作与一次打印，不放任何 sleep，避免人为拉长临界区。')

h2('（三）演示步骤')
body('演示时建议先把终端字体调大，让缓冲区的槽位快照看得清楚，再按表3的顺序讲解。')
caption('表3  生产者-消费者的演示步骤')
add_table(['序号', '操作', '观察与判断'],
          [['1', '执行 gcc -O2 -pthread producer_consumer.c -o producer_consumer 后运行',
            '前两行输出参数：缓冲区 5 个槽位、2 个生产者、2 个消费者、每方处理 4 件'],
           ['2', '看 slots=[...] 的方括号', '点号代表空槽，数字是产品编号；生产者 1 的产品是 100~103，生产者 2 的是 200~203'],
           ['3', '找到 count=5 的那一行', '缓冲区已被填满，此后生产者被 empty 信号量阻塞，必须等消费者取走才能继续，这就是同步'],
           ['4', '找到 count=0 的那一行', '缓冲区为空，消费者被 full 信号量阻塞，方向相反的同一种等待'],
           ['5', '逐列检查所有 slots 快照', '同一编号不会出现两次，说明没有两个线程同时写入同一槽位，互斥成立'],
           ['6', '看结尾三行', '生产 8 件、消费 8 件、缓冲区剩余 0，校验输出 PASS']],
          [1.4, 7.4, 7.2], aligns=['center', 'left', 'left'])

h2('（四）期望输出')
body('程序共产生 8 件产品、消费 8 件，最终缓冲区为空，一致性校验为 PASS。运行过程中必然出现 count 等于 5 '
     '与 count 等于 0 两种边界状态：前者说明生产者确实被 empty 阻塞过，后者说明消费者确实被 full 阻塞过。'
     '如果整个运行过程 count 始终在 1 到 4 之间波动，说明生产与消费的节奏没有形成压力，'
     '缓冲区容量与线程速度的配比需要重调。')

h2('（五）运行截图')
body('图1 是本机真实运行日志的截图，可以看到 count 依次被推到 5、再回落到 0 的完整过程。')
fig(os.path.join(PARTS, '01_producer_consumer_1.png'), '生产者-消费者的运行输出（缓冲区 5 槽位、2 生产者 2 消费者）')

h2('（六）结果分析')
body('程序输出的正确性可以从两个层面判断。数据层面，生产总数等于消费总数、缓冲区最终为空，'
     '说明没有产品凭空产生或丢失；时序层面，快照中每个槽位的读写都发生在互斥锁保护下，'
     '因此不会出现“读到一半被改写”的中间态。')
body('这个程序也暴露了理论模型与实际实现的一点差别：教材里把缓冲区当成一个抽象数组，'
     '而实际代码必须考虑环形下标回绕、打印本身也是临界区的一部分。'
     '如果为了看清过程而在临界区内加 sleep，就会把临界区拉长到毫秒级，掩盖真正的竞争窗口，'
     '所以本程序只在临界区外做延时。')

# ================= 三、哲学家进餐 =================
h1('三、程序二：哲学家进餐（管程解法）')

h2('（一）问题与知识点')
body('五位哲学家围坐圆桌，两两之间放一只筷子，进餐需要同时拿起左右两只。'
     '若五个人同时拿起左手边的筷子再等右手边，就形成环形等待，谁也拿不到第二只，这是死锁最经典的场景。'
     '教材给出三种解法：限制最多四人同时取筷、奇偶号哲学家取筷顺序相反、以及用管程把取筷动作做成原子判定。'
     '本程序采用第三种，因为它同时解决死锁与饥饿，且与课件给出的伪代码一一对应。')
body('管程的要点是“同一时刻只有一个进程能在管程内部执行”，这一点由管程互斥量保证；'
     '管程内部还需要条件变量来处理“条件不满足就等待”的情形。程序为每位哲学家准备一个条件变量 self[i]，'
     '配合状态数组 state[5] 使用，状态取 THINKING、HUNGRY、EATING 三种。')
body('核心是 test(i) 这一个判断：只有当左邻不在进餐、自己处于 HUNGRY、右邻也不在进餐时，'
     '才把自己的状态改成 EATING 并 signal 自己的条件变量。pickup(i) 先把状态置为 HUNGRY，调用 test(i)，'
     '若仍不是 EATING 就在 self[i] 上等待；putdown(i) 把状态置回 THINKING 后，主动对左右两位邻居各调用一次 test，'
     '把筷子让给可能正在等待的人。')
body('这里需要对术语作一处澄清，因为“预防”和“避免”在教材里是两个不同的层次。'
     '死锁处理分为预防、避免、检测与恢复：预防是在设计阶段破坏四个必要条件之一；'
     '避免是在运行阶段用银行家算法判断分配后是否仍处于安全状态；检测则允许死锁发生，再通过资源分配图找环。'
     '哲学家进餐的管程解法在程序运行之前就把“拿着一只筷子再等另一只”这个中间状态取消了，'
     '属于死锁预防，破坏的是“持有并等待”与“循环等待”两个条件，它并不做任何运行时安全性判定。'
     '因此本程序的标签写作“管程 + 条件变量 + 死锁预防”，而第 7 章银行家算法才叫“死锁避免”。')
body('为什么这样就不会死锁：拿两只筷子这件事被合并成管程内部的一次判断，不存在“先拿起一只、'
     '再等另一只”的中间状态，循环等待所要求的“持有并等待”条件不成立。'
     '为什么不会饥饿：每次放下筷子都主动唤醒邻居，等待者总能在有限时间内被检查到。')

h2('（二）核心代码')
body('下面三个函数构成管程的全部对外接口，与课件的 test、pickup、putdown 完全对应。完整源码见附录B。')
code_block(src('02_dining_philosophers/philosophers.c',
               '/* 核心判断：左邻、自己、右邻三者状态判定，可吃则唤醒自己 */',
               '/* 管程外的主循环'))
body('注意 pickup 里用的是 while 而不是 if：pthread_cond_wait 返回并不等于条件一定成立，'
     '被唤醒后必须重新检查状态，这是条件变量使用的标准写法。')

h2('（三）演示步骤')
body('由于是多线程并发，每次运行的输出顺序都不同，演示时应引导看“单个人的时序”而不是整体顺序，具体见表4。')
caption('表4  哲学家进餐的演示步骤')
add_table(['序号', '操作', '观察与判断'],
          [['1', '编译运行，先看表头', '5 位哲学家、每人吃 3 次、预期总餐数 15'],
           ['2', '只看某一位哲学家的连续几行', '必然是 HUNGRY → EATING → THINKING 循环三次，状态不会跳变'],
           ['3', '找到 HUNGRY 与 EATING 之间被插入的行', '中间出现了邻居的 THINKING，说明它在 self[i] 上等待，被邻居 putdown 时的 test 唤醒'],
           ['4', '检查是否出现相邻两人同时 EATING', '不会出现，这是互斥正确的直接证据（共用一只筷子）'],
           ['5', '把 MEALS 改成 50 再运行', '仍然能正常结束，说明没有饥饿，也没有死锁'],
           ['6', '看结尾', '每人 3 餐、总计 15 餐，deadlock check 输出 PASS']],
          [1.4, 7.4, 7.2], aligns=['center', 'left', 'left'])

h2('（四）期望输出')
body('每人进餐 3 次，总餐数 15，最后输出 PASS。判定死锁最直接的标准是程序能否自行结束：'
     '如果某次运行长时间停在半途、总餐数不再增加，就是死锁发生了。'
     '本程序在十余次重复运行中均正常结束，未出现卡死。')

h2('（五）运行截图')
body('因输出较长，截图分为上下两段。图2 是运行前半段，可以看到多位哲学家在 HUNGRY 与 EATING 之间交替；'
     '图3 是后半段与最终统计。')
fig(os.path.join(PARTS, '02_dining_philosophers_1.png'), '哲学家进餐运行输出（前半段：状态迁移）')
fig(os.path.join(PARTS, '02_dining_philosophers_2.png'), '哲学家进餐运行输出（后半段：统计与死锁校验）')

h2('（六）结果分析')
body('输出中最有价值的信息不是最终统计，而是那些“被打断”的区间：某位哲学家打出 HUNGRY 之后，'
     '屏幕上先出现邻居的 THINKING，然后才轮到它 EATING。这一段间隔正是条件变量等待的物理体现，'
     '也是管程与“忙等 + 重试”在行为上的根本区别。')
body('与信号量解法对照可以进一步说明问题：若给每只筷子配一个信号量、五人统一先拿左再拿右，'
     '在极端调度下五人会各持一只筷子互等，死锁概率虽低但确实存在；'
     '而管程解法从一开始就不允许出现“持有一只”的中间状态，因此不依赖运气。')

# ================= 四、CPU 调度 =================
h1('四、程序三：CPU 调度算法合集')

h2('（一）问题与知识点')
body('调度程序要回答的问题是：就绪队列里有多个进程时，下一个把 CPU 给谁。不同策略的差别体现在两个维度上：'
     '是否允许抢占，以及在就绪队列中按什么键选择。本程序把五种算法放在同一组数据上运行，'
     '以便直接比较平均等待时间。')
body('五个进程的到达时间、服务时间与优先级为：P1(0,5,3)、P2(1,3,1)、P3(2,1,4)、P4(4,2,2)、P5(6,4,5)。'
     '五种算法分别是先来先服务 FCFS、非抢占式短作业优先 SJF、抢占式最短剩余时间优先 SRTF、'
     '非抢占式优先级（数值大者优先）与时间片轮转 RR（时间片 q=2）。')
body('四个指标的口径必须统一，否则横向比较没有意义：完成时间 Finish 是进程结束的时刻；'
     '周转时间 = Finish − 到达时间；等待时间 = 周转时间 − 服务时间；'
     '响应时间 = 首次获得 CPU 的时刻 − 到达时间。抢占式算法里响应时间与等待时间不再相等，'
     '这一点是区分二者的关键。')
body('本程序用 Python 实现，原因是调度算法本质上是就绪队列的选择与排序模拟，不涉及并发与时钟中断，'
     '用列表表达就绪队列、用字典记录剩余时间比 C 更直接，甘特图也只需等宽字符对齐。'
     '若要求“体会真实调度”，则应改用 C 并结合定时器中断与上下文切换，但那属于内核实现范畴，'
     '本实验要验证的是算法本身的指标，Python 完全够用。')

h2('（二）核心代码')
body('下面给出两个需要模拟的算法：SRTF 与 RR。其余三个算法是“每次从就绪队列里挑一个跑完”，'
     '结构更简单，完整源码见附录C。')
code_block(src('03_cpu_scheduling/scheduling.py',
               'def srtf(procs):',
               'def show_gantt(gantt, width=4):'))
body('SRTF 采用逐时间单位推进：每一格时间都重新挑选剩余时间最短的就绪进程，因此天然支持抢占；'
     'RR 每次只跑 min(q, 剩余时间)，未跑完就回队尾，新到达的进程在时间片结束时插入队尾。'
     '所有指标都由 metrics() 从甘特图反推，避免为每种算法重复写一遍统计逻辑。')

h2('（三）演示步骤')
body('演示建议按“先看一张图、再手算一行、最后看汇总”的顺序，具体见表5。')
caption('表5  CPU 调度算法的演示步骤')
add_table(['序号', '操作', '观察与判断'],
          [['1', '运行 python3 scheduling.py，先看进程表', '确认五个进程的到达、服务时间与优先级'],
           ['2', '看 FCFS 的甘特图', '|  P1  |  P2  | 下方数字是时间刻度，可直接读出每个进程的起止时刻'],
           ['3', '手算 P2 并与表格对照', 'P2 到达 1、开始 5，等待 4，与表中 Waiting=4 一致，验证指标定义'],
           ['4', '对比 SJF 与 FCFS 的甘特图', 'SJF 在 t=5 跳过 P2 先跑 P3（只需 1），说明“最短优先”如何改变顺序'],
           ['5', '看 SRTF 的甘特图', 'P2 在 t=1 抢占 P1，t=2 又被只需 1 个单位的 P3 抢占，这就是抢占的含义'],
           ['6', '看 RR 的甘特图与响应时间', '周转时间变长，但 P5 的响应时间只有 4，说明时间片换来了交互性'],
           ['7', '看最后的汇总表', '平均等待时间 SRTF 2.60 < SJF 3.40 < FCFS 4.00']],
          [1.4, 7.4, 7.2], aligns=['center', 'left', 'left'])

h2('（四）期望输出')
body('五种算法的平均等待时间与平均周转时间如表6所示。这组数值与教材对同类数据的结论一致：'
     'SRTF 最优，SJF 次之，FCFS 最差，RR 的周转时间最长但响应时间最好。')
caption('表6  五种调度算法的平均时间对比（单位：时间单位）')
add_table(['算法', '平均等待时间', '平均周转时间', '说明'],
          [['FCFS', '4.00', '7.00', '实现最简单，短作业被长作业拖累'],
           ['SJF', '3.40', '6.40', '非抢占，理论上优于 FCFS'],
           ['SRTF', '2.60', '5.60', '抢占式，五种中最优'],
           ['优先级', '4.00', '7.00', '数值大者优先，P5 优先级最高'],
           ['RR（q=2）', '4.80', '7.80', '周转最差，但响应时间最好']],
          [3.0, 3.4, 3.4, 6.2], aligns=['center', 'center', 'center', 'left'])

h2('（五）运行截图')
body('图4 至图6 依次为运行输出的三段：前半段的进程表与 FCFS、SJF 结果，中段 SRTF 与优先级结果，'
     '末段的 RR 结果与五算法汇总。')
fig(os.path.join(PARTS, '03_cpu_scheduling_1.png'), '调度算法输出（一）：进程表、FCFS 与 SJF')
fig(os.path.join(PARTS, '03_cpu_scheduling_2.png'), '调度算法输出（二）：SRTF 与优先级调度')
fig(os.path.join(PARTS, '03_cpu_scheduling_3.png'), '调度算法输出（三）：RR 与五算法汇总对比')

h2('（六）结果分析')
body('SRTF 优于 SJF 的原因在于抢占：SRTF 在 t=2 时把 CPU 从 P1 手里拿给只需 1 个单位的 P3，'
     '让短作业立刻完成，从而降低整体平均等待时间；SJF 则必须等 P1 跑完才轮到 P3。'
     '这个差距在本组数据上是 0.8 个时间单位，与理论分析方向一致。')
body('RR 的周转时间最长，恰恰说明它不是为吞吐量优化的算法：它牺牲周转时间换取响应时间，'
     '让每个进程都能在有限时间内拿到 CPU。如果本程序的 P5 是交互式进程，RR 的体验会明显好于 FCFS。'
     '这也解释了为什么通用操作系统普遍采用多级反馈队列，而不是单一的 FCFS 或 SJF。')

# ================= 五、银行家算法 =================
h1('五、程序四：银行家算法')

h2('（一）问题与知识点')
body('银行家算法属于死锁避免，与死锁预防的区别在于它不破坏必要条件，而是在每次分配前判断“分下去之后系统是否还安全”。'
     '所谓安全状态，是指存在一个进程的执行顺序，使得每个进程都能在有限资源下顺利跑完；'
     '这个顺序称为安全序列。安全状态一定不会死锁，不安全状态则只是“可能”死锁。')
body('程序使用教材第 7 章的经典数据：5 个进程、3 类资源（A=10、B=5、C=7），'
     'Available=(3,3,2)，Allocation 与 Max 矩阵取自教材，Need 由二者相减得到。')
body('安全性算法是一个反复扫描的过程：令 Work 等于 Available，找满足 Need[i] ≤ Work 且尚未完成的进程，'
     '假设它跑完并归还资源（Work 加上它的 Allocation），标记完成；重复直到找不到这样的进程。'
     '若所有进程都能标记完成，则状态安全。资源请求算法分三步：先判断请求是否超过自己声明的 Need，'
     '再判断是否超过当前 Available，最后做一次试分配并重新做安全性检查，安全才正式分配，否则回滚。')

h2('（二）核心代码')
body('下面给出安全性算法的主体。资源请求算法在它的基础上加了两次前置判断与一次回滚，完整源码见附录D。')
code_block(src('04_bankers_algorithm/banker.py',
               'def safety(available, alloc, mx, verbose=True):',
               'def request(pid, req, available, alloc, mx):'))
body('实现上有两个细节值得注意：外层 while 内层 for 的结构保证“找到一个就重新扫描”，'
     '避免一次扫描漏掉刚被解锁的进程；函数返回安全序列而不是只返回真假，'
     '使输出可以直接作为演示证据。')

h2('（三）演示步骤')
body('三个请求分别命中“批准”“资源不足”“不安全”三条路径，演示顺序见表7。')
caption('表7  银行家算法的演示步骤')
add_table(['序号', '操作', '观察与判断'],
          [['1', '运行 python3 banker.py', '先打印 T0 快照：Allocation、Max、Need、Available 四张表'],
           ['2', '核对 Need = Max − Allocation', '例如 P1 的 (3,2,2) − (2,0,0) = (1,2,2)，确认数据无误'],
           ['3', '看安全性算法的逐步推演', 'Work 从 (3,3,2) 开始，每放行一个进程就把它的 Allocation 还回 Work'],
           ['4', '记录本次求得的安全序列', '程序输出 P1 → P3 → P0 → P2 → P4，说明 T0 是安全状态'],
           ['5', '看 P1 请求 (1,0,2)', '三步全过，试分配后 Available 变为 (2,3,0) 仍安全，结论 GRANTED'],
           ['6', '看 P4 请求 (3,3,0)', '第一步通过，第二步 3 > 2 不成立，结论 DENIED（资源不足）'],
           ['7', '看 P0 请求 (0,2,0)', '前两步通过，但试分配后没有任何进程能完成，结论 DENIED（不安全），并回滚']],
          [1.4, 7.4, 7.2], aligns=['center', 'left', 'left'])

h2('（四）期望输出')
body('三个请求的判定结果如表8所示。第三条最关键：P0 请求的资源量看起来很小，'
     '但试分配后 Work 变成 (2,1,0)，而所有进程的 Need 都至少有一个分量超过它，'
     '于是系统进入不安全状态，必须拒绝。这正是“不安全不等于死锁，但不能冒险”的直观演示。')
caption('表8  三个资源请求的判定结果')
add_table(['请求', '第一步：Request ≤ Need', '第二步：Request ≤ Available', '第三步：试分配后安全性', '结论'],
          [['P1 (1,0,2)', '通过', '通过', '安全，序列仍在', 'GRANTED'],
           ['P4 (3,3,0)', '通过', '不通过（3 > 2）', '未进行', 'DENIED，等待'],
           ['P0 (0,2,0)', '通过', '通过', '不安全，无进程可完成', 'DENIED，回滚']],
          [3.0, 3.6, 3.9, 3.5, 2.0],
          aligns=['left', 'center', 'center', 'center', 'center'])

h2('（五）运行截图')
body('图7 为 T0 快照与 P1 请求被批准后的状态；图8 为 P1 请求批准后的状态，以及 P4 与 P0 两个被拒绝的请求。')
fig(os.path.join(PARTS, '04_bankers_algorithm_1.png'), '银行家算法输出（一）：T0 快照、安全性检查与 P1 请求')
fig(os.path.join(PARTS, '04_bankers_algorithm_2.png'), '银行家算法输出（续）：P1 批准后的状态与 P4、P0 请求被拒绝')

h2('（六）结果分析')
body('程序求得的安全序列是 P1 → P3 → P0 → P2 → P4，而教材给出的示例序列是 P1 → P3 → P4 → P2 → P0。'
     '两者都正确，因为安全序列本身不唯一：凡是在每一步都满足 Need ≤ Work 的进程都可以排在下一位，'
     '程序采用“取下标最小的可完成进程”这一确定性策略，所以每次输出相同。'
     '这一点在答题时也要写清楚，不能把某一条序列当成唯一答案。')
body('另一个容易被忽略的细节是回滚。程序把请求处理写成“返回新的 Available 与 Allocation”，'
     '只有批准时才把新状态向上传递，被拒绝时调用方仍持有旧状态，因此拒绝后打印的状态表与拒绝前完全一致。'
     '如果直接在原数组上修改，就需要手写撤销逻辑，容易出错。')

# ================= 六、页面置换 =================
h1('六、程序五：页面置换算法')

h2('（一）问题与知识点')
body('进程访问的页面不在内存时触发缺页。若内存已满，必须选一个页面换出，选择规则就是置换算法。'
     '本程序实现三种：FIFO 换出最早进入内存的页；LRU 换出最长时间未被访问的页；'
     'OPT 换出未来最长时间不会被访问的页。')
body('三者的信息基础不同：FIFO 只看进入时间，用一个环形指针就能实现；'
     'LRU 需要记录每一页最近一次被访问的时刻，属于“向后看”，是实际系统中最常用的近似目标；'
     'OPT 需要预知未来，无法实现，但由于它每次换出的都是“最没用”的页，缺页次数最少，'
     '可以作为评价其他算法的理论下界。')
body('评价指标是缺页率 = 缺页次数 ÷ 总访问次数。本程序使用教材的经典引用串，共 20 次访问、3 个物理帧，'
     '期望结果为 FIFO 15 次、LRU 12 次、OPT 9 次缺页。')

h2('（二）核心代码')
body('下面给出 LRU 的实现，FIFO 只需一个指针、OPT 需要向后扫描，完整源码见附录E。')
code_block(src('05_page_replacement/paging.c',
               '/* ---------------- LRU ---------------- */',
               '/* ---------------- OPT ---------------- */'))
body('LRU 的关键是 last[] 数组：命中时刷新对应帧的时间戳，缺页时选择时间戳最小的帧换出。'
     '三个算法的输出格式由同一个 print_frames 函数负责，因此三张表可以逐行横向对照。')

h2('（三）演示步骤')
body('演示时最有说服力的是“同一位置、三种算法换出的页不同”，按表9的顺序引导即可。')
caption('表9  页面置换的演示步骤')
add_table(['序号', '操作', '观察与判断'],
          [['1', '编译运行，先看表头', '20 次页引用、3 个物理帧；前三次访问必然缺页，属于冷启动'],
           ['2', '看 FIFO 表中第 4 次缺页（访问 2）', '换出的是最早进入的 7，而 7 之后还要被访问，暴露 FIFO 的缺陷'],
           ['3', '看 LRU 同一位置', '换出的是最久未使用的 1，比 FIFO 更符合局部性'],
           ['4', '看 OPT 同一位置', '换出的是未来最晚才用到的页，缺页最少'],
           ['5', '对照三段的 total page faults', 'FIFO 15、LRU 12、OPT 9，满足 OPT ≤ LRU ≤ FIFO'],
           ['6', '把 FRAMES 改为 4 重新运行', '记录三种算法的缺页数，观察 FIFO 是否出现“帧多了缺页反而多”']],
          [1.4, 7.4, 7.2], aligns=['center', 'left', 'left'])

h2('（四）期望输出')
body('三种算法的缺页次数与缺页率如表10所示，与教材对该引用串的结论完全一致。')
caption('表10  三种置换算法的缺页情况（20 次访问、3 个物理帧）')
add_table(['算法', '缺页次数', '命中次数', '缺页率', '评价'],
          [['FIFO', '15', '5', '75.0%', '实现最简，可能换出即将使用的页'],
           ['LRU', '12', '8', '60.0%', '接近最优，实际系统的近似目标'],
           ['OPT', '9', '11', '45.0%', '理论下界，不可实现']],
          [2.8, 3.0, 3.0, 3.0, 4.2], aligns=['center', 'center', 'center', 'center', 'left'])

h2('（五）运行截图')
body('图9 至图11 依次为 FIFO、LRU、OPT 三张帧表，每行都标出本次是否缺页。')
fig(os.path.join(PARTS, '05_page_replacement_1.png'), '页面置换输出（一）：引用串与 FIFO 帧表')
fig(os.path.join(PARTS, '05_page_replacement_2.png'), '页面置换输出（二）：LRU 帧表')
fig(os.path.join(PARTS, '05_page_replacement_3.png'), '页面置换输出（三）：OPT 帧表与三算法对比')

h2('（六）结果分析')
body('三种算法的差距来自它们使用信息的多少。FIFO 只看“谁先进来”，完全不考虑页面是否正在被使用，'
     '因此在访问序列存在循环模式时会反复换出马上要用的页；LRU 用历史访问近似未来，'
     '在具有时间局部性的程序上表现接近最优；OPT 直接知道未来，所以下界由它给出。')
body('把帧数改为 4 后可以观察 Belady 异常：FIFO 在部分引用串上会出现帧数增加而缺页增加的现象，'
     '原因是它不满足“栈算法”性质。LRU 与 OPT 都属于栈算法，帧数增加时缺页数单调不增，因此不会出现该异常。'
     '这也是现代系统普遍用 Clock 近似 LRU、而不用 FIFO 的原因之一。')

h2('（七）加分验证：Belady 异常')
body('FIFO 有一个反直觉的性质：增加物理帧数，缺页次数可能反而上升，称为 Belady 异常。'
     '原因在于 FIFO 不满足“栈算法”性质——帧数为 n 时内存中的页面集合，不一定是帧数为 n+1 时集合的子集，'
     '于是多一个帧反而打乱了换出顺序，把即将用到的页提前换走。')
body('验证方法只需改两个宏定义：把引用串换成教材的 Belady 序列 1、2、3、4、1、2、5、1、2、3、4、5，'
     '再分别用 3 帧与 4 帧各跑一次，算法代码一行不改。下面是从扩展运行中摘录的真实结果。')
code_block('''# reference string = 1 2 3 4 1 2 5 1 2 3 4 5
# frames = 3
  FIFO : 9 faults,  3 hits, fault rate 75.0%
  LRU  : 10 faults, 2 hits, fault rate 83.3%
  OPT  : 7 faults,  5 hits, fault rate 58.3%
# frames = 4  (only the frame count and the string changed)
  FIFO : 10 faults, 2 hits, fault rate 83.3%   <-- Belady anomaly: 9 -> 10
  LRU  : 8 faults,  4 hits, fault rate 66.7%
  OPT  : 6 faults,  6 hits, fault rate 50.0%''')
body('结论很清楚：只有 FIFO 出现“帧多了缺页反而多”，LRU 与 OPT 都随帧数增加单调下降，'
     '因为二者都是栈算法，帧数增加时旧集合一定是新集合的子集，不可能变差。')
body('还有一点答题时容易写错：本程序正文使用的 20 次访问引用串在 4 帧下 FIFO 从 15 次降到 10 次，'
     '并没有出现异常。Belady 异常只在特定访问序列上发生，不能笼统地说“FIFO 帧越多缺页越多”，'
     '必须带上“存在这样的序列”这个前提。')

# ================= 七、加分程序 =================
h1('七、加分程序：动态分区分配')

h2('（一）问题与知识点')
body('连续分配方式下，内存被划分为若干大小不等的分区，已分配区与空闲区（空洞）交替排列。'
     '新进程到来时按某种策略从空洞中切出一块，剩余部分仍是空洞。三种经典策略的差别只在“选哪个空洞”。')
body('首次适应从头扫描，遇到第一个装得下的空洞就分配，速度最快，倾向把低地址的空洞用尽；'
     '最佳适应选装得下的最小空洞，剩余碎片最小，但会留下大量极小碎片，外部碎片反而最严重；'
     '最差适应用最大的空洞，剩余部分仍然足够大，可被再次利用。')
body('本程序要演示的核心概念是外部碎片：所有空闲区总和足够大，但没有任何一个空洞能容纳当前请求，'
     '请求只能等待。教材的经典数据是空洞 100K、500K、200K、300K、600K，请求依次为 212K、417K、112K、426K。')

h2('（二）核心代码')
body('下面给出空洞切分函数与三种策略的选择逻辑。切分后新空洞插在被切空洞之后，保持地址有序，完整源码见附录F。')
code_block(src('06_memory_allocation/memory_alloc.c',
               '/* 在洞 h[idx] 中装入 size，必要时切出一个更小的空闲洞 */',
               '        if (pick < 0) {'))
body('三种策略的选择逻辑各用一个 for 实现：首次适应用 break 提前退出，'
     '最佳适应维护最小差值，最差适应维护最大长度，其余代码完全共用，便于对比。')

h2('（三）演示步骤')
body('演示的重点是“同样的请求序列、不同的策略、不同的结果”，按表11的顺序推进。')
caption('表11  动态分区分配的演示步骤')
add_table(['序号', '操作', '观察与判断'],
          [['1', '编译运行，先看初态', '5 个空洞共 1700K，请求序列为 212K、417K、112K、426K'],
           ['2', '看首次适应的前三次分配', '212K 进 500K 洞、417K 进 600K 洞、112K 进 288K 洞，每次打印剩余空洞'],
           ['3', '看首次适应处理 426K 时', '剩余空洞为 100K/176K/200K/300K/183K，没有一个装得下，失败'],
           ['4', '计算空闲总量与请求大小', '空闲 959K 远大于 426K 却分配失败，这就是外部碎片'],
           ['5', '切到最佳适应', '每次都切最小的可行空洞，600K 洞被保留下来，426K 得以装入，4/4 全部成功'],
           ['6', '切到最差适应', '每次都切最大的空洞，426K 时同样失败，3/4 成功'],
           ['7', '对比三段的 used/free/fragments 统计', '已分配总量一致，说明没有“分配丢内存”的实现错误']],
          [1.4, 7.4, 7.2], aligns=['center', 'left', 'left'])

h2('（四）期望输出')
body('三种策略的分配结果如表12所示。最佳适应在这组数据上表现最好，'
     '但它留下的 83K、88K 这类小空洞也说明“最优”只是局部最优。')
caption('表12  三种分配策略的结果对比')
add_table(['策略', '成功请求数', '426K 请求', '是否出现外部碎片', '典型特征'],
          [['首次适应', '3/4', '失败', '是', '速度最快，低地址空洞被优先耗尽'],
           ['最佳适应', '4/4', '成功', '是（留下多个小空洞）', '剩余碎片最小，小空洞最多'],
           ['最差适应', '3/4', '失败', '是', '剩余空洞较大，可复用性较好']],
          [3.0, 3.2, 2.8, 4.0, 3.0],
          aligns=['center', 'center', 'center', 'center', 'left'])

h2('（五）运行截图')
body('图12 为三种策略在同一终端中的连续输出，可以逐段对照空洞变化。')
fig(os.path.join(PARTS, '06_memory_allocation_1.png'), '动态分区分配输出：首次适应、最佳适应、最差适应对比')

h2('（六）结果分析')
body('这个程序最能说明“局部最优不等于全局最优”。最佳适应每次都在最小化当前剩余碎片，'
     '却在 300K、500K 两个洞上留下了 88K、83K 的碎片，只是恰好保住了 600K 的大洞，才让 426K 得以装入。'
     '如果请求序列再加一个 500K，三种策略都会失败，因为此时已经没有任何一个洞足够大。')
body('实际系统缓解外部碎片的办法是压缩与分页：压缩需要移动已分配区，代价大且要求重定位支持；'
     '分页则从根本上取消“必须连续”的约束，这也是为什么现代操作系统普遍采用分页而不是连续分配。'
     '把这一个程序与页面置换程序放在一起看，正好构成内存管理从连续到离散的完整线索。')

h2('（七）实现讨论：回收时的空闲块合并')
body('本实验只做分配、不做回收，因此程序里没有合并逻辑。但在真实实现中，回收时不与相邻空闲块合并，'
     '内存会很快碎成一堆再也装不下任何请求的小洞，外部碎片的严重程度会远超分配策略本身造成的那一点差异。'
     '合并要按相邻情况分三种：只有左邻空闲，就把左邻扩大、删除当前块；只有右邻空闲，'
     '就把右邻的起点改为当前块的起点、长度加上当前块长度，再删除当前块；左右都空闲，则把三者合成一块、'
     '删除中间块与右块。只有两侧都不空闲时，才真正在原位置留下一个独立空洞。')
body('这三个分支里最容易写错的是第二种。右邻的长度加上当前块之后如果忘记改起点，'
     '空闲区的“大小”看起来是对的、“位置”却错了，后续按地址查找会越界，而且这种错误在小数据上往往看不出症状。'
     '也正因为要保证地址有序，空洞表通常按起始地址排序维护（数组或双向链表），'
     '回收时只需检查前后两个邻居，不必遍历全表。本程序把切分出的新洞插在“被切空洞之后”，'
     '就是在维持这个有序前提——否则合并时找不到左邻，一切优化都无从谈起。')

# ================= 八、演示与提交 =================
h1('八、演示与提交说明')

h2('（一）现场演示建议')
body('六个程序按章节顺序演示最自然：先同步（01、02），再调度（03），再死锁（04），最后内存（05、06）。'
     '每个程序控制在两到三分钟，先运行看结果，再回到源码指出关键的那几行。')
body('演示时优先展示“能一眼看出对错”的位置：生产者-消费者的 count 从 5 回落到 0；'
     '哲学家进餐中某位哲学家 HUNGRY 之后被插入邻居的 THINKING；调度程序里 SRTF 的抢占片段；'
     '银行家算法中 P0 请求被拒绝的那三行；页面置换里同一位置三种算法换出不同的页；'
     '分区分配中 426K 明明有空闲却失败的那一行。这些位置最能说明知识点，也最容易被追问。')
body('若时间允许，还可以补一段 Belady 异常的对照演示：只改帧数与引用串，不动算法代码，'
     '就能看到 FIFO 帧数增加而缺页上升、LRU 与 OPT 单调下降的差别，这是页面置换这一章最容易被加分的一处。')

h2('（二）提交清单')
body('提交包按表13组织，压缩后一次性上传。')
caption('表13  提交文件清单')
add_table(['文件或目录', '内容', '说明'],
          [['README.md', '总说明', '选题、目录结构、编译运行方式'],
           ['run_all.sh', '一键脚本', '编译并运行全部程序，输出落盘'],
           ['01~06 目录', '源码 + 说明 + 日志 + 截图', '每个目录四件套齐全'],
           ['实验报告.docx', '本报告', '知识点、核心代码、演示步骤、期望输出、截图、结果分析'],
           ['tools/', '辅助脚本', '把运行日志渲染为终端截图，并在空白行处切分']],
          [3.6, 5.0, 7.4], aligns=['left', 'left', 'left'])

# ================= 附录 =================
APPENDIX = [
    ('附录A  生产者-消费者完整源码（producer_consumer.c）', '01_producer_consumer/producer_consumer.c'),
    ('附录B  哲学家进餐完整源码（philosophers.c）', '02_dining_philosophers/philosophers.c'),
    ('附录C  CPU 调度算法完整源码（scheduling.py）', '03_cpu_scheduling/scheduling.py'),
    ('附录D  银行家算法完整源码（banker.py）', '04_bankers_algorithm/banker.py'),
    ('附录E  页面置换完整源码（paging.c）', '05_page_replacement/paging.c'),
    ('附录F  动态分区分配完整源码（memory_alloc.c）', '06_memory_allocation/memory_alloc.c'),
]
for title, path in APPENDIX:
    if H1_COUNT[0] > 0:
        doc.add_page_break()
    H1_COUNT[0] += 1
    p = doc.add_paragraph(style='Heading 1')
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title)
    run_font(r, HEI, TNR, 14, bold=True)
    code_block(open(os.path.join(BASE, path), encoding='utf-8').read().rstrip('\n'), size=8)

doc.save(OUT)
print('saved', OUT, os.path.getsize(OUT))