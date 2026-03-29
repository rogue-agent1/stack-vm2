#!/usr/bin/env python3
"""stack_vm2: Stack-based virtual machine with rich instruction set."""
import struct, sys

class VM:
    OPS = {
        "PUSH": 0, "POP": 1, "ADD": 2, "SUB": 3, "MUL": 4, "DIV": 5,
        "MOD": 6, "DUP": 7, "SWAP": 8, "OVER": 9, "ROT": 10,
        "JMP": 11, "JZ": 12, "JNZ": 13, "CALL": 14, "RET": 15,
        "LOAD": 16, "STORE": 17, "PRINT": 18, "HALT": 19,
        "EQ": 20, "LT": 21, "GT": 22, "NEG": 23, "NOT": 24,
        "AND": 25, "OR": 26,
    }
    REV = {v: k for k, v in OPS.items()}

    def __init__(self, memory_size=1024):
        self.stack = []
        self.call_stack = []
        self.memory = [0] * memory_size
        self.output = []

    def run(self, program, max_steps=100000):
        ip = 0
        steps = 0
        while ip < len(program) and steps < max_steps:
            op = program[ip]; ip += 1; steps += 1
            if op == self.OPS["PUSH"]:
                self.stack.append(program[ip]); ip += 1
            elif op == self.OPS["POP"]: self.stack.pop()
            elif op == self.OPS["ADD"]: b, a = self.stack.pop(), self.stack.pop(); self.stack.append(a + b)
            elif op == self.OPS["SUB"]: b, a = self.stack.pop(), self.stack.pop(); self.stack.append(a - b)
            elif op == self.OPS["MUL"]: b, a = self.stack.pop(), self.stack.pop(); self.stack.append(a * b)
            elif op == self.OPS["DIV"]: b, a = self.stack.pop(), self.stack.pop(); self.stack.append(a // b)
            elif op == self.OPS["MOD"]: b, a = self.stack.pop(), self.stack.pop(); self.stack.append(a % b)
            elif op == self.OPS["DUP"]: self.stack.append(self.stack[-1])
            elif op == self.OPS["SWAP"]: self.stack[-1], self.stack[-2] = self.stack[-2], self.stack[-1]
            elif op == self.OPS["OVER"]: self.stack.append(self.stack[-2])
            elif op == self.OPS["ROT"]: a = self.stack.pop(-3); self.stack.append(a)
            elif op == self.OPS["JMP"]: ip = program[ip]
            elif op == self.OPS["JZ"]:
                addr = program[ip]; ip += 1
                if self.stack.pop() == 0: ip = addr
            elif op == self.OPS["JNZ"]:
                addr = program[ip]; ip += 1
                if self.stack.pop() != 0: ip = addr
            elif op == self.OPS["CALL"]:
                addr = program[ip]; ip += 1
                self.call_stack.append(ip)
                ip = addr
            elif op == self.OPS["RET"]: ip = self.call_stack.pop()
            elif op == self.OPS["LOAD"]: addr = self.stack.pop(); self.stack.append(self.memory[addr])
            elif op == self.OPS["STORE"]: addr = self.stack.pop(); val = self.stack.pop(); self.memory[addr] = val
            elif op == self.OPS["PRINT"]: self.output.append(self.stack.pop())
            elif op == self.OPS["HALT"]: break
            elif op == self.OPS["EQ"]: b, a = self.stack.pop(), self.stack.pop(); self.stack.append(int(a == b))
            elif op == self.OPS["LT"]: b, a = self.stack.pop(), self.stack.pop(); self.stack.append(int(a < b))
            elif op == self.OPS["GT"]: b, a = self.stack.pop(), self.stack.pop(); self.stack.append(int(a > b))
            elif op == self.OPS["NEG"]: self.stack.append(-self.stack.pop())
            elif op == self.OPS["NOT"]: self.stack.append(int(not self.stack.pop()))
            elif op == self.OPS["AND"]: b, a = self.stack.pop(), self.stack.pop(); self.stack.append(int(a and b))
            elif op == self.OPS["OR"]: b, a = self.stack.pop(), self.stack.pop(); self.stack.append(int(a or b))
        return self.output

    def assemble(self, text):
        program = []
        labels = {}
        lines = [l.strip() for l in text.strip().split("\n") if l.strip() and not l.strip().startswith(";")]
        # First pass: find labels
        pc = 0
        for line in lines:
            if line.endswith(":"):
                labels[line[:-1]] = pc
            else:
                parts = line.split()
                pc += 1
                if parts[0].upper() in ("PUSH", "JMP", "JZ", "JNZ", "CALL"):
                    pc += 1
        # Second pass
        for line in lines:
            if line.endswith(":"): continue
            parts = line.split()
            op = parts[0].upper()
            program.append(self.OPS[op])
            if len(parts) > 1:
                arg = parts[1]
                program.append(labels[arg] if arg in labels else int(arg))
        return program

def test():
    vm = VM()
    O = VM.OPS
    # 3 + 4
    prog = [O["PUSH"], 3, O["PUSH"], 4, O["ADD"], O["PRINT"], O["HALT"]]
    assert vm.run(prog) == [7]
    # Factorial via loop: 5! = 120
    vm2 = VM()
    prog2 = vm2.assemble("""
PUSH 1
PUSH 5
loop:
DUP
JZ done
SWAP
OVER
MUL
SWAP
PUSH 1
SUB
JMP loop
done:
POP
PRINT
HALT
""")
    assert vm2.run(prog2) == [120]
    # Memory
    vm3 = VM()
    prog3 = [O["PUSH"], 42, O["PUSH"], 0, O["STORE"], O["PUSH"], 0, O["LOAD"], O["PRINT"], O["HALT"]]
    assert vm3.run(prog3) == [42]
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test": test()
    else: print("Usage: stack_vm2.py test")
