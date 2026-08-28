#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define XXH_INLINE_ALL
#include "xxhash.h"

int main(int argc, char** argv) {
    FILE* file;
    long size;
    uint8_t* data;
    uint64_t hash;

    if ((argc != 2) && (argc != 3)) {
        fprintf(stderr, "usage: rt64_xxh3 <file> [target-hash]\n");
        return 1;
    }
    file = fopen(argv[1], "rb");
    if (file == NULL) {
        return 2;
    }
    fseek(file, 0, SEEK_END);
    size = ftell(file);
    fseek(file, 0, SEEK_SET);
    data = malloc((size_t)size);
    if ((data == NULL) || (fread(data, 1, (size_t)size, file) != (size_t)size)) {
        fclose(file);
        free(data);
        return 3;
    }
    fclose(file);
    if (argc == 3) {
        uint64_t target = _strtoui64(argv[2], NULL, 16);
        long length;
        for (length = 1; length <= size; length++) {
            hash = XXH3_64bits(data, (size_t)length);
            if (hash == target) {
                printf("length=%ld\n", length);
            }
        }
    } else {
        hash = XXH3_64bits(data, (size_t)size);
        printf("%016llx\n", (unsigned long long)hash);
    }
    free(data);
    return 0;
}
