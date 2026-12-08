/* ==========================================================================
 * 06 动态分区分配（Dynamic Storage Allocation）
 * 对应章节：第 8 章 主存管理（Main Memory）
 * 实现：首次适应 First-fit、最佳适应 Best-fit、最差适应 Worst-fit
 * 数据：教材经典空洞序列 100K, 500K, 200K, 300K, 600K
 *       请求序列 212K, 417K, 112K, 426K
 * 编译：gcc -O2 memory_alloc.c -o memory_alloc
 * 运行：./memory_alloc
 * ========================================================================== */
#include <stdio.h>
#include <limits.h>

#define NHOLE 5
#define NREQ  4

typedef struct {
    int start;      /* 起始地址 */
    int size;       /* 分区大小（K） */
    int free;       /* 1 = 空闲，0 = 已分配 */
} Hole;

static const int HOLE_SIZES[NHOLE] = {100, 500, 200, 300, 600};
static const int REQUESTS[NREQ]   = {212, 417, 112, 426};

/* 惰性重置：只把空出的分区重新置为 free，不破坏内存布局的可观察性 */
static void reset(Hole h[], int n)
{
    for (int i = 0; i < n; i++) h[i].free = 1;
}

static void print_mem(Hole h[], int n)
{
    int used = 0, freeb = 0, blocks = 0;
    printf("      memory map: ");
    for (int i = 0; i < n; i++) {
        printf("[%dK %s] ", h[i].size, h[i].free ? "free" : "USED");
        if (h[i].free) { freeb += h[i].size; blocks++; }
        else           { used  += h[i].size; }
    }
    printf("\n      used = %dK, free = %dK, external fragments = %d block(s)\n",
           used, freeb, blocks);
}

/* 在洞 h[idx] 中装入 size，必要时切出一个更小的空闲洞 */
static void place(Hole h[], int n, int idx, int size, int *count)
{
    if (h[idx].size == size) {
        h[idx].free = 0;
    } else {
        /* 新洞插在 idx 之后 */
        for (int k = *count; k > idx + 1; k--) h[k] = h[k - 1];
        h[idx + 1].start = h[idx].start + size;
        h[idx + 1].size  = h[idx].size - size;
        h[idx + 1].free  = 1;
        h[idx].size = size;
        h[idx].free = 0;
        (*count)++;
    }
}

static void run(const char *name, int mode)
{
    Hole h[NHOLE + NREQ + 4];
    int n = NHOLE, addr = 0, ok_cnt = 0;

    for (int i = 0; i < NHOLE; i++) {
        h[i].start = addr;
        h[i].size  = HOLE_SIZES[i];
        h[i].free  = 1;
        addr += HOLE_SIZES[i];
    }

    printf("\n>>> %s\n", name);
    print_mem(h, n);

    for (int r = 0; r < NREQ; r++) {
        int req = REQUESTS[r], pick = -1;

        if (mode == 0) {                       /* First-fit */
            for (int i = 0; i < n; i++)
                if (h[i].free && h[i].size >= req) { pick = i; break; }
        } else if (mode == 1) {                /* Best-fit */
            int best = INT_MAX;
            for (int i = 0; i < n; i++)
                if (h[i].free && h[i].size >= req && h[i].size - req < best) {
                    best = h[i].size - req;
                    pick = i;
                }
        } else {                               /* Worst-fit */
            int worst = -1;
            for (int i = 0; i < n; i++)
                if (h[i].free && h[i].size >= req && h[i].size > worst) {
                    worst = h[i].size;
                    pick = i;
                }
        }

        if (pick < 0) {
            printf("   request %3dK : FAIL, no hole large enough"
                   " -> must wait (external fragmentation)\n", req);
            continue;
        }

        printf("   request %3dK : placed in hole #%d (start=%dK, size=%dK,"
               " leftover=%dK)\n", req, pick, h[pick].start, h[pick].size,
               h[pick].size - req);
        place(h, n, pick, req, &n);
        ok_cnt++;
        print_mem(h, n);
    }
    printf("   result: %d/%d requests satisfied\n", ok_cnt, NREQ);
}

int main(void)
{
    printf("=== Dynamic Storage Allocation ===\n");
    printf("initial holes: ");
    for (int i = 0; i < NHOLE; i++) printf("%dK ", HOLE_SIZES[i]);
    printf("\nrequests     : ");
    for (int i = 0; i < NREQ; i++) printf("%dK ", REQUESTS[i]);
    printf("\n");

    run("First-fit  (scan from the beginning, take the first hole that fits)", 0);
    run("Best-fit   (take the smallest hole that fits)", 1);
    run("Worst-fit  (take the largest hole)", 2);

    printf("\n--- Note ---\n");
    printf("  First-fit is fastest; best-fit leaves the smallest leftover holes\n");
    printf("  (more external fragmentation); worst-fit leaves the largest holes.\n");
    return 0;
}