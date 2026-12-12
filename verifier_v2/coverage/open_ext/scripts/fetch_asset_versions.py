"""(Copied from predicate_training_pilot/scripts/fetch_asset_versions.py; multi-member variant.) Range-read one object's encrypted USD out of archived asset zips (no full download) and md5 it, to find
which archived asset build matches a recording's `expected_file_hash` (md5 of the encrypted file,
OmniGibson usd_object.check_hash)."""
import hashlib, os, sys, zipfile
import io
import requests


class RangeFile(io.RawIOBase):
    """Seekable read-only view of a remote file via HTTP Range requests (CDN URL resolved once)."""

    def __init__(self, url, headers):
        r = requests.head(url, headers=headers, allow_redirects=False)
        self.url = r.headers.get("location", url)
        self.size = int(requests.head(self.url, allow_redirects=True).headers["content-length"])
        self.pos = 0

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def readinto(self, b):
        n = min(len(b), self.size - self.pos)
        if n <= 0:
            return 0
        data = requests.get(self.url, headers={"Range": f"bytes={self.pos}-{self.pos + n - 1}"}).content
        b[: len(data)] = data
        self.pos += len(data)
        return len(data)

REV = sys.argv[1]  # zipped-datasets revision
member_suffixes = sys.argv[2].split(",")  # comma-separated, e.g. objects/fridge/dszchb/usd/dszchb.encrypted.usd,...
out_dir = sys.argv[3]
zips = sys.argv[4:]
tok = open(os.path.expanduser("~/.cache/huggingface/token")).read().strip()
for z in zips:
    url = f"https://huggingface.co/datasets/behavior-1k/zipped-datasets/resolve/{REV}/{z}"
    f = io.BufferedReader(RangeFile(url, {"Authorization": f"Bearer {tok}"}), buffer_size=2**20)
    with zipfile.ZipFile(f) as zf:
        names = [n for n in zf.namelist() if any(n.endswith(s) for s in member_suffixes)]
        for n in names:
            data = zf.read(n)
            out = os.path.join(out_dir, z.replace(".zip", "") + "__" + os.path.basename(n))
            open(out, "wb").write(data)
            print(z, n, len(data), "md5", hashlib.md5(data).hexdigest(), "->", out, flush=True)
        if not names:
            print(z, "member not found")
