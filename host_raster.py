"""Assemble scanner raster rows for host-side inspection."""

from enum import Enum


class PixelFormat(Enum):
    GRAY8 = (1, b"P5")
    RGB24 = (3, b"P6")


class RasterCapture:
    def __init__(self, width: int, height: int, format: PixelFormat, *, byte_budget: int):
        if any(type(value) is not int or value <= 0 for value in (width, height, byte_budget)):
            raise ValueError("dimensions and byte budget must be positive integers")
        if not isinstance(format, PixelFormat):
            raise ValueError("unsupported pixel format")
        channels, self._magic = format.value
        self._width = width
        self._height = height
        self._stride = width * channels
        if self._stride * height > byte_budget:
            raise ValueError("capture exceeds the host byte budget")
        self._pixels = bytearray()
        self._next_row = 0

    def append_row(self, index: int, pixels: bytes) -> None:
        if type(index) is not int or index != self._next_row or index >= self._height:
            raise ValueError("unexpected raster row index")
        if not isinstance(pixels, bytes) or len(pixels) != self._stride:
            raise ValueError("raster row has the wrong byte count")
        self._pixels.extend(pixels)
        self._next_row += 1

    def netpbm(self) -> bytes:
        if self._next_row != self._height:
            raise ValueError("capture is incomplete")
        dimensions = f"{self._width} {self._height}\n255\n".encode("ascii")
        return self._magic + b"\n" + dimensions + self._pixels
