# 操作系统核心知识点程序设计（5 + 1 个经典程序）

本目录是《操作系统概念》（Operating System Concepts, 9th Edition）核心知识点的编程实践作业，共 5 个必交程序 + 1 个加分程序，知识点互不重复，覆盖进程同步、死锁、调度、主存管理、虚拟内存五条主线。

## 一、程序总览

| 序号 | 目录 | 程序 | 知识点 | 对应章节 | 语言 |
|---|---|---|---|---|---|
| 01 | `01_producer_consumer` | 生产者-消费者（有界缓冲区） | 信号量、互斥与同步、wait 顺序 | 第 5 章 | C + pthread |
| 02 | `02_dining_philosophers` | 哲学家进餐 | 管程、条件变量、死锁预防（破坏循环等待） | 第 5 章 | C + pthread |
| 03 | `03_cpu_scheduling` | 五种 CPU 调度算法 | FCFS/SJF/SRTF/优先级/RR、甘特图 | 第 6 章 | Python |
| 04 | `04_bankers_algorithm` | 银行家算法 | 安全序列、资源请求、死锁避免 | 第 7 章 | Python |
| 05 | `05_page_replacement` | 页面置换 | FIFO/LRU/OPT、缺页率 | 第 9 章 | C |
| 06 | `06_memory_allocation` | 动态分区分配（加分） | 首次/最佳/最差适应、外部碎片 | 第 8 章 | C |

## 二、目录结构

```
os_programs/
├── README.md                   总说明（本文件）
├── run_all.sh                  一键编译并运行全部程序
├── 实验报告.docx               实验报告（知识点 + 演示步骤 + 期望输出 + 运行截图）
├── 01_producer_consumer/
│   ├── producer_consumer.c     源码
│   ├── README.md               该程序的说明与演示指导
│   ├── expected_output.txt     本机真实运行日志
│   └── screenshot.png          运行截图
├── 02_dining_philosophers/     同上结构
├── 03_cpu_scheduling/
├── 04_bankers_algorithm/
├── 05_page_replacement/
├── 06_memory_allocation/
└── tools/
    └── render_shots.py         把运行日志渲染为终端截图的脚本
```

## 三、运行环境

- Linux（Ubuntu 22.04 验证通过）/ 任意类 Unix；Windows 建议使用 WSL
- gcc 11.4.0（需支持 `-pthread` 与 POSIX 信号量）
- Python 3.10+（03、04 只使用标准库，无第三方依赖）

## 四、一键运行

```bash
chmod +x run_all.sh
./run_all.sh
```

脚本会依次编译 C 程序、运行全部程序，并把输出分别写入各自目录的 `expected_output.txt`。

单独运行某个程序：

```bash
# 01
gcc -O2 -pthread 01_producer_consumer/producer_consumer.c -o 01_producer_consumer/producer_consumer
./01_producer_consumer/producer_consumer

# 02
gcc -O2 -pthread 02_dining_philosophers/philosophers.c -o 02_dining_philosophers/philosophers
./02_dining_philosophers/philosophers

# 03 / 04
python3 03_cpu_scheduling/scheduling.py
python3 04_bankers_algorithm/banker.py

# 05
gcc -O2 05_page_replacement/paging.c -o 05_page_replacement/paging
./05_page_replacement/paging

# 06
gcc -O2 06_memory_allocation/memory_alloc.c -o 06_memory_allocation/memory_alloc
./06_memory_allocation/memory_alloc
```

## 五、提交说明

每个程序目录内均含四件套：源码、README（知识点与演示指导）、`expected_output.txt`（真实运行日志）、`screenshot.png`（运行截图）。`实验报告.docx` 汇总了全部程序的背景知识、演示步骤、期望输出说明与截图，可直接打印或提交。

## 六、说明

- 全部控制台输出统一使用英文，避免不同字体的中文渲染问题；中文讲解放在 README 与实验报告中。
- 源码注释使用中文，文件以 UTF-8 保存，可直接用 gcc 编译。
- 截图内容取自本机真实运行日志（`expected_output.txt`），未手工改写数据。