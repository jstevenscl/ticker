# Ticker

![Version](https://img.shields.io/badge/version-0.7.02-blue)

A [Dispatcharr](https://github.com/Dispatcharr/Dispatcharr) plugin that injects dynamic text overlays into IPTV channels via FFmpeg. Ticker clones the channel's existing stream profile, injects overlay parameters, and restores the original profile on disable — the source profile is never modified.

Ticker uses Dispatcharr's [`{channelId}` stream profile token](https://github.com/Dispatcharr/Dispatcharr/issues/1252) to share **one** stream profile across every channel using the same overlay type and base profile, instead of cloning one profile per channel. There is nothing to configure.


## Which version do I need?

| Your Dispatcharr | Use Ticker | Documentation |
|---|---|---|
| **0.34.0 or newer** | **0.7.x** (current) | This page and the [User Guide](docs/USERGUIDE.md) |
| 0.33.x or older | 0.5.x (legacy — bug fixes only) | [Legacy documentation](https://github.com/jstevenscl/ticker/tree/legacy-0.5) |

Dispatcharr 0.34 introduced the plugin format Ticker 0.6 is built on, so 0.6 cannot be installed on 0.33 or older. On an older Dispatcharr, open Ticker in **Find Plugins** and choose a 0.5.x version from the version picker.

**Upgrading from 0.5.x on Dispatcharr 0.34+?** Update from the plugin page. Your settings and running tickers are kept, and the group and league settings convert to the new pickers automatically.

## What's new in 0.7.02

- **Lineup renames no longer need a Ticker update.** Ticker now downloads its list of old and renamed channel names automatically (and falls back to the copy built in if it can't), so channels matched by an old name keep working after SiriusXM changes its lineup.

## What's new in 0.7.01

- **Updated for the Dec 28 SiriusXM lineup change.** The holiday channels are gone and several channels moved back to their regular numbers (for example Prime Country is on 58 again). Hallmark Radio, The Kelly Clarkson Connection and Fallon Holiday Seasoning are now SiriusXM 300, 12 and 14, and KILT Houston is KIKK Houston. Run **Check Lineup** to update your channels.

## What's new in 0.7.00

- **Much faster song updates.** A new song usually reaches the overlay within about 20 seconds.
- **Check Lineup / Apply Lineup Changes.** See which channel names and numbers are out of date, then update them in one step.
- **Channels To Leave Alone**, so your own naming choices are never touched.
- Channel setup actions now respect your edits on auto-synced channels, and newly enabled channels are picked up right away.

---

## Screenshots

<table>
<tr>
<td><img src="docs/screenshots/plugin-page.jpg" alt="The Ticker plugin page: actions on the left, collapsible settings sections on the right" width="420"></td>
<td><img src="docs/screenshots/actions-manage.jpg" alt="Manage actions, including Migrate Storage and Migrate to Shared Profiles" width="420"></td>
</tr>
<tr>
<td><img src="docs/screenshots/shared-profile-detail.jpg" alt="A shared stream profile using the {channelId} token" width="420"></td>
<td><img src="docs/screenshots/nowplaying-live-overlay.jpg" alt="Now Playing overlay rendering live on a channel" width="420"></td>
</tr>
<tr>
<td colspan="2"><img src="docs/screenshots/lineup-check.jpg" alt="The Lineup Check report listing channel names and numbers to update" width="640"></td>
</tr>
</table>

---

## Features

**Satellite Radio Now Playing**
- Auto-maps Dispatcharr channels to satellite radio stations
- Fast updates: the now-playing data refreshes every 5 seconds, with a backup feed if the main one stops
- Displays artist, song title, and channel name as a live-updating overlay
- Audio-only channels receive an injected 1280x720 black video background — **the base profile must be genuinely audio-only (no `-c:v`/`-vcodec` flag, not even `-c:v copy`)** or the overlay will never render. See [Your base profile must be genuinely audio-only](docs/USERGUIDE.md#your-base-profile-must-be-genuinely-audio-only) in the User Guide.
- On-Demand mode (default): overlay activates when a viewer tunes in, restores to passthrough when idle
- Always On mode: overlay profile assigned permanently at enable time — no restart on connect, recommended for players sensitive to mid-stream restarts (e.g. Plex). On Dispatcharr v0.29.0+, every channel sharing the same base profile uses **one shared stream profile** regardless of lineup size. On older Dispatcharr versions, Ticker falls back to **one cloned stream profile per enabled channel** — see [Shared vs. per-channel stream profiles](docs/USERGUIDE.md#shared-vs-per-channel-stream-profiles) in the User Guide. No performance impact either way — FFmpeg only runs while a channel is actively connected, regardless of how many profiles exist.

**Lineup Check**
- Reports outdated channel names and numbers, and stations added, removed, renamed or renumbered
- Changes nothing until you run Apply Lineup Changes, and skips any channel you tell it to leave alone

**Satellite Radio EPG** (Fill EPG action in Satellite Radio Channel Setup)
- Sports channels: real game-by-game listings (matchups, races, events), refreshed every 4 hours
- Most other named channels (music, talk, news, comedy): real show lineup — actual program names and air times pulled from SiriusXM's own published schedules, refreshed daily — instead of one generic all-day block
- Channels with no published schedule fall back to a single all-day block automatically, same as before this existed

**EAS/JAS Weather Alerts — USA (NOAA/NWS)**
- Monitors NOAA/NWS for active weather alerts in your configured zones
- Automatically activates a full-width broadcast-style alert bar when an alert fires
- Scrolling crawl with alert details, colored severity label, and optional attention tone
- When multiple alert types are active, the label shows the most severe event and the crawl lists all of them
- Profile switches back to normal passthrough the moment the alert clears
- Attention tone (853+960 Hz EAS dual tone) repeats at a configurable interval
- Co-arms with Now Playing, Custom Text, and Sports Ticker — EAS takes precedence when an alert fires and the previous ticker resumes when it clears
- Test EAS Alert action to verify your overlay without waiting for a real alert

> **JAS — jesmannstl Alert System.**
> Dedicated to jesmannstl, a weather fanatic and beloved member of the Dispatcharr community.
> Every alert that fires is a reminder of him. Rest in peace.

**Weather Canada Alerts (Environment Canada)**
- Monitors Environment Canada for active alerts in your configured city IDs
- Same broadcast-style overlay as NWS — full-width alert bar, colored severity label, scrolling crawl
- NAAD attention signal (Canadian alerting tone) plays at the configured interval during active alerts
- Severity mapped to Canada's color system: Yellow (Watch/Moderate), Orange (Warning/Severe), Red (Emergency/Extreme)
- Bilingual area names — alert location displayed in English or French based on your language setting
- Can run simultaneously with NWS EAS — independent channel targeting for each source
- Separate city lookup action: enter a city name or province code to find your city IDs

**Custom Text**
- User-defined static or scrolling text overlay on any channel
- Configurable position (top or bottom), display timing, and style
- On-Demand mode: overlay fires when text is set, disappears when text is cleared

**Sports Ticker**
- Live scores from the ESPN API across 26 leagues and NASCAR
- Scrolling or static ticker at the top or bottom of the screen — live games shown first
- Smart trigger modes: Always On, Active Games Only, or Favorite Teams Only
- Active Games Only: ticker fires automatically when a live game is in progress, clears when all games end
- Favorite Teams Only: ticker fires only when your specified teams are playing
- Static mode: centered fixed text — ideal when showing one or two teams via Favorite Teams

---

## How On-Demand Mode Works

Every overlay type in Ticker supports an on-demand mode, which keeps your channels on normal passthrough until there is actually something to show. No re-encoding, no CPU overhead, no unnecessary profile clones — until the trigger condition is met.

### Sports Ticker

You can set the sports ticker to only display when there is actually a live game happening. If you have MLB enabled, every time there is a live MLB game on, the ticker automatically appears on any channel you are actively watching. The moment all the games end, the ticker disappears and your channel goes back to normal.

If you only care about a specific team, you can set a Favorite Teams filter. Put in the Astros and the ticker will only ever appear when the Astros are playing — not during any other game, only Houston. The moment that game ends it goes away until the next time they take the field.

If you are using Favorite Teams and only following one or two teams, you can set the Ticker Style to **Static** — the score sits centered and fixed on screen rather than scrolling. Keep Scrolling if you have multiple leagues or teams enabled, since long content will be cut off in Static mode.

### Satellite Radio Now Playing

Ticker does not do anything to a channel until someone actually starts watching it. The moment a viewer tunes in, the Now Playing overlay activates — showing the current artist, song title, and channel name. If nobody has been watching for about 30 seconds, it quietly switches back to normal passthrough until the next time someone tunes in.

This matters a lot if you have a large satellite radio lineup. Instead of re-encoding hundreds of channels around the clock whether anyone is watching or not, Ticker only runs the overlay on the channels that are actually being watched right now. FFmpeg only runs while a channel is actively connected either way — the trigger mode doesn't change that.

Switching a channel's stream profile always requires a brief restart to take effect. On-demand mode does this the moment a viewer connects, which most players handle fine — but some (Plex is a known example) are sensitive to a restart landing mid-connect. If you're seeing playback issues on first tune-in with a specific player, switch that channel's Trigger Mode to **Always On**: the overlay profile is assigned before anyone ever connects, so there's nothing to restart.

### Custom Text

Nothing happens until you give it something to display. You enable it on a channel and the channel stays completely normal until you go to Update Custom Text, type your message, and run the action — at that point the overlay appears. When you want it gone, clear the text field and run Update Custom Text again. Ticker removes the overlay and puts the channel back to passthrough instantly.

### EAS Weather Alerts

Your channel runs 100% normally at all times. Ticker sits quietly in the background watching the NWS API for your configured zone codes — no overlay, no extra encoding, nothing. The moment an actual weather alert goes active for your zone, Ticker automatically switches the channel to the EAS overlay: scrolling alert bar, severity label, and attention tone if configured. The second that alert clears on the NWS side, your channel goes silently back to normal. Completely automatic, start to finish.

Lower-severity alerts don't have to scroll nonstop for their entire duration — a per-severity **Display Interval** lets a Moderate alert (e.g. a Heat Advisory) flash on screen every so often instead of staying up continuously, while Severe/Extreme alerts can stay constant. See [Shared EAS Settings](docs/USERGUIDE.md#shared-eas-settings) in the User Guide.

---

## Upgrading from Tickarr

Ticker was renamed from **Tickarr** in v0.5.00 — a full rebrand, not a fork, but Dispatcharr treats it as a brand-new plugin (different plugin key and data directory), so an in-place update does not carry your configuration over automatically. If you still have the old Tickarr plugin installed alongside Ticker, run **Actions → Migrate from Tickarr** once: it imports Tickarr's channel configuration, moves active overlays onto new Ticker-managed stream profiles, and — if nothing fails — cleans up Tickarr's leftover data and profiles so uninstalling the Tickarr plugin is the only step left. See [Upgrading from the old Tickarr plugin](docs/USERGUIDE.md#upgrading-from-the-old-tickarr-plugin) in the User Guide for details.

## Requirements

- Dispatcharr v0.34.0 or later (see [Which version do I need?](#which-version-do-i-need) for older Dispatcharr versions). Ticker uses a single shared stream profile per overlay type instead of cloning one per channel (see [Screenshots](#screenshots) above). If you enabled tickers before upgrading, run **Actions → Migrate to Shared Profiles** once to move them onto shared profiles.
- Redis (used by Dispatcharr — standard in all installs)
- FFmpeg in the Dispatcharr container (standard in all installs)
- Channels must have an FFmpeg-based stream profile assigned — **Proxy** and **Redirect** profiles bypass FFmpeg and cannot be used with any Ticker overlay. See [Before You Start](docs/USERGUIDE.md#before-you-start--universal-requirements) in the User Guide if affected channels are being skipped.

---

## Installation

1. Open Dispatcharr → **Plugins → Find Plugins**
2. Search for **Ticker** and install
3. Enable the plugin. Dispatcharr loads new plugin code right away, so no restart is needed
4. Configure your settings on the Ticker plugin page and click **Save**
5. Run the appropriate enable action for the overlay type you want

### Updating

Use **Plugins → My Plugins → Check for Updates**, then **Update** on Ticker. Dispatcharr loads the new code right away. Starting with **0.6.01**, Ticker keeps its data (channel configuration, caches and the overlay text files) in Dispatcharr's own per-plugin data directory instead of a `ticker_data` folder next to the plugin. If you're updating from 0.6.0 or earlier, Ticker moves your existing data across automatically and running streams keep playing. **Restart Dispatcharr once after the update** to finish the move (Ticker's stream profiles are repointed to the new location when it comes back up). See [Where Ticker keeps its data](docs/USERGUIDE.md#where-ticker-keeps-its-data) in the User Guide.

Dispatcharr will also ask you to confirm Ticker's permissions the first time you enable or update to 0.6.01: access to external network services, writing outside plugin storage, and use of the live-stream proxy. Ticker has always used these; 0.6.01 just declares them (see [Installation](docs/USERGUIDE.md#installation)).

---

## Quick Start

See the [User Guide](docs/USERGUIDE.md) for full setup instructions, settings reference, and troubleshooting.

---

## Action Button Colors

Each section of the Actions list has its own button color. Filled buttons activate or update; outline buttons remove, restore, or run a secondary utility.

| Color | Section |
|---|---|
| Cyan | Satellite Radio — Now Playing and Channel Setup |
| Orange | EAS / JAS Weather Alerts (USA — NWS) |
| Teal | Weather Canada Alerts (Environment Canada) |
| Blue | Custom Text |
| Green | Sports Ticker |
| Violet | Manage |
| Red | Global destructive — Disable All Tickers only |

---

## ESPN Team Reference

See [TEAMS.md](docs/TEAMS.md) for ESPN team abbreviations used by the Sports Ticker.
