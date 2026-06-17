# Final Fantasy Pixel Remaster Save Pretty JSON

Decrypted Final Fantasy Pixel Remaster Save Files (PC and Playstation) are JSON files. <br>
While the raw JSON data is mostly human readable, every nested JSON node is stringified, making readability very difficult. <br>
The Games' save game loader parser is very sensitive: if the Save File does not conform exactly, games show an infinite loading screen. <br>

This repository provides a method to make the JSON more readable, to make it Pretty. <br>

## Why?

One the JSON is in a readable form, it is possible to make manual edits, such as to HP, MP, Gil, and other values. <br>
The Pretty JSON can then be re-wrapped back to the original format, making it ready for encryption. <br>

## How to Use

Storage is cheap, starting over is not. <br>
Always have a backup of your file. <br>

### Make Pretty

This script should be called against a decrypted Final Fantasy Pixel Remaster Save File.
See [Final Fantasy Pixel Remaster Save Decrypter](https://github.com/ReverseTelnet/final_fantasy_pixel_remaster_save_decrypter) for decryption scripts.

The original JSON file is preserved, and the Pretty JSON file is saved to the `json_pretty` folder. <br>
The output file has the suffix `_pretty` added to it. <br>
The Metadata Sidecar File is saved to the `json_pretty/meta_sidecar` folder. <br>
The sidecar file has the suffix `_meta` added to it. <br>

```shell
python make_pretty.py samples/ff3_pr/original/slot21.json

Reading   : samples/ff3_pr/original/slot21.json
Wrote     : json_pretty/slot21_pretty.json
Metadata  : json_pretty/meta_sidecar/slot21_meta.json
Unwrapped : 487 string fields
```

### Make Unpretty

This script should be called against the Pretty JSON file.
It looks for a Metadata Sidecar file of the same base name as the source file in the `json_pretty/meta_sidecar` folder.

Example:

- Filename: slot21_pretty.json
- Base Name: slot21
- Metadata file: slot21_meta.json

```shell
python make_unpretty.py json_pretty/slot21_pretty.json

Reading  : json_pretty/slot21_pretty.json
Metadata : json_pretty/meta_sidecar/slot21_meta.json
Wrote    : json_unpretty/slot21.json
```

## Prerequisites

This repository uses Python f-strings. <br>
You **must** be on Python 3.6 or later. <br>
Tested on Python 3.11.3 and Python 3.14.4. <br>
There are no third-party modules, so there is no `requirements.txt` file. <br>

## How Does It Work? - Make Pretty

Decrypted Final Fantasy Save Files are valid JSON, but some of the values are not plain strings. <br>
Instead, many values are entire JSON documents that have been serialized into a string. <br>
For example, a field might look like this in the raw file:

```json
{ "configData": "{\"difficulty\":3,\"perm_death\":false}" }
```

`buttonType` looks like a string, but it's actually JSON-inside-a-string. <br>
The inner content has been escaped.  Every `"` became `\"` so it could live safely inside the outer string. <br>
Some fields in the save are escaped multiple times (JSON-in-a-string-in-a-string). <br>

```json
{ "userData": "{\"corpsList\":\"{\\\"target\\\":
```

`make_pretty.py` walks every value in the JSON tree. <br>
When a string is encountered, it tries to `json.loads()` it. <br>
If that succeeds, the string was secretly JSON, so it replaces the string with the real parsed object and counts that as 1 layer. <br>
The script keeps trying this until it hits a string that's genuinely just a string.

Before:

```json
{ "configData": "{\"difficulty\":3,\"perm_death\":false}" }
```

After:

```json
{ "configData": { "difficulty": 3, "perm_death": false } }
```

### Metadata Sidecar File

This file records every field that was unwrapped (made pretty), and how many layers deep it was escaped. <br>

```json
{
    ".configData": 1,
    ".profile.statsBlob": 2
}
```

- .configData was escaped 1 time (JSON-in-a-string)
- .profile.statsBlob was escaped 2 times (JSON-in-a-string-in-a-string)
- The dot-separated path mirrors the key hierarchy in the JSON, and [0], [1] etc. are used for array items.

## How Does It Work? - Make UnPretty

This file does the exact reverse using the Metadata Sidecar File. <br>
For each path in the Sidecar File, it calls `json.dumps()` on the value that many times.<br>
This turns the Pretty Object back into an escaped string (or a doubly-escaped string, etc.). <br>
The result is that the the output matches the original format exactly. <br>
