# Installation

Blemen runs as a command-line program or a Python package. It renders PNG files using Blender's Python module (`bpy`). You can run the examples from a terminal without opening the Blender desktop application.

## Choose a download

For a first installation, choose the **source archive** for Blemen 0.1.0. It includes the gallery and scripts to generate two sample structures locally. If you have a CIF file or want to draw a periodic table, the **wheel** gives you the command and the Python package in a single install.

| Starting point | Open a terminal in |
| --- | --- |
| `blemen-0.1.0.tar.gz` | The extracted folder containing `pyproject.toml` and `examples/` |
| A checkout of Blemen | The repository root containing `pyproject.toml` |
| `blemen-0.1.0-py3-none-any.whl` | The folder containing the wheel, with the file still packaged |

The examples use Python 3.11. Blemen requires Python 3.11 or later and a [Blender wheel](https://pypi.org/project/bpy/#files) that matches your Python version, operating system and processor. The desktop application alone does not install `bpy` in this Python environment.

## Create an environment

Choose the commands for your shell. Run them once from the folder you chose above. Keep the same terminal open for the installation and the first render.

### macOS and Linux

To extract the source in a terminal, run these commands from the download folder. Skip them if you have already extracted it, have a checkout or are installing the wheel.

```sh
tar -xzf blemen-0.1.0.tar.gz
cd blemen-0.1.0
```

Create and activate the environment.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
```

### Windows PowerShell

With the Python launcher installed, run

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can call the programs directly. Replace `python` with `.\.venv\Scripts\python.exe` and `blemen` with `.\.venv\Scripts\blemen.exe` in the commands below. For examples split over several lines in a POSIX shell, join the lines with spaces and omit the trailing backslashes.

## Install Blemen

Choose **one** of the following commands. Both install the dependencies, including ASE and `bpy`. The first installation needs network access unless the packages are already cached.

**Source archive or checkout** — run from the folder containing `pyproject.toml`.

```sh
python -m pip install .
```

**Wheel** — run from the folder containing the downloaded file.

```sh
python -m pip install ./blemen-0.1.0-py3-none-any.whl
```

## Check the installation

```sh
blemen --help
python -m pip check
blemen cage --canvas-width 480 -o cage.png
```

The help text lists `render`, `periodic-table` and `cage`. Open `cage.png` in the current folder. You should see four blue vertices around a grey centre marker. This check uses Cycles and requires no CIF file.

Continue with [your own CIF](quickstart.md#use-your-own-cif), [the sample crystals](quickstart.md#generate-sample-structures) or [a periodic table](periodic-table.md#highlight-elements).

## Return to Blemen later

In a new terminal, go back to the folder containing `.venv` and repeat only the activation command for your shell. You can then change to the folder containing your CIF files. Run `deactivate` to leave the environment.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| `python3.11` is missing | If `python --version` reports Python 3.11, use `python -m venv .venv` instead. |
| pip cannot find a matching `bpy` distribution | Check the [wheel list](https://pypi.org/project/bpy/#files) for your platform. Create the environment with a supported Python interpreter. |
| `blemen` is missing after installation | Reactivate the environment. Run `python -m pip show blemen` and `python -m blemen.cli --help` to check which installation the interpreter can see. |
| `examples/make_inputs.py` is missing | Use the source folder. The wheel alone includes no example scripts. |
| The generator raises `FileExistsError` | Reuse the existing CIF files or give the generator a new directory name. |
| EEVEE cannot initialise the graphics context | Use `--engine cycles` with `render` or `periodic-table` for CPU rendering. |
| Blender reports an open project or interactive session | Run the command from a terminal or start a separate Python process. Each render begins with an empty scene. |

### Blender on Apple silicon

The gallery was rendered with Python 3.11, bpy 5.0.1 and NumPy 1.26.4. To check which versions you have, run

```sh
python -c "import bpy, numpy; print(bpy.app.version_string, numpy.__version__)"
```

On Apple silicon, some versions of pip may report `bpy 5.0.1 is not supported on this platform`. The [macOS arm64 wheel](https://pypi.org/project/bpy/5.0.1/#files) has a Python 3.11 filename and requires Python 3.11, but its internal wheel tag says `cp39`. If this warning appears, check the import and run the Cycles test above. Investigate any other dependency errors separately.

## Development

For an editable installation with the test and documentation tools, run these commands in the source folder.

```sh
python -m pip install -e ".[dev,docs]"
python -m pytest
python -m sphinx -W -b html docs docs/_build/html
```

Open `docs/_build/html/index.html` locally. The documentation uses the supplied PNG files, so building it does not start a render.
