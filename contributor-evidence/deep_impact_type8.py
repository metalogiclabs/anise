"""Internal experiment: select a real archive SPK and compare three Type 8 states."""
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import struct
import subprocess
import sys
from urllib.parse import urljoin, urlparse

import numpy as np
import requests
import spiceypy as spice

URL = "https://naif.jpl.nasa.gov/pub/naif/pds/data/di-c-spice-6-v1.0/disp_1000/data/spk/"
ROOT = Path("/tmp/deep-impact")
ROOT.mkdir(exist_ok=True)
RECEIPT = ROOT / "receipt.json"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href", "")
            if href.lower().endswith(".bsp"):
                url = urljoin(URL, href)
                if url.startswith(URL) and urlparse(url).netloc == urlparse(URL).netloc:
                    self.links.append(url)


def save(result):
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2), flush=True)


def select():
    index = requests.get(URL, timeout=60)
    index.raise_for_status()
    links = Links()
    links.feed(index.text)
    checked = []
    for url in sorted(set(links.links))[:24]:
        try:
            with requests.get(url, stream=True, timeout=60) as response:
                response.raise_for_status()
                if int(response.headers.get("Content-Length", "0")) > 64 * 1024**2:
                    continue
                header = response.raw.read(1024)
                if header[88:96] != b"BIG-IEEE":
                    continue
                if header[:8] != b"DAF/SPK ":
                    continue
                first = struct.unpack_from(">I", header, 76)[0]
                if not 2 <= first <= 64:
                    continue
                response.raw.read((first - 2) * 1024)
                summary = response.raw.read(1024)
                count = int(struct.unpack_from(">d", summary, 16)[0])
                if not 0 <= count <= 25:
                    continue
                if not any(
                    struct.unpack_from(">i", summary, 24 + i * 40 + 28)[0] == 8
                    and struct.unpack_from(">i", summary, 24 + i * 40 + 24)[0] == 1
                    for i in range(count)
                ):
                    continue
            original = ROOT / "original.bsp"
            little = ROOT / "little.bsp"
            with requests.get(url, stream=True, timeout=60) as response:
                response.raise_for_status()
                total = 0
                with original.open("wb") as out:
                    for chunk in response.iter_content(1024 * 1024):
                        total += len(chunk)
                        if total > 64 * 1024**2:
                            raise ValueError("fixture exceeds experiment budget")
                        out.write(chunk)
            little.unlink(missing_ok=True)
            subprocess.run(["/tmp/bingo", str(original), str(little)], check=True, timeout=120)
            assert original.read_bytes()[88:96] == b"BIG-IEEE"
            assert little.read_bytes()[88:96] == b"LTL-IEEE"
            handle = spice.dafopr(str(little))
            try:
                spice.dafbfs(handle)
                while spice.daffna():
                    dc, ic = spice.dafus(spice.dafgs(), 2, 6)
                    target, center, frame, kind = map(int, ic[:4])
                    if kind != 8 or frame != 1 or dc[1] - dc[0] < 8:
                        continue
                    epochs = [float(round(dc[0] + (dc[1] - dc[0]) * f)) for f in (0.25, 0.5, 0.75)]
                    result = {
                        "source": url, "original_sha256": hashlib.sha256(original.read_bytes()).hexdigest(),
                        "bingo_sha256": hashlib.sha256(little.read_bytes()).hexdigest(),
                        "target": target, "center": center, "frame": frame, "type": kind,
                        "epochs": epochs, "status": "selected", "checked": checked,
                    }
                    save(result)
                    return
            finally:
                spice.dafcls(handle)
        except Exception as exc:
            checked.append({"url": url, "error": repr(exc)})
    save({"status": "no eligible Type 8 kernel", "checked": checked, "links": len(links.links)})
    raise RuntimeError("No qualifying Deep Impact Type 8 fixture")


def compare():
    from anise import Almanac
    from anise.astro import Frame
    from anise.time import Epoch

    result = json.loads(RECEIPT.read_text())
    target, center, frame = (result[k] for k in ("target", "center", "frame"))
    original, little = ROOT / "original.bsp", ROOT / "little.bsp"
    spice.furnsh(str(little))
    try:
        foreign = Almanac(str(original))
        native = Almanac(str(little))
        rows = []
        for et in result["epochs"]:
            found = spice.spksfs(target, et, 256)
            _, segment = found[:2]
            _, descriptor = spice.dafus(segment, 2, 6)
            assert list(descriptor[:4]) == [target, center, frame, 8]
            expected, _ = spice.spkgeo(target, et, "J2000", center)
            epoch = Epoch.from_et_seconds(et)
            for label, almanac in (("big", foreign), ("little", native)):
                orbit = almanac.translate_geometric(Frame(target, frame), Frame(center, frame), epoch)
                observed = np.concatenate([orbit.radius_km(), orbit.velocity_km_s()])
                error = np.abs(observed - expected)
                tolerance = 8 * np.finfo(float).eps * np.maximum(np.abs(expected), 1.0)
                rows.append({
                    "order": label, "et": et, "expected": expected.tolist(),
                    "observed": observed.tolist(), "abs_error": error.tolist(),
                    "pass": bool(np.all(error <= tolerance)),
                })
        result["comparisons"] = rows
        result["tolerance"] = "8 float64 eps * max(abs(reference component), 1)"
        result["status"] = "pass" if all(r["pass"] for r in rows) else "fail"
        save(result)
        assert result["status"] == "pass"
    finally:
        spice.kclear()


if __name__ == "__main__":
    select() if sys.argv[1] == "--select" else compare()
