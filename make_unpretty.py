# ------------------------------------------------------------------------------------------------------------------------------------
#
#   This script reads an a Pretty JSON Final Fantasy Pixel Remaster Save File.
#   Using the Metadata Sidecar File, it re-encodes every previously-unwrapped values back
#   to the original number of  JSON-string-escaped layers
#
#   The resulting file is byte-for-byte semantically identical to the original file.
#
# ------------------------------------------------------------------------------------------------------------------------------------



import sys
import json
from pathlib import Path



def make_unpretty(value, path, meta):
    '''
    Recursively walk the structure.  At any node whose `path` appears in
    `meta`, re-encode the value `meta[path]` times into a JSON string.
    '''
    if isinstance(value, dict):
        rebuilt = {k: make_unpretty(v, f'{path}.{k}' if path else k, meta) for k, v in value.items()}
    elif isinstance(value, list):
        rebuilt = [make_unpretty(item, f'{path}[{i}]', meta) for i, item in enumerate(value)]
    else:
        rebuilt = value
    layers = meta.get(path, 0)
    for _ in range(layers):
        rebuilt = json.dumps(rebuilt, ensure_ascii=False, separators=(',', ':'))
    return rebuilt



def main():
    source_file = Path(sys.argv[1]) if len(sys.argv) > 1 else None


    # Creates the 'un_pretty_json' folder If It Does Not Exist.
    output_dir = Path('json_unpretty')
    output_dir.mkdir(exist_ok=True)


    # Destination JSON File                                     #   slot21_pretty.json
    base_name = source_file.stem.removesuffix('_pretty')        #   slot21.json
    dest_file = Path(f'json_unpretty/{base_name}.json')         #   json_pretty/slot21_pretty.json
    meta_name = f'{base_name}_meta.json'                        #   slot21_meta.json
    meta_file = Path(f'json_pretty/meta_sidecar/{meta_name}')   #   json_pretty/meta_sidecar/slot21_meta.json


    print(f'Reading  : {source_file}')
    print(f'Metadata : {meta_file}')


    data = json.loads(source_file.read_text(encoding='utf-8'))
    meta = json.loads(meta_file.read_text(encoding='utf-8'))


    # Convert Meta Values Back Like Original
    meta = {k: int(v) for k, v in meta.items()}
    wrapped = make_unpretty(data, '', meta)


    dest_file.write_text(json.dumps(wrapped, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


    print(f'Wrote    : {dest_file}')



if __name__ == '__main__':
    main()


