import threading
import time
from abc import ABC, abstractmethod
from typing import Optional


class LinkedListNode:
    def __init__(self, key: int):
        self.key: int = key
        self.next: Optional[LinkedListNode] = None


class LinkedList(ABC):
    def __init__(self):
        self.head: Optional[LinkedListNode] = None
        self.length: int = 0

    @abstractmethod
    def lookup(self, key: int) -> bool:
        """
        Searches for a node with the given key.
        :param key: key to be searched on the linked list
        :return: a boolean indicating whether the node is present in the list
        """
        pass

    @abstractmethod
    def insert(self, key: int):
        """
        Inserts a node with the provided key at the beginning (head) of the linked list.
        :param key: key to be inserted into the list.
        """
        pass

    @abstractmethod
    def traversal(self):
        """
        Traverses the linked list printing all its nodes.
        """
        pass

    def clear(self):
        self.head = None
        self.length = 0


class SimpleLinkedList(LinkedList):
    def lookup(self, key: int) -> bool:
        current_node = self.head

        while current_node is not None:
            # Print thread ID and the accessed key
            print(threading.get_ident(), current_node.key)

            if current_node.key == key:
                return True
            current_node = current_node.next

        return False

    def insert(self, key: int):
        new_node = LinkedListNode(key=key)
        old_head = self.head
        new_node.next = old_head
        # Delay to force race condition
        # time.sleep(0.1)
        self.head = new_node
        self.length += 1

    def traversal(self):
        current_node = self.head

        while current_node is not None:
            print(current_node.key, end=" -> ")
            current_node = current_node.next

        print("")


class StandardConcurrentLinkedList(SimpleLinkedList):
    def __init__(self):
        super().__init__()
        self.lock: threading.Lock = threading.Lock()

    def lookup(self, key: int) -> bool:
        self.lock.acquire()
        found = super().lookup(key=key)
        self.lock.release()
        return found

    def insert(self, key: int):
        self.lock.acquire()
        super().insert(key=key)
        self.lock.release()

    def traversal(self):
        self.lock.acquire()
        super().traversal()
        self.lock.release()


class ConcurrentLinkedListNode(LinkedListNode):
    def __init__(self, key: int):
        super().__init__(key=key)
        self.next: Optional[ConcurrentLinkedListNode] = None
        self.lock: threading.Lock = threading.Lock()


class HandOverHandLinkedList(SimpleLinkedList):
    def __init__(self) -> None:
        super().__init__()
        self.head: Optional[ConcurrentLinkedListNode] = None
        self.head_lock = threading.Lock()  # Lock for operations involving the head

    def lookup(self, key: int) -> bool:
        current_node = self.head
        prev_node = None

        while current_node is not None:
            # Acquire the lock of the current node
            current_node.lock.acquire()
            # Release the lock of the previous node
            if prev_node is not None:
                prev_node.lock.release()

            # Print thread ID and the accessed key
            print(threading.get_ident(), current_node.key)

            if current_node.key == key:
                # Release the lock of the current node before returning to avoid deadlocking
                current_node.lock.release()
                return True

            prev_node = current_node
            current_node = current_node.next

        # Release the lock of the previous node
        if prev_node is not None:
            prev_node.lock.release()
        return False

    def insert(self, key: int):
        new_node = ConcurrentLinkedListNode(key=key)
        # Lock the head
        self.head_lock.acquire()
        old_head = self.head
        # Add the new node to the linked list
        new_node.next = old_head
        self.head = new_node
        self.length += 1
        # Release the head
        self.head_lock.release()

    def traversal(self):
        super().traversal()
