# Guide

This guide covers the Linux login stack. It shows you exactly what this repo does, why the files go where they go, what's SDDM and how it picks a theme, how to preview it, uninstall it, and fix your system if your login screen breaks.

## The Linux login stack

Your machine can boot into a few different login environments.

The simplest setup is a TTY. This is the plain text login screen your kernel and system services throw up. It asks for your username and password in a basic terminal screen. It runs completely independent of a graphical desktop, Wayland, X11, or a display manager.

A graphical desktop setup needs more. You need something to show the actual login UI, authenticate you, list your desktop sessions, and kick off the one you choose. That program is called a display manager.

Here are the common display managers you'll run into:

| display manager | common use                                                      |
| --------------- | --------------------------------------------------------------- |
| `sddm`          | Qt/QML login manager for KDE Plasma, Wayland, and custom setups |
| `gdm3`          | GNOME's default login manager                                   |
| `lightdm`       | Lightweight login manager for older or minimal setups           |
| `ly`            | TTY style terminal display manager                              |
| `greetd`        | Minimal login daemon that works with custom greeters            |
| `xdm`           | Legacy display manager for X11                                  |

Environments like GNOME, KDE Plasma, LXQt, XFCE, Hyprland, Sway, and i3 are the sessions that launch after you log in. The display manager is just the program that gets you into them:

```text
boot
  -> systemd starts display-manager.service
  -> display manager starts
  -> greeter appears
  -> user authenticates
  -> selected desktop session starts
  -> login theme disappears
```

This theme only handles the greeter part of this chain.

## What's SDDM?

[SDDM](https://github.com/sddm/sddm) stands for Simple Desktop Display Manager.

It owns your graphical login screen. It spins up before your desktop session, displays the UI, talks to [PAM](https://en.wikipedia.org/wiki/Linux_PAM) to check your password, and boots up your chosen session.

Because SDDM is built on Qt, its themes are written in QML. SDDM grabs the theme folder, reads the metadata, loads the main QML file, that links to the other QML files, and renders it directly as your login screen.

## So what's QML?

QML is the declarative UI language for Qt.

A QML file maps out your UI layout. It builds the windows, rectangles, text, buttons, images, videos, animations, and behaviors.

When SDDM runs a theme, these are the core files it'll need:

| file               | role                                                      |
| ------------------ | --------------------------------------------------------- |
| `metadata.desktop` | Tells SDDM the theme name, main QML file, and config file |
| `presets/*.conf`   | Theme settings selected by `ConfigFile` in the metadata  |
| `Main.qml`         | Main login screen interface code                          |

This QML code executes inside the SDDM greeter environment. It needs system-readable files, system-wide fonts, and the proper Qt runtime modules installed on your machine.

## Where the theme installs and what it needs

The Python installer puts the theme in `/usr/local/share/osyx/thyx/`. SDDM opens it through the symlink at `/usr/share/sddm/themes/thyx`.

To run it, you need SDDM, the SDDM greeter binary, Qt/QML runtime modules, the font you chose to use, a link in the QML to the icons you use, and a link to the background image.

The biggest problem is using the right QT/QML runtime dependencies for your distro, that's why this project ships with automatic installers for the most used distros among Linux users.

## Check the active display manager

Run these commands to see what is currently running:

```bash
cat /etc/X11/default-display-manager 2>/dev/null || true
systemctl status display-manager --no-pager
```

If your system uses SDDM, you'll see this path:

```text
/usr/bin/sddm
```

You might also see a systemd status line pointing to `sddm.service`.

If you run GNOME with gdm3, you'll see `/usr/sbin/gdm3`.
If you use LightDM, you'll see `/usr/sbin/lightdm`.

If SDDM is inactive on your system, you can still install the theme. It displays on your real login screen once you activate SDDM.

## Switch to SDDM

**Note:** This guide uses Debian and Ubuntu commands, but the process applies across most distros.

Install SDDM:

```bash
sudo apt install sddm
```

Set SDDM as your active display manager:

```bash
sudo dpkg-reconfigure sddm
```

To switch back to GNOME's login manager later:

```bash
sudo dpkg-reconfigure gdm3
```

## How SDDM chooses a theme

SDDM pulls its configuration from `/etc/sddm.conf`.

Your active theme is set under this configuration block:

```ini
[Theme]
Current=thyx
```

Whatever name you put after `Current=` has to match an actual theme folder inside `/usr/share/sddm/themes`.

The installer sets `Current=thyx` in `/etc/sddm.conf`. It keeps a copy of the previous configuration in `/usr/local/share/osyx/thyx/sddm.conf.backup` when there's a previous configuration to restore.

Check your current theme setup:

```bash
grep -nE '^\[Theme\]|^[[:space:]]*Current[[:space:]]*=' /etc/sddm.conf 2>/dev/null || true
```

View all your installed SDDM themes:

```bash
ls -1 /usr/share/sddm/themes
```

## What the installer does

Run `uv run --isolated --locked --no-dev --python /usr/bin/python3 python -m thyx install` from the repo with Python 3.10 or newer and `uv`. Pass `--yes` to skip confirmation. The installer uses `sudo` unless you're already root.

It checks the metadata and selected preset, installs missing runtime packages, and checks for the greeter. It stages the theme before replacing the installed files. It enables `sddm.service` when `systemctl` is available and leaves the active session running.

Run `thyx pick` to browse installed presets or `thyx pick malachite` to switch directly. The installer gives your account write access to the presets and selection directory. `thyx preview` opens the selected preset in the greeter's test mode and detects Wayland or X11. Use `just p` to preview the checkout.

## Fonts

Fonts installed for your desktop user may be invisible to the greeter. Check what SDDM sees with

```bash
sudo -H -u sddm fc-list "Plus Jakarta Sans" file
```

Thyx reuses any readable copy of Plus Jakarta Sans outside its own directory. Otherwise it copies the bundled fonts into `/usr/local/share/osyx/thyx/fonts/` and registers that directory through a symlink at `/etc/fonts/conf.d/50-thyx.conf`. It refreshes the cache for that directory and checks that SDDM can see the font.

## Uninstall the theme

Run `thyx uninstall`. Pass `--yes` to skip confirmation.

If Thyx is still selected, the uninstaller restores the previous theme or removes the selection. It removes the entire `/usr/local/share/osyx/thyx/` directory, including any custom presets inside it. It removes the command, SDDM, and Fontconfig links owned by Thyx. Other OSYX files and system fonts stay in place.

## Recovery protocol

You can recover a broken login screen using a TTY.

### 1. Switch to a TTY

Hit these keys on your keyboard:

```text
Ctrl + Alt + F2
```

Use `F3` or `F4` if `F2` is occupied. Some laptops require the `Fn` key as well. Log in using your standard username and password.

### 2. List installed SDDM themes

See your available options:

```bash
ls -1 /usr/share/sddm/themes
```

Pick a working theme from the list. The default fallback is usually `breeze`.

### 3. Restore the previous SDDM config

If you have a backup of your original config, restore it:

```bash
sudo cp /usr/local/share/osyx/thyx/sddm.conf.backup /etc/sddm.conf
```

### 4. Or set SDDM to a fallback theme manually

Open the configuration file:

```bash
sudo nano /etc/sddm.conf
```

Set your active theme to your fallback choice:

```ini
[Theme]
Current=breeze
```

### 5. Restart the display manager

Apply the changes:

```bash
sudo systemctl restart display-manager
```

If that command hangs or fails, reboot the machine:

```bash
sudo reboot
```

## Disable SDDM

Stop and disable SDDM immediately:

```bash
sudo systemctl disable --now sddm
```

To hand things back to another display manager on Debian or Ubuntu:

```bash
sudo dpkg-reconfigure gdm3
sudo systemctl enable --now gdm3
```

## Log and debug commands

List your installed theme files:

```bash
find /usr/local/share/osyx/thyx -maxdepth 3 -type f | sort
```

Check the running status of SDDM:

```bash
systemctl status sddm --no-pager
```

View the boot logs specifically for SDDM:

```bash
journalctl -u sddm -b --no-pager
```
