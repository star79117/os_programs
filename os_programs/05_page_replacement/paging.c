/* ==========================================================================
 * 05 页面置换算法（Page Replacement）
 * 对应章节：第 9 章 虚拟内存（Virtual Memory）—— 也可作为第 8 章主存管理的延伸
 * 实现：FIFO、LRU、OPT（最佳置换）
 * 数据：教材 Silberschatz 经典引用串，3 个物理帧
 * 编译：gcc -O2 paging.c -o paging
 * 运行：./paging
 * 期望：FIFO 缺页 15 次、LRU 缺页 12 次、OPT 缺页 9 次
 * ========================================================================== */
#include <stdio.h>
#include <string.h>
#include <limits.h>

#define FRAMES 3
#define NPAGES 10          /* 页面编号 0..9 */

static int refs[] = {7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1};
#define NREF ((int)(sizeof(refs) / sizeof(refs[0])))

static void print_frames(int f[], int n, int page, int fault)
{
    printf("  %2d   |", page);
    for (int i = 0; i < n; i++) {
        if (f[i] < 0) printf("  -");
        else          printf(" %2d", f[i]);
    }
    printf("   | %s\n", fault ? "F" : " ");
}

/* ---------------- FIFO ---------------- */
static void fifo(void)
{
    int f[FRAMES], ptr = 0, faults = 0;

    for (int i = 0; i < FRAMES; i++) f[i] = -1;
    printf("\n>>> FIFO (frames = %d)\n", FRAMES);
    printf("  ref  | frames | fault\n");
    printf("  -----+--------+------\n");

    for (int i = 0; i < NREF; i++) {
        int page = refs[i], hit = 0;
        for (int j = 0; j < FRAMES; j++)
            if (f[j] == page) { hit = 1; break; }

        if (hit) {
            print_frames(f, FRAMES, page, 0);
        } else {
            f[ptr] = page;                 /* 换出最早进入的页 */
            ptr = (ptr + 1) % FRAMES;
            faults++;
            print_frames(f, FRAMES, page, 1);
        }
    }
    printf("  total page faults = %d, hits = %d, fault rate = %.1f%%\n",
           faults, NREF - faults, 100.0 * faults / NREF);
    printf("  page fault sequence (F = fault): ");
    for (int i = 0; i < NREF; i++) printf("%d", refs[i]);
    printf("\n  expected classic answer: 15 faults with 3 frames\n");
}

/* ---------------- LRU ---------------- */
static void lru(void)
{
    int f[FRAMES], last[FRAMES];   /* last[k] = 帧 k 上次被访问的时刻 */
    int faults = 0;

    for (int i = 0; i < FRAMES; i++) { f[i] = -1; last[i] = -1; }
    printf("\n>>> LRU (frames = %d)\n", FRAMES);
    printf("  ref  | frames | fault\n");
    printf("  -----+--------+------\n");

    for (int i = 0; i < NREF; i++) {
        int page = refs[i], hit = -1;
        for (int j = 0; j < FRAMES; j++)
            if (f[j] == page) { hit = j; break; }

        if (hit >= 0) {
            last[hit] = i;                 /* 命中：刷新最近使用时间 */
            print_frames(f, FRAMES, page, 0);
        } else {
            int victim = 0;                /* 换出最久未使用的帧 */
            for (int j = 1; j < FRAMES; j++)
                if (last[j] < last[victim]) victim = j;
            f[victim] = page;
            last[victim] = i;
            faults++;
            print_frames(f, FRAMES, page, 1);
        }
    }
    printf("  total page faults = %d, hits = %d, fault rate = %.1f%%\n",
           faults, NREF - faults, 100.0 * faults / NREF);
    printf("  expected classic answer: 12 faults with 3 frames\n");
}

/* ---------------- OPT ---------------- */
static void opt(void)
{
    int f[FRAMES], faults = 0;

    for (int i = 0; i < FRAMES; i++) f[i] = -1;
    printf("\n>>> OPT / MIN (frames = %d)\n", FRAMES);
    printf("  ref  | frames | fault\n");
    printf("  -----+--------+------\n");

    for (int i = 0; i < NREF; i++) {
        int page = refs[i], hit = 0;
        for (int j = 0; j < FRAMES; j++)
            if (f[j] == page) { hit = 1; break; }

        if (hit) {
            print_frames(f, FRAMES, page, 0);
        } else {
            int victim = -1, farthest = -1;
            for (int j = 0; j < FRAMES; j++) {
                int next = INT_MAX;        /* 该帧内容下次被引用的时刻 */
                for (int k = i + 1; k < NREF; k++)
                    if (refs[k] == f[j]) { next = k; break; }
                if (next > farthest) { farthest = next; victim = j; }
            }
            f[victim] = page;
            faults++;
            print_frames(f, FRAMES, page, 1);
        }
    }
    printf("  total page faults = %d, hits = %d, fault rate = %.1f%%\n",
           faults, NREF - faults, 100.0 * faults / NREF);
    printf("  expected classic answer: 9 faults with 3 frames\n");
}

int main(void)
{
    printf("=== Page Replacement Algorithms ===\n");
    printf("reference string (%d refs): ", NREF);
    for (int i = 0; i < NREF; i++) printf("%d ", refs[i]);
    printf("\nphysical frames = %d\n", FRAMES);

    fifo();
    lru();
    opt();

    printf("\n--- Comparison ---\n");
    printf("  FIFO : 15 faults\n  LRU  : 12 faults\n");
    printf("  OPT  :  9 faults (theoretical lower bound)\n");
    return 0;
}