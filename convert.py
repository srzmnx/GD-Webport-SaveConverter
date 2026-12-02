import base64, gzip, json, os, re
from datetime import datetime, timezone

# TRIM_CACHES empties the online level caches (GLM_03, GLM_10).
# They're re-downloaded by the game and make the file ~10x bigger.
TRIM_CACHES = True

save_dir = os.path.expandvars(r"%localappdata%\GeometryDash")
output_dir = os.path.join(os.path.expanduser("~"), "Downloads", "ExportedBase64")
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, "gd-webport-save.json")


def decrypt(raw: bytes) -> bytes:
    x = bytes(c ^ 11 for c in raw).rstrip(b"\0")
    x = x.replace(b"-", b"+").replace(b"_", b"/")
    x += b"=" * (-len(x) % 4)
    return gzip.decompress(base64.b64decode(x))


def encrypt(data: bytes) -> bytes:
    b = base64.b64encode(gzip.compress(data, 9)).replace(b"+", b"-").replace(b"/", b"_")
    return bytes(c ^ 11 for c in b)


def to_utf8(data: bytes) -> bytes:
    """Re-encode stray Windows-1252 bytes (e.g. '«' = 0xAB) as valid UTF-8."""
    s = data.decode("utf-8", errors="surrogateescape")
    s = "".join(
        bytes([ord(c) - 0xDC00]).decode("cp1252", errors="replace")
        if 0xDC80 <= ord(c) <= 0xDCFF else c
        for c in s
    )
    return s.encode("utf-8")


def blank_key(s: str, key: str) -> str:
    start = s.find(f"<k>{key}</k><d>")
    if start < 0:
        return s
    i = start + len(f"<k>{key}</k>")
    depth = 0
    for t in re.finditer(r"<d>|</d>|<d />", s[i:]):
        if t.group() == "<d>":
            depth += 1
        elif t.group() == "</d>":
            depth -= 1
            if depth == 0:
                return s[:i] + "<d />" + s[i + t.end():]
    return s


files_data = {"CCGameManager.dat": "", "CCLocalLevels.dat": ""}

for filename in files_data:
    filepath = os.path.join(save_dir, filename)
    if not os.path.exists(filepath):
        print(f"Warning: {filename} was not found in {save_dir}")
        continue
    with open(filepath, "rb") as f:
        data = to_utf8(decrypt(f.read()))
    if TRIM_CACHES and filename == "CCGameManager.dat":
        text = data.decode("utf-8")
        for key in ("GLM_03", "GLM_10"):
            text = blank_key(text, key)
        data = text.encode("utf-8")
    files_data[filename] = base64.b64encode(encrypt(data)).decode("ascii")

export_payload = {
    "app": "GeometryDashWebport",
    "version": 1,
    "exportedAt": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
    "files": files_data,
}

with open(output_path, "w", encoding="utf-8") as out:
    json.dump(export_payload, out, separators=(",", ":"))

print(f"Saved successfully to: {output_path}")
