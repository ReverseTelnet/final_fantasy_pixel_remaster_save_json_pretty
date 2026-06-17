# ------------------------------------------------------------------------------------------------------------------------------------
#
#   This script reads an unencrypted Final Fantasy Pixel Remaster Save File.
#   It detects every string value that is itself valid JSON, parses it into a real object,
#   and writes a pretty-printed output file.
#
#   The Metadata Sidecar File (_meta.json) records which keys were unwrapped and to what depth.
#   This file is used by the `make_unpretty` script to perfectly reverse the operation of this script.
#
# ------------------------------------------------------------------------------------------------------------------------------------



import sys
import json
from pathlib import Path



def try_parse_json(value):
    '''
    If `value` is a JSON-encoded string, return the parsed object.
    Returns None if it cannot be parsed (i.e. it's just a plain string).
    '''
    if not isinstance(value, str):
        return None
    stripped = value.strip()
    if not (
        (stripped.startswith('{') and stripped.endswith('}'))
        or (stripped.startswith('[') and stripped.endswith(']'))
        or (stripped.startswith('"') and stripped.endswith('"'))):
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return None



def make_pretty(value, path, meta, depth = 0):
    '''
    Recursively unwrap any string that contains valid JSON.
    `path` is a dot-separated key path used for the metadata.
    `meta` collects {path: depth_of_unwrapping} for each unwrapped value.
    '''
    if isinstance(value, str):
        layers = 0
        current = value
        while True:
            parsed = try_parse_json(current)
            if parsed is None:
                break
            layers += 1
            current = parsed
        if layers > 0:
            meta[path] = layers
            # Recursively Unwrap The Parsed Result
            return make_pretty(current, path, meta, depth + layers)
        return value
    if isinstance(value, dict):
        return {k: make_pretty(v, f'{path}.{k}' if path else k, meta, depth) for k, v in value.items()}
    if isinstance(value, list):
        return [make_pretty(item, f'{path}[{i}]', meta, depth) for i, item in enumerate(value)]
    return value



def main():
    source_file = Path(sys.argv[1]) if len(sys.argv) > 1 else None


    # Creates the 'json_pretty' And `meta_sidecar` Folders If They Do Not Exist.
    output_dir = Path('json_pretty')
    output_dir.mkdir(exist_ok=True)


    sidecar_dir = Path('json_pretty/meta_sidecar')
    sidecar_dir.mkdir(exist_ok=True)


    # Destination JSON File and Meta Sidecar File                   #   slot21.json
    dest_file = Path(f'json_pretty/{source_file.stem}_pretty.json') #   json_pretty/slot21_pretty.json
    meta_name = f'{source_file.stem}_meta.json'                     #   slot21_meta.json
    meta_file = Path(f'json_pretty/meta_sidecar/{meta_name}')       #   json_pretty/meta_sidecar/slot21_meta.json


    print(f'Reading   : {source_file}')
    raw = source_file.read_text(encoding='utf-8')
    data = json.loads(raw)


    meta_dict = {}
    unwrapped = make_pretty(data, '', meta_dict, 0)


    dest_file.write_text(json.dumps(unwrapped, indent=4, ensure_ascii=False), encoding='utf-8')
    meta_file.write_text(json.dumps(meta_dict, indent=4, ensure_ascii=False), encoding='utf-8')


    print(f'Wrote     : {dest_file}')
    print(f'Metadata  : {meta_file}')
    print(f'Unwrapped : {len(meta_dict)} string fields')



if __name__ == '__main__':
    main()


