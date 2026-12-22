import re
import random
from time import perf_counter
from statistics import median

class Node:
    def __init__(self):
        self.children = {}
        self.weight = 0

class Trie:
    def __init__(self, words):
        self.root = Node()
        for word, weight in words.items():
            node = self.root
            for ch in word:
                if ch not in node.children:
                    node.children[ch] = Node()
                node = node.children[ch]
            node.weight = weight

    def search(self, query, k):
        result = []
        visited = 0
        initial = list(range(len(query) + 1))
        stack = [(self.root, '', initial)]
        while stack:
            node, prefix, row = stack.pop()
            if node.weight and row[-1] <= k:
                result.append((row[-1], -node.weight, prefix))
            for ch, child in node.children.items():
                visited += 1
                nxt = step(row, ch, query)
                if min(nxt) <= k:
                    stack.append((child, prefix + ch, nxt))
        return sorted(result), visited

def step(row, ch, query):
    nxt = [row[0] + 1]
    for j, q in enumerate(query, 1):
        nxt.append(min(row[j] + 1, nxt[-1] + 1,
                       row[j-1] + (ch != q)))
    return nxt

def distance(a, b):
    row = list(range(len(b) + 1))
    for ch in a:
        row = step(row, ch, b)
    return row[-1]

def brute(words, query, k):
    result = []
    for word, weight in words.items():
        d = distance(word, query)
        if d <= k:
            result.append((d, -weight, word))
    return sorted(result)

WORDS = {w: 10 for w in (
    'поиск алгоритм программа программирование '
    'клавиатура клавиатуру купить компьютер монитор '
    'кот кит код коты данные дерево префикс телефон'
).split()}

WORDS['клавиатуру'] = 20

def correct(query, words, trie, k=2):
    if len(query) > 256 or not 0 <= k <= 3:
        raise ValueError('Недопустимый запрос или порог')
    def replace(match):
        original = match.group()
        token = original.lower()
        if token in words:
            return original
        candidates, _ = trie.search(token, k)
        if not candidates:
            return original
        word = candidates[0][2]
        if original.isupper():
            return word.upper()
        if original.istitle():
            return word.capitalize()
        return word
    return re.sub(r'[А-Яа-яЁёA-Za-z]+', replace, query)

def experiment():
    rng = random.Random(42)
    for size in (100, 500, 1000):
        words = WORDS.copy()
        while len(words) < size:
            word = ''.join(rng.choices('абвгдежзиклмнопрсту', k=8))
            words[word] = 1
        trie = Trie(words)
        q = 'алгаритм'
        expected = brute(words, q, 2)
        actual, visited = trie.search(q, 2)
        assert expected == actual
        a, b = [], []
        for _ in range(7):
            t = perf_counter(); brute(words, q, 2)
            a.append(perf_counter() - t)
            t = perf_counter(); trie.search(q, 2)
            b.append(perf_counter() - t)
        print(size, visited, median(a)*1000, median(b)*1000)

if __name__ == '__main__':
    trie = Trie(WORDS)
    assert distance('кот', 'кит') == 1
    assert distance('', 'кот') == 3
    assert distance('описк', 'поиск') == 2
    for q in ('алгаритм', 'поис', 'поииск', 'кот', '', 'яяяя'):
        for k in range(4):
            assert trie.search(q, k)[0] == brute(WORDS, q, k)
    assert correct('купить клавиатру!', WORDS, trie) == 'купить клавиатуру!'
    experiment()
    while True:
        q = input('Запрос (Enter — выход): ')
        if not q:
            break
        print(correct(q, WORDS, trie))
