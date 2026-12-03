# Tetorica MEA8000 Synth

A Tauri desktop edition of the speech synthesizer. Play the keyboard, edit speech frames, or use JavaScript to schedule amplitude and formant changes. The chip runs in a local AudioWorklet. The editable Web release is included in `dist/` and bundled under `source/`. The plain text editor works offline. Monaco loads from a CDN.

## Development

Install Node.js 22+, Python 3.11+, Rust and the [Tauri prerequisites](https://tauri.app/start/prerequisites/).

```sh
npm ci
npm test
npm run dev
```

## Build

For a local unsigned macOS app, run `npm run build -- --no-sign --bundles app -- --locked`. For signed Intel and Apple Silicon DMGs, install both Rust targets, configure your Developer ID certificate and notarization credentials, then run `sh deploy_mac.sh`.

The Build Desktop GitHub Actions workflow builds installers for Windows, Linux and macOS on manual dispatch or a v-prefixed tag. Download the artifacts from the workflow run.

## Update the Web snapshot

```sh
npm run import:release -- ../../release/tetorica_mea8000_synth_0.1.0_itch.zip --version 0.1.0
```

The import pins the archive and file hashes in `release.lock.json`. Dev and build verify those hashes. To keep intentional local edits under `dist/`, run `npm run record:edits`. See [the Synth guide](dist/synth-mea8000/README.md) for controls and examples.
