# CHECKLIST — 囊 hardening

Tick each one on the device itself, not from memory.

## Before the reset

- [ ] Battery checked — back flat, screen not lifting
- [ ] Previous owner's photos pulled; file counts match phone ↔ workstation ↔ drive
- [ ] Texts backed up (MMS on), sha256 matches both ends
- [ ] Handover drive ejected properly (`unmount` + `power-off`)
- [ ] Samsung account removed (first)
- [ ] Every Google account removed
- [ ] SIM tray empty; no microSD card

## Setup

- [ ] Factory reset done
- [ ] Wi-Fi skipped at setup — never joined
- [ ] No Google account · no Samsung account
- [ ] Every optional Google / Samsung / carrier toggle off

## Radios

- [ ] Airplane mode **on**
- [ ] Wi-Fi **off**
- [ ] Bluetooth **off**
- [ ] NFC **off** (no **N** in the status bar)

## Clock

- [ ] Automatic date and time **off**
- [ ] Automatic time zone **off**, zone set by hand
- [ ] Time matches a networked clock to the minute

## Lock

- [ ] Screen lock = PIN, 6+ digits, unique · no biometrics
- [ ] Smart Lock: nothing set
- [ ] Lock automatically = Immediately
- [ ] Lock instantly with side key = on
- [ ] Screen timeout 30 s – 1 min
- [ ] Lock-screen notifications off · Always On Display off · Roaming clock off
- [ ] Auto factory reset **off** (until off-device backups exist)

## Aegis

- [ ] APK sha256 matches the digest on the GitHub release page
- [ ] Installed with `adb install` — phone stayed offline
- [ ] Vault password set (not "None") — on paper, stored apart from the phone
- [ ] Biometrics off
- [ ] Auto lock on · Screen security on · Tap to reveal on
- [ ] Time-sync warning dismissed deliberately
- [ ] Automatic backups on → `Aegis-Backups/`, keep 10 versions
- [ ] Android cloud backups **off**

## Home screen + power

- [ ] Only Aegis + Settings visible · layout locked
- [ ] Media page off · icon badges off
- [ ] Protect battery on (85%) · Power saving on

## USB

- [ ] Default USB configuration = Charging only
- [ ] Only one workstation authorized for `adb`
- [ ] **USB debugging off** at the end of every session

## Recovery

- [ ] Identity accounts enrolled first, then the rest
- [ ] Every entry: Issuer · exact login · note on where recovery codes live
- [ ] Both phones show the same code for each account
- [ ] Recovery codes on paper
- [ ] Latest Aegis export pulled off-device, hashed, on two encrypted drives in two places
- [ ] Only now: consider wrong-PIN auto-wipe

## Recurring

- [ ] Monthly clock check (> ~15 s off → fix by hand)
- [ ] Fresh off-device export after adding accounts
- [ ] Battery check each session
