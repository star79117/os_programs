#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把真实运行日志渲染成终端风格截图（内容全部来自 expected_output.txt）"""
import os
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
S = 2            # 渲染倍率：2 倍分辨率，插入 Word 后约 300 dpi
FS = 15 * S
LH = 23 * S
PAD = 22 * S
BAR = 44 * S

BG = (13, 17, 23)
BAR_BG = (27, 32, 39)
FG = (201, 209, 217)
C_TITLE = (86, 212, 221)
C_SECTION = (88, 166, 255)
C_ARROW = (230, 180, 80)
C_OK = (63, 185, 80)
C_BAD = (248, 81, 73)
C_DIM = (139, 148, 158)
C_PROMPT_USER = (63, 185, 80)
C_PROMPT_PATH = (88, 166, 255)
C_CMD = (240, 246, 252)

JOBS = [
    ('01_producer_consumer', './producer_consumer'),
    ('02_dining_philosophers', './philosophers'),
    ('03_cpu_scheduling', 'python3 scheduling.py'),
    ('04_bankers_algorithm', 'python3 banker.py'),
    ('05_page_replacement', './paging'),
    ('06_memory_allocation', './memory_alloc'),
]

BASE = '/home/user/Doubao/chats/38444441863920642/os_programs'


def color_of(line):
    s = line.strip()
    if 'PASS' in line:
        return C_OK
    if 'FAIL' in line or 'DENIED' in line or 'UNSAFE' in line:
        return C_BAD
    if s.startswith('==='):
        return C_TITLE
    if s.startswith('>>>'):
        return C_SECTION
    if s.startswith('---'):
        return C_ARROW
    if s.startswith('expected') or s.startswith('('):
        return C_DIM
    return FG


def render(folder, cmd, out):
    src = os.path.join(BASE, folder, 'expected_output.txt')
    with open(src, encoding='utf-8') as f:
        lines = f.read().replace('\t', '    ').splitlines()

    font = ImageFont.truetype(FONT, FS)
    font_b = ImageFont.truetype(FONT_B, FS)
    prompt = 'student@ubuntu:~/os_programs/%s$ ' % folder

    allw = [font.getlength(prompt + cmd)]
    for ln in lines:
        allw.append(font.getlength(ln))
    width = int(max(allw)) + PAD * 2 + 4
    height = BAR + PAD + (len(lines) + 2) * LH + PAD

    img = Image.new('RGB', (width, height), BG)
    d = ImageDraw.Draw(img)

    # 标题栏
    d.rectangle([0, 0, width, BAR], fill=BAR_BG)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = 22 * S + i * 22 * S
        r = 6 * S
        d.ellipse([cx - r, BAR // 2 - r, cx + r, BAR // 2 + r], fill=c)
    t = folder.replace('_', ' ').title()
    d.text((width / 2 - font.getlength(t) / 2, BAR / 2 - FS / 2 - 2), t,
           font=font, fill=(190, 198, 208))

    # 命令行
    y = BAR + PAD
    x = PAD
    for seg, col in ((prompt, C_PROMPT_PATH), (cmd, C_CMD)):
        d.text((x, y), seg, font=font_b, fill=col)
        x += font.getlength(seg)
    y += LH

    # 输出正文
    for ln in lines:
        d.text((PAD, y), ln, font=font, fill=color_of(ln))
        y += LH

    # 光标
    d.rectangle([PAD, y + 2 * S, PAD + 9 * S, y + FS + 1], fill=(200, 210, 220))

    img.save(out)
    print('saved', out, img.size)


for folder, cmd in JOBS:
    render(folder, cmd, os.path.join(BASE, folder, 'screenshot.png'))