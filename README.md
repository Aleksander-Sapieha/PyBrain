# Py Brain

A WIP Brainfuck extension with a C++26 interpreter. The interpreter retains the
Python implementation's `#import`, `:n...:` function definitions, `@n` calls,
and Python plugin functions used by `&name` calls.

## Build and run

The C++ interpreter embeds Python to load `.py` plugins, so a C++26 compiler and
the Python development headers/libraries are required:

```sh
g++ -std=c++26 $(python3-config --includes) src/pybrain.cpp -o pybrain \
  $(python3-config --embed --ldflags)
./pybrain program.bf [plugin-folder]
```

The plugin folder defaults to `python`. Each `.py` file in that folder is
loaded, and its callable module attributes are available to `&name` commands.