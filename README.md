# FrenteSonoro cheats 1.4.10.1

This unofficial Windows add-on is for the [original Frente Sonoro 1.4.10](https://github.com/hxebolax/FrenteSonoro/releases/tag/v1.4.10) by Héctor J. Benítez Corredera and the Frente Sonoro contributors. It uses the original installation’s data and keeps a separate configuration and character record. It contains no game maps, voices, music or sound packs.

## Start the game

1. Close the original game. Download **FrenteSonoro-cheats-1.4.10.1-windows-x64.zip** from [Releases](https://github.com/bashue1984/FrenteSonoro-cheats/releases/latest).
2. Extract the ZIP inside the folder that contains **FrenteSonoro.exe**. The ZIP already contains one folder called **FrenteSonoro cheats**. Keep it intact.
3. Open that folder and run **FrenteSonoro cheats.exe**. On the first launch, choose your language and settings. The original game still starts from **FrenteSonoro.exe**.
4. Choose **Offline cheats** just below Options in the main menu. Press F1 for help on each entry. Change the switches you want and start a local match. All switches start off. You can change them for the next match from the main menu.

Check the folder layout against this example.

    FrenteSonoro/
        FrenteSonoro.exe
        CHANGELOG.md
        data/
        FrenteSonoro cheats/
            FrenteSonoro cheats.exe
            lib/
            share/

If the game cannot find its files, check for an extra folder between the two executables. This build checks the installed version. Keep the original 1.4.10 installation until you have a compatible add-on for any later version.

## Your soldier

Press Escape during a local match and choose **My soldier’s status**. It reports the current body, armour, equipment, recorded matches and points. **My inventory** lists items by their original slot. Search for part of a name, leave the search blank to list everything, or press Enter on an item to select it and resume.

Switching to a squadmate pauses all eight effects. That squadmate never receives your abilities. Choose **Return to my soldier** from the pause menu when your original body is available. The usual squad restrictions apply. If the soldier is unavailable the game will not send you to a different person.

## Eight independent switches

- **Persistent character** keeps a record under your player name. It keeps matches, earned points, unlocked personal equipment and the last selection across local matches. Names are case insensitive. A different name starts a different record. Temporary items granted by All equipment do not become earned items.
- **Invincibility** blocks damage and direct death events for your original character. It also protects a vehicle while you occupy its pilot seat. Mission time limits and objectives still apply.
- **Always full health** restores class health and clears ongoing injuries each simulation step. For protection against a fatal hit, also turn on Invincibility.
- **Reflect hits** sends a hostile hit’s damage back to its source once, even if player damage is set to zero. This happens when the game registers a hit. It does not animate a projectile flying backwards. Friendly and environmental damage stay separate.
- **Defeat enemies on contact** applies to enemies you touch on foot or as a driver. It respects walls and height.
- **All equipment** adds eligible portable items and their existing variants. The game has no separate attachment upgrade system. Mounted-only items remain at their seats.
- **Replenish ammunition and supplies** covers personal, single-use and mounted items. Leaving a seat restores its ordinary stock for the next occupant.
- **Armour fusion** gives the character a permanent armour rating of 100 and an infinite flag. This add-on supplies the personal armour stat. It absorbs 80 percent of ordinary damage without running out. Switching the effect off leaves the saved rating intact. It works independently of Persistent character.

## Updates and removal

Use the official launcher for updates to the base game. This add-on never installs an official game update over itself. Download compatible add-on updates from this repository. Keep the **local** folder inside **FrenteSonoro cheats** for your settings and characters. You can stop using the add-on at any time by launching the original game. Move the add-on folder out of the game folder to uninstall it and keep its settings for later.

## Source and credits

The repository contains a patch against [the exact 1.4.10 source](https://github.com/hxebolax/FrenteSonoro/tree/e79008abfd3ffce2ee8e94fdd0313f70f36cca74). See [BUILD.md](BUILD.md) for the build and test steps.

Required Notice: Copyright (c) 2026 Héctor J. Benítez Corredera and the Frente Sonoro contributors (https://xebolax.synology.me/FrenteSonoro)

Community changes by bashue1984 with development assistance by OpenAI Codex. The original project and its authors retain their credits. For noncommercial use under the bundled PolyForm Noncommercial 1.0.0 code licence and the original contents licence. Third-party libraries retain their own terms.
