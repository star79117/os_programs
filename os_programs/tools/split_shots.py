#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把过高的终端截图在空白行处切成多段，便于放进 Word 页面且保持可读字号。
只在纯背景色的整行处下刀，不会切断文字。"""
import os
from PIL import Image

BASE = '/home/user/Doubao/chats/38444441863920642/os_programs'
OUT = os.path.join(BASE, 'tools', 'parts')
BG = (13, 17, 23)

# 目标：切成几段
JOBS = [('01_producer_consumer', 1), ('02_dining_philosophers', 2),
        ('03_cpu_scheduling', 3), ('04_bankers_algorithm', 2),
        ('05_page_replacement', 3), ('06_memory_allocation', 1)]


def is_blank_row(img, y):
    w = img.size[0]
    px = img.load()
    for x in range(40, w - 20, 3):
        if px[x, y] != BG:
            return False
    return True


def find_cut(img, target, lo, hi):
    for d in range(0, 120):
        for y in (target - d, target + d):
            if lo < y < hi and is_blank_row(img, y):
                return y
    return target


def main():
    os.makedirs(OUT, exist_ok=True)
    for folder, n in JOBS:
        src = os.path.join(BASE, folder, 'screenshot.png')
        img = Image.open(src).convert('RGB')
        w, h = img.size
        if n == 1:
            img.save(os.path.join(OUT, folder + '_1.png'))
            print(folder, 1, img.size)
            continue
        cuts = [0]
        for i in range(1, n):
            cuts.append(find_cut(img, h * i // n, cuts[-1] + 60, h - 60))
        cuts.append(h)
        for i in range(n):
            part = img.crop((0, cuts[i], w, cuts[i + 1]))
            part.save(os.path.join(OUT, f'{folder}_{i + 1}.png'))
            print(folder, i + 1, part.size)


main()