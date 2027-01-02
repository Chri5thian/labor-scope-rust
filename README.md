# Labor Scope in Rust

A rewrite of the firmware (v1.0) of the Labor Scope, the oscilloscope add-on for the
Erica Synths x Moritz Klein [EDU DIY Labor](https://www.ericasynths.lv/edu-diy-labor/), with programs for the
computer. For now it is a beta.

**[The website](https://chri5thian.github.io/labor-scope-firmware/)** has the same pages as here, with a search.

This is not made, checked or supported by Erica Synths or Moritz Klein. Their names belong to them. Use it at your
own risk.

![A Labor Scope on the EDU DIY Labor, with a sine wave on its screen](labor-scope.jpg)

This firmware on a [Labor Scope](https://www.ericasynths.lv/edu-diy-labor-scope-3236/), board v4.0.

You do not need to change anything on your Scope to start. The programs for the computer also work with
the original firmware.

## What is included

| Part | What it is for | Firmware on the Scope | How to use it |
|---|---|---|---|
| Window | See, measure and record the three channels with the mouse | Any. All screens: version 2 | [docs/window.md](docs/window.md) |
| Terminal view | The same live view in a terminal | Any. Screens, settings and recording: version 2 | [docs/terminal.md](docs/terminal.md) |
| Command line | One task at a time, also in scripts | Any for pictures. The rest: version 2 | [docs/command-line.md](docs/command-line.md) |
| Plugin | The channels as sound in a music program such as Bitwig | Version 2 | [docs/plugin.md](docs/plugin.md) |
| MCP server | Lets an AI assistant measure with the Scope and help with the Labor | Any for pictures. The rest: version 2 | [docs/assistants.md](docs/assistants.md) to connect it, [docs/mcp.md](docs/mcp.md) for what it can do |
| Python library | Your own measurements in Python | Any for pictures. The rest: version 2 | [docs/python.md](docs/python.md) |
| Rust packages | Your own measurements and signal processing in Rust | Any for pictures. The rest: version 2 | [docs/rust.md](docs/rust.md) |
| Firmware version 2 | Lets the computer show and control all screens, and get every sample | It replaces the original | [On the Scope](#on-the-scope) |
| Firmware version 1 | Stays close to the original | It replaces the original | [Two lines of firmware](#two-lines-of-firmware) |

The window, the terminal view, the command line and the MCP server are one program, `labor-scope`, for Windows, Linux and
macOS. The plugin comes with it. The Python library is a
package of its own: [install it here](docs/install.md#python). So are the [Rust packages](docs/rust.md#install).

Something does not work? See [docs/troubleshooting.md](docs/troubleshooting.md), also for
[how to report it](docs/troubleshooting.md#report-a-problem).

## Quick start

1. **Install the program.** [docs/install.md](docs/install.md) has the steps for Windows, macOS and Linux, with an
   installer or with one command in a terminal. For now there is [a beta](docs/install.md#the-beta).
2. **Connect the Scope** to the computer with a USB cable, and switch it on. This shows whether the
   computer finds it. The name of the port is different on each computer.

   ```
   > labor-scope list
   COM7
   ```

3. **Open the window:** open Labor Scope like any other program, or type `labor-scope` without anything behind it.
4. **With the original firmware:** open the scope screen on the Scope, and turn the knobs Range, Offset and
   Time in the window to what the Scope has. That firmware does not send its settings, so otherwise the
   volts and times are wrong.

If you unpacked the program instead of installing it, or dragged it to Applications on a Mac, a terminal does not know
`labor-scope`. Then [say where it is](docs/troubleshooting.md#the-terminal-does-not-know-labor-scope).

## On the computer

![The window with the scope screen: three channels, their values and the knobs](window.png)

![The terminal view with the spectrum of three channels](terminal.png)

The signals in both pictures are examples.

Channel 3 has no input of its own: it is the audio output of the Labor, so its height follows the volume
there. That output only passes changes, so a steady voltage such as a CV does not show there, also with the coupling on DC.
Connect it to IN1 or IN2.

The Scope takes 48048 samples a second of each channel, so it can show signals up to 24 kHz. A sample has 12 bits:
4096 steps of about 5 mV, from -10 to +10 V. [More about that](docs/window.md#how-fast-and-how-precise-the-scope-measures).

### Which firmware can do what

| | Original, and version 1 | Version 2 |
|---|---|---|
| Live picture, measurements, one picture as a file | yes | yes |
| Settings go to the computer | no, set them there yourself | yes, in both directions |
| Lissajous, Spectrum, Voltmeter, Tuner, State and Settings on the computer | no | yes |
| Recording | separate pictures with gaps, as `.csv` | every sample, 48048 a second, as `.wav` or `.csv` |
| The channels in one picture belong together | not always, see [torn pictures](docs/troubleshooting.md#torn-pictures) | yes |

With version 2:

- A setting that changes on the computer changes on the Scope at once, and the other way round. The window
  and the terminal view also open the same screen as the Scope.
- Calibrating and the factory reset are only on the Scope itself.
- The Scope saves what its Settings screen has, such as the Scope Width, 2 seconds after the last change on
  the computer. During a recording it waits until the end.

[An early version 2](docs/troubleshooting.md#an-early-version-2), which calls itself v5.0, can do less.

### What has been tested

With the original firmware on a real Scope, with a 1.5 kHz sine on channel 1, at Range 5 V, Time 1 ms and
Scope Width x1: the volts and the frequency are the same as on the Scope. It reads 60 to 120 pictures per
second there. At Time 500 ms a recording of a 3.3 Hz sine was one unbroken wave for 40 seconds. The ranges
from 5 V to 1 V, an offset, channel 2, Time 1 to 20 ms and Width x1 to x4 were also right.

With version 2, on the same Scope: all screens, the settings in both directions, loading a state, and
recordings of every sample. The repairs of the calibration, the factory reset, the tuner below 1 Hz and the long averages,
[see below](#known-differences-from-the-original), have only been tested on the computer itself so far.

All of this was on Windows 11. On macOS and Linux the programs have not been tried with a real Scope yet.

### Downloads

[docs/install.md](docs/install.md) tells which file you need, how to install it and how to remove it.

- GitHub builds the programs with every push. Open the newest green run under
  [Actions](https://github.com/Chri5thian/labor-scope-firmware/actions), and take the file for your system under
  Artifacts (this needs a GitHub account).
- A version with a tag is under [Releases](https://github.com/Chri5thian/labor-scope-firmware/releases).
- The programs are not signed. Windows warns that it does not know them, and macOS refuses them the first time:
  see [Windows](docs/install.md#windows) and [macOS](docs/install.md#macos).

### Build it yourself

With [Rust](https://rustup.rs), to try it without installing:

    git clone https://github.com/Chri5thian/labor-scope-firmware
    cd labor-scope-firmware/rust/labor-scope
    cargo run --release

What you type behind `--` goes to the program, such as `cargo run --release -- measure`. The finished program is
in `target/release`. [docs/install.md](docs/install.md#build-it-yourself) has what your system needs for this, and how to
install it.

## Two lines of firmware

**This unofficial version is developed and tested on hardware version 4 (board v4.0, EDUSCP4).** It works
there from RAM and from the flash. It has not been tried on older boards.

The Scope shows its version under Settings; the original is 1.0.

- **Version 2** (this branch) goes further than the original: the computer shows and controls all its
  screens, in sync with the Scope, and it sends every sample.
- **Version 1** stays close to the original. 1.01 (tag `v1.01`) works on a real Scope. 1.02 (branch
  `version-1`) also repairs the Scope Width, see [below](#known-differences-from-the-original). The tag
  `exact-copy` does the same as the original, bugs included, but for the differences listed there.

The firmware is not a download, as it holds fonts and pictures of Erica Synths. You
[build it yourself](#on-the-scope), with [files from your own Scope](#files-that-are-not-in-this-repository).

## The folders in `rust`

- `scope-core`: all behaviour, without hardware. Every screen and menu, the measurements, the
  settings, the files, and the program around them.
- `scope-meters`: what the Lissajous, Spectrum, Voltmeter and Tuner screens calculate, for the Scope and the
  computer.
- `scope-firmware`: the drivers for the chip. It builds in two variants, see below.
- `littlefs-rust-core`: the file system, with five faults of the published version repaired.
- `scope-protocol`: the messages between the Scope and the computer.
- `labor-scope`: the program for the computer.
- `labor-scope-plugin`: the plugin for music programs.
- `labor-scope-python`: the same for Python.

## On the Scope

This needs [Rust](https://rustup.rs) with `rustup target add thumbv8m.main-none-eabihf`, Python, and the
[files from your own Scope](#files-that-are-not-in-this-repository).

    cd rust/scope-firmware
    cargo ram                       # two programs that run from RAM only
    python -I uf2.py target/ram/thumbv8m.main-none-eabihf/release/first-test
    python -I uf2.py target/ram/thumbv8m.main-none-eabihf/release/scope-firmware

`uf2.py` only makes a file. The chip takes it as a USB drive, in BOOTSEL mode. The programs for RAM
have no code to change the flash: the original firmware and the files stay, and come back when the
Scope is switched off and on. Nothing is saved then.

1. `first-test` shows a picture and blinks the LEDs. After 5 seconds it also tells whether it can
   read the calibration.
2. `scope-firmware` is the whole program.

`cargo build --release` makes the variant for the flash. **It replaces the original firmware, and it
erases all files, with the calibration from the factory, if it cannot read them.** Make a backup of
the 2 MB first. There are no steps for that here yet. So only do this if you know how to save the flash of an RP2350
and how to put it back, for example with [picotool](https://github.com/raspberrypi/picotool). That calibration
is different for every Scope, and nobody else has yours.

## Files that are not in this repository

Fonts, pictures and test recordings come from Erica Synths' firmware, so they are not included.
Without them the firmware does not build; the programs for the computer do. You need your own backup
of a Scope with firmware v1.0:

    python -I rust/extract_assets.py dump/labor_scope_backup.bin rust/scope-core/assets

The recordings in `rust/scope-core/tests/vectors` were made by running the original firmware in an emulator: single
functions, and the whole program from power-on. The scripts for that are no longer included.

## Test

    cd rust/scope-core
    cargo test --release
    cd ../usb-test
    cargo test

The other folders in `rust` have their own tests, also with `cargo test`. GitHub tests and builds the
programs for the computer on Windows, Linux and macOS with every push (`.github/workflows/ci.yml`). It
cannot do that for the firmware, as the files above are missing there.

The tests of `scope-core` replay the recordings. Every result and every pixel must be the same as the
original's, and every byte that it writes to the flash.

## Known differences from the original

New in version 2:

- It answers extra requests over USB, for the settings, the screens, the states and every sample. What the
  computer changes of the Settings screen is saved after 2 seconds. During a recording the
  display may be drawn a little less often. The requests of the original still work as before.
- A larger Scope Width is right at once. The original shows a later part of the signal at the left
  until the next start. (Also in 1.02.)
- The Scope screen goes on while another screen is open, also for a single shot. The original waits, and
  then draws on next to the older part, so that the picture has parts of different moments. With AC coupling
  the Scope screen also no longer jumps after the voltmeter.
- Lissajous, while it runs: only the newest points. The original also draws 8 places of its memory that can have
  points of 250 ms ago, which shows as a second spot or a stray line with a slow signal.
- Voltages that are left at 0 in the calibration are not accepted. The original saves them, and that input then
  reads 0 V on every screen.
- A factory reset leaves the factory's calibration where it is. The original erases it and writes it again, so
  it is lost if the power goes off in between.
- A smaller Scope Width, or a state that was saved with a larger one, always shows the signal. In the original the
  picture can stand still.
- Spectrum, stopped: another Block waits until it runs again. The original then shows wrong frequencies.
- Tuner: right below 1 Hz too. The original misses whole seconds, and can stop working on a channel
  after a wave of exactly one second.
- Vavg and Vrms are also right over more than a few seconds. The original adds them up with too few digits:
  5.00 V becomes 5.07 V, or 4.33 V after 5 minutes without a trigger.
- It finds a request behind stray bytes of another program. The original then ignores every request until
  the cable is plugged in again.

In all versions:

- Brightness 0 also works after a restart. The original saves it, but leaves the display bright until
  the setting changes. Fixed after the tag `exact-copy`.
- Scope screen, zoomed out or scrolled as far as possible: the original can read past its
  measurements and then draws random spikes from other variables. This version does not.
- Scope screen, stopped at a fine Time setting above 10 and then set to a preset: the original reads
  past its table of times. This version uses the slowest preset.
- Settings or state file with values that no menu can set: the original uses them to read past its
  tables. This version takes the last value of the table.
- The original hangs when the brightness changes while a picture is still on its way to the display,
  and when a sample comes in at the very moment that it stops sampling to use a file. This version
  waits.
- Samples wait in a queue for the main loop. The original handles each one in its interrupt.
- It tries three times to read the files before it erases them all. The original tries once.
- A factory reset also stops the sampling, and the settings file is opened twice to save it.
- USB: a request that came in pieces cannot block the port, a configuration
  above 1 is refused, and a reply can wait behind the one before it.
- The serial port takes more than 255 bytes in one pass of the main loop.
- The code for a second flash chip is left out. The Scope has none.

## License

MIT, see [LICENSE](LICENSE). `rust/littlefs-rust-core` has its own license, BSD-3-Clause, and parts of
`rust/scope-meters` follow code of Arm and Raspberry Pi, see its [NOTICE](rust/scope-meters/NOTICE). None of them
covers the fonts, pictures and firmware of Erica Synths, which are not in this repository.
