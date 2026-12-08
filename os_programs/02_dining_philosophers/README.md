# 02 哲学家进餐（管程解法）

**对应章节**：第 5 章 进程同步（Process Synchronization）
**关键词**：管程（monitor）、条件变量（condition variable）、`pickup/putdown/test`、死锁预防（破坏循环等待）

## 1. 知识点

五位哲学家围坐，两两之间一只筷子，吃饭需要同时拿起左右两只。若五人同时拿起左手筷子，就形成循环等待——这是死锁的经典场景。本程序使用**管程**解法，与课件 `pickup / putdown / test` 三个函数严格对应。

- 状态枚举：`THINKING`（思考）、`HUNGRY`（饥饿，想吃）、`EATING`（进餐）。
- `state[i]` 记录五人状态，`self[i]` 是每人一个条件变量；管程互斥量 `monitor` 保证同一时刻只有一人进入管程。
- `test(i)`：**左邻不在吃 && 我处于 HUNGRY && 右邻不在吃** → 置 `EATING` 并 `signal(self[i])`。
- `pickup(i)`：置 `HUNGRY` → `test(i)` → 若仍不是 `EATING` 就 `wait(self[i])` 挂起。
- `putdown(i)`：置 `THINKING` → `test(左邻)` → `test(右邻)`，把筷子让给可能等着的邻居。

术语上要说清楚：这属于**死锁预防**，不是死锁避免。避免（avoidance）专指银行家算法那类运行时安全状态判定；预防（prevention）是在设计阶段破坏四个必要条件之一。

死锁为什么被消除：置 `EATING` 这个"拿筷子"的动作集中在管程内部一次判定完成，不存在"拿起一只、等另一只"的中间状态，"持有并等待"与"循环等待"两个条件同时被破坏。同时因为 `putdown` 会主动唤醒邻居，也不会饿死。

## 2. 文件说明

| 文件 | 作用 |
|---|---|
| `philosophers.c` | 源码，C + pthread 互斥量 + 条件变量实现管程 |
| `expected_output.txt` | 本机真实运行日志 |
| `screenshot.png` | 对应运行截图 |

## 3. 环境与编译

```bash
gcc -O2 -pthread philosophers.c -o philosophers
./philosophers
```

## 4. 演示步骤

1. 运行，先看表头：5 位哲学家、每人吃 3 次、预期总餐数 15。
2. 由于输出是并发产生的，实际顺序每次略有不同，但只看**每位哲学家自己的时序**：一定是 `HUNGRY → EATING → THINKING` 循环 3 次。
3. 找到某位哲学家打出 `HUNGRY` 之后、`EATING` 之前的那一段——中间插入了邻居的 `THINKING`，说明它正在 `wait(self[i])` 上挂起，等邻居放下筷子时被 `test()` 唤醒。这一处最能说明"管程内部的条件等待"。
4. 观察是否出现"两人同时 EATING 且共用同一只筷子"——不会出现，这是互斥正确性的直接证据。
5. 看结尾 `total meals = 15` 与 `deadlock check : PASS`。

## 5. 期望输出要点

- 每人 `meals = 3`，`total meals = 15`；
- 不会出现程序卡住不动（卡住即死锁）；
- 任一时刻处于 `EATING` 的哲学家最多两人，且相邻者不同时进餐。

## 6. 代码要点

- `pthread_cond_wait(&self[i], &monitor)` 会原子地释放管程锁并挂起，被唤醒后重新加锁——所以 `while (state[i] != EATING)` 必须用循环判断，不能用 `if`（虚假唤醒）。
- 打印用独立的 `out_lock`，避免多线程输出交错，同时不污染管程状态。
- `test()` 里的 `signal` 在持有管程锁时发出，被唤醒者需要等 `pickup` 释放锁才能真正继续，这正是 Hoare/Mesa 语义差异的落点。

## 7. 可改参数与思考题

- 把 `test()` 的条件改成"只要我 HUNGRY 就置 EATING"（去掉邻居判断），运行后会看到相邻哲学家同时进餐，说明死锁/互斥被破坏。
- 把 `MEALS` 改大（如 50）观察是否有人长期吃不到（饥饿）。
- 思考：若改用信号量解法（每只筷子一个信号量，五人先拿左后拿右），为什么会死锁？把第五人改成"先右后左"为什么就能避免？