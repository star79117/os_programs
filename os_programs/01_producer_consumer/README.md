# 01 生产者-消费者（有界缓冲区）

**对应章节**：第 5 章 进程同步（Process Synchronization）
**关键词**：信号量（semaphore）、互斥（mutual exclusion）、有界缓冲区、`empty/full/mutex`

## 1. 知识点

有界缓冲区是生产者-消费者问题的标准模型：生产者把产品放进 N 个槽位的缓冲区，消费者从中取出。三类约束必须同时满足。

- **互斥**：`buffer[]`、`in`、`out`、`count` 是临界资源，同一时刻只允许一个线程操作，用 `mutex` 保护。
- **同步（两个方向）**：缓冲区满时生产者必须等待（`empty` 信号量），缓冲区空时消费者必须等待（`full` 信号量）。
- **wait 顺序铁律（考试高频坑点）**：必须先 `wait` 资源信号量，再 `wait` 互斥量；反过来会出现"拿着锁等空位"的死锁。本程序的注释把①②③④⑤五步标出来了。

```
producer:  wait(empty) → wait(mutex) → 放产品 → signal(mutex) → signal(full)
consumer:  wait(full)  → wait(mutex) → 取产品 → signal(mutex) → signal(empty)
```

## 2. 文件说明

| 文件 | 作用 |
|---|---|
| `producer_consumer.c` | 源码，C + pthread + POSIX 信号量 |
| `expected_output.txt` | 本机真实运行日志 |
| `screenshot.png` | 该日志对应的运行截图 |

## 3. 环境与编译

要求 Linux/类 Unix（POSIX 信号量）。Windows 需在 WSL 或 Cygwin 下运行。

```bash
gcc -O2 -pthread producer_consumer.c -o producer_consumer
./producer_consumer
```

## 4. 演示步骤

1. 编译并运行，观察前 3 行参数输出：缓冲区 5、2 个生产者、2 个消费者、每方处理 4 件。
2. 盯住 `slots=[...]`：`.` 表示空槽，数字是产品编号（生产者 1 的产品是 100~103，生产者 2 的是 200~203）。
3. 找到 `count=5` 的那几行，说明缓冲区已被填满，此时生产者被 `empty` 信号量阻塞，必须等消费者取走产品才能继续——这就是同步。
4. 观察 `PUT` 与 `GET` 是否严格交替出现、`slots` 是否始终没有两个线程同时写入同一槽位。
5. 看结尾 `consistency check : PASS`。

## 5. 期望输出要点

- 产品总数 8 = 消费总数 8，最终 `final_count = 0`，校验 `PASS`；
- 中途出现 `count=5`（缓冲区满）与 `count=0`（缓冲区空）两种边界状态；
- 任何一行 `slots` 中不会出现两个相同的产品编号，即无重复写入、无数据覆盖。

## 6. 代码要点

- `sem_init(&empty_sem, 0, BUFFER_SIZE)`：空槽初值为容量 N；`full_sem` 初值 0，表示一开始没有产品可取。
- `in = (in + 1) % BUFFER_SIZE` 环形数组实现 FIFO 语义。
- 临界区内只做内存操作和打印，不 `sleep`，避免人为拉长临界区。
- 消费者取出后把槽位置为 -1，便于在快照中看出槽位已空。

## 7. 可改参数与思考题

- 把 `BUFFER_SIZE` 改成 1：退化为"单槽"模型，生产者与消费者必须严格交替。
- 把 `empty` 与 `mutex` 两次 `wait` 的顺序对调，观察程序多久后卡死——这是最值得亲手复现的死锁。
- 把 `sem_wait` 换成"先查 `count` 再决定是否等待"的忙等方式，讨论为什么它仍然可能出错（检查与使用之间存在间隙）。