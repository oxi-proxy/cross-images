"""Resolve matching, checksummed Darling archives for the ClashRS Dockerfile."""

import json
import re
import subprocess

BASE = "https://objectstorage.eu-frankfurt-1.oraclecloud.com/n/frkl6trjljgg/b/darlinghq/o/"
SUMS = re.compile(r"nightly/(\d{8})/darling-\1-([a-f0-9]{7,40})-SHA256SUMS")


def fetch(path):
    return subprocess.check_output(
        ["curl", "-fsSL", "--retry", "5", BASE + path], text=True
    )


def resolve(names, download):
    path = max(name for name in names if SUMS.fullmatch(name))
    date, commit = SUMS.fullmatch(path).groups()
    prefix = path.removesuffix("-SHA256SUMS")
    files = download(path).splitlines()
    values = {"DARLING_DATE": date, "DARLING_COMMIT": commit, "VERSION": f"{date}-{commit}"}
    for key, kind in (("HOST", "host-x86_64"), ("MACHO", "macho")):
        archive = f"{prefix}-{kind}.tar.xz"
        if archive not in names:
            raise ValueError(f"Missing {archive}")
        filename = archive.split("/")[-1]
        hashes = [line.split()[0] for line in files if line.split()[1:] == [filename]]
        if len(hashes) != 1 or not re.fullmatch("[a-f0-9]{64}", hashes[0]):
            raise ValueError(f"Missing, duplicate or invalid checksum for {filename}")
        values[f"DARLING_{key}_SHA256"] = hashes[0]
    return values


if __name__ == "__main__":
    listing = json.loads(fetch("?prefix=nightly/"))
    if listing.get("nextStartWith"):
        raise ValueError("Incomplete nightly listing")
    for key, value in resolve({obj["name"] for obj in listing["objects"]}, fetch).items():
        print(f"{key}={value}")
