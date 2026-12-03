# Tetorica MEA8000 Synth 0.1.0

Run `python3 -m http.server 8000` from this directory and open
http://localhost:8000/. Run the tests with Node.js 22 or later
using `node --test synth-mea8000/*.test.mjs`.
Edit the files directly, then reload the browser. No install or build step is required.
The root index opens the editable [Synth interface](synth-mea8000/index.html).
Edit [the speech renderer](synth-mea8000/voice.js) or the factory examples in
[synth-mea8000/project.js](synth-mea8000/project.js). Try
`/examples/scheduled-vowel.js` in Files for a timed voice example.
Monaco uses a CDN. The local text editor also supports Run, Apply and Stop.
To share your edit, zip the contents of this directory with index.html at the root.
Keep the included license notices with redistributed copies.

See [the Synth guide](synth-mea8000/README.md) for controls and examples.
