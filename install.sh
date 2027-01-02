#!/bin/sh
# Installs or updates labor-scope and its plugin for the current user, on macOS and Linux:
#   curl -fsSL https://raw.githubusercontent.com/Chri5thian/labor-scope-firmware/main/install.sh | sh
# LABOR_SCOPE_VERSION=v2.0.0-beta.2 takes that version, and LABOR_SCOPE_DIR another folder than ~/.local/bin.
set -eu

fail() {
    echo "labor-scope: $*" >&2
    exit 1
}

# In a function, so that nothing happens if only a part of this file came in.
main() {
    case "$(uname -s) $(uname -m)" in
        "Linux x86_64") file=labor-scope-linux-x64.tar.gz ;;
        "Linux aarch64" | "Linux arm64") file=labor-scope-linux-arm64.tar.gz ;;
        "Darwin "*) file=labor-scope-macos.tar.gz ;;
        *) fail "there is no program for $(uname -s) on $(uname -m). You can build it yourself." ;;
    esac
    case "$(uname -s)" in
        Darwin) plugins=$HOME/Library/Audio/Plug-Ins/CLAP ;;
        *) plugins=$HOME/.clap ;;
    esac
    releases=https://github.com/Chri5thian/labor-scope-firmware/releases
    if [ -n "${LABOR_SCOPE_VERSION:-}" ]; then
        from=$releases/download/$LABOR_SCOPE_VERSION
    else
        from=$releases/latest/download
    fi
    # Only for the test of this file.
    from=${LABOR_SCOPE_FROM:-$from}
    to=${LABOR_SCOPE_DIR:-$HOME/.local/bin}

    [ ! -d "$to/labor-scope" ] || fail "$to/labor-scope is a folder. Choose another one with LABOR_SCOPE_DIR."
    # Not in /tmp, where some computers start no programs.
    made=
    [ -d "$to" ] || made=$to
    mkdir -p "$to"
    new=$(mktemp -d "$to/.labor-scope.XXXXXX")
    trap 'rm -rf "$new"; [ -z "$made" ] || rmdir "$made" 2> /dev/null || true' EXIT
    echo "Downloading $file"
    curl -fsSL "$from/$file" -o "$new/$file" || fail "could not download $from/$file"
    curl -fsSL "$from/SHA256SUMS" -o "$new/SHA256SUMS" || fail "could not download the checksums"
    sum=$(grep " [ *]\{0,1\}$file\$" "$new/SHA256SUMS" | cut -d ' ' -f 1)
    if command -v sha256sum > /dev/null; then
        found=$(sha256sum "$new/$file" | cut -d ' ' -f 1)
    else
        found=$(shasum -a 256 "$new/$file" | cut -d ' ' -f 1)
    fi
    [ -n "$sum" ] && [ "$sum" = "$found" ] || fail "the checksum is wrong. Nothing was installed."
    # o: for root, it stays the owner.
    tar -xzof "$new/$file" -C "$new"

    program=$new/labor-scope
    if ! "$program" --version > /dev/null 2>&1 && [ -f "$new/labor-scope-terminal" ]; then
        program=$new/labor-scope-terminal
        "$program" --version > /dev/null ||
            fail "the program does not start here. It needs glibc 2.35: Ubuntu 22.04, Debian 12 or newer."
        echo "This computer misses the libraries for the window: libxcb1, libxkbcommon0 and"
        echo "libxkbcommon-x11-0. Installing the version without the window."
    fi
    "$program" --version > /dev/null || fail "the program does not start on this computer."
    chmod 755 "$program"
    # In its place at once, so that one that is running goes on.
    mv -f "$program" "$to/labor-scope"
    made=
    # For music programs, in the folder where they look for plugins. An older version may not have it.
    plugin="Labor Scope In.clap"
    if [ -e "$new/$plugin" ]; then
        mkdir -p "$plugins"
        [ ! -e "$plugins/$plugin" ] || mv "$plugins/$plugin" "$new/old"
        mv "$new/$plugin" "$plugins/"
    fi

    echo "Installed $("$to/labor-scope" --version) in $to"
    [ ! -e "$plugins/$plugin" ] || echo "Installed the plugin for music programs in $plugins"
    case ":$PATH:" in
        *":$to:"*) echo "Connect the Scope and type: labor-scope" ;;
        *)
            echo "That folder is not in your PATH yet. Add this line to ~/.profile, or ~/.zprofile on a Mac:"
            echo "  export PATH=\"$to:\$PATH\""
            echo "Or start it as: $to/labor-scope"
            ;;
    esac
}

main
