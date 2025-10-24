def calc_checksum(data):
    checksum = 0
    for i in range(len(data)):
        if 0x6A <= i <= 0x6D or 0x70 <= i <= 0x73:
            continue
        checksum = ((checksum << 31) | (checksum >> 1)) + data[i]
        checksum &= 0xFFFFFFFF
    return checksum

with open("sector0.bin", "rb") as f:
    sector = f.read(512)

print(f"Checksum: 0x{calc_checksum(sector):08X}")
