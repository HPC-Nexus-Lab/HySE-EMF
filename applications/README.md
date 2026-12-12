# applications/

Put the **compiled executable** of the application you want to measure here, e.g.

```bash
cp /path/to/my_app applications/
chmod +x applications/my_app
```

`./emf` lists every executable in this folder. The application is run from this
folder, so input files it opens with relative paths can be placed here too.

Compile your application **before** measuring: the framework measures only the
run of the executable, never its compilation.

`make demo` compiles the example programs from `examples/` into this folder.
