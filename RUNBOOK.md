# RUNBOOK — building 囊

Tested on a **Samsung Galaxy A71 5G (SM-A716U, T-Mobile)**, One UI 5.1 / Android 13,
security patch 2023-12-01. Menu names are Samsung's; other Android phones are close.

Workstation: any Linux box with `adb`. Commands below are from Pop!_OS / Ubuntu.

> **Rule for the whole build:** after the factory reset (Phase 3), the phone never joins
> a network. Everything it needs arrives over the USB cable.

---

## Phase 0 — Check the hardware

1. Charge it. Look at the back and the screen edges: **if the back bulges or the screen is
   lifting, stop** and replace the battery first.
2. Check the security patch level: **Settings → About phone → Software information →
   Android security patch level.** Write it down. If it's recent and the phone still gets
   updates, you have more options — but this build assumes it doesn't.

## Phase 1 — Back up whatever the previous owner wants

Skip if the phone is already empty. Otherwise, copy **everything** first and let them sort
it later on a bigger screen — a photo skipped before the reset is gone.

### 1a. Get `adb` talking to the phone

On the workstation:

```
sudo apt install adb
```

On the phone: **Settings → About phone → Software information → tap Build number 7 times**
→ enter the PIN. Then **Settings → Developer options → USB debugging → on.**

Plug in, then on the workstation:

```
adb devices
```

`unauthorized` means the phone is waiting: unlock it, tick **Always allow from this
computer**, tap **Allow**, re-run. You want `device`.

### 1b. Size check before copying

```
adb shell du -sh /sdcard/DCIM /sdcard/Pictures
```

Make sure the destination drive is big enough.

### 1c. Pull the photos

```
mkdir -p ~/phone-backup/Photos ~/phone-backup/Messages
```
```
adb pull -a /sdcard/DCIM ~/phone-backup/Photos/
```
```
adb pull -a /sdcard/Pictures ~/phone-backup/Photos/
```

`-a` keeps the original timestamps so photos still sort by date.

**Verify by count** — the two numbers must match:

```
adb shell "find /sdcard/DCIM /sdcard/Pictures -type f | wc -l"
```
```
find ~/phone-backup/Photos -type f | wc -l
```

### 1d. Texts (SMS + MMS)

On the phone, install **SMS Backup & Restore** (SyncTech). Back up **Messages** with
**MMS on**, storage **Your phone** → **Your own folder → Browse** → create a folder named
`SMSBackup` in internal storage.

> Don't pick "Internal app folder" — it's private to the app, `adb` can't read it without
> root, and it's deleted when the app is uninstalled.

Find and pull the file:

```
adb shell "find /sdcard/SMSBackup -type f"
```
```
adb pull -a /sdcard/SMSBackup/sms-YYYYMMDDHHMMSS.xml ~/phone-backup/Messages/
```

Verify by hash — both lines must match:

```
adb shell sha256sum /sdcard/SMSBackup/sms-YYYYMMDDHHMMSS.xml
```
```
sha256sum ~/phone-backup/Messages/sms-YYYYMMDDHHMMSS.xml
```

How many messages did it catch?

```
grep -o 'count="[0-9]*"' ~/phone-backup/Messages/sms-*.xml | head -1
```

> **Caveats.** RCS ("Chat") messages aren't covered by this app. Don't use its online
> viewer — that uploads someone's private messages to a third-party site. It can print
> conversations to PDF on the phone if a readable copy is wanted.

### 1e. Hand the copy over (exFAT, opens anywhere)

Identify the USB drive **by `TRAN usb`, label, and contents — not just size**:

```
lsblk -o NAME,SIZE,MODEL,TRAN,LABEL,FSTYPE,MOUNTPOINTS
```

If any partition is unfamiliar, look before you wipe (read-only):

```
sudo mount -o ro /dev/sdX4 /mnt
```
```
sudo du -sh /mnt
```
```
sudo umount /mnt
```

Then, with **`sdX` replaced by the verified device**:

```
sudo wipefs --all /dev/sdX1 /dev/sdX2
```
```
sudo wipefs --all /dev/sdX
```
```
sudo parted /dev/sdX --script mklabel msdos mkpart primary ntfs 1MiB 100%
```
```
sudo mkfs.exfat -L PHONE-BACKUP /dev/sdX1
```
```
udisksctl mount -b /dev/sdX1
```

(`ntfs` in `parted` just sets MBR partition type `0x07`, which is what Windows and macOS
expect for exFAT.)

Copy, verify counts on the drive, and eject properly — `cp` returning doesn't mean the
data is on the stick yet:

```
cp -r --preserve=timestamps ~/phone-backup/. /media/$USER/PHONE-BACKUP/
```
```
find /media/$USER/PHONE-BACKUP -type f | wc -l
```
```
udisksctl unmount -b /dev/sdX1
```
```
udisksctl power-off -b /dev/sdX
```

Keep `~/phone-backup` on the workstation as the second copy.

## Phase 2 — Strip the accounts

**Settings → Accounts and backup → Manage accounts.** Remove:

1. **Samsung account first** — it asks for its password. If it's forgotten, use *Forgot
   password*: the reset link goes to the Gmail address, which is still signed in on this
   phone. That's why Samsung goes first.
2. **Every Google account.**

The other accounts (Facebook, OneDrive, etc.) don't matter — the reset wipes them.

> **Why:** any Google or Samsung account left on the device triggers Factory Reset
> Protection / Reactivation Lock. After the reset the phone demands that account's password
> and is useless without it.

Pop the SIM tray (pinhole on the edge, push straight in). Remove any SIM — and **check for
a microSD card**; photos on it weren't in Phase 1.

## Phase 3 — Factory reset

Plugged in, then: **Settings → General management → Reset → Factory data reset → Reset →
PIN → Delete all.**

First boot is slow. Stop at **Welcome**.

## Phase 4 — Offline setup

From here on: **nothing joins a network.**

| Screen | Choice |
|---|---|
| Agreements | Required only; every optional box unticked |
| Wi-Fi | **Skip** / *Set up offline* |
| No SIM warning | Skip |
| Google services | **Every toggle off** (location, scanning, diagnostics) |
| Samsung account | **Skip** |
| Samsung services | All off (Continuity, Customization, Nearby scanning) |
| Carrier diagnostics | Both off |
| Display | Dark (AMOLED — dark pixels cost less battery) |

At the home screen:

1. **Quick settings (swipe down twice):** Airplane mode **on**; Wi-Fi, Bluetooth, NFC **off**.
   Check the status bar — airplane mode doesn't always kill NFC (an **N** icon means it's on).
2. **Settings → Lock screen → Screen lock type → PIN**, 6+ digits, unique. Skip biometrics.
3. **Settings → General management → Date and time:** Automatic date and time **off**,
   automatic time zone **off**, set your zone, set the date and time **to the minute**
   against a networked clock.

## Phase 5 — Sideload Aegis over USB

On the phone: enable Developer options and **USB debugging** (as in 1a). On the
workstation, open the [latest Aegis release](https://github.com/beemdevelopment/Aegis/releases/latest)
and download the `.apk` asset.

Hash it and **compare against the sha256 digest GitHub shows next to the asset**:

```
sha256sum ~/Downloads/aegis-v3.4.3.apk
```

For reference, the file used in this build:

```
fa091c91912c0d56ec3553394fac4158f9a9d178e93bcbb35419601d788cb528  aegis-v3.4.3.apk
```

Don't trust this repo's hash over GitHub's — trust the release page. Mismatch = delete it.

```
adb devices
```
```
adb install ~/Downloads/aegis-v3.4.3.apk
```

`Success` = installed. The phone never went online.

## Phase 6 — Configure Aegis

First run:

- **Security: Password** (not "None"). Long, unique, different from the PIN. **Write it on
  paper and store it apart from the phone** — lose it and the vault and every backup are
  unrecoverable.
- Biometrics: skip.
- **Time-sync warning:** tick *Stop warning me* → **No**. Auto-sync is off on purpose.

⋮ → Settings:

- **Security:** Encryption on; Auto lock on (back button + minimized); Screen security on;
  Tap to reveal on.
- **Backups:** Automatically back up the vault **on** → *Keep a number of versions* →
  create folder `Aegis-Backups` → 10 versions. **Android cloud backups: off.**

## Phase 7 — Lock the phone down

- **Home screen:** hide every app except Aegis and Settings; media page off; app icon badges
  off; add-new-apps off; delete empty pages; **Lock Home screen layout on.**
- **Lock screen:** Smart Lock — nothing set. Always On Display off. Roaming clock off.
  Lock-screen notifications off.
- **Secure lock settings:** Lock automatically → Immediately; Lock instantly with side key on.
  **Auto factory reset: leave OFF** until Aegis exports exist off-device.
- **Display → Screen timeout:** 30 s – 1 min.
- **Battery → More battery settings → Protect battery: on** (85% cap). Power saving on.
- **Developer options:** Default USB configuration → **Charging only**. **USB debugging off.**
  The workstation's authorization stays saved for next time.

### Wallpapers (optional)

```
adb push wallpapers/nang_lock.png wallpapers/nang_home.png /sdcard/Pictures/
```

Pushed files skip the media scan, so Gallery won't see them until:

```
adb shell content call --method scan_volume --uri content://media --arg external_primary
```

Then **Settings → Wallpaper and style → Change wallpapers → Gallery** → lock / home.
(My Files' built-in viewer has no *Set as wallpaper* option.)

## Phase 8 — Enroll accounts

Most sites allow **one** authenticator secret at a time, so each account is **re-enrolled**
and the same QR scanned into both phones:

1. On a computer, sign in → security settings → *change / set up authenticator app*.
2. **囊:** Aegis → **+** → Scan QR code.
3. **Daily phone:** scan the same QR.
4. Confirm on the site with **囊's** code.
5. Check both phones show the **same code at the same moment.**
6. Recovery codes → paper. Delete the old, now-dead entry on the daily phone.

Practice on a low-stakes account first. Then:

| Group | Examples |
|---|---|
| `01-Infrastructure` | VPS host, DNS/CDN, GitHub, domain registrar |
| `02-Business` | Work email, brokerage, payments |
| `03-Identity` | Personal email, Apple ID — the accounts that recover everything else. **Do these first; pin as favorites.** |
| `04-Finance` | Banks, cards |
| `05-Comms` | Discord, Slack |
| `06-Learning` | HTB and similar |

Per entry: **Issuer** = service name as the site writes it · **Name** = exact login ·
**Note** = where the recovery codes live + date added.

## Phase 9 — Get backups off the phone

Until this is done, 囊 is the only copy. USB debugging on, then:

```
adb shell ls /sdcard/Aegis-Backups/
```
```
adb pull -a /sdcard/Aegis-Backups/ ~/cold-staging/
```

Hash on both ends, copy to two LUKS-encrypted USB drives kept in different places, then USB
debugging **off**. Aegis exports are already encrypted with the vault password; LUKS is the
second layer.

Only **after** that exists: consider enabling *Auto factory reset* on wrong PINs.

---

## Maintenance

| When | What |
|---|---|
| Every session | USB debugging off when done · glance at the battery |
| Monthly | Compare 囊's clock to a networked clock; fix by hand if > ~15 s off |
| After adding accounts | Pull the newest Aegis export off-device |
| If codes are rejected | **Check the clock first** |
| Never | Wi-Fi, SIM, Bluetooth, NFC, Google/Samsung sign-in — not even "just once" |
