# Host scaffold migration

The pinned [source scaffold](https://github.com/squirelworks/international-squirrel-machines/tree/98f5c515602d6a5f3428cb543b7c2596f46ca887/scanner) contains host-side Python and design notes. Sensor, transport, optics and mechanics remain open.

The standalone initial commit preserves the exact source directory as the repository root. CI checks both original file hashes and reproduces binary PGM and PPM byte sequences and incomplete-raster rejection. Each successful run uploads `scanner-host-parity` with the two revisions, per-file SHA-256 digests and the outputs produced from each checkout.

From this repository's root, with the original repository checked out at the pinned revision, run:

```sh
python3 -B .github/verify_host_scaffold.py /path/to/original/scanner host-parity.json
```
