"""Rebuild filtered compact inputs in a fresh private copy."""
import gzip, json, re, hashlib, sys, os
from screen import extract, data
if len(sys.argv) != 3:
    sys.exit("python3 rebuild-index.py v2.parquet 'v21/*.parquet'")
def token(match):
    return b'mail_' + hashlib.sha256(match[0]).hexdigest()[:20].encode()
for index, source in enumerate(sys.argv[1:]):
    dst = data / f'screen-{index}.jsonl.gz'
    tmp = dst.with_suffix('.tmp')
    count = 0
    with gzip.open(tmp,'wb') as out:
        for row in extract(source):
            line = (json.dumps(row,ensure_ascii=False)+'\n').encode()
            out.write(re.sub(rb'[a-zA-Z0-9._+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', token, line))
            count += 1
    if count != (7243,11925)[index]:
        raise ValueError((source,count))
    os.replace(tmp,dst)
