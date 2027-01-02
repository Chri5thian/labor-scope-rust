# Install the program

This installs the computer program: the window, the terminal view, the command line and the MCP server, and
[the plugin for music programs](plugin.md). It changes nothing on the Scope. The Python library is not in it: see [Python](#python). For
your own program in Rust, see [the Rust packages](rust.md#install).

**For now there is only a beta: see [the beta](#the-beta).** What this page says about the newest release, and about the
packages for `apt-get`, `dnf`, `pacman`, Python and Rust, works from the final 2.0 on.

| System | With a file | In a terminal |
|---|---|---|
| Windows 10 and 11 | `labor-scope-setup.exe` | `install.ps1` |
| macOS, Apple silicon and Intel | `labor-scope-macos.dmg` | `install.sh` |
| Debian, Ubuntu and the like | `labor-scope-linux-x64.deb` or `-arm64.deb` | `apt-get` or `install.sh` |
| Fedora | | `dnf` or `install.sh` |
| Arch Linux, x64 | | `pacman` or `install.sh` |
| Another Linux | | `install.sh` |

The files are on the [releases](https://github.com/Chri5thian/labor-scope-firmware/releases) page. The
programs are not signed, as that costs money every year. So Windows and macOS warn you the first time.
`SHA256SUMS` has the checksums, to see that a file came in whole.

## The beta

`v2.0.0-beta.2` is complete, but few people have used it yet. Take a file for your system from
[its page](https://github.com/Chri5thian/labor-scope-firmware/releases/tag/v2.0.0-beta.2) and follow the steps for your system below. Or use one
command in a terminal. On Windows, in PowerShell:

```powershell
$env:LABOR_SCOPE_VERSION = 'v2.0.0-beta.2'; irm https://raw.githubusercontent.com/Chri5thian/labor-scope-firmware/main/install.ps1 | iex
```

On macOS and every Linux:

```sh
curl -fsSL https://raw.githubusercontent.com/Chri5thian/labor-scope-firmware/main/install.sh | LABOR_SCOPE_VERSION=v2.0.0-beta.2 sh
```

On Debian and Ubuntu the `.deb` is better: that also puts it in the menu, and lets you open the port of the Scope.

- It does not update by itself. Install the next version over it.
- Your own files stay when you install another version or remove it. Recordings and pictures are in the folder `Labor Scope`
  in your Documents.
- [Tell it](troubleshooting.md#report-a-problem) when something is wrong. That is what a beta is for.

## Windows

1. Download `labor-scope-setup.exe` and open it. If Windows says that it protected your PC, it does not know
   this program: choose "More info" and "Run anyway" only if you got the file from the page above. If there is no such choice,
   Smart App Control is on: that refuses every program that is not signed.
2. Follow the steps. It installs for you only and asks for no administrator. The plugin for music programs is one of the
   choices.
3. Connect the Scope, and open "Labor Scope" in the Start menu.

Or in PowerShell, which does the same without questions:

```powershell
irm https://raw.githubusercontent.com/Chri5thian/labor-scope-firmware/main/install.ps1 | iex
```

Either way, `labor-scope` works in a new terminal. To remove it: Settings, Apps, Labor Scope.

## macOS

This needs macOS 12 or newer.

1. Download `labor-scope-macos.dmg`, open it, and drag Labor Scope to Applications.
2. Open it. macOS refuses that the first time. Go to System Settings, Privacy & Security, and choose "Open
   Anyway" at the bottom.

For `labor-scope` in a terminal, or instead of the app:

```sh
curl -fsSL https://raw.githubusercontent.com/Chri5thian/labor-scope-firmware/main/install.sh | sh
```

The `.dmg` also has the plugin for music programs: [where to put it](plugin.md#where-it-is). `install.sh` does that by itself.

To remove it: move the app to the Trash, or `rm ~/.local/bin/labor-scope`. The plugin:
`rm -r ~/Library/Audio/Plug-Ins/CLAP/"Labor Scope In.clap"`.

## Linux

Add the packages of this project once, and your system installs Labor Scope and updates it together with everything
else. This works from the final 2.0 on. It puts Labor Scope in the menu, and lets you open the port of the Scope
without more settings. The packages are signed, and your system refuses them if the signature is wrong.

### Debian and Ubuntu

Debian 12, Ubuntu 22.04 or newer, x64 or arm64, such as a Raspberry Pi with a 64-bit system:

```sh
sudo apt-get update
sudo apt-get install curl
sudo curl -fsSL https://chri5thian.github.io/labor-scope-firmware/packages/labor-scope.asc -o /etc/apt/keyrings/labor-scope.asc
sudo curl -fsSL https://chri5thian.github.io/labor-scope-firmware/packages/labor-scope.sources -o /etc/apt/sources.list.d/labor-scope.sources
sudo apt-get update
sudo apt-get install labor-scope
```

To remove it, and the packages of this project from the list of your system:

```sh
sudo apt-get remove labor-scope
sudo rm /etc/apt/sources.list.d/labor-scope.sources /etc/apt/keyrings/labor-scope.asc
```

Or only once, without updates: download the `.deb` for your computer (`x64` for most) and type
`sudo apt install ./labor-scope-linux-x64.deb`.

### Fedora

The first time, `dnf` asks whether you trust the key "Labor Scope packages":

```sh
sudo curl -fsSL https://chri5thian.github.io/labor-scope-firmware/packages/labor-scope.repo -o /etc/yum.repos.d/labor-scope.repo
sudo dnf install labor-scope
```

To remove it:

```sh
sudo dnf remove labor-scope
sudo rm /etc/yum.repos.d/labor-scope.repo
```

### Arch Linux

Do this once. The fourth line also updates your system, as Arch wants that before you install something:

```sh
curl -fsSL https://chri5thian.github.io/labor-scope-firmware/packages/labor-scope.asc | sudo pacman-key --add -
sudo pacman-key --lsign-key "Labor Scope packages"
curl -fsSL https://chri5thian.github.io/labor-scope-firmware/packages/labor-scope.conf | sudo tee -a /etc/pacman.conf
sudo pacman -Syu
sudo pacman -S labor-scope
```

To remove it:

```sh
sudo pacman -R labor-scope
sudo sed -i '/^\[labor-scope\]$/,/^Server/d' /etc/pacman.conf
sudo pacman-key --delete "Labor Scope packages"
```

### Another Linux, or without `sudo`

For you only. This needs glibc 2.35, so a system from 2022 or newer, and not Alpine:

```sh
curl -fsSL https://raw.githubusercontent.com/Chri5thian/labor-scope-firmware/main/install.sh | sh
```

That one does not touch the system, so you may have to add yourself to the group that owns the port, mostly
`dialout` (`sudo usermod -aG dialout $USER`, then log in again). The window needs a desktop with the libraries
`libxcb1`, `libxkbcommon0` and `libxkbcommon-x11-0`. Without them it installs the version without the window, also
as `labor-scope`. To remove it: `rm ~/.local/bin/labor-scope ~/.clap/"Labor Scope In.clap"`.

## Python

The library `labor_scope` is a package of its own. It does not need the program, and the program does not need it.

1. **Install Python** 3.10 or newer, from [python.org](https://www.python.org/downloads/) or, on Linux, from your system.
   On Debian and Ubuntu also install `python3-venv`.
2. **Make a place for your own programs.** Make a new folder, for example `scope-programs`, and open a terminal in it (on
   Windows: PowerShell). This makes a Python of its own in that folder, so that nothing else on your computer changes:

   | Windows | macOS and Linux |
   |---|---|
   | `py -m venv .venv` | `python3 -m venv .venv` |

   **From here on, where it just says `python`, type `.venv\Scripts\python` on Windows and `.venv/bin/python` on macOS
   and Linux.**
3. **Install the library:** `python -m pip install labor-scope`. This works from the final 2.0 on. Before that, and on
   a Mac with Intel, take one of the two ways below. All of them also install numpy, which it needs.
   With [uv](https://docs.astral.sh/uv/) you do not need step 2: `uv add labor-scope` in your project. For
   the beta that line is longer, see below.
4. **See whether it works**, with the Scope connected:

   ```sh
   python -c "from labor_scope import find; print(find())"
   ```

   This shows the port of your Scope, such as `['COM7']`, or `[]` if there is none.

Then go on with [the Python library](python.md).

**A ready package.** Take the `.whl` file for your system from the release, or as [below](#the-newest-build)
from the artifacts that start with `python-`, and install it with its whole name, and its folder in front if it is in
another one:

| System | File |
|---|---|
| Windows | `labor_scope-2.0.0b2-cp310-abi3-win_amd64.whl` |
| macOS with Apple silicon | `labor_scope-2.0.0b2-cp310-abi3-macosx_11_0_arm64.whl` |
| Linux x64 | `labor_scope-2.0.0b2-cp310-abi3-manylinux_2_34_x86_64.whl` |
| Linux arm64 | `labor_scope-2.0.0b2-cp310-abi3-manylinux_2_34_aarch64.whl` |

```sh
python -m pip install labor_scope-2.0.0b2-cp310-abi3-win_amd64.whl
```

`cp310-abi3` means that it works with Python 3.10 and everything after it. Those for Linux need glibc 2.34,
such as Ubuntu 22.04 or Debian 12: for an older system, take the source.

**The beta with uv.** Type this in the folder of your project, with the file for your system from the table. This one is for
Windows:

```sh
uv add "labor-scope @ https://github.com/Chri5thian/labor-scope-firmware/releases/download/v2.0.0-beta.2/labor_scope-2.0.0b2-cp310-abi3-win_amd64.whl"
uv run python -c "from labor_scope import find; print(find())"
```

uv remembers that address. So for a newer version first type `uv remove labor-scope`, and then add it again.

**From the source**, for any system, also a Mac with Intel. It takes a few minutes. You need Git, [Rust](https://rustup.rs)
(if you have it already: `rustup update`) and the build tools of your system:

- Windows: the "Desktop development with C++" part of the Visual Studio Build Tools. The installer of Rust offers to
  install them.
- macOS: `xcode-select --install`
- Debian and Ubuntu: `sudo apt install build-essential`

Open a new terminal after that, and type:

```sh
python -m pip install "labor-scope @ git+https://github.com/Chri5thian/labor-scope-firmware#subdirectory=rust/labor-scope-python"
```

If you have the source on your computer already, give its folder instead:
`python -m pip install path/to/rust/labor-scope-python`.

To get a newer version: `python -m pip install --upgrade labor-scope`, or with one of the two ways above, install it again
with `--force-reinstall` behind `install`. To remove it: `python -m pip uninstall labor-scope`.

## About the one-line commands

They download the newest release from GitHub, check its checksum, and install it. Nothing is installed if the
checksum is wrong. Run them again to update. On Windows, close Labor Scope first, and AI assistants that use
it. You can read them first:
[install.sh](../install.sh) and [install.ps1](../install.ps1). For another version or folder:

```sh
curl -fsSL https://raw.githubusercontent.com/Chri5thian/labor-scope-firmware/main/install.sh \
    | LABOR_SCOPE_VERSION=v2.0.0-beta.2 LABOR_SCOPE_DIR=~/bin sh
```

On Windows you can only choose the version: type `$env:LABOR_SCOPE_VERSION = 'v2.0.0-beta.2'` first.

## Is it working?

```sh
labor-scope --version
labor-scope list        # the connected Scopes
labor-scope measure     # the channels in numbers
labor-scope             # the window
```

If the terminal does not know `labor-scope`, or the Scope is not found, see
[When something does not work](troubleshooting.md). Otherwise go on with [the window](window.md),
[the terminal view](terminal.md), [the command line](command-line.md) or [an AI assistant](assistants.md).

## The newest build

GitHub builds all these files with every change, also between two releases. This needs a GitHub account:

1. Open [Actions](https://github.com/Chri5thian/labor-scope-firmware/actions) and the newest run with a green
   mark.
2. At the bottom, under Artifacts, take `program-windows-x64`, `program-macos`, `program-linux-x64` or
   `program-linux-arm64`.
   For Python: `python-windows-latest`, `python-macos-latest`, `python-ubuntu-22.04` or
   `python-ubuntu-22.04-arm`.
3. Unpack it. The installer is in it, and the program itself in a `.zip` or `.tar.gz`, which also works
   without installing. On a Mac that one needs this first, in its folder:
   `xattr -d com.apple.quarantine labor-scope`. The one for Linux also has `labor-scope-terminal`, the version without
   the window, which does not need the libraries of a desktop.

## Build it yourself

You need [Rust](https://rustup.rs) and Git.

```sh
git clone https://github.com/Chri5thian/labor-scope-firmware
cd labor-scope-firmware
cargo install --locked --path rust/labor-scope
```

`cargo` puts `labor-scope` in its own folder, which is in your PATH. With `--no-default-features` it builds
without the window.

- Windows: Rust also asks for the C++ build tools of Visual Studio.
- macOS: the window needs Xcode with its Metal toolchain. The command line tools alone cannot compile its
  graphics.
- Linux: the window needs the development files of Wayland, xkbcommon (with its X11 part), XCB and
  fontconfig. On Ubuntu: `sudo apt install libwayland-dev libxkbcommon-dev libxkbcommon-x11-dev libxcb1-dev
  libx11-xcb-dev libfontconfig-dev libfreetype-dev`.
