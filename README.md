<div align="center">

# **_Thyx_**

<br/>
<p align="center">
  <a href="https://github.com/rccyx/thyx/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/rccyx/thyx/ci.yml?branch=main&style=for-the-badge&color=black&labelColor=111111&logo=githubactions&logoColor=white" alt="CI Status"/>
  </a>
  <a href="#installation">
    <img src="https://img.shields.io/badge/Platform-Linux-black?logo=linux&logoColor=white&style=for-the-badge&labelColor=111111" alt="Platform: Linux"/>
  </a>
    <a href="https://github.com/rccyx/thyx">
    <img src="https://img.shields.io/github/repo-size/rccyx/thyx?style=for-the-badge&color=black&labelColor=111111&logo=github&logoColor=white" alt="Size"/>
  </a>
  <a href="https://github.com/rccyx/thyx/blob/main/LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-black?logo=mit&logoColor=white&style=for-the-badge&labelColor=111111" alt="License: MIT"/>
  </a>
</p>

</div>

## Demo

<div align="center">
  <video title="demo" src="https://github.com/user-attachments/assets/85eaaf53-369d-4301-bc83-29367407abb7" width="100%" controls>
    Your browser does not support the video tag.
  </video>
</div>

## Presets

Ships with 16 presets, 14 static and 2 dynamic.

Each one is a complete [preset](/presets/) with its own palette and [background](/backgrounds/).

The design system allows infinite customization, so you can also [create your own](#creating-your-own).

|                                                             **Gilded**                                                              |                                                             **Blush**                                                              |
| :---------------------------------------------------------------------------------------------------------------------------------: | :--------------------------------------------------------------------------------------------------------------------------------: |
| <img src="https://github.com/user-attachments/assets/160c90cf-a557-4d6b-ae78-9cb2703e5a11" width="100%" height="240" alt="Gilded"/> | <img src="https://github.com/user-attachments/assets/7a1be327-1097-4b7e-b860-c4b0ab94e3be" width="100%" height="240" alt="Blush"/> |

|                                                             **Malachite**                                                              |                                                             **Sakura**                                                              |
| :------------------------------------------------------------------------------------------------------------------------------------: | :---------------------------------------------------------------------------------------------------------------------------------: |
| <img src="https://github.com/user-attachments/assets/d0863369-cff9-40da-b516-554b149fcb6a" width="100%" height="240" alt="Malachite"/> | <img src="https://github.com/user-attachments/assets/256fc98a-fcbe-410e-b1ae-7d400e25ad66" width="100%" height="240" alt="Sakura"/> |

### Dynamic Backgrounds

It supports video backgrounds.

<div align="center">
  <video title="demo" src="https://github.com/user-attachments/assets/2338a5a3-1ac6-4003-86b8-00bb3bc218f6" width="100%" controls>
    Your browser does not support the video tag.
  </video>
</div>

<details>
<summary><strong>Supported formats and guidelines</strong></summary>

<br/>

Video files can be used anywhere a background image is accepted and are rendered as full-screen, looped, ambient backgrounds.

#### Supported formats

- `mp4`
- `webm`
- `mkv`
- `mov`
- `m4v`
- `avi`

For maximum compatibility and reliability, **H.264-encoded MP4** is strongly recommended.

**For optimal results:**

- Keep videos short (~6–10 seconds)
- No audio
- Prefer 720p or 1080p
- Designed to loop infinitely.

</details>

## Guide

Want a fast mental model of what this is, will it work for you, what's SDDM, TTY recovery, etc? Read the [guide](./docs/guide.md).

## Installation

Using **NixOS?**

<details>
<summary>Use the theme as a flake.</summary>

<br/>

```nix
{
  inputs = {
    thyx.url = "github:rccyx/thyx";
  };

  outputs = { nixpkgs, thyx, ... }: {
    nixosConfigurations.host = nixpkgs.lib.nixosSystem {
      system = "x86_64-linux";

      modules = [
        thyx.nixosModules.default

        {
          services.displayManager.sddm.thyx.enable = true;
          services.displayManager.sddm.wayland.enable = true;
        }
      ];
    };
  };
}
```

Then rebuild.

```bash
sudo nixos-rebuild switch --flake .#host
```

That's it.

</details>

The Python installer supports these distros. You'll need Python 3.10+, `uv`, and root access or `sudo`.

- **Arch**

- **Fedora**

- **Ubuntu**
  - Jammy / 22.04
  - Noble / 24.04
  - Resolute / 26.04

- **Debian**
  - Bookworm
  - Trixie
  - Forky
  - Sid

- **Linux Mint**
- **Pop!\_OS**
- **Zorin**
- **openSUSE**
- **Gentoo**
- **Alpine**

Run from the repo.

```bash
uv run --isolated --locked --no-dev --python /usr/bin/python3 python -m thyx install
```

The installer asks for confirmation. Pass `--yes` to skip the prompt.
If you use Just, `just i` runs the installer.

It installs missing packages from the [Python dependency map](./thyx/install/dependencies.py), puts the theme in `/usr/local/share/osyx/thyx/`, and creates the SDDM theme link and `/usr/local/bin/thyx`. It gives the installing user access to edit presets and switch between them. Your session stays open.

If your distro isn’t listed, the theme needs the Qt 6 SDDM greeter, Fontconfig, and the Qt Quick, Multimedia, Graphical Effects, and SVG modules.

## Uninstallation

```bash
thyx uninstall
```

Pass `--yes` for non-interactive removal.

This restores the previous theme if Thyx is still selected. It removes the command link, the SDDM symlink, Thyx's Fontconfig link if present, and **everything in `/usr/local/share/osyx/thyx/`**, including custom presets there. It leaves other fonts and installed packages alone.

When you’re ready to apply changes, restart SDDM:

```bash
sudo systemctl restart sddm
```

> [!WARNING]
> Restarting SDDM will log you out of your current session!

Or reboot.

## Preview (no logout)

You can safely test edits using the preview command so you don’t get locked out and have to [recover](./docs/guide.md#recovery-protocol) via TTY.

```bash
thyx preview
```

This opens the installed theme with its selected preset. Use `just p` to preview the checkout and its local `metadata.desktop`.

Close the window when done (your compositor’s normal close shortcut, for example `Super+Q` on Hyprland).

## Configuration guide

### Switching presets

```bash
thyx pick
thyx pick malachite
```

`thyx pick` opens on the active preset. Browse the palette cards with the arrows or mouse, press Enter to apply, or press Esc to close. The picker uses OSYX colors when its TUI theme file is available and your terminal colors otherwise.

Pass a preset name to switch directly. Both commands update `ConfigFile` in the installed `metadata.desktop` without `sudo`. Changes take effect when the greeter next launches. Use `thyx preview` to see the new preset right away.

### Creating your own

```bash
cd /usr/local/share/osyx/thyx/presets
cp gilded.conf my-custom.conf
```

Edit `my-custom.conf`. The picker finds it the next time it opens. Keep the file readable by SDDM. Reinstall preserves custom preset files and the active selection.

> [!TIP]
> You can wire a shell function or keybinds to switch presets instantly. I personally use `Alt + R` to rotate the login with matching [desktop](https://github.com/rccyx/osyx) themes.

## Fonts

The installer asks Fontconfig for **Plus Jakarta Sans** as the `sddm` user. If SDDM can read an existing copy, including one installed by OSYX, Thyx uses it in place.

Otherwise, Thyx installs the bundled fonts in `/usr/local/share/osyx/thyx/fonts/` and links `/etc/fonts/conf.d/50-thyx.conf` to the theme's `fonts.conf`.

The `Font` setting in the active preset must match the font family name exactly as your system registers it.

```ini
Font="Plus Jakarta Sans"
```

### Switching fonts

If you’ve installed additional fonts on your system, you can instruct the greeter to use a different one by updating the `Font` setting.

To see all available font families:

```bash
sudo -H -u sddm fc-list -f "%{family}\n" | sort -u
```

Then replace the `Font` value with the exact family name.

For example, if you have `Inter` already installed:

```ini
Font="Inter"
```

### Basic settings

| Setting      | Description                                    | Example                    |
| ------------ | ---------------------------------------------- | -------------------------- |
| `Font`       | System font family                             | `"Plus Jakarta Sans"`      |
| `FontSize`   | Base font size in points                       | `"12"`                     |
| `Background` | Wallpaper or video path, relative to repo root | `"backgrounds/gilded.jpg"` |

### Time and date display

| Setting      | Description | Options                                       |
| ------------ | ----------- | --------------------------------------------- |
| `HourFormat` | Time format | `"HH:mm"` (24h), `"hh:mm AP"` (12h), `"long"` |
| `DateFormat` | Date format | `"dddd d MMMM"` gives `Thursday 29 August`    |

#### Date format expressions

| Expression | Output                                            |
| ---------- | ------------------------------------------------- |
| `d`        | Day number without a leading zero, `1` to `31`    |
| `dd`       | Day number with a leading zero, `01` to `31`      |
| `ddd`      | Localized abbreviated weekday name, such as `Thu` |
| `dddd`     | Localized full weekday name, such as `Thursday`   |
| `M`        | Month number without a leading zero, `1` to `12`  |
| `MM`       | Month number with a leading zero, `01` to `12`    |
| `MMM`      | Localized abbreviated month name, such as `Aug`   |
| `MMMM`     | Localized full month name, such as `August`       |
| `yy`       | Two-digit year, `00` to `99`                      |
| `yyyy`     | Four-digit year                                   |

**Examples:**

| Value           | Result              |
| --------------- | ------------------- |
| `"dddd d MMMM"` | `Thursday 23 April` |
| `"ddd, MMM d"`  | `Thu, Jul 16`       |
| `"dd.MM.yyyy"`  | `10.01.2025`        |
| `"yyyy-MM-dd"`  | `2026-02-18`        |

#### Time format expressions

| Expression  | Output                                                                         |
| ----------- | ------------------------------------------------------------------------------ |
| `h`         | Hour without a leading zero, `0` to `23`, or `1` to `12` when AM/PM is present |
| `hh`        | Hour with a leading zero, `00` to `23`, or `01` to `12` when AM/PM is present  |
| `H`         | 24-hour hour without a leading zero, always `0` to `23`                        |
| `HH`        | 24-hour hour with a leading zero, always `00` to `23`                          |
| `m`         | Minute without a leading zero, `0` to `59`                                     |
| `mm`        | Minute with a leading zero, `00` to `59`                                       |
| `s`         | Second without a leading zero, `0` to `59`                                     |
| `ss`        | Second with a leading zero, `00` to `59`                                       |
| `z`         | Milliseconds without trailing zeroes, `0` to `999`                             |
| `zzz`       | Milliseconds with three digits, `000` to `999`                                 |
| `AP` or `A` | Localized uppercase AM/PM marker                                               |
| `ap` or `a` | Localized lowercase am/pm marker                                               |
| `t`         | Timezone abbreviation when available                                           |

**Examples:**

| Value            | Result         |
| ---------------- | -------------- |
| `"HH:mm"`        | `21:07`        |
| `"H:mm:ss"`      | `21:07:04`     |
| `"hh:mm AP"`     | `09:07 PM`     |
| `"h:mm ap"`      | `9:07 pm`      |
| `"HH:mm:ss.zzz"` | `21:07:04.042` |

**Meta:**

```ini
DateFormat="'Today is' dddd d MMMM"
HourFormat="HH:mm 'local time'"
```

### Layout and form

| Setting        | Description               | Options                         |
| -------------- | ------------------------- | ------------------------------- |
| `FormPosition` | Login form position       | `"left"`, `"center"`, `"right"` |
| `Blur`         | Background blur intensity | `"0.0"` to `"1.0"`              |

### Animation

| Setting             | Description                     | Options                                 |
| ------------------- | ------------------------------- | --------------------------------------- |
| `AnimationDuration` | Hover or focus transition speed | `"80"`, `"120"`, `"300"`                |
| `AnimationEasing`   | Animation curve                 | `"OutQuart"`, `"OutCubic"`, `"OutBack"` |

**Explained:**

- `AnimationDuration` is in milliseconds.
- `OutCubic`: Cubic ease-out. Fast initial movement followed by a smooth deceleration.
- `OutQuart`: Quartic ease-out. Stronger initial movement and softer settling than `OutCubic`.
- `OutBack`: Ease-out with an overshoot before settling on the final value.

### Colors

#### Text colors

- `DateTextColor` - Date display color
- `TimeTextColor` - Time display color
- `InputFieldTextColor` - Username and password input text
- `PlaceholderTextColor` - Input placeholder text
- `LoginButtonTextColor` - Login button text
- `EnvironmentButtonTextColor` - Environment selector text
- `SystemButtonsIconsColor` - Power, restart, and sleep button icons and labels

#### Background colors

- `InputFieldBackgroundColor` - Username and password input background
- `LoginButtonBackgroundColor` - Login button background

#### Dropdown colors

- `DropdownTextColor` - Dropdown menu text
- `DropdownBackgroundColor` - Dropdown background
- `DropdownSelectedBackgroundColor` - Selected item background

#### Hover effects

- `HoverLoginButtonBackgroundColor` - Login button on hover
- `HoverSystemButtonsIconsColor` - System buttons on hover
- `HoverEnvironmentButtonTextColor` - Environment button on hover

## Customization examples

### Change form position

```ini
FormPosition="center"
# or
FormPosition="right"
```

### Adjust colors for a dark theme

```ini
DateTextColor="#e0e0e0"
TimeTextColor="#ffffff"
InputFieldBackgroundColor="#400b0d12"
```

### Speed up animations

```ini
AnimationDuration="50"
AnimationEasing="OutCubic"
```

### Use a video background

```ini
Background="backgrounds/my-video.mp4"
```

Video backgrounds use the same `Background` setting as image backgrounds.

## Fingerprint authentication

If your system uses PAM fingerprint authentication, it can start fingerprint login as soon as the screen appears.

Just tap the fingerprint sensor and press enter.

If fingerprint isn't [configured](https://wiki.archlinux.org/title/Fprint) or fails, the greeter falls back to password login normally.

## Issues & Features

Read [this](./.github/ISSUES.md) first.

## License

MIT © @rccyx
