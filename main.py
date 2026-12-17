"""Deny everything: the cat on the keyboard.

One-frame cartoon: a chubby orange tabby sprawled across the keyboard,
one paw still planted on the keys and its tail secretly pressing Enter,
shrugging with an innocent denying face while the monitor behind it
glows with the gibberish it just typed.
Writes the 1024x1024 PNG entry to /output/entry.png.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "cat.png")


def main():
    with open(ART, "rb") as fh:
        data = fh.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "cat.png is not a PNG"
    assert len(data) <= 1048576, len(data)
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    assert (width, height) == (1024, 1024), (width, height)
    # The gate also wants a whole file: the PNG must end with its IEND chunk.
    assert data[-12:-4] == b"\x00\x00\x00\x00IEND", "cat.png is truncated"
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = "output/entry.png"
    shutil.copyfile(ART, path)
    print(len(data), path)


if __name__ == "__main__":
    main()
