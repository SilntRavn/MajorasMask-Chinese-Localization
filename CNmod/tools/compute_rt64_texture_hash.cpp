#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

#define XXH_INLINE_ALL
#include "xxHash/xxh3.h"

#define G_IM_FMT_RGBA 0
#define G_IM_FMT_IA 3
#define G_IM_FMT_I 4
#define G_IM_SIZ_4b 0
#define G_IM_SIZ_8b 1
#define G_IM_SIZ_16b 2
#define G_IM_SIZ_32b 3

namespace RT64 {
struct LoadTile {
    uint8_t fmt;
    uint8_t siz;
    uint16_t line;
    uint16_t tmem;
    uint8_t palette;
    uint8_t cms;
    uint8_t cmt;
    uint8_t masks;
    uint8_t maskt;
    uint8_t shifts;
    uint8_t shiftt;
    uint16_t uls;
    uint16_t ult;
    uint16_t lrs;
    uint16_t lrt;
};
}

#include "rt64_tmem_hasher.h"

static uint64_t parse_integer(const char *text) {
    return std::stoull(text, nullptr, 0);
}

int main(int argc, char **argv) {
    if (argc != 7) {
        std::cerr << "usage: compute_rt64_texture_hash <rom> <offset> <width> <height> <fmt> <siz>\n";
        return 2;
    }

    const uint64_t offset = parse_integer(argv[2]);
    const uint16_t width = static_cast<uint16_t>(parse_integer(argv[3]));
    const uint16_t height = static_cast<uint16_t>(parse_integer(argv[4]));
    const uint8_t fmt = static_cast<uint8_t>(parse_integer(argv[5]));
    const uint8_t siz = static_cast<uint8_t>(parse_integer(argv[6]));
    const uint32_t byte_count = (uint32_t(width) * height << siz) >> 1U;
    const uint32_t bytes_per_row = (uint32_t(width) << siz) >> 1U;
    const uint32_t words_per_row = (bytes_per_row + 7U) / 8U;
    const uint32_t word_count = (byte_count + 7U) / 8U;
    const uint32_t dxt = (0x800U + words_per_row - 1U) / words_per_row;

    std::ifstream rom(argv[1], std::ios::binary);
    if (!rom) {
        std::cerr << "unable to open ROM\n";
        return 1;
    }
    std::vector<uint8_t> source(word_count * 8U);
    rom.seekg(static_cast<std::streamoff>(offset));
    rom.read(reinterpret_cast<char *>(source.data()), source.size());
    if (rom.gcount() != static_cast<std::streamsize>(source.size())) {
        std::cerr << "unable to read texture bytes\n";
        return 1;
    }

    uint8_t tmem[4096] = {};
    uint32_t tmem_address = 0;
    uint32_t tmem_xor = 0;
    uint32_t dxt_counter = 0;
    for (uint32_t word = 0; word < word_count; word++) {
        for (uint32_t byte = 0; byte < 8; byte++) {
            tmem[(tmem_address + byte) ^ tmem_xor] = source[word * 8U + byte];
        }
        dxt_counter += dxt;
        while (dxt_counter >= 0x800U) {
            dxt_counter -= 0x800U;
            tmem_xor ^= 4U;
        }
        tmem_address = (tmem_address + 8U) & 4095U;
    }

    RT64::LoadTile tile = {};
    tile.fmt = fmt;
    tile.siz = siz;
    tile.line = static_cast<uint16_t>(words_per_row);
    tile.lrs = static_cast<uint16_t>((width - 1U) << 2U);
    tile.lrt = static_cast<uint16_t>((height - 1U) << 2U);
    const uint64_t hash = RT64::TMEMHasher::hash(
        tmem, tile, width, height, 0, RT64::TMEMHasher::CurrentHashVersion);
    std::cout << std::hex << std::setfill('0') << std::setw(16) << hash << "\n";
    return 0;
}
