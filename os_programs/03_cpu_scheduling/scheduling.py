#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
03 CPU 调度算法合集（第 6 章 CPU Scheduling）
包含：FCFS、SJF（非抢占）、SRTF（抢占式最短剩余时间）、
      优先级调度（非抢占，数值越大优先级越高）、时间片轮转 RR（q=2）
输出：每种算法的甘特图（ASCII）、各进程等待/周转/响应时间、平均值对比表
运行：python3 scheduling.py
"""

PROCS = [
    # name, arrival, burst, priority(数值越大优先级越高)
    dict(name='P1', arrival=0, burst=5, priority=3),
    dict(name='P2', arrival=1, burst=3, priority=1),
    dict(name='P3', arrival=2, burst=1, priority=4),
    dict(name='P4', arrival=4, burst=2, priority=2),
    dict(name='P5', arrival=6, burst=4, priority=5),
]


def metrics(gantt, procs):
    """由甘特图计算完成/周转/等待/响应时间"""
    first = {}
    finish = {}
    for name, s, e in gantt:
        first.setdefault(name, s)
        finish[name] = e
    rows = {}
    for p in procs:
        n = p['name']
        tat = finish[n] - p['arrival']
        rows[n] = dict(finish=finish[n], tat=tat,
                       wait=tat - p['burst'], resp=first[n] - p['arrival'])
    return rows


def merge(gantt):
    """合并相邻同名片段"""
    out = []
    for seg in gantt:
        if out and out[-1][0] == seg[0] and out[-1][2] == seg[1]:
            out[-1] = (out[-1][0], out[-1][1], seg[2])
        else:
            out.append(tuple(seg))
    return out


def fcfs(procs):
    t, gantt = 0, []
    for p in sorted(procs, key=lambda x: x['arrival']):
        t = max(t, p['arrival'])
        gantt.append((p['name'], t, t + p['burst']))
        t += p['burst']
    return merge(gantt)


def sjf(procs):
    """非抢占式短作业优先"""
    t, done, gantt = 0, set(), []
    while len(done) < len(procs):
        ready = [p for p in procs if p['arrival'] <= t and p['name'] not in done]
        if not ready:
            t = min(p['arrival'] for p in procs if p['name'] not in done)
            continue
        p = min(ready, key=lambda x: (x['burst'], x['arrival']))
        gantt.append((p['name'], t, t + p['burst']))
        t += p['burst']
        done.add(p['name'])
    return merge(gantt)


def priority_np(procs):
    """非抢占式优先级调度，数值大者优先"""
    t, done, gantt = 0, set(), []
    while len(done) < len(procs):
        ready = [p for p in procs if p['arrival'] <= t and p['name'] not in done]
        if not ready:
            t = min(p['arrival'] for p in procs if p['name'] not in done)
            continue
        p = max(ready, key=lambda x: (x['priority'], -x['arrival']))
        gantt.append((p['name'], t, t + p['burst']))
        t += p['burst']
        done.add(p['name'])
    return merge(gantt)


def srtf(procs):
    """抢占式最短剩余时间优先：逐时间单位模拟"""
    rem = {p['name']: p['burst'] for p in procs}
    info = {p['name']: p for p in procs}
    t, gantt, done = 0, [], 0
    while done < len(procs):
        ready = [p for p in procs if p['arrival'] <= t and rem[p['name']] > 0]
        if not ready:
            t += 1
            continue
        p = min(ready, key=lambda x: (rem[x['name']], x['arrival']))
        gantt.append((p['name'], t, t + 1))
        rem[p['name']] -= 1
        if rem[p['name']] == 0:
            done += 1
        t += 1
    return merge(gantt)


def rr(procs, q=2):
    """时间片轮转，时间片 q"""
    rem = {p['name']: p['burst'] for p in procs}
    order = sorted(procs, key=lambda x: x['arrival'])
    t, idx, queue, gantt, done = 0, 0, [], [], 0
    while done < len(procs):
        while idx < len(order) and order[idx]['arrival'] <= t:
            queue.append(order[idx])
            idx += 1
        if not queue:
            t = order[idx]['arrival']
            continue
        p = queue.pop(0)
        run = min(q, rem[p['name']])
        gantt.append((p['name'], t, t + run))
        t += run
        rem[p['name']] -= run
        while idx < len(order) and order[idx]['arrival'] <= t:
            queue.append(order[idx])
            idx += 1
        if rem[p['name']] > 0:
            queue.append(p)
        else:
            done += 1
    return merge(gantt)


def show_gantt(gantt, width=4):
    bar = ''
    scale = ''
    for name, s, e in gantt:
        seg = ' ' * width + name + ' ' * width
        bar += '|' + seg
        scale += str(s).ljust(len(seg))
    bar += '|'
    scale += str(gantt[-1][2])
    print(bar)
    print(scale)


def report(title, gantt, procs):
    rows = metrics(gantt, procs)
    print(f'\n>>> {title}')
    print('Gantt chart:')
    show_gantt(gantt)
    hdr = (f"{'Proc':<6}{'Arrive':>7}{'Burst':>7}{'Finish':>8}"
           f"{'Turnaround':>12}{'Waiting':>9}{'Response':>10}")
    print(hdr)
    tw = tt = 0
    for p in procs:
        r = rows[p['name']]
        print(f"{p['name']:<6}{p['arrival']:>7}{p['burst']:>7}{r['finish']:>8}"
              f"{r['tat']:>12}{r['wait']:>9}{r['resp']:>10}")
        tw += r['wait']
        tt += r['tat']
    n = len(procs)
    print(f"average waiting time    = {tw / n:.2f}")
    print(f"average turnaround time = {tt / n:.2f}")
    return tw / n, tt / n


def main():
    print('=== CPU Scheduling Algorithms Demo ===')
    print(f"{'Proc':<6}{'Arrival':>8}{'Burst':>7}{'Priority':>9}")
    for p in PROCS:
        print(f"{p['name']:<6}{p['arrival']:>8}{p['burst']:>7}{p['priority']:>9}")
    print('\n(priority: larger number = higher priority; RR quantum = 2)')

    results = {}
    results['FCFS'] = report('FCFS (non-preemptive)', fcfs(PROCS), PROCS)
    results['SJF'] = report('SJF (non-preemptive, shortest burst first)',
                            sjf(PROCS), PROCS)
    results['SRTF'] = report('SRTF (preemptive shortest remaining time)',
                             srtf(PROCS), PROCS)
    results['Priority'] = report('Priority (non-preemptive)', priority_np(PROCS), PROCS)
    results['RR(q=2)'] = report('Round Robin (q=2)', rr(PROCS, 2), PROCS)

    print('\n=== Comparison of average waiting / turnaround time ===')
    print(f"{'Algorithm':<12}{'Avg waiting':>14}{'Avg turnaround':>17}")
    for k, (w, t) in results.items():
        print(f'{k:<12}{w:>14.2f}{t:>17.2f}')


if __name__ == '__main__':
    main()