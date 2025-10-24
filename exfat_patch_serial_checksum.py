import struct
import sys

def calc_checksum(data):
    # Calculate checksum skipping offsets 0x6A-0x6D and 0x70-0x73 (checksum fields)
    checksum = 0
    for i in range(len(data)):
        if 0x6A <= i <= 0x6D or 0x70 <= i <= 0x73:
            continue
        checksum = ((checksum << 31) | (checksum >> 1)) + data[i]
        checksum &= 0xFFFFFFFF
    return checksum

def patch_serial_and_checksum(boot_image, new_serial):
    # boot_image: bytearray of at least 6144 bytes (12 sectors * 512)
    # new_serial: uint32 int

    for sector_base in (0, 12*512):
        # Patch serial number at offset 0x64
        struct.pack_into("<I", boot_image, sector_base + 0x64, new_serial)

    # Recalculate checksums for sector 0 and sector 12
    for sector_base in (0, 12*512):
        sector = boot_image[sector_base : sector_base + 512]
        chksum = calc_checksum(sector)
        # Write checksum at 0x6A and 0x70
        struct.pack_into("<I", boot_image, sector_base + 0x6A, chksum)
        struct.pack_into("<I", boot_image, sector_base + 0x70, chksum)

    return boot_image

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python exfat_patch_serial_checksum.py <input_12sectors.bin> <output_12sectors.bin> <new_serial_hex>")
        print("Example: python exfat_patch_serial_checksum.py original.bin patched.bin 0xCC28381E")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]
    new_serial = int(sys.argv[3], 16)

    with open(input_file, "rb") as f:
        boot_image = bytearray(f.read())

    if len(boot_image) < 12*512:
        print("Error: Input file is smaller than 12 sectors (6144 bytes).")
        sys.exit(1)

    patched = patch_serial_and_checksum(boot_image, new_serial)

    with open(output_file, "wb") as f:
        f.write(patched)

    print(f"Patched serial number to 0x{new_serial:08X} and recalculated checksums.")
