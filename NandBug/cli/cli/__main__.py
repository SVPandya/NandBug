import sys
import os
import subprocess
import click
import select

def main():
    longestLineLen = 0
    pc = 0
    breakpoints = set()

    # initialize segments and stack
    segments = {
        "local":    {},
        "argument": {},
        "static":   {},
        "this":     {},
        "that":     {},
        "temp":     {},
    }
    stack = []


    if len(sys.argv) < 2:
        print("Please run in this format: cli <jack folder>", file=sys.stderr)
        sys.exit(1)

    jackFolder = sys.argv[1]

    compPath = os.path.join(os.path.dirname(__file__), "compiler.py")
    subprocess.run(["python3", compPath, jackFolder]) #run the compiler on the jack file

    # for each vm file in the jack folder, read the instructions and store them in a list
    instructions = []
    for f in os.listdir(jackFolder):
        if f.endswith(".vm"):
            vmFile = os.path.join(jackFolder, f)
            with open(vmFile) as file:
                for line in file:
                    line = line.strip()
                    if (longestLineLen < len(line)): #get the longest line length to format the tables to the same width
                        longestLineLen = len(line)
                    instructions.append(line)

        # executes one instruction and updates the stack and segments. It also lets the user step backwards
        def oneInstructionStackOp(instr):
            allParts = instr.split()
            cmd = allParts[0]

            if cmd == "push" and allParts[1] == "constant": #push a constant val on the stack
                stack.append(int(allParts[2]))

            elif cmd == "push" and allParts[1] in segments: #push a val from the segment on the stack
                val = segments[allParts[1]].get(int(allParts[2]), 0)
                stack.append(val)

            elif cmd == "pop" and allParts[1] in segments: #pop a val from the stack and store it in the segment
                segments[allParts[1]][int(allParts[2])] = stack.pop()

            elif cmd == "add": #math
                stack.append(stack.pop() + stack.pop())

            elif cmd == "sub": #math
                firstRemoved = stack.pop()
                secondRemoved = stack.pop()
                stack.append(firstRemoved - secondRemoved)

        # prints a table of the memory segments and their values. it also prints the stack and formats the tables.
        def printMemorySegments():
            print("\n")
            printHeader = f"| {'Segment':<8} | {'Index':<8} | {'Value':<{longestLineLen-11}} |" #start memory table
            border = "-" * (15 + longestLineLen)
            print(border)
            print(printHeader)
            print(border)
            print(f"| {'stack':<8} | {'':<8} | {str(stack):<{longestLineLen - 11}} |") #start stack table
            for seg, vals in segments.items():
                if vals:
                    for idx, val in vals.items():
                        print(f"| {seg:<8} | {idx:<8} | {val:<{longestLineLen - 11}} |")
            print(border)

        # prints the stack in a vertical format with proper rectangular formatting
        def printStack(stackList):
            if not stackList:
                return
            maximum = max(stackList)
            longestLineLen = len(str(maximum))
            print("\nStack:")
            print("-" * (4 + longestLineLen))
            for i in range(len(stackList)-1, -1, -1):
                print(f"| {stackList[i]:<{longestLineLen}} |")
                print("-" * (4 + longestLineLen))

        # prints the current instruction and memory segments in the formatted table. this is called after every instruction is executed to show the state at that instruction.
        def createTable(pc):
            os.system('clear')
            printHeader = f"| {'Index':<8} | {'Instruction':<{longestLineLen}} |"
            print("-" * (15+longestLineLen))
            print(printHeader)
            print("-" * (15+longestLineLen))
            for i, val in enumerate(instructions):
                if i == pc-1:
                    print(f"| {i:<8} | {val:<{longestLineLen}} |")
            print("-" * (15+longestLineLen))
            printMemorySegments()
            printStack(stack)

        # setup phase: user can set breakpoints before execution starts
        print("Set breakpoints with 'p <line>' or press Enter to start stepping")
        while True:
            cmd = input("> ").strip()
            if cmd == "":
                break
            elif cmd.startswith("p ") and cmd.split()[1].isdigit(): #add a breakpoint at the inputted line number
                breakpoints.add(int(cmd.split()[1]))
            else:
                print("Write 'p <line number>' or press Enter to start")

        # main loop with user input
        while True:
            key = click.getchar()
            if key == "q": #q quits the program
                break
            elif key == " ":
                if pc < len(instructions):
                    oneInstructionStackOp(instructions[pc])
                    pc += 1
                createTable(pc)
            elif key == "r": #r runs until the next breakpoint
                while pc < len(instructions):
                    oneInstructionStackOp(instructions[pc])
                    pc += 1
                    if select.select([sys.stdin], [], [], 0)[0]:
                        if click.getchar() == "b": #step backwards
                            break
                    if pc - 1 in breakpoints: #stop at the next breakpoint
                        break
                createTable(pc)
            elif key == "b": #b steps backwards one line be resetting and reexecuting all the instructions up until the previous instruction
                #go back one instruction
                if pc > 0:
                    pc -= 1
                    stack = [] #this might be too inefficient especially at later instructiosn when you have to redo hundreds to go back one instruction
                    segments = {seg: {} for seg in segments} #reset the segments
                    for i in range(pc):
                        oneInstructionStackOp(instructions[i])
                    createTable(pc)

if __name__ == "__main__":
    main()