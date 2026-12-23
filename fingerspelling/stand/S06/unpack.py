from pathlib import Path
import hashlib
import zipfile
from io import BytesIO

root = Path(__file__).resolve().parent
data = b''.join((root / f'DexKit-S06.zip.{i:03}').read_bytes() for i in range(1,4))
if hashlib.sha256(data).hexdigest() != '0ed204e1fd295c930683769abcf3a8f8ad6b50e542d35dc26792fa98528a6c70':
    raise SystemExit("Check that all three parts were downloaded correctly.")
with zipfile.ZipFile(BytesIO(data)) as z:
    if z.testzip():
        raise SystemExit("Damaged archive")
    target = root / "extracted"
    target.mkdir(exist_ok=False)
    z.extractall(target)
    print(target)
