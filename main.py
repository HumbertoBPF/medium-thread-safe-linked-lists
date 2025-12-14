import threading
from datetime import datetime

import matplotlib.pyplot as plt

from linked_lists import LinkedList, StandardLinkedList, StandardThreadSafeLinkedList, HandOverHandLinkedList, \
    HybridHandOverhandLinkedList

# Maximum number of threads to be used when comparing the performance of the linked lists
N_THREADS = 32
# Number of items to insert in the linked list before the lookup comparison
NUM_ITEMS = 10**6


def test_standard_linked_list():
    linked_list = StandardLinkedList()

    linked_list.insert(key=1)
    linked_list.insert(key=2)
    linked_list.insert(key=3)

    print("Node 1 exists?", linked_list.lookup(key=1))
    print("Node 2 exists?", linked_list.lookup(key=2))
    print("Node 3 exists?", linked_list.lookup(key=3))
    print("Node 4 exists?", linked_list.lookup(key=4))

    print("Traverse the linked list:")
    linked_list.traversal()


def test_concurrent_inserts_linked_list(linked_list: LinkedList):
    # Should insert nodes from 0 to 9 to the linked list
    thread_1 = threading.Thread(target=insert_n_times, args=(linked_list, 10, 0))
    # Should insert nodes from 10 to 19 to the linked list
    thread_2 = threading.Thread(target=insert_n_times, args=(linked_list, 10, 10))

    thread_1.start()
    thread_2.start()

    thread_1.join()
    thread_2.join()

    print("Traverse the linked list:")
    linked_list.traversal()


def test_concurrent_inserts_at_linked_list(linked_list: LinkedList):
    # Should insert nodes from 10 to 19 into the linked list at the fifth position
    thread_1 = threading.Thread(target=insert_at_n_times, args=(linked_list, 10, 10, 5))
    # Should insert nodes from 20 to 29 into the linked list at the fifth position
    thread_2 = threading.Thread(target=insert_at_n_times, args=(linked_list, 10, 20, 5))

    thread_1.start()
    thread_2.start()

    thread_1.join()
    thread_2.join()

    print("Traverse the linked list:")
    linked_list.traversal()


def insert_at_n_times(linked_list: LinkedList, n: int, start_index: int, insertion_position: int):
    """
    Function that inserts into the linked list n times.
    :param linked_list: concerned linked list.
    :param n: number of insertions.
    :param start_index: starting index.
    :param insertion_position: insertion position.
    """
    for i in range(n):
        linked_list.insert_at(key=start_index + i, idx=insertion_position)


def lookup_n_times(linked_list: LinkedList, n: int):
    """
    Function that looks up in the linked list n times.
    :param linked_list: concerned linked list.
    :param n: number of lookups.
    """
    for i in range(n):
        linked_list.lookup(key=-1)


def insert_n_times(linked_list: LinkedList, n: int, start_index: int):
    """
    Function that inserts into the linked list n times.
    :param linked_list: concerned linked list.
    :param n: number of insertions.
    :param start_index: starting index.
    """
    for i in range(n):
        linked_list.insert(key=start_index + i)


def measure_time_to_run(func):
    """
    Measures the execution time of the provided function.
    :param func: function to measure the execution time.
    :return: the time the function takes to complete.
    """
    initial_time = datetime.now()

    func()

    final_time = datetime.now()
    delta_t_in_seconds = (final_time - initial_time).total_seconds()
    print("Total time:", delta_t_in_seconds)

    return delta_t_in_seconds


# Removes the time measurements from this function since they will be performed by the MeasurementMixin
def start_threads(threads: list[threading.Thread]):
    """
    Triggers all the threads provided in the input list.
    :param threads: an array of threading.Thread objects.
    """
    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()


def initialize_linked_list(linked_list: LinkedList, n: int) -> LinkedList:
    """
    Initialize linked list by inserting values from 0 to n - 1 into it.
    :param linked_list: linked list to be initialized.
    :param n: number of items to be inserted.
    :return: the initialized linked list.
    """
    for i in range(n):
        linked_list.insert(key=i)
    return linked_list


def lookup_in_threads(linked_list: LinkedList, n_threads: int) -> float:
    """
    This function lookups into the provided linked list in n threads (100k times each).
    :param linked_list: linked list to be used
    :param n_threads: number of threads to be spawned
    :return: the time it takes to complete the insert operation in all involved threads.
    """
    threads = []

    for i in range(n_threads):
        threads.append(threading.Thread(target=lookup_n_times, args=(linked_list, 1)))

    # Call measure_time_to_run to measure how long all threads take to execute
    return measure_time_to_run(lambda: start_threads(threads))


def compare_linked_lists():
    """
    This function compares several linked list implementations wrt to concurrent lookup operations.
    A plot with the outcome of the comparison is output at the end.
    """
    n_threads_array = []
    t_standard_array = []
    t_standard_thread_safe_array = []
    t_hand_over_hand_array = []
    t_hybrid_hand_over_hand_array = []

    standard_linked_list = initialize_linked_list(StandardLinkedList(), NUM_ITEMS)
    standard_thread_safe_linked_list = initialize_linked_list(StandardThreadSafeLinkedList(), NUM_ITEMS)
    hand_over_hand_linked_list = initialize_linked_list(HandOverHandLinkedList(), NUM_ITEMS)
    hybrid_hand_over_hand_linked_list = initialize_linked_list(HybridHandOverhandLinkedList(capacity=128), NUM_ITEMS)

    for n_threads in range(1, N_THREADS + 1):
        print("=============================================================================")
        n_threads_array.append(n_threads)

        t_standard = lookup_in_threads(standard_linked_list, n_threads)
        t_standard_thread_safe = lookup_in_threads(standard_thread_safe_linked_list, n_threads)
        t_hand_over_hand = lookup_in_threads(hand_over_hand_linked_list, n_threads)
        t_hybrid_hand_over_hand = lookup_in_threads(hybrid_hand_over_hand_linked_list, n_threads)

        t_standard_array.append(t_standard)
        t_standard_thread_safe_array.append(t_standard_thread_safe)
        t_hand_over_hand_array.append(t_hand_over_hand)
        t_hybrid_hand_over_hand_array.append(t_hybrid_hand_over_hand)

    fig, ax = plt.subplots()
    ax.plot(n_threads_array, t_standard_array, color="blue", label="Standard")
    ax.plot(n_threads_array, t_standard_thread_safe_array, color="red", label="Standard thread-safe")
    ax.plot(n_threads_array, t_hand_over_hand_array, color="green", label="Hand-over-hand")
    ax.plot(n_threads_array, t_hybrid_hand_over_hand_array, color="yellow", label="Hybrid hand-over-hand")
    ax.legend()
    ax.set_title("Comparison between multiple linked list implementation")
    ax.set_xlabel("Number of threads")
    ax.set_ylabel("Time (seconds)")
    plt.show()


def find_item(target: int, linked_list: LinkedList):
    return linked_list.lookup(key=target)


def hybrid_hand_over_hand_linked_list_performance_vs_capacity():
    capacity_array = []
    execution_time_array = []

    for n in range(9, 21):
        capacity = 2 ** n

        linked_list_for_lookup = initialize_linked_list(linked_list=HybridHandOverhandLinkedList(capacity=capacity), n=NUM_ITEMS)
        execution_time = lookup_in_threads(linked_list=linked_list_for_lookup, n_threads=32)

        capacity_array.append(capacity)
        execution_time_array.append(execution_time)

    fig, ax = plt.subplots()
    ax.plot(capacity_array, execution_time_array, color="red", label="Execution time varying capacity")
    ax.legend()
    ax.set_title("Execution time vs capacity for a hybrid hand-over-hand linked list")
    ax.set_xlabel("Capacity")
    ax.set_ylabel("Execution time (seconds)")
    plt.show()


if __name__ == "__main__":
    # compare_linked_lists()
    # test_concurrent_inserts_linked_list(linked_list=HandOverHandLinkedList())
    # test_standard_linked_list()
    hybrid_hand_over_hand_linked_list_performance_vs_capacity()
