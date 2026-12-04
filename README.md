# Airwaves

Airwaves turns an RTL-SDR, a cheap USB radio stick, into a full radio receiver for Windows, macOS, and Linux. With it you can:

* Listen to AM, FM stereo, and shortwave stations.
* Play HD Radio stations and their extra channels (HD2, HD3), with the song and artist on screen.
* Hear pilots talk to control towers on the aviation band.
* Read the messages that planes send to the ground (ACARS), such as where they are and where they are going.
* Get NOAA weather alerts the moment a station sends them.
* Listen in on GMRS two-way radio calls.

You can run it in a terminal, or open it [on the web](#user-content-using-a-browser) on your phone or any computer at home.

The web interface feels, sounds, and looks like a real radio (presets and vintage vibes included!).

It can also cast audio to Sonos speakers or AirPlay devices, or record what you hear for later listening.

Finally, Airwaves is the only app of its kind that is known to work flawlessly with screen readers and assistive technology. Accessibility is fundamental to this application, and it is our hope that this will increase the number of people able to enjoy the SDR hobby.

<img src="docs/images/web-hd.png" width="760" alt="The Airwaves web page in a desktop browser. An HD badge sits above 93.3 MHz HD2 of 2. Below that are the program name, Oldies 92.7, the song, Stevie Wonder - Signed, Sealed, Delivered (I'm Yours), the HD signal quality, MER 4.2 and 4.8 dB, and Playing on Server speakers. Under the display are buttons for Seek and Step in both directions, then Frequency, Presets, Band, HD, Play on, Save preset, What's playing, Settings, and Help. A bar at the bottom holds the Pause and Mute buttons.">

To get started, [download the app for Windows, macOS, or Linux](https://github.com/cartertemm/airwaves/releases/latest) and set up your dongle as shown below. You do not need Python. To run Airwaves from source instead, see [Installing](#installing).

## Setting up Your RTLSDR

Before `airwaves` can use the dongle, the computer needs the right USB driver for it. You only do this once per computer. For more help, see the [RTL-SDR quick start guide](https://www.rtl-sdr.com/rtl-sdr-quick-start-guide/).

### Windows

Windows does not include a driver that works with the dongle. You will have to install the WinUSB driver with Zadig:

1. Plug in the dongle.
1. Download Zadig from [zadig.akeo.ie](https://zadig.akeo.ie/) and open it.
1. Press Alt to go to the menu, right arrow over to **Options**, and down arrow to **List All Devices**. If you do not see the dongle in the next step, also clear **Options > Ignore Hubs or Composite Parents**.
1. In the device list, select **Bulk-In, Interface (Interface 0)**. Some dongles show as **RTL2832U**, **RTL2832UHIDIR**, or **Blog V4** instead. Make sure the USB ID next to the list shows `0BDA 2838 00`. If you are using a screen reader, you may need to use object navigation (NVDA) or the JAWS cursor (JAWS) to reach the device list.

	**Warning:** Do not select any other device. Zadig replaces the driver of the device you select, meaning a wrong choice can stop your keyboard, mouse, or another device from working.

1. Make sure the box to the right of the selected device shows **WinUSB**.
1. Click **Replace Driver**. If Windows warns about the publisher, click **Install this driver software anyway**.

When Zadig finishes, the dongle is ready to use with `airwaves`.

### macOS

The macOS download is for Apple silicon and includes everything it needs. Unpack `airwaves-macos-arm64.tar.gz` and run `./airwaves 97.9` in Terminal. The app is not signed, so the first time, tell macOS to trust it:

```
xattr -d com.apple.quarantine airwaves
```

### Linux

The Linux download is for x86_64 PCs and includes the dongle driver and HD Radio. It requires glibc 2.35 or later, which is available on Ubuntu 22.04, Debian 12, and newer distributions. Unpack `airwaves-linux-x86_64.tar.gz` and run `./airwaves {frequency}`, for example, `./airwaves 97.9`.

Linux only lets root use the dongle until a udev rule gives other users access. The `rtl-sdr` package will install the rule for you:

```
sudo apt install rtl-sdr
```

On other distributions, the package is usually called `rtl-sdr` too. After installing it, unplug the dongle and plug it back in.

Linux may also load a TV driver, `dvb_usb_rtl28xxu`, for the dongle. The Linux download takes the dongle from it by itself. If `airwaves` says that this module is using the dongle, unload it and keep it from loading again by typing:

```
sudo modprobe -r dvb_usb_rtl28xxu
echo "blacklist dvb_usb_rtl28xxu" | sudo tee /etc/modprobe.d/blacklist-rtl28xxu.conf
```

## Installing

The commands need Python 3.10 or later and [uv](https://docs.astral.sh/uv/). On macOS and Linux, first install the libraries in [docs/building.md](docs/building.md). Then, in this folder, run:

```
uv sync
```

Then run each command with `uv run`, for example `uv run airwaves 97.9`. Some features need extra packages. The `sonos` and `airplay` extras are for casting to Sonos speakers and AirPlay devices. The `web` extra is for controlling the radio from a browser. To install all of them, run:

```
uv sync --extra sonos --extra airplay --extra web
```

`uv sync` removes extras that you do not name. List every one you want.

To use the commands from any folder without `uv run`, install them as tools instead:

```
uv tool install ".[sonos,airplay,web]"
```

## Using the radio

### Features

* AM radio from 0.53 to 1.7 MHz.
* Shortwave radio from 2.3 to 14.4 MHz, in 5 kHz channels.
* FM radio in stereo, with the station name and radio text (often the artist and song) from RDS.
* HD Radio channels (HD1, HD2, and so on) on FM stations that send them, with the station name, channel names, and the song.
* The aviation band from 118.000 to 136.975 MHz, in 25 kHz channels. You will hear static between transmissions because aircraft and control towers only transmit when someone talks.
* NOAA weather radio from 162.400 to 162.550 MHz, with weather alerts. The script reads the alert codes (SAME) that stations send before each alert, and the 1050 Hz alarm tone.
* GMRS two-way radio from 462.5500 to 462.7250 MHz and from 467.5500 to 467.7250 MHz, in 12.5 kHz channels. US only. Each range is its own band. The sound is muted between calls. The channel shows with its frequency, for example `GMRS 16 (462.5750 MHz)`.
* ACARS messages from aircraft, decoded on several channels at once.
* Scanning up or down to the next station in the band. On GMRS, a scan that finds no other call waits for one in the same band and tunes to it. To stop waiting, tune or step to another channel. After a call ends, scan again to find the next one.
* US and European band settings. In Europe, AM is 531 to 1602 kHz in 9 kHz steps, FM uses 50 microsecond de-emphasis, and there is no NOAA weather radio or GMRS.
* The status line and the window title show the frequency and optionally the signal strength.
* Casting to Sonos speakers, with the station and song shown in the Sonos app, or to AirPlay devices.
* Recording to MP3 or WAV files with one key.

AM and shortwave use the dongle's direct sampling mode. Some dongles need a hardware change before direct sampling picks up anything. Direct sampling stops at 14.4 MHz. Shortwave above 14.4 MHz needs an upconverter.

Shortwave also needs a long wire antenna, ideally placed outside.

HD Radio uses libnrsc5 from the [nrsc5](https://github.com/theori-io/nrsc5) project, which is included.

### Running

Give a frequency in MHz, or give no frequency to start at 87.5 MHz.

For GMRS, you can give a channel from `g1` to `g22` instead. Put the channel before `--web`, `--sonos`, or `--airplay`, for example `airwaves g16 --web`.

When tuning to AM frequencies, specify them in MHz. For example, to listen to 1400 kHz, type "1.4".

Usage:

```
uv run airwaves
uv run airwaves 97.9
uv run airwaves 1.4
uv run airwaves 9.58
uv run airwaves 127.575
uv run airwaves 162.55
uv run airwaves g16
```

<img src="docs/images/terminal-hd.png" width="935" alt="Airwaves running in Windows Terminal. After the version number and the list of keys, it prints Checking for HD, then HD found, retrieving channels, then HD2 Oldies 92.7. The status line reads: 93.3 MHz HD2 of 2, MER 6.0/6.6 dB, Oldies 92.7, Sam &amp; Dave - Soul Man.">

Press `P` (Shift+P) to save the playing station, or HD channel, to the next free preset number. Press `p` to list the presets and type the number of the one to play, or nothing to cancel. A preset that is outside the bands of the current region shows as not available.

The volume and presets are saved to `airwaves.conf` in the current folder, and used the next time the script starts. The volume is saved each time you change it with `_` or `+`. Speaker volume while casting is not saved.

The configuration file looks like this. Feel free to edit it at any time:

```
[airwaves]
volume = 80
gain = 30
ppm = 42

[presets]
1 = 97.9
2 = 106.5 HD2
3 = 1.4
```

`gain` and `ppm` are optional. They work like `--gain` and `--ppm` below, for every run.

If the file has an error, such as the same preset number twice, the radio might read only the settings above the error, and it does not save to the file. It will show a message with the line number instead. Fix or delete that line, and saving works again.

### Options

| Option | Purpose |
| --- | --- |
| `--region us`, `--region eu` | Use US or European band settings. The default comes from the Windows region, or the `LANG` setting on Linux and macOS. Without either, it is US. |
| `--gain DB` | Set the tuner gain, from 0 to 50 dB, or `auto`. Try it when strong stations nearby cause noise, or weak stations do not come in. The dongle uses the closest gain it has. The default is `gain` in `airwaves.conf`, or `auto`. |
| `--ppm PPM` | Correct the dongle's frequency error, from -200 to 200 parts per million. The default is `ppm` in `airwaves.conf`, or 0. |
| `--device N` | Use the Nth dongle, counting from 1. Without it, `airwaves` asks when you have more than one. |
| `--county FIPS` | Only show weather alerts for this county FIPS code. Alerts for the whole US always show. |
| `--alert-mode` | Keep the sound off until a weather alert arrives, like a weather radio. |
| `--record-format wav` | Record to WAV files. The default is MP3. |
| `--record-dir FOLDER` | Save recordings and `flights.log` in this folder. The default is the current folder. |
| `--acars` | Start by decoding ACARS. See ACARS. |
| `--log FILE` | Add each ACARS message to this file. See ACARS. |
| `--sonos [SPEAKER]`, `--airplay [DEVICE]` | Start casting. See Casting to Sonos or AirPlay. |
| `--web [PORT]` | Control the radio from a browser. See Using a browser. |
| `--web-password PASSWORD` | Ask browsers for this password. |
| `-v`, `--version` | Print the version and exit. |

For example:

```
uv run airwaves 162.55 --county 004013 --alert-mode --ppm 42
```

Most dongles tune a little above or below the frequency you ask for. On cheap dongles the error can be 50 ppm or more, which puts NOAA weather radio about 8 kHz off. At 462 MHz, an error of 27 ppm is about one 12.5 kHz GMRS channel, and the radio can show the wrong channel. Dongles with a TCXO (temperature compensated crystal), such as the RTL-SDR Blog V3 and V4, are usually within 2 ppm and do not need `--ppm`. A tool such as `rtl_test -p` or kalibrate-rtl can measure the error for you.

### Weather alerts

On weather radio, each alert prints on its own line, for example `ALERT: Tornado Warning until 3:45 PM for 004013`, and stays on the status line until it expires. The numbers are county FIPS codes.

Stations send a required weekly test, usually on Wednesday between 11 AM and noon local time. It shows as `ALERT: Required Weekly Test`.

### Recording

Press `r` to record what is playing to a file, and `r` again to stop. The file is named by the date, time, and frequency, for example `2026-10-07 14-30-05 95.3MHz.mp3`. Tuning, scanning, HD Radio, and casting do not stop the recording. Pausing leaves a gap, except while casting, when the space key pauses the speaker and the recording continues.

### ACARS

ACARS is a system that aircraft and ground stations use to send short text messages, such as position reports, weather requests, and gate information. Press `a` to decode ACARS, or start with `--acars`:

```
uv run airwaves --acars
```

Each message with text prints as one readable line containing the time, the flight and aircraft registration, where it flies from and to, what kind of message it is, and what it reports. For example, this message:

```
22:26 131.550 Y41747 XA-VLH: POSRPT 1747/06 KLAS/MMGL .XA-VLH /POS N33080W111591/ALT +36977/MCH 767/FOB 0080/ETA 0745
```

prints as:

```
22:26: Flight Y4 1747 (XA-VLH) from LAS (Las Vegas) to GDL (Guadalajara), position report, at 36,977 ft near CGZ (Casa Grande), Mach 0.767, fuel 80, ETA 00:45
```

Here are some other sample messages:

```
11:36: Flight G4 646 (N256NV), position report, at 6,402 ft near AZA (Phoenix), heading 197, ETA 13:32
11:41: Flight G4 2311 (N297NV), position report, at 3,207 ft near AZA (Phoenix), heading 63, ETA 11:42
13:32: Flight Y4 1774 (XA-VSG) from GDL (Guadalajara) to OAK (Oakland), position report, at 36,002 ft near PHX (Phoenix), Mach 0.791, fuel 89, ETA 15:06 | 3N01
```

Times show in your local time, and a position shows the closest airport.

Unfortunately, ACARS text has no single format. While we have tried to parse as many formats as possible, sometimes Airwaves gets a little tripped up. In that case, any text the script does not understand is added after a `|` character at the end of the line.

Messages without text, such as acknowledgments, are ignored. Other than that, if you find a message that is not printed correctly, please open an issue so we can fix it.

To also save the messages to a file, add `--log` with a file name. Each message adds the readable line, then the message as sent on the next line:

```
uv run airwaves --acars --log flights.log
```

While decoding ACARS, `r` appends messages to `flights.log` in the record folder (see `--record-dir`) in the same format, until you press `r` again. If a recording is already running when you enter ACARS mode, `r` stops that recording first.

The status line shows the channels and how many messages have printed. Press `a` again to go back to the frequency you were on. Tuning, stepping, or scanning also leaves ACARS mode.

The script decodes these channels at the same time:

| Region | Channels (MHz) |
| --- | --- |
| US | 130.425, 130.450, 131.125, 131.550 |
| Europe | 131.525, 131.725, 131.825 |

Limits:

* ACARS takes over the dongle. No sound plays, and you cannot listen to other frequencies (for example a control tower) while it decodes.
* The dongle receives 1.44 MHz at a time, which unfortunately means that only channels within that range decode together. In the US, 129.125 and 130.025 MHz are valid but outside this range.
* Aircraft only send ACARS when they are in range. If you are not near an airport or a common flight path, do not expect too many messages.

### Keystrokes

These keys work on Windows, macOS, and Linux.

| Key | Action |
| --- | --- |
| Space | Play or pause |
| `_` | Volume down |
| `+` | Volume up |
| `s` | Go back one step (10 kHz on AM, 5 kHz on shortwave, 0.1 MHz on FM, 25 kHz on aviation and weather radio, 12.5 kHz on GMRS) |
| `w` | Go forward one step |
| `S` (Shift+S) | Scan back to the previous station |
| `W` (Shift+W) | Scan forward to the next station |
| `t` | Type a frequency in MHz, or a GMRS channel from `g1` to `g22` |
| `m` | Mute or unmute |
| `i` | Show or hide the signal strength |
| `a` | Start or stop decoding ACARS |
| `d` | Check for HD Radio, then go to the next HD channel. After the last channel, go back to analog. FM only. |
| `D` (Shift+D) | Check for HD Radio, then go to the previous HD channel. From HD1, go back to analog. |
| `c` | Start or stop casting to Sonos or AirPlay |
| `r` | Start or stop recording to a file. In ACARS mode, start or stop logging messages to `flights.log`. |
| `h` | List the keys |
| Ctrl+C | Quit |

On Windows, the keyboard's Previous Track and Next Track keys also scan, even when another window has focus.

When you press `d`, the analog sound stops and the script checks the station for HD Radio for up to 3 seconds. If it finds HD, HD1 plays and the status line shows the channel and how many the station has, for example `93.3 MHz HD2 of 3 | Oldies 92.7`. Channel names and more channels can show up a few seconds later. Moving between HD channels is instant. Tuning, stepping, or scanning goes back to analog.

### Casting to Sonos or AirPlay

If you are running from source, make sure you add the `sonos` extra for Sonos, and the `airplay` extra for AirPlay (see Installing).

Press `c` while the script runs to start or stop casting. It will list the Sonos groups and the AirPlay devices it finds for you to choose from. Sonos speakers will show up in both lists because they also support AirPlay.

To cast from the start, add `--sonos` or `--airplay` and a name. Without a name, the script lists only that kind for you to choose from.

```
uv run airwaves 97.9 --sonos Kitchen
uv run airwaves 97.9 --airplay Office
uv run airwaves 97.9 --sonos
```

While casting, the computer is silent, and Space, `_`, `+`, and `m` pause, change the volume of, and mute the speakers.

#### Sonos

* The radio plays on that speaker's group, as the groups are set up in the Sonos app.
* The Sonos speakers play about 4 seconds behind the radio. This is a limitation caused by the way that the local Sonos API works and not anything we have control over, unfortunately.
* The skip buttons on the speakers and in the Sonos app scan to the previous or next station.
* The Sonos app shows the frequency and station name, and the song from RDS.
* If someone plays something else on the speakers, the script plays on the computer again.
* If the speakers are unplugged or drop off the network, the script plays on the computer again after about 30 seconds.

Casting replaces the Sonos queue for the group. When you stop casting or quit, the speakers stop.

#### AirPlay

* AirPlay plays to one device at a time.
* The skip buttons on the device do not scan. Use the keys or the keyboard's media keys instead.
* The device shows the station and the song from RDS when casting starts. It does not update while the station plays.
* Sonos speakers preserve their volume. Other AirPlay devices start at 30%.
* A Sonos speaker that is in a group leaves the group while AirPlay plays. When casting stops, the script puts it back if the `sonos` extra is installed.

The first time you cast, Windows or macOS may ask whether Python can use the network. Allow it (on Windows, for private networks), otherwise the speakers will not be able to reach the script.

### Using a browser

`airwaves --web` runs the radio with no terminal keyboard controls and serves a page that any browser on your network can use.

This interface is far more user friendly if you aren't fond of the command line. It works equally well on mobile devices, and it lets you run Airwaves on a home server or a Raspberry Pi and listen however (and from wherever) you want.

If you are running from source, make sure you grab the `web` extra (see Installing).

```
uv run airwaves 97.9 --web
```

`airwaves` prints the address to open, such as `http://192.168.1.20:8000`. Use `--web 8080` for another port. If the port is in use, `airwaves` prints an error and exits.

The page works like a radio's front panel, in that every command is both a button in the UI and a key when a keyboard is connected.

<img src="docs/images/web-phone.png" width="390" alt="The web page on a phone-sized screen, showing 93.3 MHz HD2 of 2, Oldies 92.7, and the song Stevie Wonder - Signed, Sealed, Delivered (I'm Yours). The buttons are in two columns, with Pause and Mute in a bar at the bottom.">

Short beeps play for key presses, while seeking, and at the end of a band. Settings (press S) turn each sound and spoken item on or off. The page speaks through a screen reader by default. If one is not running and you still want audio announcements, you can turn on Text to speech under Speech in Settings.

Here are the keys you can press and what they do:

| Key | Action |
| --- | --- |
| Space | Play or pause |
| Left, Right | Step down, step up |
| Shift+Left, Shift+Right (or Ctrl+Left, Ctrl+Right) | Seek to the previous or next station |
| Up, Down | Volume up, volume down |
| M | Mute or unmute |
| F | Type a frequency in MHz, or a GMRS channel from `g1` to `g22` |
| 1 to 0 | Tune to that preset. 0 is preset 10. |
| Shift+1 to Shift+0 | Save the station to that preset |
| B, Shift+B | Next band, previous band |
| D, Shift+D | Next and previous HD program. The first press checks for HD. |
| P | Presets. Delete clears the highlighted preset. You can also use the Clear button next to each preset. |
| O | Choose where the sound plays |
| I | Say what is playing |
| S | Settings |
| H | Help |

Escape goes back to the front panel from any other screen.

On a phone, open the page and add it to the home screen (in Safari, tap Share, then Add to Home Screen) to use it like an app.

Press O, or the Play on button, to choose where the sound plays:

* **Server speakers**: the sound card of the computer running `airwaves`. If "server speakers" is not listed, no soundcard was detected. Play, Mute, and the Up and Down keys then change the sound on that computer. Note that the radio starts paused by default.
* **This browser**: press Play to listen. Play, Mute, and the Up and Down keys then only change this browser. Several browsers can listen at once. On iPhone, iOS does not let a page set the volume. As such the volume slider is hidden unless you are listening on the server speakers or casting to another device on the network.
* **A Sonos or AirPlay speaker**: press Find Sonos and AirPlay speakers first. Needs the `sonos` or `airplay` extra. The panel shows a volume slider for the speaker.

<img src="docs/images/web-play-on.png" width="390" alt="The Play on screen on a phone-sized screen. It lists Server speakers, which is selected, This browser, and eight speakers found on the network: Bedroom, Kitchen, Living Room, and Office, each listed once as Sonos and once as AirPlay. Below the list is a button to find Sonos and AirPlay speakers.">

Anyone on your network can open the page. To ask for a password, add `--web-password PASSWORD`. Note that browsers currently send it without encryption. Any username should work.

With more than one dongle, choose one with `--device N`, counting from 1. `--sonos` and `--airplay` need a speaker name with `--web`. Messages that the page shows also print in the console.

### Using the receiver from another program

To use the receiver from your own Python code, see [docs/api.md](docs/api.md).

## License

GPL version 3 or later, because `airwaves` includes libnrsc5. The Windows, macOS, and Linux apps also include the [osmocom rtl-sdr](https://gitea.osmocom.org/sdr/rtl-sdr) dongle driver (GPL version 2 or later). See `LICENSE`.
