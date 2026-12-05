# 囊 (Náng) — an air-gapped 2FA vault from an old phone

> 锦囊妙计 — in *Romance of the Three Kingdoms*, Zhuge Liang hands Zhao Yun three sealed
> brocade pouches, each to be opened only when things go wrong. Each one saves them.
> 囊 is the pouch: the place recovery lives, opened only in a crisis.

An old Android phone, factory-reset and turned into an **offline TOTP vault**. No SIM, no
Wi-Fi, no Bluetooth, no NFC, no Google account, no Samsung account. The authenticator
app (Aegis) was sideloaded over a USB cable from a Linux workstation — **the phone never
touched a network after the reset.**

It's the cold backup for 2FA. The daily-driver phone holds the same codes for everyday
use; 囊 sits in a drawer on a charger in case that phone is lost, stolen, wiped, or locked
out.

<p align="center">
  <img src="wallpapers/nang_lock.png" width="260" alt="Lock screen: a red brocade pouch tied with a gold cord, 囊 on a medallion, captioned 锦囊 · 临危方启">
  &nbsp;&nbsp;
  <img src="wallpapers/nang_home.png" width="260" alt="Home screen: dark brocade lattice with a faint 囊 watermark">
</p>

<p align="center"><sub>临危方启 — "open only in danger."</sub></p>

---

## Why this works on an end-of-life phone

The test device is a **Galaxy A71 5G** (T-Mobile variant) on Android 13 with its **last
security patch from December 2023**. Samsung no longer updates it. On a networked phone
that's disqualifying. Here it's acceptable for exactly one reason: **the air gap is the
control.**

Almost every serious Android exploit chain needs a way in — a browser, a message, a
radio, a network service. Take away every radio and every account and most of that
attack surface is simply unreachable. What's left is **physical and USB access**, and that
is handled by possession, a PIN, USB debugging off, and Aegis's own encryption.

That's also why this repo doesn't put Linux on the phone. postmarketOS support for older
Samsungs is patchy, the camera (needed to scan enrollment QR codes) is often the first
thing that breaks, and it adds surface. The vault should be small and boring.

## Threat model

| Threat | Covered by |
|---|---|
| Daily phone lost / stolen / wiped | 囊 holds every TOTP secret independently |
| Remote exploit of an unpatched OS | No radios, no SIM, no accounts — no network path in |
| Cloud account takeover (Google/Samsung) | No accounts on the device; Android cloud backup off in Aegis |
| Someone picks the phone up | 6-digit PIN, 1-minute auto-lock, Aegis vault password, codes hidden until tapped, screenshots blocked |
| Compromised workstation | USB debugging is **off** between sessions; only one host is ever authorized |
| Clock drift breaking codes | Manual monthly check against a networked clock |
| 囊 itself dies | Aegis writes encrypted exports; those get pulled off-device to encrypted cold storage |

## Residual risks — stated, not hidden

- **Unpatched physical-access bugs.** Lock-screen bypasses and USB exploit chains published
  after December 2023 are not fixed on this phone. Keep it in your possession and keep USB
  debugging off. Aegis's vault encryption is the second wall.
- **Backups that live on the device they back up are not backups.** Until the Aegis export
  is copied off the phone, 囊 is a single point of failure. Don't enable wrong-PIN
  auto-wipe until off-device copies exist.
- **No clock source.** TOTP is time-based. An offline phone drifts. If codes are rejected,
  check the clock first.
- **Battery age.** It's an old phone on a permanent charger. Cap charging at 85% and check
  for swelling.

## What's in here

| File | What it is |
|---|---|
| [`RUNBOOK.md`](RUNBOOK.md) | The build, step by step: back up → strip accounts → reset → offline setup → sideload Aegis → lock down |
| [`CHECKLIST.md`](CHECKLIST.md) | Every setting as a tick-box, plus the recurring maintenance |
| [`wallpapers/`](wallpapers/) | Both wallpapers (1080×2400) and the Pillow script that draws them — reproducible byte-for-byte |
| [`SHA256SUMS`](SHA256SUMS) | Hashes of everything in the repo |

## Stack

- **Vault app:** [Aegis Authenticator](https://github.com/beemdevelopment/Aegis) (open source, GPLv3). Encrypted vault, groups, automatic encrypted backups, no network permission needed.
- **Transfer:** `adb` over a USB cable from a Linux workstation. Software goes in by cable, never by Wi-Fi.
- **Cold storage:** encrypted exports pulled off-device to LUKS-encrypted USB drives kept in two places.

## Credits

Built and documented by [NidusVespae](https://github.com/NidusVespae). Companion to
[`guan`](https://github.com/NidusVespae/guan) — 关 is the pass that holds the network; 囊
is the pouch you open when it falls.
