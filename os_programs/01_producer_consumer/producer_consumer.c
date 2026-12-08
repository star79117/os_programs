/* ==========================================================================
 * 01 生产者-消费者问题（有界缓冲区 Bounded Buffer）
 * 对应章节：第 5 章 进程同步（Process Synchronization）
 * 考点：empty/full 资源信号量 + mutex 互斥信号量，wait 顺序必须先资源后互斥
 * 编译：gcc -O2 -pthread producer_consumer.c -o producer_consumer
 * 运行：./producer_consumer
 * ========================================================================== */
#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#include <semaphore.h>
#include <unistd.h>

#define BUFFER_SIZE 5          /* 缓冲区容量 N */
#define PRODUCERS   2          /* 生产者个数 */
#define CONSUMERS   2          /* 消费者个数 */
#define ITEMS_EACH  4          /* 每个生产者/消费者处理的产品数 */

static int buffer[BUFFER_SIZE];
static int in = 0;             /* 生产者写入位置 */
static int out = 0;            /* 消费者取出位置 */
static int count = 0;          /* 缓冲区中现有产品数 */
static int produced_total = 0;
static int consumed_total = 0;

static sem_t empty_sem;        /* 空槽个数，初值 BUFFER_SIZE */
static sem_t full_sem;         /* 满槽个数，初值 0 */
static pthread_mutex_t mutex;  /* 保护 buffer / in / out / count */

/* 打印当前缓冲区快照：'.' 表示空槽 */
static void print_state(const char *who, const char *action, int item)
{
    printf("%-14s %-4s item=%3d | slots=[", who, action, item);
    for (int i = 0; i < BUFFER_SIZE; i++) {
        if (buffer[i] >= 0) printf("%4d", buffer[i]);
        else                printf("   .");
    }
    printf(" ] count=%d\n", count);
}

static void *producer(void *arg)
{
    long id = (long)arg;
    char who[32];

    for (int k = 0; k < ITEMS_EACH; k++) {
        int item = (int)(id * 100 + k);      /* 产品编号：生产者1 -> 100..102 */

        sem_wait(&empty_sem);                /* ① 先等空槽（资源信号量） */
        pthread_mutex_lock(&mutex);          /* ② 再拿互斥锁 */
        buffer[in] = item;
        in = (in + 1) % BUFFER_SIZE;
        count++;
        produced_total++;
        snprintf(who, sizeof who, "[Producer %ld]", id);
        print_state(who, "PUT", item);       /* ③ 临界区内操作缓冲区 */
        pthread_mutex_unlock(&mutex);        /* ④ 释放互斥锁 */
        sem_post(&full_sem);                 /* ⑤ 通知有新数据 */

        usleep(20000 * id);            /* 生产者快：很快填满缓冲区，触发 empty 阻塞 */
    }
    return NULL;
}

static void *consumer(void *arg)
{
    long id = (long)arg;
    char who[32];

    for (int k = 0; k < ITEMS_EACH; k++) {
        sem_wait(&full_sem);                 /* ① 先等满槽 */
        pthread_mutex_lock(&mutex);          /* ② 再拿互斥锁 */
        int item = buffer[out];
        buffer[out] = -1;
        out = (out + 1) % BUFFER_SIZE;
        count--;
        consumed_total++;
        snprintf(who, sizeof who, "[Consumer %ld]", id);
        print_state(who, "GET", item);
        pthread_mutex_unlock(&mutex);
        sem_post(&empty_sem);                /* ⑤ 归还空槽 */

        usleep(90000 * (id + 1));      /* 消费者慢：让缓冲区先被填满 */
    }
    return NULL;
}

int main(void)
{
    pthread_t prod[PRODUCERS], cons[CONSUMERS];

    for (int i = 0; i < BUFFER_SIZE; i++) buffer[i] = -1;
    sem_init(&empty_sem, 0, BUFFER_SIZE);
    sem_init(&full_sem, 0, 0);
    pthread_mutex_init(&mutex, NULL);

    printf("=== Producer-Consumer Demo ===\n");
    printf("buffer size = %d, producers = %d, consumers = %d, items each = %d\n\n",
           BUFFER_SIZE, PRODUCERS, CONSUMERS, ITEMS_EACH);

    for (long i = 0; i < PRODUCERS; i++)
        pthread_create(&prod[i], NULL, producer, (void *)(i + 1));
    for (long i = 0; i < CONSUMERS; i++)
        pthread_create(&cons[i], NULL, consumer, (void *)(i + 1));

    for (int i = 0; i < PRODUCERS; i++) pthread_join(prod[i], NULL);
    for (int i = 0; i < CONSUMERS; i++) pthread_join(cons[i], NULL);

    printf("\n--- Summary ---\n");
    printf("produced total = %d\n", produced_total);
    printf("consumed total = %d\n", consumed_total);
    printf("final count in buffer = %d\n", count);
    printf("consistency check : %s\n",
           (produced_total == consumed_total && count == 0) ? "PASS" : "FAIL");

    sem_destroy(&empty_sem);
    sem_destroy(&full_sem);
    pthread_mutex_destroy(&mutex);
    return 0;
}