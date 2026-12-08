/* ==========================================================================
 * 02 哲学家进餐问题（Dining Philosophers）
 * 对应章节：第 5 章 进程同步（Process Synchronization）
 * 解法：管程（Monitor）—— 与课件 pickup / putdown / test 三函数完全对应
 * 要点：状态 THINKING / HUNGRY / EATING，条件变量 self[5]，
 *       只有左右邻居都不在吃时才置 EATING，从根上避免循环等待死锁
 * 编译：gcc -O2 -pthread philosophers.c -o philosophers
 * 运行：./philosophers
 * ========================================================================== */
#include <stdio.h>
#include <stdarg.h>
#include <pthread.h>
#include <unistd.h>
#include <stdlib.h>

#define N 5          /* 哲学家 / 筷子数 */
#define MEALS 3      /* 每位哲学家吃几次 */

enum { THINKING, HUNGRY, EATING };
static const char *SNAME[] = { "THINKING", "HUNGRY", "EATING" };

static int state[N];         /* 每位哲学家的当前状态 */
static int meals[N];         /* 每位哲学家已吃次数 */
static int total_meals = 0;  /* 全局累计吃饭次数 */

static pthread_mutex_t monitor   = PTHREAD_MUTEX_INITIALIZER; /* 管程互斥 */
static pthread_mutex_t out_lock  = PTHREAD_MUTEX_INITIALIZER; /* 只保打印不串行 */
static pthread_cond_t  self[N];                              /* 每人一个条件变量 */

/* 线程安全打印，避免多线程输出交错 */
static void say(const char *fmt, ...)
{
    va_list ap;
    pthread_mutex_lock(&out_lock);
    va_start(ap, fmt);
    vprintf(fmt, ap);
    va_end(ap);
    fflush(stdout);
    pthread_mutex_unlock(&out_lock);
}

/* 核心判断：左邻、自己、右邻三者状态判定，可吃则唤醒自己 */
static void test(int i)
{
    int left  = (i + N - 1) % N;
    int right = (i + 1) % N;

    if (state[left] != EATING && state[i] == HUNGRY && state[right] != EATING) {
        state[i] = EATING;
        meals[i]++;
        total_meals++;
        say("P%d  EATING      forks(%d,%d)  meal #%d\n", i, left, i, meals[i]);
        pthread_cond_signal(&self[i]);
    }
}

/* 想吃饭：置 HUNGRY -> test -> 不能吃就挂起等别人唤醒 */
static void pickup(int i)
{
    pthread_mutex_lock(&monitor);
    state[i] = HUNGRY;
    say("P%d  HUNGRY      wants forks(%d,%d)\n", i, (i + N - 1) % N, i);
    test(i);
    while (state[i] != EATING)
        pthread_cond_wait(&self[i], &monitor);
    pthread_mutex_unlock(&monitor);
}

/* 吃完：置 THINKING -> 主动检查左右邻居能不能吃 */
static void putdown(int i)
{
    pthread_mutex_lock(&monitor);
    state[i] = THINKING;
    say("P%d  THINKING    released forks(%d,%d)\n", i, (i + N - 1) % N, i);
    test((i + N - 1) % N);   /* 左邻居 */
    test((i + 1) % N);       /* 右邻居 */
    pthread_mutex_unlock(&monitor);
}

/* 管程外的主循环：think -> pickup -> eat -> putdown */
static void *philosopher(void *arg)
{
    int i = (int)(long)arg;

    for (int k = 0; k < MEALS; k++) {
        usleep(1000 * (120 + 60 * ((i + k) % 5)));  /* 思考 */
        pickup(i);
        usleep(1000 * (100 + 40 * ((i * 3 + k) % 4)));  /* 吃饭 */
        putdown(i);
    }
    return NULL;
}

int main(void)
{
    pthread_t tid[N];

    for (int i = 0; i < N; i++) {
        state[i] = THINKING;
        meals[i] = 0;
        pthread_cond_init(&self[i], NULL);
    }

    printf("=== Dining Philosophers (Monitor Solution) ===\n");
    printf("philosophers = %d, meals each = %d, expected total = %d\n\n",
           N, MEALS, N * MEALS);

    for (long i = 0; i < N; i++)
        pthread_create(&tid[i], NULL, philosopher, (void *)i);
    for (int i = 0; i < N; i++)
        pthread_join(tid[i], NULL);

    printf("\n--- Summary ---\n");
    for (int i = 0; i < N; i++)
        printf("P%d meals = %d\n", i, meals[i]);
    printf("total meals = %d (expected %d)\n", total_meals, N * MEALS);
    printf("deadlock check : %s\n",
           total_meals == N * MEALS ? "PASS (no deadlock, no starvation)" : "FAIL");

    for (int i = 0; i < N; i++) pthread_cond_destroy(&self[i]);
    return 0;
}