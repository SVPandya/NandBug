# NandBug
NandBug is a Python CLI debugger and visualizer for the Nand2Tetris virtual machine. This CLI includes a Jack-to-VM compiler so you can compile Jack source code and inspect the stack and memory segmentation for supported VM instructions.

## Quick Start
Use Python3 in a macOS or Linux terminal.
```bash
git clone https://github.com/SVPandya/NandBug.git
cd NandBug/NandBug/cli
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install click -e .
```
To run the debugger with a short VM program, run:
```bash
demo_dir="$(mktemp -d)"
cat > "$demo_dir/Demo.vm" <<'VM'
push constant 7
push constant 5
add
pop temp 0
VM

cli "$demo_dir"
```

### Input Actions

| Input | Action |
| --- | --- |
| `p 2` | Set a breakpoint at VM instruction index 2 (starting at 0) |
| Enter | Finish setting breakpoints and enter the debugger |
| Space | Step to the next VM instruction |
| `r` | Run until the next breakpoint or end of the instruction list |
| `b` | Step back 1 instruction |
| `q` | Quit |

## Compile Jack Source Code
From the same directory, pass a Jack file or a directory containing multiple Jack files to the compiler as follows:
```bash
python3 cli/compiler.py /path/to/file.jack
python3 cli/compiler.py /path/to/jack-project
```

### Current Debugger Coverage
Currently, the debugger executes `push`, `pop`, `add`, and `sub` commands. It displays the current instruction being executed, the status of the stack, and memory segments. Branching and function calls are not yet implemented.
