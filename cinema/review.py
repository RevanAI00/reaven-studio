"""Seal review files for a public Actions runner. Identity stays off GitHub."""
from pathlib import Path
import argparse
import io
import zipfile
import pyrage
from pyrage import x25519

recipient = Path(__file__).with_name('review.pub')
def main():
    p = argparse.ArgumentParser()
    p.add_argument('operation', choices=['init','seal','open'])
    p.add_argument('--key', type=Path)
    p.add_argument('--file', type=Path, default=Path('review.age'))
    args = p.parse_args()
    if args.operation == 'init':
        if args.key is None or Path(__file__).resolve().parents[1] in args.key.resolve().parents:
            p.error('Choose an identity path outside the repository')
        if recipient.exists():
            p.error('Recipient exists')
        identity = x25519.Identity.generate()
        with args.key.open('x', encoding='ascii') as f:
            f.write(str(identity))
        recipient.write_text(str(identity.to_public()), encoding='ascii')
    elif args.operation == 'seal':
        target = x25519.Recipient.from_str(recipient.read_text().strip())
        buf = io.BytesIO()
        with zipfile.ZipFile(buf,'w') as z:
            for name in ('review.txt','draft.mp4'):
                z.write(name)
        with args.file.open('xb') as f:
            f.write(pyrage.encrypt(buf.getvalue(),[target]))
    else:
        identity = x25519.Identity.from_str(args.key.read_text().strip())
        data = pyrage.decrypt(args.file.read_bytes(),[identity])
        with args.file.with_suffix('.zip').open('xb') as f:
            f.write(data)
if __name__ == '__main__':
    main()
