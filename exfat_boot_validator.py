import struct
import sys

def read_uint32_le(data, offset):
    return struct.unpack_from("<I", data, offset)[0]

def read_uint16_le(data, offset):
    return struct.unpack_from("<H", data, offset)[0]

def validate_boot_sector(sector):
    if len(sector) != 512:
        print("❌ Error: Sector size is not 512 bytes.")
        return

    print("🔍 Validating exFAT Boot Sector (sector 0)...")

    # 0x03: OEM Name (must be "EXFAT   ")
    oem = sector[3:11].decode(errors='ignore')
    print(f"OEM Name: '{oem}'", "✅ OK" if oem.strip() == "EXFAT" else "❌ Unexpected")

    # 0x0B: Bytes per sector shift (usually 9 for 512 bytes)
    bps_shift = sector[0x0B]
    bps = 1 << bps_shift
    print(f"Bytes per sector shift: {bps_shift} → {bps} bytes", "✅ OK" if bps == 512 else "❌ Unusual")

    # 0x0C: Sectors per cluster shift (e.g., 4 = 16 sectors = 8 KiB clusters)
    spc_shift = sector[0x0C]
    spc = 1 << spc_shift
    print(f"Sectors per cluster shift: {spc_shift} → {spc} sectors", "✅ OK" if spc >= 1 else "❌ Unusual")

    # 0x0D: Reserved sector count (usually 32)
    reserved = sector[0x0D]
    print(f"Reserved sector count: {reserved}", "✅ OK" if reserved >= 32 else "❌ Suspicious")

    # 0x24: Volume flags (should be 0x0000)
    flags = read_uint16_le(sector, 0x24)
    print(f"Volume flags: 0x{flags:04X}", "✅ OK" if flags == 0 else "⚠️ Non-zero")

    # 0x30: FAT offset
    fat_offset = read_uint32_le(sector, 0x30)
    print(f"FAT offset: {fat_offset} sectors")

    # 0x34: FAT length
    fat_length = read_uint32_le(sector, 0x34)
    print(f"FAT length: {fat_length} sectors")

    # 0x38: Cluster heap offset
    heap_offset = read_uint32_le(sector, 0x38)
    print(f"Cluster heap offset: {heap_offset} sectors")

    # 0x3C: Cluster count
    cluster_count = read_uint32_le(sector, 0x3C)
    print(f"Cluster count: {cluster_count} clusters")

    # 0x40: First FAT cluster (usually 2)
    fat_cluster = read_uint32_le(sector, 0x40)
    print(f"First FAT cluster: {fat_cluster}", "✅ OK" if fat_cluster == 2 else "⚠️ Unexpected")

    # 0x44: Root dir start cluster
    root_cluster = read_uint32_le(sector, 0x44)
    print(f"Root directory start cluster: {root_cluster}", "✅ OK" if root_cluster >= 2 else "❌ Invalid")

    # 0x64: Volume serial number (correct offset)
    serial = read_uint32_le(sector, 0x64)
    print(f"Volume serial number: 0x{serial:08X}")

    # 0x6A: Boot sector checksum
    checksum = read_uint32_le(sector, 0x6A)
    print(f"Boot sector checksum (at 0x6A): 0x{checksum:08X}")

    # 0x70: Checksum copy
    checksum_copy = read_uint32_le(sector, 0x70)
    print(f"Checksum copy (at 0x70):       0x{checksum_copy:08X}", "✅ Match" if checksum == checksum_copy else "❌ Mismatch")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python exfat_boot_validator.py <sector0.bin>")
        sys.exit(1)

    with open(sys.argv[1], "rb") as f:
        sector0 = f.read(512)

    validate_boot_sector(sector0)
