# pybrain.py
import sys
import importlib.util
import os
from collections.abc import Callable

loaded_files: set[str] = set()

def load_bf_file(path: str) -> str:
    """Load a .bf file, handle nested imports, and return its contents."""
    global loaded_files

    _path: str = os.path.abspath(path)

    # Avoid re-importing the same file
    if _path in loaded_files:
        return ""

    loaded_files.add(_path)

    with open(path, "r") as f:
        text = f.read()

    lines: list[str] = text.splitlines()
    output: list[str] = []

    for line in lines:
        line: str = line.strip()

        if line.startswith("#import"):
            # Parse import syntax #import "filename"
            start = line.find('"') + 1
            end = line.rfind('"')
            file_path = line[start:end]

            # Resolve relative to current file directory
            dirpath = os.path.dirname(_path)
            file_path = os.path.join(dirpath, file_path)

            # Recursively load imported file
            imported_code = load_bf_file(file_path)
            output.append(imported_code)
        else:
            output.append(line)

    return "\n".join(output)


external_functions: dict[str, Callable[[list[int], list[int]], dict[str, int]]] = {}

def load_plugins(folder: str = "python") -> None:
    """Load all Python plugin files from the specified folder and register their functions.

    Args:
        folder (str, optional): The folder containing plugin files. Defaults to "python".
    """
    for file in os.listdir(folder):
        if file.endswith(".py"):
            path = os.path.join(folder, file)
            spec = importlib.util.spec_from_file_location(file[:-3], path)
            if spec is None:
                raise ImportError(f"Could not load plugin spec for '{path}'")
            module: object = importlib.util.module_from_spec(spec)
            assert spec.loader is not None
            spec.loader.exec_module(module)
            # Register all functions from the plugin module
            for name in dir(module):
                if callable(getattr(module, name)):
                    external_functions[name] = getattr(module, name)

def call_external(mem: list[int], func_name: str, args: list[int]) -> dict[str, int]:
    """Call an external function registered from a plugin.

    Args:
        mem (list[int]): The Brainfuck memory array.
        func_name (str): The name of the external function to call.
        args (list[int]): Arguments to pass to the external function.

    Returns:
        dict: The result of the external function call.
    """
    if func_name in external_functions:
        func: Callable[[list[int], list[int]], dict[str, int]] = external_functions[func_name]
        return func(mem, args)
    else:
        raise Exception(f"External function '{func_name}' not found")

def brainfuck_interpreter(code: str, input_func: Callable[[], str] = input, output_func: Callable[[str], None] = print) -> None:
    """Interpret and execute Brainfuck code with support for extended commands.

    Args:
        code (str): The Brainfuck code to execute.
        input_func (callable, optional): Function to read input. Defaults to input.
        output_func (callable, optional): Function to output characters. Defaults to print.
    """
    memory: list[int] = [0] * 30000
    ptr: int = 0
    pc: int = 0
    code_len: int = len(code)

    # Precompute matching brackets
    brackets: dict[int, int] = {}
    stack: list[int] = []
    for i, c in enumerate(code):
        if c == '[':
            stack.append(i)
        elif c == ']':
            start: int = stack.pop()
            brackets[start] = i
            brackets[i] = start

    # Find function definitions
    functions: dict[int, tuple[int, int]] = {}  # func_id -> (start, end)
    i: int = 0
    while i < code_len:
        if code[i] == ':':
            i += 1
            func_id = int(code[i])
            func_start = i + 1
            func_end = code.find(':', func_start)
            if func_end == -1:
                raise Exception(f"Function :{func_id} not closed with ':'")
            functions[func_id] = (func_start, func_end)
            i = func_end
        i += 1

    call_stack: list[int] = []

    while pc < code_len:
        cmd = code[pc]
        if cmd == '>':
            ptr += 1
        elif cmd == '<':
            ptr -= 1
        elif cmd == '+':
            memory[ptr] = (memory[ptr] + 1) % 256
        elif cmd == '-':
            memory[ptr] = (memory[ptr] - 1) % 256
        elif cmd == '.':
            output_func(chr(memory[ptr]))
        elif cmd == ',':
            memory[ptr] = ord(input_func()[0])
        elif cmd == '[' and memory[ptr] == 0:
            pc = brackets[pc]
        elif cmd == ']' and memory[ptr] != 0:
            pc = brackets[pc]
        elif cmd == '@':  # Call function
            pc += 1
            func_id = int(code[pc])
            if func_id not in functions:
                raise Exception(f"Function :{func_id} not defined")
            func_start, func_end = functions[func_id]
            call_stack.append(pc)  # Return address
            pc = func_start - 1
        elif cmd == ':' and pc in [start for start, _ in functions.values()]:
            # Skip function body if not called
            end = [end for start, end in functions.values() if start == pc+1][0]
            pc = end
        elif cmd == '&':
            pc += 1
            
            # === Parse function name ===
            start = pc
            while pc < code_len and (code[pc].isalnum() or code[pc] in "_"):
                pc += 1
            func_name = code[start:pc]
            
            # Skip whitespace
            while pc < code_len and code[pc].isspace():
                pc += 1

            # === Parse a list of integer arguments ===
            args: list[int] = []
            while pc < code_len:
                # If not a digit, stop parsing arguments
                if not code[pc].isdigit():
                    break
                
                # Parse multi-digit integer
                arg_start = pc
                while pc < code_len and code[pc].isdigit():
                    pc += 1
                args.append(int(code[arg_start:pc]))

                # Skip whitespace before next argument
                while pc < code_len and code[pc].isspace():
                    pc += 1

            # Call the external function
            call_external(memory, func_name, args)

            # Adjust because main loop will increment pc
            pc -= 1


        pc += 1

        # Return from function
        if pc >= code_len and call_stack:
            pc = call_stack.pop() + 1



if __name__ == "__main__":
    file: str = sys.argv[1]
    path: str = sys.argv[2] if len(sys.argv) > 2 else "python"

    if(file):
        with open(file) as bfpp_code:
            load_plugins(path)
            brainfuck_interpreter(load_bf_file(file))
        

    else:
        print(
            "Usage: pybrain [filename]", 
            sep="", 
            end="\n", 
            file=sys.stderr, 
            flush=True
        )