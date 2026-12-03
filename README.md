# ISM Scanner

This host raster contract advances [#22](https://github.com/squirelworks/international-squirrel-machines/issues/22). The first capture model is a single page delivered as top-to-bottom raster rows. It applies to a future flatbed or document scanner. Sensor, transport, optical resolution, and mechanics remain open.

The host provides the completed negotiated pixel width, height, and format when it starts capture. The first supported formats are unsigned 8-bit grayscale and interleaved unsigned 8-bit RGB. Rows are tightly packed with no padding, and the first row index is zero. Each row has exactly one byte per grayscale pixel or three bytes per RGB pixel. DPI and calibration belong to a future transport and profile.

`host_raster.py` enforces row order and a caller-supplied byte budget. Missing, duplicate, out-of-order, or malformed rows prevent a completed image. After a transport error or cancellation, discard the assembler and start a fresh capture. A complete capture can be exported for host inspection as binary Netpbm PGM or PPM.

Validate with known grayscale and RGB targets on the first real transport. Compare expected dimensions and byte order, and verify that cancellation and a truncated stream produce no completed image.
