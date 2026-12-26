# Arturia KeyLab Essential mk3 Ã‚Â· RackForge controller

This repository owns the Arturia process driver, device protocol and package
manifest. RackForge owns the SMALL user interface and shared controller API.
Development currently uses a sibling checkout named **rackforge** with
Controller API 1.5. The Rust dependencies in driver/Cargo.toml point to that
checkout. RackForge can build its own bundled snapshot independently.

## Build and verify

Run these commands from the repository root using Rust 2024 and Python 3.11+.

    cargo test --locked --workspace
    cargo build --locked --release --bin rackforge-arturia-keylab-essential-mk3-driver
    python package_driver.py
    python snapshot.py

For a debug build, omit --release and use python package_driver.py --debug.
The packager verifies driver-info against the manifest, stamps a content
revision, and writes a platform-specific .rfcontroller directory under out/.
It does not install the package or touch a MIDI device.

## Device profiles

- Stock firmware uses little@1, the existing MIDI endpoint matchers and the
  original character display. The normal process-v1 service owns those ports.
- RackForge firmware 0.0.14 through 0.0.18 uses small@1 on the dedicated
  RackForge SMALL MIDI pair. The 61-key unit was tested with 0.0.17.
  The host runs the small-stdio command with private pipes and no console.
  Desktop sends frames, navigation feedback and an optional parameter poll.
  The driver owns page deltas, compression, lamp overrides, gestures and ADC
  calibration. Closing the input pipe ends the session.
- The four logical keys and encoder drive SMALL. Parameter changes use
  the existing map and stable source ID. Live sessions deliver keyboard notes on
  channel 1 and pad notes on channel 10 with their measured velocities.
  Pitch bend, modulation and calibrated sustain use the same musical path.
  The emulator stays silent. Use a calibrated pedal.txt beside
  the Desktop executable for the pedal. Raw mode disables CC64.

Desktop automatically connects each enabled SMALL package and starts in
Session. Controllers Ã¢â€ â€™ Package Ã¢â€ â€™ Display source changes the view without
interrupting the musical inputs. The gallery only isolates display gestures.
Close Desktop before using standalone MIDI diagnostics.
Panel, surface and pedal text overrides may sit beside rackforge.exe.

## Maintaining the bundled copy

Edit driver/ and controller/package/ here first. Run python snapshot.py
to compare against the sibling RackForge tree. Inspect local differences
before running python snapshot.py --export to update its source snapshot.
The exporter remaps Cargo and manifest paths, leaves unrelated files alone,
and reports stale files for manual review. Platform packaging scripts stay
local to each repository. Rebuild the bundled driver before building Desktop.

The API types and wire description live in RackForge under
crates/rackforge-controller-api/src/small.rs and docs/architecture/small-surfaces.md.
The firmware lab and physical captures are separate from this repository.
Never commit firmware binaries, captures or generated packages here.

## Mapping ownership

The package manifest owns the SMALL source identity, inherited stock
ports, legacy CC numbers and relative knob encoding. The driver returns
current CCs and pitch bend. RackForge resolves session overrides and
plugin maps. The optional desktop-compat feature builds only the stock LITTLE
fallback. The process driver supports USB and emulator sessions in either
build.

## Local emulator

Controller API 1.4 reads the emulator flag in the SMALL display table.
Desktop launches the installed driver with small-emulator-stdio. The
driver opens the lab peer on IPv4 loopback port 47861. The headless ARM
test can assign a temporary port using RACKFORGE_EMULATOR_PORT. Emulator
sessions never open MIDI devices. They share the frame encoder, gesture
decoder and parameter translation with the physical session.

## LIVE with RackForge firmware

Version 0.27.0 declares a LIVE layout independently of the PLAY plugin maps.
Enter a rack list, song, or setlist on SMALL. The eight pads follow the group
of eight containing the cursor. Blue means available, amber means preview,
green means active. A dark pad is silent. Tap a pad to preview, then press
the encoder or GO to activate a playable cue. Rewind and Forward browse
one step at a time. Bank cycles groups, including a short last group.
Hold Bank and turn the encoder to inspect the current group.

Faders 1–8 control temporary main-send levels. Cross the displayed mark to
pick up a level after loading a rack or switching banks. Knobs 1–8 control
pan. Part switches between sends 1–8 and 9–16. Hold Part for the list.
Knob 9 retains master volume. Fader 9 retains its existing assignments.
Explicit MIDI links for staged slots take priority over the default mix.

Play and Stop control the sequencer, not cue activation. Tap sets tempo.
Rec toggles MIDI capture on the focused lane and can start the transport.
It does not save an audio file. Bright green, white and red indicate
running, stopped and capture armed respectively. Loop and Metronome
remain unassigned. No firmware update is needed.

## Instrument controls with RackForge firmware

In Session with a compatible PLAY instrument, hold Bank to inspect the
current assignments and states. Turn the encoder or use Up and Down to
scroll. Release Bank to restore the previous screen. Tap a pad to edit the
sound directly. The header briefly shows the change. A short Bank tap
switches between notes and actions unless the mapping reserves pads for actions. The driver
tracks each press until its release. Local surface.txt bindings take priority.

### Program browser

Tap Prog in a Play instrument to browse its programs. Select a program to
return to the instrument Home or use Back to cancel. Prog glows dim cyan in Play and bright cyan in the program browser.
Holding Prog opens the same browser once, without invoking a plugin action.

### RF-Organ

RF-Organ starts on bank 1. Tap Bank to switch between two action banks.
Holding Bank shows only the active bank. Turn the encoder to browse all
its assignments without changing banks.

| Input | Bank 1 | Bank 2 |
| --- | --- | --- |
| Pad 1 | Leslie on/off · white | V1 |
| Pad 2 | Brake · red | V2 |
| Pad 3 | Chorale · blue / Tremolo · green | V3 |
| Pad 4 | Hold for Tremolo · violet | Upper scanner on/off |
| Pads 5–7 | Percussion on/off, harmonic, volume | C1, C2, C3 |
| Pad 8 | Decay | Lower scanner on/off |

Power and brake remember the last running speed. Pad 3 starts at Chorale
when stopped or bypassed. Pad 4 temporarily overrides the rotor while held.
Releasing it restores the underlying mode, including pedal changes made
during the hold. Selecting a mode explicitly takes priority over the hold.

Arp and Chord toggle the upper and lower scanner in either bank.
Scale cycles through Off, V1–V3 and C1–C3. The selected scanner mode
is audible on manuals whose scanner is enabled.

In Part A, Save synchronizes the nine physical faders to the editable
registration and returns to Preset. It does not write to disk. Prog is
reserved for program browsing in both parts.

Dim lights show available actions, brighter lights indicate focus, and
full brightness marks active settings. The LCD reports the exact state.
Tap Part to switch layers on release. Hold Part for the layer guide.
Scroll with the encoder or Up and Down. A single list pairs F1 with K1
through F9 with K9. Turning left from F1 takes you directly to K9.
Moving a fader or knob focuses its row and still operates the assigned
parameter. Releasing Part closes the guide without switching layers.
Cyan indicates A and
violet indicates B. RF-Organ assigns eight generator and rotor parameters
to the alternate faders and eight lower drawbars to the alternate knobs.
In A, all nine faders follow the upper drawbars from 16' through 1'.
Fader 9 keeps the upper 1' drawbar in B. Knob 8 controls Leslie amp drive in A and retains
its lower drawbar in B. Knob 9 controls master volume across instruments
and layers. Master pan has no default hardware assignment. The driver
starts in A on each new connection.

### RF-Concert Grand

Tap Bank to use the piano actions. Each color group follows one live
parameter. A continuous value between targets leaves the group dim.
Arp and Chord select the key action while preserving the current program.

| Input | Targets in physical order | Light |
| --- | --- | --- |
| Pads 1–4 | Warm 30%, Natural 44%, Bright 60%, Brilliant 75% | Amber |
| Pads 5–8 | Low lid 2.9°, short stick 12°, half lid 24.4°, full lid 45.8° | Cyan |
| Arp and Chord | Grand and upright action | Violet |

Part switches these eight pairs independently of the action guide.
The factory map provides A and the first eight faders on B. The driver
fills vacant B slots while preserving custom assignments.

| Pair | A fader | A knob | B fader | B knob |
| --- | --- | --- | --- | --- |
| 1 | Brightness | Hammer hardness | Felt | Action noise |
| 2 | Dynamics | Hammer mass | Bloom | Release noise |
| 3 | Decay | Detune | Clang | Pedal noise |
| 4 | Unison | Sympathy | Phantoms | Click colour |
| 5 | Air | Treble life | Prompt decay | Glide |
| 6 | Room size | Lid | Tail | High frequency floor |
| 7 | Mic distance | Room hardness | Board | Board damping |
| 8 | Width | Mic pattern | Thump | Damper grip |

### RF-5

Tap Bank to select actions. The eight pads follow the factory
switch order. Each oscillator can mix several waves. Turning off all the
waves for one oscillator silences that oscillator. Bright green lights
indicate enabled filter routes, even if their modulation amount is zero.

| Input | Function | Light |
| --- | --- | --- |
| Pads 1–2 | Oscillator A saw and pulse | Cyan |
| Pads 3–5 | Oscillator B saw, triangle and pulse | Amber |
| Pads 6–7 | Oscillator sync and unison | Violet |
| Pad 8 | Filter keyboard tracking | Green |
| Arp | Route Poly-Mod to the filter | Green |
| Chord | Route wheel modulation to the filter | Green |

Part B keeps the factory mixer faders and adds knobs for fine tuning
and modulation. Adjust cutoff and resonance with knobs 5 and 6 while
balancing oscillators A and B on faders 1 and 2. Part leaves pair 9
alone. Personal assignments take precedence.

| Pair | A fader | A knob | B fader | B knob |
| --- | --- | --- | --- | --- |
| 1 | Amp attack | A pulse width | A level | Vintage spread |
| 2 | Amp decay | B detune | B level | B frequency |
| 3 | Amp sustain | B frequency | Noise level | B detune |
| 4 | Amp release | Filter envelope amount | A frequency | A pulse width |
| 5 | Cutoff | Filter attack | B pulse width | Cutoff |
| 6 | Resonance | Filter decay | Poly-Mod B amount | Resonance |
| 7 | LFO frequency | Filter sustain | Wheel source mix | LFO frequency |
| 8 | Poly-Mod envelope amount | Filter release | Glide | Poly-Mod envelope amount |

### RF-106

All eight pads control the instrument immediately in Play. Hold Bank to
inspect their assignments and release it to return. A short tap leaves the
current controls unchanged. Pulse and saw can sound together.
Choose Chorus I or II directly. Press the selected chorus again to turn
it off. The Home indicator follows the confirmed chorus setting.

| Input | Function | Light |
| --- | --- | --- |
| Pads 1–2 | DCO pulse and saw | Cyan |
| Pads 3–4 | Chorus I and II | Violet |
| Pad 5 | PWM source | Cyan for LFO, dim for manual |
| Pad 6 | Filter envelope polarity | Amber for negative, dim for positive |
| Pad 7 | Amplifier mode | Green for gate, dim for envelope |
| Pad 8 | High-pass filter | Blue for bass boost, dim green for flat, amber for 2, red for 3 |
| Arp | Portamento switch | Blue |
| Chord | Voice allocation | Red for unison, dim green for Poly 1, violet for Poly 2 |

The following table shows the factory mapping. If learned controls take
over attack or decay, the controller can recover them on free knobs 2
and 4 in A. The corresponding knob and parameter must both be unassigned.
Layer B keeps the five factory performance faders. Its first four knobs
put the whole envelope together in either setup.

| Pair | A fader | A knob | B fader | B knob |
| --- | --- | --- | --- | --- |
| 1 | Attack | PWM | Portamento time | Attack |
| 2 | Decay | Sub level | Pitch bend to oscillator | Decay |
| 3 | Sustain | Noise level | Pitch bend to filter | Sustain |
| 4 | Release | Filter envelope amount | LFO trigger sensitivity | Release |
| 5 | Cutoff | LFO to filter | Tuning | Cutoff |
| 6 | Resonance | Filter key tracking | Sub level | Resonance |
| 7 | LFO rate | LFO delay | Noise level | LFO rate |
| 8 | LFO to oscillator | Amplifier level | Amplifier level | LFO to oscillator |

### RF-Musette

Tap Bank to select Actions. Part selects the bank for both the guide
and the first eight faders and knobs. Blue indicates A and violet B.
Outside Actions the pads play notes. The brightest register pad follows
the instrument. Switching banks leaves the sound unchanged, so a register
on the other bank has no active pad on this one.

| Input | A | B |
| --- | --- | --- |
| Pad 1 | Clarinet · cyan | Harmonium · green |
| Pad 2 | Celeste · violet | Violin · cyan |
| Pad 3 | Bassoon · amber | Tremolo · violet |
| Pad 4 | Bandoneon · amber | Musette · violet |
| Pad 5 | Cello · amber | Accordion · green |
| Pad 6 | Piccolo · cyan | Master · red |
| Pad 7 | Organ · green | Cycle seven bass registers |
| Pad 8 | Oboe · cyan | Key Touch · green |
| Arp | Cassotto · amber | Cycle seven microphone layouts |
| Chord | Free Bass · blue | Audience perspective · blue |

The two cycles show the current choice on the LCD and change hue with
the selection. Their default settings are dim. Microphone-specific
parameters take effect when their layout is in use. Personal mappings
take priority and knob 9 retains master volume.

| Pair | A fader | A knob | B fader | B knob |
| --- | --- | --- | --- | --- |
| 1 | Pallet opening | Bellows curve | Room level | Internal high-pass |
| 2 | Attack kick | Bellows ceiling | Room size | Clip-on high-pass |
| 3 | Pallet lift | Arm speed | Wall hardness | Treble spot distance |
| 4 | Pallet closing | Bellows leak | Stereo width | Bass spot distance |
| 5 | Pad seating | Bellows travel | Internal balance | ORTF height |
| 6 | Reed drift | Reversal time | Clip-on balance | ORTF pattern |
| 7 | Tremolo | Cassotto resonance | Spot ambience | Spaced pair spacing |
| 8 | Bellows volume | Cassotto Q | ORTF distance | Single mic distance |

### RF-7

Hold Bank for the guide. Part selects A (blue) or B (violet). The sixteen pad
assignments follow the RF-7 factory layout. Tapping Bank again returns the
pads to notes. Switching Part leaves the sound unchanged.

| Input | A · Operators and performance | B · Quick edits |
| --- | --- | --- |
| Pad 1 | Operator 1 | Transpose to −12 semitones · blue |
| Pad 2 | Operator 2 | Reset transpose · green |
| Pad 3 | Operator 3 | Transpose to +12 semitones · violet |
| Pad 4 | Operator 4 | Bend range · 2, 7, 12 semitones |
| Pad 5 | Operator 5 | Envelope time · 0.5×, 1×, 2× |
| Pad 6 | Operator 6 | Brightness · 0.6×, 1×, 1.4× |
| Pad 7 | Mono / Poly · amber when mono | Velocity depth · 0.5×, 1×, 1.5× |
| Pad 8 | Mod wheel target | LFO depth · zero or 0.3, violet |
| Arp | Glide time · zero or 50, green | Aftertouch target |
| Chord | Foot controller target | Breath controller target |

Cyan shows enabled operators. Switching off all six can silence the sound.
The modulation targets use blue for pitch, green for amplitude, violet for
both and amber for EG bias. A target requires a matching MIDI source and
nonzero range. Foot uses CC4, independent of the sustain switch on CC64.
Glide sets the time parameter. A separate CC65 switch can inhibit the glide.

The B quick edits follow live values. The default is dim. Bend uses blue,
violet and red. Pads 5–7 use blue, green and amber with cyan between stops.

| Pair | A fader | A knob | B fader | B knob |
| --- | --- | --- | --- | --- |
| 1 | Envelope time | Master tune | Pressure range | Pressure target |
| 2 | Velocity depth | Bend range | Breath range | Breath target |
| 3 | Wheel range | Breath range | Foot range | Foot target |
| 4 | Glide time | Foot range | Wheel range | Wheel target |
| 5 | Brightness | Breath target | LFO rate | Brightness |
| 6 | Pressure range | Pressure target | LFO depth | Envelope time |
| 7 | LFO rate | LFO delay | LFO delay | Velocity depth |
| 8 | LFO depth | Gain | Glide time | Bend range |

### RF-D

These RackForge stage mappings follow the two factory switch banks. Press
Bank for Actions. Part switches the pads, Arp, Chord and pairs 1–8 together.
Part is blue in A and violet in B. Knob 9 retains master volume.
Closing Actions returns the pads to notes.

| Input | A · Mixer and articulation | B · Modulation and tracking |
| --- | --- | --- |
| Pad 1 | Oscillator 1 · cyan | Oscillator modulation · violet |
| Pad 2 | Oscillator 2 · cyan | Oscillator 3 keyboard tracking · green |
| Pad 3 | Oscillator 3 · cyan | Filter tracking 1/3 · cyan |
| Pad 4 | Noise · amber | Filter tracking 2/3 · cyan |
| Pad 5 | External input · blue | White / pink noise · amber when pink |
| Pad 6 | Glide · green | LO output feedback · red |
| Pad 7 | Release uses decay · green | Hold S-Trigger · green |
| Pad 8 | Filter modulation · violet | Oscillator 3 range |
| Arp | Oscillator 1 wave | Oscillator 3 wave |
| Chord | Oscillator 2 wave | Voice mode · mono to six voices |

Waveform, range and voice selectors cycle through cyan, green, amber,
violet, blue and red in instrument order. The LCD names the current
selection. Enabled switches are bright. The two filter tracking switches
can be combined. Lower the external level before enabling feedback.

Hold B7 to assert the external trigger and release it to close the gate.
Switching Part, changing banks or disconnecting also releases it.
An encoder click on S-Trigger produces a short pulse.

| Pair | A fader | A knob | B fader | B knob |
| --- | --- | --- | --- | --- |
| 1 | Amp attack | Oscillator 1 level | Tune | Oscillator 1 range |
| 2 | Amp decay | Oscillator 2 level | Oscillator 2 frequency | Oscillator 2 range |
| 3 | Amp sustain | Oscillator 3 level | Oscillator 3 frequency | Oscillator 3 range |
| 4 | Contour amount | Noise level | Output level | Modulation mix |
| 5 | Cutoff | Filter attack | Headphone level | Velocity to loudness |
| 6 | Emphasis | Filter decay | Pitch CV | Pressure to filter |
| 7 | Glide time | Filter sustain | Filter CV | Cutoff |
| 8 | Modulation mix | External level | Loudness CV | Emphasis |

### RF-EPiano

Press Bank to use the pads as switches. Press it again to play notes.
Part changes banks without loading another program. Knobs 1–3 follow
the Home dials in both banks (Volume, Tremolo, Speaker). In B, faders
1–3 also reach those controls in the same order. Other strip assignments
are left alone.

| Input | A · Blue Part | B · Violet Part |
| --- | --- | --- |
| Pads 1–4 | Cyan · Tremolo 0, 25, 50, 65% | Green · Volume 50, 70, 80, 90% |
| Pads 5–8 | Amber · Speaker 0, 33, 67, 100% | Cyan · Tremolo 10, 35, 80, 100% |
| Arp | Cyan · Tremolo off / 50% | Same |
| Chord | Amber · Direct / full cabinet | Same |

Bright pads indicate exact stops. Arp and Chord stay bright at any
nonzero setting, including intermediate values set with a dial.
The level pads affect instrument volume only. Master level stays on knob 9.

### RF-Tines

Bank switches between notes and actions. Part switches the pads
and strips together. Arp selects the preamp in either layer. In A, the
second pad row and Chord follow the confirmed preamp, including changes
from a program recall. Changing depth leaves the vibrato switch alone.

| Input | A · Blue Part | B · Violet Part |
| --- | --- | --- |
| Pads 1–4 | Cyan · Bell 18, 26, 40, 60% | Amber · Hardness 22, 45, 60, 80% |
| Pads 5–8 · Passive | Amber · Bass Boost 0, 50, 85, 100% | Green · Sustain 30, 50, 65, 80% |
| Pads 5–8 · Console | Violet · Vibrato depth 20, 50, 75, 100% | Same sustain stops |
| Arp | Amber · Passive / violet · Console | Same |
| Chord · Passive | Cycle pickup model | Cycle pickup model |
| Chord · Console | Violet · Vibrato on/off | Cycle pickup model |

Pickup colors are blue for Production, cyan for Aperture and green for
Register Aperture. Bright pads identify the selected stops.

| Strip | A | B |
| --- | --- | --- |
| Faders 1–4 | Bass, Treble, Hammer, Tine | Hardness, Bell, Sustain, Dynamics |
| Faders 5–8 | Pole, Twist, Speed, Intensity | Distance, Alignment, Bass Boost, Gain |
| Knobs 1–4 | Hardness, Bell, Sustain, Dynamics | Hammer, Tine, Pole, Twist |
| Knobs 5–8 | Distance, Alignment, Bass Boost, Gain | Bass, Treble, Speed, Intensity |

### Hardware checks with RF-Organ

Desktop observed changes to all ten actions on the 61-key unit with
firmware 0.0.17 and driver 0.11.0. The first fader and knob switched
between upper 16′ and expression in A, and leakage and lower 16′ in B.
The operator saw blue in A and purple in B. The bright third pad matched
Chorale after the last rotor selection.

Two observations still need diagnosis.

- Repeated percussion toggles sometimes changed the apparent colors of
  unrelated lights, including Up even when using the central encoder.
  The driver test checks changes to the requested lamp table. It cannot
  confirm the light emitted by the device. Compare the firmware light
  readback with the requested table during a burst before attributing the
  symptom to the transport or LED hardware.
- Moving knob 1 alone produced occasional CC 99 events alongside CC 96.
  A subsequent pass produced only the intended events. Compare the raw
  encoder counters with decoded CCs before adding any filtering.
