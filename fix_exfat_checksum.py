import sys
import struct

def compute_checksum(data):
    checksum = 0
    for i in range(len(data)):
        if i in [106, 107, 112, 113]:  # skip checksum fields in sector 0
            continue
        checksum = ((checksum << 31) | (checksum >> 1)) + data[i]
        checksum &= 0xFFFFFFFF
    return checksum

def patch_checksum(filename):
    with open(filename, "rb") as f:
        sectors = bytearray(f.read(12 * 512))

    chk = compute_checksum(sectors)
    print(f"Computed exFAT boot sector checksum: 0x{chk:08X}")

    # Write checksum to offset 0x6A and 0x70
    sectors[0x6A:0x6E] = struct.pack("<I", chk)
    sectors[0x70:0x74] = struct.pack("<I", chk)

    outname = filename.replace(".bin", "_patched.bin")
    with open(outname, "wb") as f:
        f.write(sectors)

    print(f"Patched file saved as: {outname}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python fix_exfat_checksum.py <bootsector.bin>")
    else:
        patch_checksum(sys.argv[1])
