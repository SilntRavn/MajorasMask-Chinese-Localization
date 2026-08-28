#ifndef CN_CHINESE_DATA_H
#define CN_CHINESE_DATA_H

#include "PR/ultratypes.h"

typedef struct {
    u16 textId;
    u16 firstPage;
    u8 pageCount;
    u8 pad;
} CnMessage;

typedef struct {
    u32 commandOffset;
    u32 revealOffset;
    u16 commandCount;
    u16 revealCount;
    u8 lineCount;
    u8 flags;
    u16 pad;
} CnPage;

typedef struct {
    u16 key;
    u32 textureOffset;
} CnTextureRef;

#include "chinese_data.inc"

#endif
