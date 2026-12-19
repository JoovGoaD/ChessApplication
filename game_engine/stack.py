class Stack:
    def __init__(self):
        self.data = []

    def push(self, state):
        self.data.append(state)

    def pop(self):
        return self.data.pop()

    def top(self):
        return self.data[-1]

    def is_empty(self):
        return len(self.data) == 0

    def size(self):
        return len(self.data)