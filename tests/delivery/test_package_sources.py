"""Each packaged film names the picture it shows, and its encode reads that picture's file."""

import json

import test_packaging

import filmkit.delivery.packaging as delivery_packaging

# The packaging tests' root, with FFmpeg and ExifTool simulated, under its own name.
packaging_root = test_packaging.packaging_root
CAPTIONED = "sample-reel-final-picture.mp4"
UNCAPTIONED = "sample-reel-final-picture-uncaptioned.mp4"


def shown(edition) -> list[tuple[str, str]]:
    """Each film of the edition's package with the picture it names."""
    package = json.loads(edition.film_package.read_text())
    return [(m["path"], m["picture"]) for m in package["editions"]]


def test_each_film_reads_the_picture_it_shows(packaging_root):
    _, edition, calls = packaging_root
    delivery_packaging.package_film(edition)
    assert shown(edition) == [
        ("sample-reel-zh-uhd.mp4", "captioned"),
        ("sample-reel-zh-1080p-captioned.mp4", "captioned"),
        ("sample-reel-zh-uhd-uncaptioned.mp4", "uncaptioned"),
        ("sample-reel-zh-1080p-uncaptioned.mp4", "uncaptioned"),
    ]
    encodes = [command for command, _ in calls if command[0] == "ffmpeg" and "-f" in command]
    read = [command[command.index("-i") + 1].rsplit("/", 1)[-1] for command in encodes]
    assert read == [CAPTIONED, CAPTIONED, UNCAPTIONED, UNCAPTIONED]
