Programs for the computer to see, measure and record the three channels of a Labor Scope: a window, a view for the
terminal, a command line, an MCP server for AI assistants, a CLAP plugin for music programs, and a Python library.

| System | Download |
|---|---|
| Windows 10 and 11 | `labor-scope-setup.exe` |
| macOS | `labor-scope-macos.dmg` |
| Debian, Ubuntu, Raspberry Pi | the `.deb` for your computer |
| Another Linux, or one command for any system | [how to install](https://github.com/Chri5thian/labor-scope-firmware/blob/main/docs/install.md) |
| Python | the `.whl` for your system: [how](https://github.com/Chri5thian/labor-scope-firmware/blob/main/docs/install.md#python) |

**New since beta.1**

- **Labor Scope In**, a CLAP plugin that puts the channels of the Scope on a track of your music program, for Windows, macOS
  and Linux: [how to use it](https://github.com/Chri5thian/labor-scope-firmware/blob/main/docs/plugin.md). It needs version 2
  of the firmware.
- Several programs can use the Scope at the same time, such as the window next to the plugin. They all have to be from this
  release: close an older Labor Scope first.
- The docs are [a website](https://chri5thian.github.io/labor-scope-firmware/) too.

**What works with your Scope.** With the firmware that is on it, you get the live picture, the measurements, and
recordings of separate pictures. Every sample, the other screens, and settings that stay the same on both sides need
[version 2 of the firmware](https://github.com/Chri5thian/labor-scope-firmware#which-firmware-can-do-what). That is not in
this release, as it holds fonts and pictures of Erica Synths. The programs themselves do not change the firmware.

**What to know first**

- The programs are not signed, so Windows and macOS warn you the first time. `SHA256SUMS` has the checksums.
- Tested with a Scope with board v4.0, on Windows. On macOS and Linux it has not been tried with a real Scope yet.
- The plugin is the newest part. It has run without gaps with a real Scope in a test program, and it loads in REAPER. Nobody
  has played with it live in a music program yet, so [tell how it goes](https://github.com/Chri5thian/labor-scope-firmware/issues/new).
- A beta does not update by itself, and is not in the lists of apt, dnf, pacman, PyPI and crates.io.

Something wrong? [Tell it here](https://github.com/Chri5thian/labor-scope-firmware/issues/new), with your system, what
`labor-scope --version` says, and the version that the Scope shows under Settings.

This is not made, checked or supported by Erica Synths or Moritz Klein. Their names belong to them. Use it at your own risk.
