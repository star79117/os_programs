#!/usr/bin/env bash
# 一键编译并运行全部程序，输出保存到各自目录的 expected_output.txt
set -u
cd "$(dirname "$0")"

echo "==== 编译 C 程序 ===="
gcc -O2 -pthread 01_producer_consumer/producer_consumer.c -o 01_producer_consumer/producer_consumer || exit 1
gcc -O2 -pthread 02_dining_philosophers/philosophers.c   -o 02_dining_philosophers/philosophers   || exit 1
gcc -O2 05_page_replacement/paging.c                     -o 05_page_replacement/paging             || exit 1
gcc -O2 06_memory_allocation/memory_alloc.c              -o 06_memory_allocation/memory_alloc      || exit 1
echo "OK"

run() {
    local dir="$1"; shift
    echo
    echo "==== 运行 $dir ===="
    "$@" > "$dir/expected_output.txt" 2>&1
    tail -n 4 "$dir/expected_output.txt"
}

run 01_producer_consumer  ./01_producer_consumer/producer_consumer
run 02_dining_philosophers ./02_dining_philosophers/philosophers
run 03_cpu_scheduling     python3 03_cpu_scheduling/scheduling.py
run 04_bankers_algorithm  python3 04_bankers_algorithm/banker.py
run 05_page_replacement   ./05_page_replacement/paging
run 06_memory_allocation  ./06_memory_allocation/memory_alloc

echo
echo "全部程序运行完毕，日志见各目录 expected_output.txt"