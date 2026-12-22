# Arturia KeyLab Essential mk3 · RackForge controller

This repository owns the Arturia process driver, device protocol and package
manifest. RackForge owns the SMALL user interface and shared controller API.
Development currently uses a sibling checkout named **rackforge** with
Controller API 1.3. The Rust dependencies in driver/Cargo.toml point to that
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
- RackForge firmware 0.0.14 through 0.0.17 uses small@1 on the dedicated
  RackForge SMALL MIDI pair. The 61-key unit was tested with 0.0.17.
  The host runs the small-stdio command with private pipes and no console.
  Desktop sends frames, navigation feedback and an optional parameter poll.
  The driver owns page deltas, compression, lamp overrides, gestures and ADC
  calibration. Closing the input pipe ends the session.
- The four logical keys and encoder drive SMALL. Parameter changes use
  the existing map and stable source ID. Keyboard notes and pad strikes are
  drained for scanner health. Routing these as musical notes is separate work.

Use Settings → Screen → SMALL output in Desktop. Automatic chooses a single
eligible package. Choose the named driver if more than one is installed.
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
plugin maps. The optional desktop-compat feature builds the stock LITTLE
fallback and the local emulator transport for the bundled host.
