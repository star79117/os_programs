#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
04 银行家算法（Banker's Algorithm）—— 第 7 章 死锁避免
功能：
  1) 打印 T0 时刻的 Allocation / Max / Need / Available
  2) 安全性算法求安全序列
  3) 资源请求算法：Request <= Need? Request <= Available? 试分配后是否安全?
数据取自教材 Silberschatz 第 7 章例题（5 进程、3 类资源 A=10, B=5, C=7）
运行：python3 banker.py
"""

N = 5
M = 3
RES = ['A', 'B', 'C']

AVAILABLE = [3, 3, 2]
MAX = [[7, 5, 3],
       [3, 2, 2],
       [9, 0, 2],
       [2, 2, 2],
       [4, 3, 3]]
ALLOC = [[0, 1, 0],
         [2, 0, 0],
         [3, 0, 2],
         [2, 1, 1],
         [0, 0, 2]]


def need_of(alloc, mx):
    return [[mx[i][j] - alloc[i][j] for j in range(M)] for i in range(N)]


def vstr(v):
    return '(' + ' '.join(str(x) for x in v) + ')'


def show(available, alloc, mx, title):
    need = need_of(alloc, mx)
    print(f'\n{title}')
    print(f"{'Proc':<6}{'Allocation':>14}{'Max':>14}{'Need':>14}")
    for i in range(N):
        print(f"P{i:<5}{str(alloc[i]).replace(',', ' '):>14}"
              f"{str(mx[i]).replace(',', ' '):>14}"
              f"{str(need[i]).replace(',', ' '):>14}")
    print(f"Available: {vstr(available)}")


def safety(available, alloc, mx, verbose=True):
    """安全性算法：返回 (是否安全, 安全序列)"""
    need = need_of(alloc, mx)
    work = available[:]
    finish = [False] * N
    seq = []

    if verbose:
        print('\n[Safety algorithm]')
        print(f'  init: Work = {vstr(work)}, Finish = {finish}')

    while True:
        found = False
        for i in range(N):
            if not finish[i] and all(need[i][j] <= work[j] for j in range(M)):
                if verbose:
                    print(f'  P{i}: Need{vstr(need[i])} <= Work{vstr(work)}'
                          f'  -> can finish', end='')
                work = [work[j] + alloc[i][j] for j in range(M)]
                finish[i] = True
                seq.append(f'P{i}')
                if verbose:
                    print(f', Work = {vstr(work)}')
                found = True
                break
        if not found:
            break

    ok = all(finish)
    if verbose:
        if ok:
            print(f'  all Finish = True -> SAFE, safe sequence: ' + ' -> '.join(seq))
        else:
            stuck = [f'P{i}' for i in range(N) if not finish[i]]
            print(f'  cannot finish: {stuck} -> UNSAFE')
    return ok, seq


def request(pid, req, available, alloc, mx):
    """资源请求算法"""
    print(f'\n[Request] P{pid} requests {vstr(req)}')
    need = need_of(alloc, mx)

    # Step 1: Request <= Need ?
    if not all(req[j] <= need[pid][j] for j in range(M)):
        print(f'  Step1 Request{vstr(req)} <= Need{vstr(need[pid])} ?  NO'
              f'  -> ERROR (exceeds max claim)')
        print('  => DENIED')
        return False, available, alloc
    print(f'  Step1 Request{vstr(req)} <= Need{vstr(need[pid])} ?  YES')

    # Step 2: Request <= Available ?
    if not all(req[j] <= available[j] for j in range(M)):
        print(f'  Step2 Request{vstr(req)} <= Available{vstr(available)} ?  NO'
              f'  -> P{pid} must wait')
        print('  => DENIED (resources not available now)')
        return False, available, alloc
    print(f'  Step2 Request{vstr(req)} <= Available{vstr(available)} ?  YES')

    # Step 3: 试分配
    new_avail = [available[j] - req[j] for j in range(M)]
    new_alloc = [row[:] for row in alloc]
    new_alloc[pid] = [alloc[pid][j] + req[j] for j in range(M)]
    print(f'  Step3 pretend allocation: '
          f'Available = {vstr(available)} - {vstr(req)} = {vstr(new_avail)}')

    ok, seq = safety(new_avail, new_alloc, mx, verbose=True)
    if ok:
        print('  => GRANTED (state is still safe)')
        return True, new_avail, new_alloc
    print('  => DENIED (unsafe state), rollback to previous state')
    return False, available, alloc


def main():
    print('=== Banker\'s Algorithm Demo (Silberschatz Ch.7 example) ===')
    print(f'processes = {N}, resources = {M} (A=10, B=5, C=7)')

    avail, alloc = AVAILABLE[:], [r[:] for r in ALLOC]
    show(avail, alloc, MAX, 'Snapshot at T0:')
    safety(avail, alloc, MAX, verbose=True)

    # 三个典型请求
    ok, avail, alloc = request(1, [1, 0, 2], avail, alloc, MAX)
    if ok:
        show(avail, alloc, MAX, 'State after granting P1 (1 0 2):')

    ok, avail, alloc = request(4, [3, 3, 0], avail, alloc, MAX)
    ok, avail, alloc = request(0, [0, 2, 0], avail, alloc, MAX)

    print('\n=== End of demo ===')


if __name__ == '__main__':
    main()