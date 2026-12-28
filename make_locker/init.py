from Crypto.Cipher import AES
from hashlib import sha256
import getpass
import os
from typing import Final
import sys

from .locked_template import TEMPLATE

def main():
    DEBUG: Final = True
    input_path = ""
    output_path = ""
    auto_delete_origin_file = True
    passwd = ""

    print("Input Executable File: ", end='')
    input_path = input().strip().strip('"')

    if not os.path.exists(input_path):
        print("Path not found")
        sys.exit(1)

    if not os.path.isfile(input_path):
        print("Input Path must be a file!!!", file=sys.stderr)
        sys.exit(1)

    print("Output Path (leave blank for input path without extension): ", end='')
    output_path = input().strip().strip('"')
    if not output_path:
        output_path = os.path.splitext(input_path)[0]

    print("Process Name to Monitor (leave blank for input file name): ", end='')
    process_name = input().strip().strip('"')
    if not process_name:
        process_name = os.path.basename(input_path)

    passwd = getpass.getpass("Password: ")
    if not passwd:
        print("Password cannot be empty", file=sys.stderr)
        sys.exit(1)

    input_path = os.path.abspath(input_path)
    output_path = os.path.abspath(output_path)
    output_dir = os.path.dirname(output_path)
    os.makedirs(output_dir, exist_ok=True)

    key = sha256(passwd.encode()).digest()
    cipher = AES.new(key, AES.MODE_GCM)
    with open(input_path, "rb") as f:
        pt = f.read()
    ct, tag = cipher.encrypt_and_digest(pt)
    nonce = cipher.nonce

    bin_path = output_path + ".bin"
    with open(bin_path, "wb") as f:
        f.write(nonce + tag + ct)

    exe_name = os.path.basename(input_path)
    pass_hash = sha256(passwd.encode()).hexdigest()
    pyw_path = output_path + ".pyw"
    with open(pyw_path, "w", encoding="utf-8") as f:
        f.write(TEMPLATE % (bin_path, exe_name, pass_hash, process_name))

    if auto_delete_origin_file:
        os.remove(input_path)

    if DEBUG:
        excluded = {"key", "passwd", "cipher"}
        dump = {
            k: v
            for k, v in locals().items()
            if k not in excluded and not isinstance(v, bytes)
        }
        print("-----Debug Dump-----")
        for key, value in dump.items():
            print(f"{key} = {value!r}")

    print("Done")

if __name__ == "__main__":
    main()