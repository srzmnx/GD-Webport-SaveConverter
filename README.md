# GD Webport Save Exporter

Converts your desktop **Geometry Dash** save files into a single JSON file that can be imported into the **Geometry Dash Webport** build.

This is a companion tool for [Ale7208/Geometry-Dash-webport](https://github.com/Ale7208/Geometry-Dash-webport). The webport itself is the work of its original author; this repo only handles save conversion.

## What it does

The script reads the two main save files from your Windows install:

|File|Contents|
|---|---|
|`CCGameManager.dat`|Icons, colors, stats, achievements, settings, keybinds, cached data|
|`CCLocalLevels.dat`|Your locally created levels|

It prepares them for the webport and writes one importable file:

```
%USERPROFILE%\Downloads\ExportedBase64\gd-webport-save.json
```

## Requirements

- Windows with Geometry Dash installed (save folder at `%localappdata%\GeometryDash`)
- Python 3.8+
- No third-party packages

## Usage

1. Close Geometry Dash so the save files are fully written.
2. Run:
    
    ```
    python convert.py
    ```
    
3. Open the webport and choose **Import progress**.
4. Select `gd-webport-save.json` and confirm.

The import **replaces** the webport's current save, so export a backup from the webport first if you want to keep it.

## Configuration

Set at the top of the script:

|Option|Default|Description|
|---|---|---|
|`TRIM_CACHES`|`True`|Empties the downloaded online-level caches (`GLM_03`, `GLM_10`) inside `CCGameManager.dat`.|
|`save_dir`|`%localappdata%\GeometryDash`|Where to read the save files from.|
|`output_dir`|`~/Downloads/ExportedBase64`|Where the JSON is written.|

### Why trim caches?

The online-level caches can make up most of a save. In one real save they were about 11.7 MB of a 12.7 MB file. The game re-downloads them as needed, so removing them loses nothing. Icons, colors, stats, achievements, keybinds, custom objects and local levels are all kept.

A full-size save becomes a base64 string of around 16 MB. The webport's import validation does not handle strings that large and reports **"Invalid or incompatible file."** With caches trimmed, the same save is under 2 MB and imports normally. If your save is small, or your webport build handles large files, set `TRIM_CACHES = False` to keep everything.

## Output format

```json
{
  "app": "GeometryDashWebport",
  "version": 1,
  "exportedAt": "2026-12-02T00:04:21.433Z",
  "files": {
    "CCGameManager.dat": "<base64>",
    "CCLocalLevels.dat": "<base64>"
  }
}
```

- `app` and `version` must match exactly, or the webport rejects the file.
- `files` must contain exactly the two entries above.
- Each value is standard base64 (`+`, `/`, `=` padding) of the save file's bytes.
- The JSON is written compactly, with no extra whitespace.

## How it works

Desktop GD save files are layered:

```
plist XML → gzip → base64 (URL-safe) → XOR every byte with 11
```

For each file, the script:

1. **Decrypts:** XOR 11, converts URL-safe base64 to standard, base64-decodes, then gunzips to the XML.
2. **Normalizes encoding:** converts any stray Windows-1252 bytes (for example `«` in a song name) to valid UTF-8, so the XML is clean.
3. **Trims caches** (if `TRIM_CACHES` is on): replaces `GLM_03` and `GLM_10` with empty dictionaries by tracking nested `<d>` tags, so the surrounding XML stays valid.
4. **Re-encrypts:** gzip, URL-safe base64, XOR 11. This is the same format the game itself writes.
5. **Wraps:** base64-encodes the result and stores it in the JSON under the file's name.

The webport stores these same encrypted bytes internally and lets the game decrypt them when it starts, so the output matches what the webport's own **Export** produces.

## Troubleshooting

|Symptom|Likely cause|
|---|---|
|`Warning: <file> was not found`|Wrong `save_dir`, or GD has never created that file. The output will contain an empty string for it and the import will fail.|
|"Invalid or incompatible file."|The file is too large for the webport. Make sure `TRIM_CACHES = True`.|
|"Unsupported save format."|The JSON's `app` or `version` was edited or is wrong.|
|"Invalid save files."|`files` doesn't contain exactly `CCGameManager.dat` and `CCLocalLevels.dat`.|
|"Invalid Base64."|The file was modified after export. Re-run the script.|

## Notes

- The script only reads your save files. It never modifies them.
- Keep a copy of your original `.dat` files before experimenting.
- Not affiliated with RobTop Games.
- Built for [Geometry-Dash-webport](https://github.com/Ale7208/Geometry-Dash-webport); see that repo for the webport itself.