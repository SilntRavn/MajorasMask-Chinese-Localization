#include "modding.h"
#include "global.h"
#include "recomputils.h"
#include "message_data_fmt_nes.h"
#include "overlays/actors/ovl_En_Mag/z_en_mag.h"
#include "overlays/gamestates/ovl_file_choose/z_file_select.h"
#include "overlays/gamestates/ovl_daytelop/z_daytelop.h"
#include "generated/chinese_data.h"
#include "generated/staff_credits.inc"
#include "generated/hud_counter_digits.inc"
#include "generated/clock_day_textures.inc"
#include "generated/title_credit_texture.inc"
#include "generated/title_screen_textures.inc"
#include "generated/button_icon_textures.inc"
#include "generated/file_select_arrow_texture.inc"

#define CN_TITLE_SCREEN_LOCALIZATION 1

#define CN_GLYPH_TEX_SIZE 128
#define CN_GLYPH_HALF_SIZE 64
#define CN_GLYPH_DRAW_SIZE 10
#define CN_REVEAL_FADE_FRAMES 5
#define CN_REVEAL_FADE_ALPHA_START 48
#define CN_REVEAL_FADE_ALPHA_STEP 42
#define CN_BUTTON_ICON_X_QUARTER_OFFSET 0
#define CN_SCENE_TITLE_GLYPH_DRAW_SIZE 14
#define CN_VANILLA_ACTION_TEX_U_OFFSET 10
#define CN_MODERN_HUD_A_ACTION_TEX_U_OFFSET 26

static PlayState* sBButtonPlay;
static Gfx* sBButtonDrawStart;

RECOMP_HOOK("Interface_DrawAButton") void cn_draw_a_button(PlayState* play) {
    Vtx* actionVtx = play->interfaceCtx.actionVtx;
    s16 width = actionVtx[9].v.ob[0] - actionVtx[8].v.ob[0];
    s16 offset = (width == 48) ? CN_VANILLA_ACTION_TEX_U_OFFSET : CN_MODERN_HUD_A_ACTION_TEX_U_OFFSET;

    actionVtx[8].v.tc[0] = actionVtx[10].v.tc[0] = offset;
    actionVtx[9].v.tc[0] = actionVtx[11].v.tc[0] = (48 << 5) + offset;
}

RECOMP_HOOK("Interface_DrawBButtonIcons") void cn_draw_b_button(PlayState* play) {
    sBButtonPlay = play;
    sBButtonDrawStart = play->state.gfxCtx->overlay.p;
}

RECOMP_HOOK_RETURN("Interface_DrawBButtonIcons") void cn_draw_b_button_return(void) {
    Gfx* command;
    Gfx* end = sBButtonPlay->state.gfxCtx->overlay.p;

    if ((sBButtonPlay->interfaceCtx.actionVtx[9].v.ob[0] -
         sBButtonPlay->interfaceCtx.actionVtx[8].v.ob[0]) != 48) {
        return;
    }

    for (command = sBButtonDrawStart; command + 2 < end; command++) {
        u32 xh;
        u32 yh;
        u32 xl;
        u32 yl;

        if ((command->words.w0 >> 24) != G_TEXRECT) {
            continue;
        }
        xh = (command->words.w0 >> 12) & 0xFFF;
        yh = command->words.w0 & 0xFFF;
        xl = (command->words.w1 >> 12) & 0xFFF;
        yl = command->words.w1 & 0xFFF;
        if (((xh - xl) == (48 << 2)) && ((yh - yl) == (16 << 2)) &&
            (((xl == (158 << 2)) && (yl == (23 << 2))) ||
             ((xl == (155 << 2)) && (yl == (22 << 2)))) &&
            ((command[1].words.w0 >> 24) == G_RDPHALF_1)) {
            command[1].words.w1 += CN_VANILLA_ACTION_TEX_U_OFFSET << 16;
            break;
        }
    }
}

#define CN_LINE_HEIGHT 11
#define CN_FILE_SELECT_MASK_X_OFFSET (-14)
#define CN_COMMAND_NEWLINE 0xFFFF
#define CN_COMMAND_COLOR 0xFFFE
#define CN_COMMAND_PLAYER_NAME 0xFFFD
#define CN_COMMAND_CHOICE_TWO 0xFFFC
#define CN_COMMAND_CHOICE_THREE 0xFFFB
#define CN_COMMAND_TIMER_POSTMAN 0xFFFA
#define CN_COMMAND_TIMER_MINIGAME_2 0xFFF9
#define CN_COMMAND_HS_DEKU_PLAYGROUND_DAY_1 0xFFF8
#define CN_COMMAND_HS_DEKU_PLAYGROUND_DAY_2 0xFFF7
#define CN_COMMAND_HS_DEKU_PLAYGROUND_DAY_3 0xFFF6
#define CN_COMMAND_HOURS_UNTIL_MOON_CRASH 0xFFF5
#define CN_COMMAND_HELD_ITEM_PRICE 0xFFF4
#define CN_COMMAND_LOTTERY_CODE 0xFFF3
#define CN_COMMAND_LOTTERY_CODE_GUESS 0xFFF2
#define CN_COMMAND_HS_HORSE_BACK_BALLOON 0xFFF1
#define CN_COMMAND_RUPEES_SELECTED 0xFFF0
#define CN_COMMAND_RUPEES_TOTAL 0xFFEF
#define CN_COMMAND_TIME_UNTIL_NEW_DAY 0xFFEE
#define CN_COMMAND_HS_TOWN_SHOOTING_GALLERY 0xFFED
#define CN_COMMAND_CHEST_FLAGS 0xFFEC
#define CN_COMMAND_STRAY_FAIRIES_LEFT_WOODFALL 0xFFEB
#define CN_COMMAND_STRAY_FAIRIES_LEFT_SNOWHEAD 0xFFEA
#define CN_COMMAND_STRAY_FAIRIES_LEFT_GREAT_BAY 0xFFE9
#define CN_COMMAND_STRAY_FAIRIES_LEFT_STONE_TOWER 0xFFE8
#define CN_COMMAND_BOMBER_CODE 0xFFE7
#define CN_COMMAND_HS_BOAT_ARCHERY 0xFFE6
#define CN_COMMAND_POINTS_BOAT_ARCHERY 0xFFE5
#define CN_COMMAND_SPIDER_HOUSE_MASK_CODE_1 0xFFE4
#define CN_COMMAND_SPIDER_HOUSE_MASK_CODE_6 0xFFDF
#define CN_COMMAND_INPUT_BANK 0xFFDE
#define CN_COMMAND_STRAY_FAIRIES 0xFFDD
#define CN_COMMAND_TOKENS 0xFFDC
#define CN_COMMAND_TIME_UNTIL_MOON_CRASH 0xFFDB
#define CN_COMMAND_OWL_WARP 0xFFDA
#define CN_COMMAND_BUTTON_A 0xFFD9
#define CN_COMMAND_BUTTON_B 0xFFD8
#define CN_COMMAND_BUTTON_C 0xFFD7
#define CN_COMMAND_BUTTON_L 0xFFD6
#define CN_COMMAND_BUTTON_R 0xFFD5
#define CN_COMMAND_BUTTON_Z 0xFFD4
#define CN_COMMAND_BUTTON_C_UP 0xFFD3
#define CN_COMMAND_BUTTON_C_DOWN 0xFFD2
#define CN_COMMAND_BUTTON_C_LEFT 0xFFD1
#define CN_COMMAND_BUTTON_C_RIGHT 0xFFD0
#define CN_COMMAND_Z_TARGET 0xFFCF
#define CN_COMMAND_CONTROL_STICK 0xFFCE
#define CN_MESSAGE_ITEM_NONE 0xFE
#define CN_PAGE_FLAG_BOX_BREAK2 1
#define CN_TEXT_AREA_WIDTH 192
#define CN_SCREEN_WIDTH 320
#define CN_CREDIT_SHIFT 0x06
#define CN_CREDIT_FADE2 0x11
#define CN_CREDIT_SFX 0x12

static PlayState* sPlay;
static Gfx** sGfxP;
static const CnMessage* sMessage;
static s16 sPageIndex;
static u16 sTextId;
static u8 sSavedTextAlpha;
static bool sVanillaTextHidden;
static bool sCreditTextHidden;
static u8 sSavedCreditTextAlpha;
static const CnCreditEntry* sCredit;
static bool sDrawTextThisFrame;
static bool sRevealFadeValid;
static u16 sRevealFadeTextId;
static s16 sRevealFadePageIndex;
static u16 sRevealFadeVisibleBeats;
static bool sRevealFadeSkipped;
static const u8* sGlyphBitmaps = gCnGlyphBitmaps;
static bool sBetterDoubleSotChecked;
static bool sBetterDoubleSotLoaded;
static bool sOwlsNeverQuitChecked;
static bool sOwlsNeverQuitLoaded;
static FileSelectState* sFileSelect;
static EnMag* sTitleActor;
static Gfx** sTitleGfxP;
static DayTelopState* sDayTelop;
static Gfx* sDayTelopOpaStart;
#if CN_TITLE_SCREEN_LOCALIZATION
static bool sDrawingTitleInner;
static bool sPressStartAlphaCaptured;
static u8 sPressStartAlpha;
#endif
static const u8* cn_find_glyph_in(const u8* glyphBitmaps, u16 codepoint);

void EnMag_DrawTextureIA8(
    Gfx** gfxP, TexturePtr texture, s16 texWidth, s16 texHeight, s16 rectLeft, s16 rectTop);

void EnMag_DrawCharTexture(Gfx** gfxP, TexturePtr texture, s16 rectLeft, s16 rectTop);

static const u16 sCnFileData1[] = { 0x4FDD, 0x5B58, 0x6570, 0x636E, '1' };
static const u16 sCnFileData2[] = { 0x4FDD, 0x5B58, 0x6570, 0x636E, '2' };
static const u16 sCnCopy[] = { 0x590D, 0x5236 };
static const u16 sCnErase[] = { 0x5220, 0x9664 };
static const u16 sCnConfirm[] = { 0x786E, 0x5B9A };
static const u16 sCnQuit[] = { 0x9000, 0x51FA };
static const u16 sCnRewind[] = { 0x65F6, 0x5149, 0x56DE, 0x6EAF };
static const u16 sCnComplete[] = { 0x5B8C, 0x6210 };

static const u16 sCnOwlGreatBayCoast[] = { 0x5927, 0x6D77, 0x6E7E, 0x6D77, 0x5CB8 };
static const u16 sCnOwlZoraCape[] = { 0x5353, 0x62C9, 0x6D77, 0x89D2 };
static const u16 sCnOwlSnowhead[] = { 0x96EA, 0x4E4B, 0x5DC5 };
static const u16 sCnOwlMountainVillage[] = { 0x5C71, 0x6751 };
static const u16 sCnOwlClockTown[] = { 0x65F6, 0x949F, 0x9547 };
static const u16 sCnOwlMilkRoad[] = { 0x725B, 0x5976, 0x4E4B, 0x8DEF };
static const u16 sCnOwlWoodfall[] = { 0x68EE, 0x6797, 0x7011, 0x5E03 };
static const u16 sCnOwlSouthernSwamp[] = { 0x5357, 0x65B9, 0x6CBC, 0x6CFD };
static const u16 sCnOwlIkanaCanyon[] = { 0x4F0A, 0x5361, 0x7EB3, 0x5CE1, 0x8C37 };
static const u16 sCnOwlStoneTower[] = { 0x77F3, 0x5854 };
static const u16 sCnOwlEntrance[] = { 0x5165, 0x53E3 };

typedef struct {
    const u16* text;
    s16 length;
} CnOwlWarpLabel;

static const CnOwlWarpLabel sCnOwlWarpLabels[OWL_WARP_MAX] = {
    { sCnOwlGreatBayCoast, ARRAY_COUNT(sCnOwlGreatBayCoast) },
    { sCnOwlZoraCape, ARRAY_COUNT(sCnOwlZoraCape) },
    { sCnOwlSnowhead, ARRAY_COUNT(sCnOwlSnowhead) },
    { sCnOwlMountainVillage, ARRAY_COUNT(sCnOwlMountainVillage) },
    { sCnOwlClockTown, ARRAY_COUNT(sCnOwlClockTown) },
    { sCnOwlMilkRoad, ARRAY_COUNT(sCnOwlMilkRoad) },
    { sCnOwlWoodfall, ARRAY_COUNT(sCnOwlWoodfall) },
    { sCnOwlSouthernSwamp, ARRAY_COUNT(sCnOwlSouthernSwamp) },
    { sCnOwlIkanaCanyon, ARRAY_COUNT(sCnOwlIkanaCanyon) },
    { sCnOwlStoneTower, ARRAY_COUNT(sCnOwlStoneTower) },
    { sCnOwlEntrance, ARRAY_COUNT(sCnOwlEntrance) },
};

static const u8* cn_find_ui_glyph(u16 codepoint) {
    s32 low = 0;
    s32 high = CN_UI_GLYPH_COUNT - 1;

    while (low <= high) {
        s32 mid = low + ((high - low) / 2);
        if (gCnUiGlyphCodepoints[mid] == codepoint) {
            return gCnUiGlyphBitmaps + (mid * CN_GLYPH_BYTES);
        }
        if (gCnUiGlyphCodepoints[mid] < codepoint) {
            low = mid + 1;
        } else {
            high = mid - 1;
        }
    }
    return NULL;
}

static void cn_set_file_select_glyph_quad(
    Vtx* vtx, s16 left, s16 top, s16 right, s16 bottom, s16 z) {
    s32 i;
    vtx[0].v.ob[0] = vtx[2].v.ob[0] = left;
    vtx[1].v.ob[0] = vtx[3].v.ob[0] = right;
    vtx[0].v.ob[1] = vtx[1].v.ob[1] = top;
    vtx[2].v.ob[1] = vtx[3].v.ob[1] = bottom;
    for (i = 0; i < 4; i++) {
        vtx[i].v.ob[2] = z;
        vtx[i].v.flag = 0;
        vtx[i].v.cn[0] = 255;
        vtx[i].v.cn[1] = 255;
        vtx[i].v.cn[2] = 255;
        vtx[i].v.cn[3] = 255;
    }
    vtx[0].v.tc[0] = vtx[2].v.tc[0] = 0;
    vtx[1].v.tc[0] = vtx[3].v.tc[0] = 128 << 5;
    vtx[0].v.tc[1] = vtx[1].v.tc[1] = 0;
    vtx[2].v.tc[1] = vtx[3].v.tc[1] = 64 << 5;
}

static void cn_draw_file_select_label(
    GraphicsContext* gfxCtx, Gfx** gfxP, const Vtx* button,
    const u16* label, s16 length, s16 alpha, s16 xOffset, s16 yOffset) {
    Gfx* gfx = *gfxP;
    s16 drawSize = 10;
    s16 halfSize = drawSize / 2;
    s16 advance = 9;
    s16 centerX;
    s16 centerY;
    s16 x;
    s16 top;
    s16 i;

    if (alpha <= 0) {
        return;
    }
    if (alpha > 255) {
        alpha = 255;
    }
    centerX = (button[0].v.ob[0] + button[1].v.ob[0]) / 2;
    centerY = (button[0].v.ob[1] + button[2].v.ob[1]) / 2;
    x = centerX - ((length * advance) / 2) + xOffset;
    top = centerY + (drawSize / 2) + yOffset;

    gDPPipeSync(gfx++);
    gDPSetRenderMode(gfx++, G_RM_XLU_SURF, G_RM_XLU_SURF2);
    gDPSetCombineLERP(gfx++, 0, 0, 0, PRIMITIVE, TEXEL0, 0, PRIMITIVE, 0,
                      0, 0, 0, PRIMITIVE, TEXEL0, 0, PRIMITIVE, 0);
    gDPSetTextureFilter(gfx++, G_TF_BILERP);
    gDPSetPrimColor(gfx++, 0, 0, 255, 245, 217, alpha);

    for (i = 0; i < length; i++, x += advance) {
        const u8* glyph = cn_find_ui_glyph(label[i]);
        Vtx* vtx;
        if (glyph == NULL) {
            continue;
        }
        vtx = GRAPH_ALLOC(gfxCtx, sizeof(Vtx) * 8);
        if (vtx == NULL) {
            break;
        }
        cn_set_file_select_glyph_quad(
            &vtx[0], x, top, x + drawSize, top - halfSize, button[0].v.ob[2]
        );
        cn_set_file_select_glyph_quad(
            &vtx[4], x, top - halfSize, x + drawSize, top - drawSize,
            button[0].v.ob[2]
        );
        gDPLoadTextureBlock_4b(gfx++, glyph, G_IM_FMT_I, 128, 64, 0,
                               G_TX_NOMIRROR | G_TX_CLAMP, G_TX_NOMIRROR | G_TX_CLAMP,
                               G_TX_NOMASK, G_TX_NOMASK, G_TX_NOLOD, G_TX_NOLOD);
        gSPVertex(gfx++, &vtx[0], 4, 0);
        gSP1Quadrangle(gfx++, 0, 2, 3, 1, 0);
        gDPLoadTextureBlock_4b(gfx++, glyph + (128 * 64 / 2), G_IM_FMT_I, 128, 64, 0,
                               G_TX_NOMIRROR | G_TX_CLAMP, G_TX_NOMIRROR | G_TX_CLAMP,
                               G_TX_NOMASK, G_TX_NOMASK, G_TX_NOLOD, G_TX_NOLOD);
        gSPVertex(gfx++, &vtx[4], 4, 0);
        gSP1Quadrangle(gfx++, 0, 2, 3, 1, 0);
    }
    *gfxP = gfx;
}

static void cn_draw_file_select_arrow(GameState* thisx) {
    FileSelectState* fileSelect = (FileSelectState*)thisx;
    Gfx* gfx;
    Vtx* vtx;
    s16 centerX;
    s16 centerY;

    if ((fileSelect == NULL) || (fileSelect->keyboard2Vtx == NULL)) {
        return;
    }
    OPEN_DISPS(fileSelect->state.gfxCtx);
    gfx = POLY_OPA_DISP;
    centerX = (fileSelect->keyboard2Vtx[16].v.ob[0] + fileSelect->keyboard2Vtx[17].v.ob[0]) / 2;
    centerY = (fileSelect->keyboard2Vtx[16].v.ob[1] + fileSelect->keyboard2Vtx[18].v.ob[1]) / 2;
    vtx = GRAPH_ALLOC(fileSelect->state.gfxCtx, sizeof(Vtx) * 8);
    if (vtx != NULL) {
        gDPPipeSync(gfx++);
        gDPSetRenderMode(gfx++, G_RM_XLU_SURF, G_RM_XLU_SURF2);
        gSPClearGeometryMode(gfx++, G_CULL_BOTH);
        gDPSetCombineMode(gfx++, G_CC_PRIMITIVE, G_CC_PRIMITIVE);
        gDPSetPrimColor(gfx++, 0, 0, 255, 245, 217, 255);
        cn_set_file_select_glyph_quad(&vtx[0], centerX - 5, centerY + 4, centerX - 1, centerY - 4,
                                      fileSelect->keyboard2Vtx[16].v.ob[2]);
        vtx[0].v.ob[0] = centerX - 5;
        vtx[0].v.ob[1] = centerY;
        vtx[1].v.ob[0] = centerX - 1;
        vtx[1].v.ob[1] = centerY + 4;
        vtx[2].v.ob[0] = centerX - 1;
        vtx[2].v.ob[1] = centerY - 4;
        cn_set_file_select_glyph_quad(&vtx[3], centerX - 1, centerY + 2, centerX + 5, centerY - 2,
                                      fileSelect->keyboard2Vtx[16].v.ob[2]);
        gSPVertex(gfx++, vtx, 8, 0);
        gSP1Triangle(gfx++, 0, 1, 2, 0);
        gSP1Quadrangle(gfx++, 3, 5, 6, 4, 0);
    }
    POLY_OPA_DISP = gfx;
    CLOSE_DISPS(fileSelect->state.gfxCtx);
}

RECOMP_HOOK_RETURN("FileSelect_DrawKeyboard") void cn_file_select_draw_keyboard_return(void) {
    cn_draw_file_select_arrow((GameState*)sFileSelect);
}

RECOMP_HOOK("FileSelect_SetNameEntryVtx") void cn_name_entry_draw(GameState* thisx) {
    sFileSelect = (FileSelectState*)thisx;
}

RECOMP_HOOK_RETURN("FileSelect_SetNameEntryVtx") void cn_name_entry_draw_return(void) {
    Gfx* gfx;

    if ((sFileSelect == NULL) || (sFileSelect->keyboard2Vtx == NULL)) {
        return;
    }
    OPEN_DISPS(sFileSelect->state.gfxCtx);
    gfx = POLY_OPA_DISP;
    cn_draw_file_select_label(
        sFileSelect->state.gfxCtx, &gfx, &sFileSelect->keyboard2Vtx[20],
        sCnComplete, ARRAY_COUNT(sCnComplete), 255, 0, 0
    );
    POLY_OPA_DISP = gfx;
    CLOSE_DISPS(sFileSelect->state.gfxCtx);
}

RECOMP_HOOK("FileSelect_DrawWindowContents") void cn_file_select_draw(GameState* thisx) {
    static const s16 timeVtxStarts[] = { 364, 632, 900 };
    static const s16 maskVtxStarts[] = { 224, 492, 760 };
    s32 fileIndex;
    s32 vertexIndex;

    sFileSelect = (FileSelectState*)thisx;
    if (sFileSelect->windowContentVtx == NULL) {
        return;
    }
    for (fileIndex = 0; fileIndex < ARRAY_COUNT(timeVtxStarts); fileIndex++) {
        for (vertexIndex = 0; vertexIndex < 40; vertexIndex++) {
            sFileSelect->windowContentVtx[timeVtxStarts[fileIndex] + vertexIndex]
                .v.ob[0] -= 2;
        }
        for (vertexIndex = 0; vertexIndex < 16; vertexIndex++) {
            sFileSelect->windowContentVtx[maskVtxStarts[fileIndex] + vertexIndex]
                .v.ob[0] += CN_FILE_SELECT_MASK_X_OFFSET;
        }
    }
}

RECOMP_HOOK_RETURN("FileSelect_DrawWindowContents") void cn_file_select_draw_return(void) {
    static const u16* buttonLabels[] = { sCnCopy, sCnErase, sCnConfirm, sCnQuit };
    static const s16 buttonLengths[] = { 2, 2, 2, 2 };
    Gfx* gfx;
    s16 i;

    if ((sFileSelect == NULL) || (sFileSelect->windowContentVtx == NULL)) {
        return;
    }
    OPEN_DISPS(sFileSelect->state.gfxCtx);
    gfx = POLY_OPA_DISP;
    cn_draw_file_select_label(
        sFileSelect->state.gfxCtx, &gfx, &sFileSelect->windowContentVtx[88],
        sCnFileData1, ARRAY_COUNT(sCnFileData1), sFileSelect->fileButtonAlpha[0], -3, 0
    );
    cn_draw_file_select_label(
        sFileSelect->state.gfxCtx, &gfx, &sFileSelect->windowContentVtx[104],
        sCnFileData2, ARRAY_COUNT(sCnFileData2), sFileSelect->fileButtonAlpha[1], -3, 0
    );
    for (i = 0; i < 2; i++) {
        cn_draw_file_select_label(
            sFileSelect->state.gfxCtx, &gfx,
            &sFileSelect->windowContentVtx[0x3AC + (i * 4)],
            buttonLabels[i], buttonLengths[i], sFileSelect->actionButtonAlpha[i], 0, 0
        );
        if ((sFileSelect->confirmButtonTexIndices[i] >= 0) &&
            (sFileSelect->confirmButtonTexIndices[i] < ARRAY_COUNT(buttonLabels))) {
            s16 labelIndex = sFileSelect->confirmButtonTexIndices[i];
            cn_draw_file_select_label(
                sFileSelect->state.gfxCtx, &gfx,
                &sFileSelect->windowContentVtx[0x3AC + (i * 4)],
                buttonLabels[labelIndex], buttonLengths[labelIndex],
                sFileSelect->confirmButtonAlpha[i], 0, 0
            );
        }
    }
    cn_draw_file_select_label(
        sFileSelect->state.gfxCtx, &gfx, &sFileSelect->windowContentVtx[0x3AC + 8],
        sCnQuit, ARRAY_COUNT(sCnQuit), sFileSelect->optionButtonAlpha, 0, 0
    );
    if ((sFileSelect->menuMode == FS_MENU_MODE_SELECT) &&
        sFileSelect->isOwlSave[sFileSelect->buttonIndex + 2]) {
        cn_draw_file_select_label(
            sFileSelect->state.gfxCtx, &gfx,
            &sFileSelect->windowContentVtx[0x3AC + 16],
            sCnRewind, ARRAY_COUNT(sCnRewind),
            sFileSelect->confirmButtonAlpha[FS_BTN_CONFIRM_YES], 0, 0
        );
    }
    POLY_OPA_DISP = gfx;
    CLOSE_DISPS(sFileSelect->state.gfxCtx);
}

RECOMP_HOOK("EnMag_DrawInner") void cn_title_draw(
    Actor* thisx, PlayState* play, Gfx** gfxP) {
    sTitleActor = (EnMag*)thisx;
    sTitleGfxP = gfxP;
#if CN_TITLE_SCREEN_LOCALIZATION
    sDrawingTitleInner = true;
    sPressStartAlphaCaptured = false;
#endif
}

#if CN_TITLE_SCREEN_LOCALIZATION
RECOMP_HOOK("EnMag_DrawCharTexture") void cn_title_hide_press_start(
    Gfx** gfxP, TexturePtr texture, s16 rectLeft, s16 rectTop) {
    Gfx* gfx;
    u32 primColor;

    if (!sDrawingTitleInner || (gSaveContext.fileNum == 0xFEDC) || (gfxP == NULL)) {
        return;
    }
    if (!(((rectLeft == 120) && (rectTop == 175)) ||
          ((rectLeft == 119) && (rectTop == 174)))) {
        return;
    }
    gfx = *gfxP;
    if ((gfx == NULL) || ((gfx[-1].words.w0 >> 24) != G_SETPRIMCOLOR)) {
        return;
    }

    primColor = gfx[-1].words.w1;
    sPressStartAlpha = primColor & 0xFF;
    sPressStartAlphaCaptured = true;
    gDPSetPrimColor(gfx++, 0, 0, (primColor >> 24) & 0xFF,
                    (primColor >> 16) & 0xFF, (primColor >> 8) & 0xFF, 0);
    *gfxP = gfx;
}
#endif

RECOMP_HOOK_RETURN("EnMag_DrawInner") void cn_title_draw_return(void) {
    Gfx* gfx;

#if CN_TITLE_SCREEN_LOCALIZATION
    sDrawingTitleInner = false;
#endif
    if ((sTitleActor == NULL) || (sTitleGfxP == NULL)) {
        return;
    }
    gfx = *sTitleGfxP;
    gDPPipeSync(gfx++);
    gDPSetAlphaCompare(gfx++, G_AC_NONE);
    gDPSetCombineMode(gfx++, G_CC_MODULATEIA_PRIM, G_CC_MODULATEIA_PRIM);
    gDPSetRenderMode(gfx++, G_RM_XLU_SURF, G_RM_XLU_SURF2);
    gDPSetTextureFilter(gfx++, G_TF_BILERP);

#if CN_TITLE_SCREEN_LOCALIZATION
    if (sTitleActor->subtitleAlpha != 0) {
        gDPSetPrimColor(gfx++, 0, 120, 208, 102, 222, sTitleActor->subtitleAlpha);
        EnMag_DrawTextureIA8(
            &gfx, (TexturePtr)gCnTitleScreenSubtitleTex,
            CN_TITLE_SCREEN_SUBTITLE_WIDTH, CN_TITLE_SCREEN_SUBTITLE_HEIGHT, 80, 142);
    }

    if (sPressStartAlphaCaptured && (sPressStartAlpha != 0)) {
        gDPSetPrimColor(gfx++, 0, 0, 0, 0, 0, sPressStartAlpha);
        EnMag_DrawTextureIA8(
            &gfx, (TexturePtr)gCnTitleScreenPressStartTex,
            CN_TITLE_SCREEN_PRESS_START_WIDTH, CN_TITLE_SCREEN_PRESS_START_HEIGHT, 113, 173);
        gDPSetPrimColor(gfx++, 0, 0, 255, 30, 30, sPressStartAlpha);
        EnMag_DrawTextureIA8(
            &gfx, (TexturePtr)gCnTitleScreenPressStartTex,
            CN_TITLE_SCREEN_PRESS_START_WIDTH, CN_TITLE_SCREEN_PRESS_START_HEIGHT, 112, 172);
    }
#endif

    if (sTitleActor->copyrightAlpha != 0) {
        gDPSetPrimColor(gfx++, 0, 0, 255, 255, 255, sTitleActor->copyrightAlpha);
        EnMag_DrawTextureIA8(
            &gfx, (TexturePtr)gCnTitleCreditTex, CN_TITLE_CREDIT_TEX_WIDTH,
            CN_TITLE_CREDIT_TEX_HEIGHT, 32, 216);
    }
    *sTitleGfxP = gfx;
}

RECOMP_HOOK("Interface_Draw") void cn_interface_draw(PlayState* play) {
    u8* target;
    u32 i;
    s32 dayIndex;

    if (play->interfaceCtx.parameterSegment == NULL) {
        return;
    }
    target = play->interfaceCtx.parameterSegment + 0x44A0;
    for (i = 0; i < sizeof(gCnCounterDigitTex); i++) {
        target[i] = gCnCounterDigitTex[i];
    }

    if (play->interfaceCtx.doActionSegment == NULL) {
        return;
    }
    target = play->interfaceCtx.doActionSegment + DO_ACTION_OFFSET_DAY_NUMBER;
    dayIndex = gSaveContext.save.day - 1;
    if ((dayIndex < 0) || (dayIndex >= CN_CLOCK_DAY_COUNT)) {
        dayIndex = 0;
    }
    {
        const u8* source = gCnClockDayTex + dayIndex * CN_CLOCK_DAY_TEX_SIZE;
        for (i = 0; i < CN_CLOCK_DAY_TEX_SIZE; i++) {
            target[i] = source[i];
        }
    }
}

static const CnMessage* cn_find_message(u16 textId) {
    s32 low = 0;
    s32 high = CN_MESSAGE_COUNT - 1;

    while (low <= high) {
        s32 mid = low + ((high - low) / 2);
        if (gCnMessages[mid].textId == textId) {
            return &gCnMessages[mid];
        }
        if (gCnMessages[mid].textId < textId) {
            low = mid + 1;
        } else {
            high = mid - 1;
        }
    }
    return NULL;
}

static const u8* cn_find_glyph_in(const u8* glyphBitmaps, u16 codepoint) {
    s32 low = 0;
    s32 high = CN_GLYPH_COUNT - 1;

    while (low <= high) {
        s32 mid = low + ((high - low) / 2);
        if (gCnGlyphCodepoints[mid] == codepoint) {
            return &glyphBitmaps[mid * CN_GLYPH_BYTES];
        }
        if (gCnGlyphCodepoints[mid] < codepoint) {
            low = mid + 1;
        } else {
            high = mid - 1;
        }
    }
    return NULL;
}

static const u8* cn_find_glyph(u16 codepoint) {
    return cn_find_glyph_in(sGlyphBitmaps, codepoint);
}

static void cn_select_message(u16 textId) {
    sTextId = textId;
    sMessage = cn_find_message(textId);
    sPageIndex = -1;
}

static bool cn_better_double_sot_loaded(void) {
    if (!sBetterDoubleSotChecked) {
        sBetterDoubleSotLoaded =
            (recomp_is_dependency_met("mm_recomp_better_double_sot") == DEPENDENCY_STATUS_FOUND);
        sBetterDoubleSotChecked = true;
    }
    return sBetterDoubleSotLoaded;
}

static bool cn_owls_never_quit_loaded(void) {
    if (!sOwlsNeverQuitChecked) {
        sOwlsNeverQuitLoaded =
            (recomp_is_dependency_met("owls_never_quit") == DEPENDENCY_STATUS_FOUND);
        sOwlsNeverQuitChecked = true;
    }
    return sOwlsNeverQuitLoaded;
}

/* Better Song of Double Time reuses 1B92 and writes its English prompt into
 * the decoded buffer. Select dedicated, otherwise-unused message entries so
 * the vanilla three-day prompts remain untouched when that Mod is absent. */
static u16 cn_better_double_sot_text_id(PlayState* play) {
    switch (gSaveContext.save.day) {
        case 1: return 0x1B58; /* 首日 */
        case 2: return 0x1B5B; /* 翌日 */
        default: return 0x1B96; /* 最终日 */
    }
}

static bool cn_is_better_double_sot_prompt(void) {
    return (sTextId == 0x1B58) || (sTextId == 0x1B5B) || (sTextId == 0x1B96);
}

static u16 cn_desired_message_id(PlayState* play) {
    if (cn_owls_never_quit_loaded() && (play->msgCtx.currentTextId == 0x0C01)) {
        return 0x1B67;
    }
    if (cn_better_double_sot_loaded() &&
        (play->msgCtx.ocarinaMode == OCARINA_MODE_PROCESS_DOUBLE_TIME) &&
        (play->msgCtx.currentTextId == 0x1B92)) {
        return cn_better_double_sot_text_id(play);
    }
    return play->msgCtx.currentTextId;
}

static Color_RGB8 cn_color(u16 color, MessageContext* msgCtx) {
    static const Color_RGB8 colors[] = {
        { 255, 245, 217 }, { 253, 60, 93 }, { 80, 255, 120 }, { 57, 239, 211 },
        { 255, 230, 70 }, { 100, 240, 255 }, { 255, 130, 210 }, { 220, 220, 220 },
        { 255, 170, 60 },
    };
    if ((msgCtx->textBoxType == TEXTBOX_TYPE_CLEAR) ||
        (msgCtx->textBoxType == TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION)) {
        Color_RGB8 black = { 0, 0, 0 };
        return black;
    }
    if ((color == 0) && (sPlay != NULL) && sPlay->pauseCtx.bombersNotebookOpen) {
        Color_RGB8 black = { 0, 0, 0 };
        return black;
    }
    if (color >= ARRAY_COUNT(colors)) {
        color = 0;
    }
    return colors[color];
}

static void cn_draw_glyph_subpixel(Gfx** gfxP, const u8* texture, s16 x, s16 y,
                                   s16 drawSize, s16 xQuarterOffset,
                                   Color_RGB8 color, u8 alpha, bool shadow) {
    Gfx* gfx = *gfxP;
    s16 firstHeight = drawSize / 2;
    s16 secondHeight = drawSize - firstHeight;
    s32 scaleX = (CN_GLYPH_TEX_SIZE << 10) / drawSize;
    s32 firstScaleY = (CN_GLYPH_HALF_SIZE << 10) / firstHeight;
    s32 secondScaleY = (CN_GLYPH_HALF_SIZE << 10) / secondHeight;
    const u8* secondTexture = texture + (CN_GLYPH_HALF_SIZE * CN_GLYPH_TEX_SIZE / 2);

    gDPPipeSync(gfx++);
    gDPLoadTextureBlock_4b(gfx++, texture, G_IM_FMT_I, CN_GLYPH_TEX_SIZE, CN_GLYPH_HALF_SIZE, 0,
                           G_TX_NOMIRROR | G_TX_CLAMP, G_TX_NOMIRROR | G_TX_CLAMP,
                           G_TX_NOMASK, G_TX_NOMASK, G_TX_NOLOD, G_TX_NOLOD);
    gDPSetPrimColor(gfx++, 0, 0, color.r, color.g, color.b, alpha);
    gSPTextureRectangle(gfx++, (x << 2) + xQuarterOffset, y << 2,
                        ((x + drawSize) << 2) + xQuarterOffset,
                        (y + firstHeight) << 2, G_TX_RENDERTILE, 0, 0, scaleX, firstScaleY);
    gDPPipeSync(gfx++);
    gDPLoadTextureBlock_4b(gfx++, secondTexture, G_IM_FMT_I, CN_GLYPH_TEX_SIZE,
                           CN_GLYPH_HALF_SIZE, 0, G_TX_NOMIRROR | G_TX_CLAMP,
                           G_TX_NOMIRROR | G_TX_CLAMP, G_TX_NOMASK, G_TX_NOMASK,
                           G_TX_NOLOD, G_TX_NOLOD);
    gDPSetPrimColor(gfx++, 0, 0, color.r, color.g, color.b, alpha);
    gSPTextureRectangle(gfx++, (x << 2) + xQuarterOffset, (y + firstHeight) << 2,
                        ((x + drawSize) << 2) + xQuarterOffset, (y + drawSize) << 2,
                        G_TX_RENDERTILE, 0, 0, scaleX, secondScaleY);
    *gfxP = gfx;
}

static void cn_draw_glyph(Gfx** gfxP, const u8* texture, s16 x, s16 y, s16 drawSize,
                          Color_RGB8 color, u8 alpha, bool shadow) {
    cn_draw_glyph_subpixel(gfxP, texture, x, y, drawSize, 0, color, alpha, shadow);
}

static const CnCreditEntry* cn_find_credit(u16 textId) {
    u16 i;
    for (i = 0; i < ARRAY_COUNT(gCnCreditEntries); i++) {
        if (gCnCreditEntries[i].textId == textId) {
            return &gCnCreditEntries[i];
        }
    }
    return NULL;
}

static u16 cn_credit_visible_count(const MessageContext* msgCtx, u16 limit) {
    u16 count = 0;
    u16 i;
    if (limit > msgCtx->decodedTextLen) {
        limit = msgCtx->decodedTextLen;
    }
    for (i = 0; i < limit; i++) {
        if ((u8)msgCtx->decodedBuffer.schar[i] == CN_CREDIT_SHIFT) {
            i++;
        } else if (((u8)msgCtx->decodedBuffer.schar[i] == CN_CREDIT_FADE2) ||
                   ((u8)msgCtx->decodedBuffer.schar[i] == CN_CREDIT_SFX)) {
            i += 2;
        } else if ((u8)msgCtx->decodedBuffer.schar[i] >= ' ') {
            count++;
        }
    }
    return count;
}

static bool cn_credit_line_contains(const u16* text, u16 start, u16 end,
                                   const u16* needle, u16 needleLength) {
    u16 i;
    if ((needleLength == 0) || ((end - start) < needleLength)) {
        return false;
    }
    for (i = start; i + needleLength <= end; i++) {
        u16 j;
        for (j = 0; j < needleLength; j++) {
            if (text[i + j] != needle[j]) {
                break;
            }
        }
        if (j == needleLength) {
            return true;
        }
    }
    return false;
}

static bool cn_credit_line_is_role(const u16* text, u16 start, u16 end) {
    static const u16 roleWords[][8] = {
        u"制作", u"监制", u"总监", u"作曲", u"管理", u"演出", u"程序",
        u"设计", u"动画", u"配音", u"支援", u"鸣谢", u"本地化",
        u"界面文本", u"工程调试",
    };
    u16 i;
    if ((start < end) && (text[start] == 0x300A)) {
        return false;
    }
    for (i = 0; i < ARRAY_COUNT(roleWords); i++) {
        u16 length = 0;
        while ((length < ARRAY_COUNT(roleWords[i])) && (roleWords[i][length] != 0)) {
            length++;
        }
        if (cn_credit_line_contains(text, start, end, roleWords[i], length)) {
            return true;
        }
    }
    return false;
}

static s16 cn_credit_glyph_advance(u16 codepoint, s16 glyphSize) {
    if (codepoint == '/') {
        return (glyphSize * 3 + 5) / 10;
    }
    if ((codepoint == 0x00B7) || (codepoint == ' ')) {
        return (glyphSize + 1) / 2;
    }
    if ((codepoint >= 'A') && (codepoint <= 'Z')) {
        return (glyphSize * ((codepoint == 'M') || (codepoint == 'W') ? 10 : 8) + 7) / 14;
    }
    if ((codepoint >= 'a') && (codepoint <= 'z')) {
        if (codepoint == 'l') {
            return (glyphSize * 2 + 7) / 14;
        }
        if ((codepoint == 'i') || (codepoint == 't')) {
            return (glyphSize * 4 + 7) / 14;
        }
        return (glyphSize * 6 + 7) / 14;
    }
    return glyphSize;
}

static s16 cn_credit_line_width(const u16* text, u16 start, u16 end, s16 glyphSize) {
    s16 width = 0;
    u16 i;
    for (i = start; i < end; i++) {
        width += cn_credit_glyph_advance(text[i], glyphSize);
    }
    return width;
}

static s16 cn_credit_line_step(bool roleLine, bool nextRoleLine) {
    if (!roleLine && nextRoleLine) {
        return 24;
    }
    if (roleLine && nextRoleLine) {
        return 18;
    }
    if (roleLine) {
        return 14;
    }
    return 16;
}

static bool cn_credit_line_is_silnt_ravn(const u16* text, u16 start, u16 end) {
    static const u16 name[] = u"SilntRavn";
    u16 i;
    if ((end - start) != (ARRAY_COUNT(name) - 1)) {
        return false;
    }
    for (i = 0; i < ARRAY_COUNT(name) - 1; i++) {
        if (text[start + i] != name[i]) {
            return false;
        }
    }
    return true;
}

static void cn_draw_credits(PlayState* play, Gfx** gfxP, const CnCreditEntry* credit, u8 alpha) {
    MessageContext* msgCtx = &play->msgCtx;
    const u16* text = credit->text;
    u16 sourceTotal = cn_credit_visible_count(msgCtx, msgCtx->decodedTextLen);
    u16 sourceShown = cn_credit_visible_count(msgCtx, msgCtx->textDrawPos);
    u16 translatedTotal = 0;
    u16 translatedShown;
    u16 lineStarts[16];
    u16 lineEnds[16];
    bool roleLines[16];
    u16 lineCount = 0;
    u16 lineIndex;
    u16 i;
    s16 y;
    s16 x = 0;
    s16 lineWidth = 0;
    u16 lineStart = 0;
    u16 shown;
    Color_RGB8 color = { 255, 245, 217 };

    for (i = 0; i < credit->length; i++) {
        if (text[i] != '\n') {
            translatedTotal++;
        }
    }
    translatedShown = (sourceTotal == 0) ? translatedTotal :
        (u16)(((u32)sourceShown * translatedTotal + sourceTotal - 1) / sourceTotal);
    if (translatedShown > translatedTotal) {
        translatedShown = translatedTotal;
    }

    for (i = 0; i <= credit->length; i++) {
        if ((i == credit->length) || (text[i] == '\n')) {
            if (lineCount < ARRAY_COUNT(lineStarts)) {
                lineStarts[lineCount] = lineStart;
                lineEnds[lineCount] = i;
                roleLines[lineCount] = cn_credit_line_is_role(text, lineStart, i);
                lineCount++;
            }
            lineStart = i + 1;
        }
    }

    if (lineCount == 0) {
        return;
    }
    if ((credit->textId >= 0x4E40) && (credit->textId <= 0x4E47)) {
        y = 180;
    } else {
        s16 blockHeight = roleLines[lineCount - 1] ? 10 :
            (cn_credit_line_is_silnt_ravn(
                text, lineStarts[lineCount - 1], lineEnds[lineCount - 1]
            ) ? 21 : 14);
        for (lineIndex = 0; lineIndex + 1 < lineCount; lineIndex++) {
            blockHeight += cn_credit_line_step(roleLines[lineIndex], roleLines[lineIndex + 1]);
        }
        y = 96 - (blockHeight / 2);
    }

    for (lineIndex = 0; lineIndex < lineCount; lineIndex++) {
        bool roleLine = roleLines[lineIndex];
        s16 lineGlyphSize = roleLine ? 10 :
            (cn_credit_line_is_silnt_ravn(
                text, lineStarts[lineIndex], lineEnds[lineIndex]
            ) ? 21 : 14);
        lineStart = lineStarts[lineIndex];
        i = lineEnds[lineIndex];
        lineWidth = cn_credit_line_width(text, lineStart, i, lineGlyphSize);
        x = (CN_SCREEN_WIDTH - lineWidth) / 2;
        for (shown = lineStart; shown < i && translatedShown != 0; shown++) {
            const u8* glyph = cn_find_glyph(text[shown]);
            s16 advance = cn_credit_glyph_advance(text[shown], lineGlyphSize);
            if (glyph != NULL) {
                cn_draw_glyph(
                    gfxP, glyph, x + ((advance - lineGlyphSize) / 2), y,
                    lineGlyphSize, color, alpha, false
                );
            }
            x += advance;
            translatedShown--;
        }
        if (translatedShown == 0) {
            break;
        }
        if (lineIndex + 1 < lineCount) {
            y += cn_credit_line_step(roleLine, roleLines[lineIndex + 1]);
        }
    }
}

RECOMP_HOOK("DayTelop_Draw") void cn_day_telop_draw(DayTelopState* this) {
    sDayTelop = this;
    sDayTelopOpaStart = this->state.gfxCtx->polyOpa.p;
}

RECOMP_HOOK_RETURN("DayTelop_Draw") void cn_day_telop_draw_return(void) {
    Gfx opaque = gsDPSetRenderMode(G_RM_OPA_SURF, G_RM_OPA_SURF2);
    Gfx translucent = gsDPSetRenderMode(G_RM_XLU_SURF, G_RM_XLU_SURF2);
    Gfx* command;
    Gfx* end;

    if ((sDayTelop == NULL) || (sDayTelopOpaStart == NULL)) {
        return;
    }
    end = sDayTelop->state.gfxCtx->polyOpa.p;
    for (command = sDayTelopOpaStart; command < end; command++) {
        if ((command->words.w0 == opaque.words.w0) &&
            (command->words.w1 == opaque.words.w1)) {
            *command = translucent;
        }
    }
    sDayTelop = NULL;
    sDayTelopOpaStart = NULL;
}

static s16 cn_glyph_size(PlayState* play) {
    if (play->pauseCtx.bombersNotebookOpen) {
        return 19;
    }
    return CN_GLYPH_DRAW_SIZE;
}

static s16 cn_postman_timer_glyph_count(void) {
    return (gSaveContext.timerCurTimes[TIMER_ID_POSTMAN] >= SECONDS_TO_TIMER(10)) ? 5 : 4;
}

static void cn_format_timer(s32 time, u16* digits) {
    digits[0] = '0' + (time / SECONDS_TO_TIMER(360));
    time %= SECONDS_TO_TIMER(360);
    digits[1] = '0' + (time / SECONDS_TO_TIMER(60));
    time %= SECONDS_TO_TIMER(60);
    digits[2] = '\'';
    digits[3] = '0' + (time / SECONDS_TO_TIMER(10));
    time %= SECONDS_TO_TIMER(10);
    digits[4] = '0' + (time / SECONDS_TO_TIMER(1));
    time %= SECONDS_TO_TIMER(1);
    digits[5] = '"';
    digits[6] = '0' + (time / 10);
    digits[7] = '0' + (time % 10);
}

static s16 cn_line_width(const CnPage* page, s16 targetLine, s16 advance) {
    s16 line = 0;
    s16 width = 0;
    u16 i;
    for (i = 0; i < page->commandCount; i++) {
        u16 command = gCnCommands[page->commandOffset + i];
        if (command == CN_COMMAND_NEWLINE) {
            if (line == targetLine) {
                break;
            }
            line++;
            width = 0;
        } else if (command == CN_COMMAND_COLOR) {
            i++;
        } else if ((command >= CN_COMMAND_CONTROL_STICK) &&
                   (command <= CN_COMMAND_BUTTON_A)) {
            width += advance;
        } else if (command == CN_COMMAND_TIMER_POSTMAN) {
            width += advance * cn_postman_timer_glyph_count();
        } else if ((command == CN_COMMAND_TIMER_MINIGAME_2) ||
                   (command == CN_COMMAND_HS_DEKU_PLAYGROUND_DAY_1) ||
                   (command == CN_COMMAND_HS_DEKU_PLAYGROUND_DAY_2) ||
                   (command == CN_COMMAND_HS_DEKU_PLAYGROUND_DAY_3) ||
                   (command == CN_COMMAND_HS_HORSE_BACK_BALLOON)) {
            width += advance * 8;
        } else if (command == CN_COMMAND_HOURS_UNTIL_MOON_CRASH) {
            width += advance * 2;
        } else if (command == CN_COMMAND_HELD_ITEM_PRICE) {
            width += advance * 4;
        } else if ((command == CN_COMMAND_LOTTERY_CODE) ||
                   (command == CN_COMMAND_LOTTERY_CODE_GUESS)) {
            width += advance * 3;
        } else if (command == CN_COMMAND_RUPEES_SELECTED) {
            width += advance * 3;
        } else if (command == CN_COMMAND_RUPEES_TOTAL) {
            width += advance * 4;
        } else if (command == CN_COMMAND_TIME_UNTIL_NEW_DAY) {
            width += advance * 5;
        } else if ((command == CN_COMMAND_HS_TOWN_SHOOTING_GALLERY) ||
                   (command == CN_COMMAND_CHEST_FLAGS)) {
            width += advance * 4;
        } else if ((command >= CN_COMMAND_STRAY_FAIRIES_LEFT_STONE_TOWER) &&
                   (command <= CN_COMMAND_STRAY_FAIRIES_LEFT_WOODFALL)) {
            width += advance * 2;
        } else if (command == CN_COMMAND_STRAY_FAIRIES) {
            s16 value = gSaveContext.save.saveInfo.inventory
                            .strayFairies[gSaveContext.dungeonSceneSharedIndex];
            width += advance * ((value >= 10) ? 2 : 1);
        } else if (command == CN_COMMAND_TOKENS) {
            s16 value = (sPlay != NULL) ? Inventory_GetSkullTokenCount(sPlay->sceneId) : 0;
            width += advance * ((value >= 10) ? 2 : 1);
        } else if (command == CN_COMMAND_BOMBER_CODE) {
            width += advance * 5;
        } else if (command == CN_COMMAND_TIME_UNTIL_MOON_CRASH) {
            width += advance * 7;
        } else if (command == CN_COMMAND_OWL_WARP) {
            s16 owlWarpId = OWL_WARP_ENTRANCE;
            if ((sPlay != NULL) && !Map_CurRoomHasMapI(sPlay) &&
                (sPlay->sceneId != SCENE_SECOM)) {
                owlWarpId = sPlay->pauseCtx.cursorPoint[PAUSE_WORLD_MAP];
            }
            if ((owlWarpId < 0) || (owlWarpId >= OWL_WARP_MAX)) {
                owlWarpId = OWL_WARP_ENTRANCE;
            }
            width += advance * sCnOwlWarpLabels[owlWarpId].length;
        } else if ((command == CN_COMMAND_HS_BOAT_ARCHERY) ||
                   (command == CN_COMMAND_POINTS_BOAT_ARCHERY)) {
            width += advance * 4;
        } else if ((command >= CN_COMMAND_SPIDER_HOUSE_MASK_CODE_6) &&
                   (command <= CN_COMMAND_SPIDER_HOUSE_MASK_CODE_1)) {
            width += advance * 2;
        } else if (command == CN_COMMAND_INPUT_BANK) {
            continue;
        } else if ((command != CN_COMMAND_CHOICE_TWO) &&
                   (command != CN_COMMAND_CHOICE_THREE)) {
            width += advance;
        }
    }
    return width;
}

static s16 cn_line_x(MessageContext* msgCtx, const CnPage* page, s16 line, s16 advance) {
    s16 x = msgCtx->textPosXTarget;
    if (!((sTextId >= 0x1F52) && (sTextId <= 0x1F56)) &&
        ((msgCtx->textBoxProperties & 0xF000) != 0)) {
        s16 indent = (CN_TEXT_AREA_WIDTH - cn_line_width(page, line, advance)) / 2;
        if (indent > 0) {
            x += indent;
        }
    }
    if (msgCtx->itemId != CN_MESSAGE_ITEM_NONE) {
        x += ((sPlay != NULL) && sPlay->pauseCtx.bombersNotebookOpen) ? 50 : 16;
    }
    return x;
}

static bool cn_is_numeric_input(u8 textboxEndType);

static s16 cn_page_y(MessageContext* msgCtx, const CnPage* page) {
    s16 offset;
    if (cn_is_better_double_sot_prompt()) {
        return msgCtx->textPosYTarget;
    }
    if ((msgCtx->msgMode == MSGMODE_16) || (msgCtx->msgMode == MSGMODE_17)) {
        return msgCtx->textPosYTarget + 6;
    }
    if (cn_is_numeric_input(msgCtx->textboxEndType) ||
        (msgCtx->textBoxType == TEXTBOX_TYPE_OCARINA) ||
        (msgCtx->textBoxType == TEXTBOX_TYPE_4)) {
        return msgCtx->textPosYTarget;
    }
    if ((page->flags & CN_PAGE_FLAG_BOX_BREAK2) != 0) {
        if (page->lineCount <= 2) {
            offset = 26;
        } else if (page->lineCount == 3) {
            offset = 20;
        } else {
            offset = 14;
        }
    } else {
        offset = 26 - ((page->lineCount - 1) * 6);
        if (offset < 8) {
            offset = 8;
        }
    }
    return msgCtx->textboxYTarget + offset;
}

static s16 cn_page_index_for_draw(MessageContext* msgCtx) {
    s16 pageIndex = sPageIndex;

    if ((sTextId == 0x0C01) && (sMessage != NULL) && (sMessage->pageCount > 1)) {
        s16 choicePage = sMessage->pageCount - 1;
        if (msgCtx->textboxEndType == TEXTBOX_ENDTYPE_TWO_CHOICE) {
            return choicePage;
        }
        if (pageIndex >= choicePage) {
            pageIndex = choicePage - 1;
        }
    }
    return pageIndex;
}

static u16 cn_page_command_limit(MessageContext* msgCtx, const CnPage* page,
                                 u16* visibleBeatsOut) {
    u32 visibleBeats;
    u16 textDrawPos;

    *visibleBeatsOut = page->revealCount;
    if (page->revealCount == 0) {
        return page->commandCount;
    }
    if ((msgCtx->msgMode != MSGMODE_TEXT_DISPLAYING) &&
        (msgCtx->msgMode != MSGMODE_TEXT_DELAYED_BREAK) &&
        (msgCtx->msgMode != MSGMODE_9)) {
        return page->commandCount;
    }
    if (msgCtx->decodedTextLen == 0) {
        *visibleBeatsOut = 0;
        return 0;
    }

    textDrawPos = msgCtx->textDrawPos;
    if (textDrawPos > msgCtx->decodedTextLen) {
        textDrawPos = msgCtx->decodedTextLen;
    }
    visibleBeats = ((u32)textDrawPos * page->revealCount +
                    msgCtx->decodedTextLen - 1) /
                   msgCtx->decodedTextLen;
    if (visibleBeats == 0) {
        *visibleBeatsOut = 0;
        return 0;
    }
    if (visibleBeats > page->revealCount) {
        visibleBeats = page->revealCount;
    }
    *visibleBeatsOut = visibleBeats;
    return gCnRevealEnds[page->revealOffset + visibleBeats - 1];
}

static bool cn_reveal_fade_skipped(MessageContext* msgCtx, s16 pageIndex,
                                   u16 visibleBeats) {
    if ((msgCtx->msgMode != MSGMODE_TEXT_DISPLAYING) ||
        (visibleBeats == 0) || (msgCtx->textDrawPos >= msgCtx->decodedTextLen)) {
        return true;
    }

    if (!sRevealFadeValid || (sRevealFadeTextId != sTextId) ||
        (sRevealFadePageIndex != pageIndex) ||
        (visibleBeats < sRevealFadeVisibleBeats)) {
        sRevealFadeValid = true;
        sRevealFadeTextId = sTextId;
        sRevealFadePageIndex = pageIndex;
        sRevealFadeVisibleBeats = visibleBeats;
        sRevealFadeSkipped = visibleBeats > 1;
    } else if (visibleBeats > sRevealFadeVisibleBeats) {
        u16 revealDelta = visibleBeats - sRevealFadeVisibleBeats;
        sRevealFadeVisibleBeats = visibleBeats;
        sRevealFadeSkipped = revealDelta > 1;
    }
    return sRevealFadeSkipped;
}

static u8 cn_reveal_beat_alpha(MessageContext* msgCtx, const CnPage* page,
                               u16 revealBeat, bool skipped) {
    u32 revealPos;
    u32 revealAge;
    u16 fadeAlpha;

    if (skipped || (page->revealCount == 0) ||
        (revealBeat >= page->revealCount)) {
        return msgCtx->textColorAlpha;
    }

    revealPos = (((u32)revealBeat * msgCtx->decodedTextLen) /
                 page->revealCount) + 1;
    if (msgCtx->textDrawPos < revealPos) {
        return 0;
    }
    revealAge = msgCtx->textDrawPos - revealPos;
    if (revealAge >= CN_REVEAL_FADE_FRAMES) {
        return msgCtx->textColorAlpha;
    }
    fadeAlpha = CN_REVEAL_FADE_ALPHA_START +
                (revealAge * CN_REVEAL_FADE_ALPHA_STEP);
    return (u8)(((u16)msgCtx->textColorAlpha * fadeAlpha + 127) / 255);
}

static void cn_draw_page(PlayState* play, Gfx** gfxP) {
    MessageContext* msgCtx = &play->msgCtx;
    const CnPage* page;
    Gfx* gfx = *gfxP;
    Color_RGB8 color = cn_color(0, msgCtx);
    s16 x;
    s16 baseX;
    s16 y;
    s16 choiceX = 0;
    s16 choiceIndex = -1;
    s16 lineIndex = 0;
    s16 glyphSize;
    s16 pageIndex;
    u16 commandLimit;
    u16 visibleBeats;
    u16 revealBeat = 0;
    bool revealFadeSkipped;
    u16 i;

    if (sMessage == NULL) {
        return;
    }
    pageIndex = cn_page_index_for_draw(msgCtx);
    if ((pageIndex < 0) || (pageIndex >= sMessage->pageCount)) {
        return;
    }
    page = &gCnPages[sMessage->firstPage + pageIndex];
    commandLimit = cn_page_command_limit(msgCtx, page, &visibleBeats);
    revealFadeSkipped = cn_reveal_fade_skipped(msgCtx, pageIndex, visibleBeats);
    glyphSize = cn_glyph_size(play);
    baseX = cn_line_x(msgCtx, page, 0, glyphSize);
    x = baseX;
    y = cn_page_y(msgCtx, page);

    gDPPipeSync(gfx++);
    gDPSetAlphaCompare(gfx++, G_AC_NONE);
    gDPSetRenderMode(gfx++, G_RM_XLU_SURF, G_RM_XLU_SURF2);
    gDPSetCombineLERP(gfx++, 0, 0, 0, PRIMITIVE, TEXEL0, 0, PRIMITIVE, 0,
                      0, 0, 0, PRIMITIVE, TEXEL0, 0, PRIMITIVE, 0);
    gDPSetTextureFilter(gfx++, G_TF_BILERP);
    *gfxP = gfx;

    for (i = 0; i < commandLimit; i++) {
        u16 command = gCnCommands[page->commandOffset + i];
        u8 commandAlpha;
        while ((revealBeat < visibleBeats) &&
               (i >= gCnRevealEnds[page->revealOffset + revealBeat])) {
            revealBeat++;
        }
        commandAlpha = cn_reveal_beat_alpha(msgCtx, page, revealBeat,
                                            revealFadeSkipped);
        if (command == CN_COMMAND_NEWLINE) {
            if (choiceIndex >= 0) {
                choiceIndex++;
                x = choiceX;
                if (choiceIndex < ARRAY_COUNT(msgCtx->choicePosY)) {
                    y = msgCtx->choicePosY[choiceIndex];
                }
            } else {
                lineIndex++;
                baseX = cn_line_x(msgCtx, page, lineIndex, glyphSize);
                x = baseX;
                y += msgCtx->lineHeight;
            }
            continue;
        }
        if ((command == CN_COMMAND_COLOR) && ((i + 1) < page->commandCount)) {
            color = cn_color(gCnCommands[page->commandOffset + ++i], msgCtx);
            continue;
        }
        if (command == CN_COMMAND_INPUT_BANK) {
            continue;
        }
        if ((command == CN_COMMAND_CHOICE_TWO) || (command == CN_COMMAND_CHOICE_THREE)) {
            choiceIndex = (command == CN_COMMAND_CHOICE_TWO) ? 1 : 0;
            choiceX = msgCtx->textPosXTarget +
                      ((command == CN_COMMAND_CHOICE_TWO) ? 10 : 0);
            x = choiceX;
            y = msgCtx->choicePosY[choiceIndex];
            continue;
        }
        if (command == CN_COMMAND_PLAYER_NAME) {
            command = 0x6797; /* 林 */
        }
        if ((command >= CN_COMMAND_CONTROL_STICK) &&
            (command <= CN_COMMAND_BUTTON_A)) {
            static const Color_RGB8 buttonColors[] = {
                { 80, 90, 255 },   /* A */
                { 70, 255, 80 },   /* B */
                { 255, 255, 50 },  /* C */
                { 180, 180, 200 }, /* L */
                { 180, 180, 200 }, /* R */
                { 180, 180, 200 }, /* Z */
                { 255, 255, 50 },  /* C-Up */
                { 255, 255, 50 },  /* C-Down */
                { 255, 255, 50 },  /* C-Left */
                { 255, 255, 50 },  /* C-Right */
                { 70, 255, 80 },   /* Z target */
                { 180, 180, 200 }, /* Control Stick */
            };
            s16 iconIndex = CN_COMMAND_BUTTON_A - command;
            cn_draw_glyph_subpixel(gfxP, gCnButtonIconTextures[iconIndex], x, y,
                                   glyphSize, CN_BUTTON_ICON_X_QUARTER_OFFSET,
                                   buttonColors[iconIndex], commandAlpha, false);
            x += glyphSize;
            continue;
        }
        if (command == CN_COMMAND_TIMER_POSTMAN) {
            s32 time = gSaveContext.timerCurTimes[TIMER_ID_POSTMAN];
            u16 digits[5];
            s16 first;
            s16 j;

            digits[0] = '0' + (time / SECONDS_TO_TIMER(10));
            time %= SECONDS_TO_TIMER(10);
            digits[1] = '0' + (time / SECONDS_TO_TIMER(1));
            time %= SECONDS_TO_TIMER(1);
            digits[2] = '"';
            digits[3] = '0' + (time / 10);
            digits[4] = '0' + (time % 10);
            first = (digits[0] == '0') ? 1 : 0;

            for (j = first; j < ARRAY_COUNT(digits); j++) {
                const u8* timerGlyph = cn_find_glyph(digits[j]);
                if (timerGlyph != NULL) {
                    bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                  (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                  !play->pauseCtx.bombersNotebookOpen;
                    cn_draw_glyph(gfxP, timerGlyph, x, y, glyphSize, color,
                                  commandAlpha, shadow);
                }
                x += glyphSize;
            }
            continue;
        }
        if ((command == CN_COMMAND_TIMER_MINIGAME_2) ||
            (command == CN_COMMAND_HS_DEKU_PLAYGROUND_DAY_1) ||
            (command == CN_COMMAND_HS_DEKU_PLAYGROUND_DAY_2) ||
            (command == CN_COMMAND_HS_DEKU_PLAYGROUND_DAY_3) ||
            (command == CN_COMMAND_HS_HORSE_BACK_BALLOON)) {
            s32 time;
            u16 digits[8];
            bool loadDigit;
            s16 j;

            if (command == CN_COMMAND_TIMER_MINIGAME_2) {
                time = gSaveContext.timerCurTimes[TIMER_ID_MINIGAME_2];
                loadDigit = false;
            } else if (command == CN_COMMAND_HS_HORSE_BACK_BALLOON) {
                time = HS_GET_HORSE_BACK_BALLOON_TIME();
                loadDigit = false;
            } else {
                s16 day = CN_COMMAND_HS_DEKU_PLAYGROUND_DAY_1 - command;
                time = gSaveContext.save.saveInfo.dekuPlaygroundHighScores[day];
                loadDigit = true;
            }
            cn_format_timer(time, digits);

            for (j = 0; j < ARRAY_COUNT(digits); j++) {
                if (((command == CN_COMMAND_TIMER_MINIGAME_2) ||
                     (command == CN_COMMAND_HS_HORSE_BACK_BALLOON)) &&
                    ((j == 4) || ((j != 2) && (j != 5) && (digits[j] != '0')))) {
                    loadDigit = true;
                }
                if (loadDigit) {
                    const u8* timerGlyph = cn_find_glyph(digits[j]);
                    if (timerGlyph != NULL) {
                        bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                      (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                      !play->pauseCtx.bombersNotebookOpen;
                        cn_draw_glyph(gfxP, timerGlyph, x, y, glyphSize, color,
                                      commandAlpha, shadow);
                    }
                    x += glyphSize;
                }
            }
            continue;
        }
        if (command == CN_COMMAND_HOURS_UNTIL_MOON_CRASH) {
            s16 hours = TIME_TO_HOURS_F_ALT(TIME_UNTIL_MOON_CRASH);
            u16 digits[2];
            s16 first;
            s16 j;

            digits[0] = '0' + (hours / 10);
            digits[1] = '0' + (hours % 10);
            first = (hours >= 10) ? 0 : 1;
            for (j = first; j < ARRAY_COUNT(digits); j++) {
                const u8* hourGlyph = cn_find_glyph(digits[j]);
                if (hourGlyph != NULL) {
                    bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                  (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                  !play->pauseCtx.bombersNotebookOpen;
                    cn_draw_glyph(gfxP, hourGlyph, x, y, glyphSize, color,
                                  commandAlpha, shadow);
                }
                x += glyphSize;
            }
            continue;
        }
        if (command == CN_COMMAND_HELD_ITEM_PRICE) {
            Player* player = GET_PLAYER(play);
            s32 price = gItemPrices[GET_CUR_FORM_BTN_ITEM(player->heldItemButton)];
            s16 divisor = 1000;
            bool started = false;

            while (divisor > 0) {
                s16 digit = price / divisor;
                price %= divisor;
                if ((digit != 0) || started || (divisor == 1)) {
                    const u8* priceGlyph = cn_find_glyph('0' + digit);
                    if (priceGlyph != NULL) {
                        bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                      (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                      !play->pauseCtx.bombersNotebookOpen;
                        cn_draw_glyph(gfxP, priceGlyph, x, y, glyphSize, color,
                                      commandAlpha, shadow);
                    }
                    x += glyphSize;
                    started = true;
                }
                divisor /= 10;
            }
            continue;
        }
        if ((command == CN_COMMAND_LOTTERY_CODE) ||
            (command == CN_COMMAND_LOTTERY_CODE_GUESS)) {
            u16 digits[3];
            s16 j;

            if (command == CN_COMMAND_LOTTERY_CODE) {
                digits[0] = gSaveContext.save.saveInfo.lotteryCodes[CURRENT_DAY - 1][0];
                digits[1] = gSaveContext.save.saveInfo.lotteryCodes[CURRENT_DAY - 1][1];
                digits[2] = gSaveContext.save.saveInfo.lotteryCodes[CURRENT_DAY - 1][2];
            } else {
                digits[0] = (HS_GET_LOTTERY_CODE_GUESS() & 0xF00) >> 8;
                digits[1] = (HS_GET_LOTTERY_CODE_GUESS() & 0xF0) >> 4;
                digits[2] = HS_GET_LOTTERY_CODE_GUESS() & 0xF;
            }
            for (j = 0; j < ARRAY_COUNT(digits); j++) {
                const u8* digitGlyph = cn_find_glyph('0' + digits[j]);
                if (digitGlyph != NULL) {
                    bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                  (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                  !play->pauseCtx.bombersNotebookOpen;
                    cn_draw_glyph(gfxP, digitGlyph, x, y, glyphSize, color,
                                  commandAlpha, shadow);
                }
                x += glyphSize;
            }
            continue;
        }
        if ((command == CN_COMMAND_RUPEES_SELECTED) ||
            (command == CN_COMMAND_RUPEES_TOTAL)) {
            s32 value = (command == CN_COMMAND_RUPEES_SELECTED) ?
                            msgCtx->rupeesSelected : msgCtx->rupeesTotal;
            s16 divisor = (command == CN_COMMAND_RUPEES_SELECTED) ? 100 : 1000;
            bool started = false;

            while (divisor > 0) {
                s16 digit = value / divisor;
                value %= divisor;
                if ((digit != 0) || started || (divisor == 1)) {
                    const u8* digitGlyph = cn_find_glyph('0' + digit);
                    if (digitGlyph != NULL) {
                        bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                      (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                      !play->pauseCtx.bombersNotebookOpen;
                        cn_draw_glyph(gfxP, digitGlyph, x, y, glyphSize, color,
                                      commandAlpha, shadow);
                    }
                    x += glyphSize;
                    started = true;
                }
                divisor /= 10;
            }
            continue;
        }
        if (command == CN_COMMAND_TIME_UNTIL_NEW_DAY) {
            s32 minutes = (s32)TIME_TO_MINUTES_F(TIME_UNTIL_NEW_DAY);
            u16 digits[5];
            s16 j;

            digits[0] = '0' + ((minutes / 60) / 10);
            digits[1] = '0' + ((minutes / 60) % 10);
            digits[2] = ':';
            digits[3] = '0' + ((minutes % 60) / 10);
            digits[4] = '0' + (minutes % 10);
            for (j = 0; j < ARRAY_COUNT(digits); j++) {
                const u8* timeGlyph = cn_find_glyph(digits[j]);
                if (timeGlyph != NULL) {
                    bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                  (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                  !play->pauseCtx.bombersNotebookOpen;
                    cn_draw_glyph(gfxP, timeGlyph, x, y, glyphSize, color,
                                  commandAlpha, shadow);
                }
                x += glyphSize;
            }
            continue;
        }
        if ((command == CN_COMMAND_HS_TOWN_SHOOTING_GALLERY) ||
            (command == CN_COMMAND_CHEST_FLAGS)) {
            s32 value = (command == CN_COMMAND_HS_TOWN_SHOOTING_GALLERY) ?
                            HS_GET_TOWN_SHOOTING_GALLERY_HIGH_SCORE() :
                            Flags_GetAllTreasure(play);
            s16 divisor = 1000;
            bool started = false;

            while (divisor > 0) {
                s16 digit = value / divisor;
                value %= divisor;
                if ((digit != 0) || started || (divisor == 1)) {
                    const u8* digitGlyph = cn_find_glyph('0' + digit);
                    if (digitGlyph != NULL) {
                        bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                      (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                      !play->pauseCtx.bombersNotebookOpen;
                        cn_draw_glyph(gfxP, digitGlyph, x, y, glyphSize, color,
                                      commandAlpha, shadow);
                    }
                    x += glyphSize;
                    started = true;
                }
                divisor /= 10;
            }
            continue;
        }
        if ((command >= CN_COMMAND_STRAY_FAIRIES_LEFT_STONE_TOWER) &&
            (command <= CN_COMMAND_STRAY_FAIRIES_LEFT_WOODFALL)) {
            s16 dungeon = CN_COMMAND_STRAY_FAIRIES_LEFT_WOODFALL - command;
            s16 value = STRAY_FAIRY_SCATTERED_TOTAL -
                        gSaveContext.save.saveInfo.inventory.strayFairies[dungeon];
            s16 divisor = 10;
            bool started = false;

            while (divisor > 0) {
                s16 digit = value / divisor;
                value %= divisor;
                if ((digit != 0) || started || (divisor == 1)) {
                    const u8* digitGlyph = cn_find_glyph('0' + digit);
                    if (digitGlyph != NULL) {
                        bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                      (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                      !play->pauseCtx.bombersNotebookOpen;
                        cn_draw_glyph(gfxP, digitGlyph, x, y, glyphSize, color,
                                      commandAlpha, shadow);
                    }
                    x += glyphSize;
                    started = true;
                }
                divisor /= 10;
            }
            continue;
        }
        if ((command == CN_COMMAND_STRAY_FAIRIES) || (command == CN_COMMAND_TOKENS)) {
            s16 value = (command == CN_COMMAND_STRAY_FAIRIES)
                            ? gSaveContext.save.saveInfo.inventory
                                  .strayFairies[gSaveContext.dungeonSceneSharedIndex]
                            : Inventory_GetSkullTokenCount(play->sceneId);
            s16 divisor = 10;
            bool started = false;

            while (divisor > 0) {
                s16 digit = value / divisor;
                value %= divisor;
                if ((digit != 0) || started || (divisor == 1)) {
                    const u8* digitGlyph = cn_find_glyph('0' + digit);
                    if (digitGlyph != NULL) {
                        bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                      (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                      !play->pauseCtx.bombersNotebookOpen;
                        cn_draw_glyph(gfxP, digitGlyph, x, y, glyphSize, color,
                                      commandAlpha, shadow);
                    }
                    x += glyphSize;
                    started = true;
                }
                divisor /= 10;
            }
            continue;
        }
        if (command == CN_COMMAND_BOMBER_CODE) {
            s16 j;

            for (j = 0; j < ARRAY_COUNT(gSaveContext.save.saveInfo.bomberCode); j++) {
                const u8* digitGlyph =
                    cn_find_glyph('0' + gSaveContext.save.saveInfo.bomberCode[j]);
                if (digitGlyph != NULL) {
                    bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                  (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                  !play->pauseCtx.bombersNotebookOpen;
                    cn_draw_glyph(gfxP, digitGlyph, x, y, glyphSize, color,
                                  commandAlpha, shadow);
                }
                x += glyphSize;
            }
            continue;
        }
        if (command == CN_COMMAND_TIME_UNTIL_MOON_CRASH) {
            s32 minutes = (s32)TIME_TO_MINUTES_F(TIME_UNTIL_MOON_CRASH);
            u16 timeText[7] = {
                '0' + ((minutes / 60) / 10),
                '0' + ((minutes / 60) % 10),
                0x5C0F,
                0x65F6,
                '0' + ((minutes % 60) / 10),
                '0' + (minutes % 10),
                0x5206,
            };
            s16 j;

            for (j = 0; j < ARRAY_COUNT(timeText); j++) {
                const u8* timeGlyph = cn_find_glyph(timeText[j]);
                if (timeGlyph != NULL) {
                    bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                  (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                  !play->pauseCtx.bombersNotebookOpen;
                    cn_draw_glyph(gfxP, timeGlyph, x, y, glyphSize, color,
                                  commandAlpha, shadow);
                }
                x += glyphSize;
            }
            continue;
        }
        if (command == CN_COMMAND_OWL_WARP) {
            s16 owlWarpId;
            const CnOwlWarpLabel* label;
            s16 j;

            if (Map_CurRoomHasMapI(play) || (play->sceneId == SCENE_SECOM)) {
                owlWarpId = OWL_WARP_ENTRANCE;
            } else {
                owlWarpId = play->pauseCtx.cursorPoint[PAUSE_WORLD_MAP];
            }
            if ((owlWarpId < 0) || (owlWarpId >= OWL_WARP_MAX)) {
                owlWarpId = OWL_WARP_ENTRANCE;
            }
            label = &sCnOwlWarpLabels[owlWarpId];
            for (j = 0; j < label->length; j++) {
                const u8* labelGlyph = cn_find_glyph(label->text[j]);
                if (labelGlyph != NULL) {
                    bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                  (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                  !play->pauseCtx.bombersNotebookOpen;
                    cn_draw_glyph(gfxP, labelGlyph, x, y, glyphSize, color,
                                  commandAlpha, shadow);
                }
                x += glyphSize;
            }
            continue;
        }
        if ((command == CN_COMMAND_HS_BOAT_ARCHERY) ||
            (command == CN_COMMAND_POINTS_BOAT_ARCHERY)) {
            s32 value = (command == CN_COMMAND_HS_BOAT_ARCHERY) ?
                            HS_GET_BOAT_ARCHERY_HIGH_SCORE() : gSaveContext.minigameScore;
            s16 divisor = 1000;
            bool started = false;

            while (divisor > 0) {
                s16 digit = value / divisor;
                value %= divisor;
                if ((digit != 0) || started || (divisor == 1)) {
                    const u8* digitGlyph = cn_find_glyph('0' + digit);
                    if (digitGlyph != NULL) {
                        bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                      (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                      !play->pauseCtx.bombersNotebookOpen;
                        cn_draw_glyph(gfxP, digitGlyph, x, y, glyphSize, color,
                                      commandAlpha, shadow);
                    }
                    x += glyphSize;
                    started = true;
                }
                divisor /= 10;
            }
            continue;
        }
        if ((command >= CN_COMMAND_SPIDER_HOUSE_MASK_CODE_6) &&
            (command <= CN_COMMAND_SPIDER_HOUSE_MASK_CODE_1)) {
            static const u16 labels[][2] = {
                { 0x7EA2, 0x8272 }, /* 红色 */
                { 0x84DD, 0x8272 }, /* 蓝色 */
                { 0x9EC4, 0x8272 }, /* 黄色 */
                { 0x7EFF, 0x8272 }, /* 绿色 */
            };
            static const u8 colors[] = { 1, 3, 4, 2 };
            s16 codeIndex = CN_COMMAND_SPIDER_HOUSE_MASK_CODE_1 - command;
            s16 mask = gSaveContext.save.saveInfo.spiderHouseMaskOrder[codeIndex];
            Color_RGB8 maskColor = cn_color(colors[mask], msgCtx);
            s16 j;

            for (j = 0; j < 2; j++) {
                const u8* maskGlyph = cn_find_glyph(labels[mask][j]);
                if (maskGlyph != NULL) {
                    bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                                  (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                                  !play->pauseCtx.bombersNotebookOpen;
                    cn_draw_glyph(gfxP, maskGlyph, x, y, glyphSize, maskColor,
                                  commandAlpha, shadow);
                }
                x += glyphSize;
            }
            continue;
        }

        const u8* glyph = cn_find_glyph(command);
        if (glyph != NULL) {
            bool shadow = (msgCtx->textBoxType != TEXTBOX_TYPE_CLEAR) &&
                          (msgCtx->textBoxType != TEXTBOX_TYPE_NOTEBOOK_NOTIFICATION) &&
                          !play->pauseCtx.bombersNotebookOpen;
            cn_draw_glyph(gfxP, glyph, x, y, glyphSize, color, commandAlpha, shadow);
        }
        x += glyphSize;
    }
}

static bool cn_message_draws_text_this_frame(MessageContext* msgCtx) {
    if (msgCtx->msgLength == 0) {
        return false;
    }

    if (cn_is_better_double_sot_prompt()) {
        return (msgCtx->msgMode == MSGMODE_TEXT_DISPLAYING) ||
               (msgCtx->msgMode == MSGMODE_TEXT_AWAIT_INPUT) ||
               (msgCtx->msgMode == MSGMODE_TEXT_DELAYED_BREAK) ||
               (msgCtx->msgMode == MSGMODE_9) ||
               (msgCtx->msgMode == MSGMODE_TEXT_AWAIT_NEXT) ||
               (msgCtx->msgMode == MSGMODE_TEXT_DONE) ||
               (msgCtx->msgMode == MSGMODE_16) ||
               (msgCtx->msgMode == MSGMODE_17);
    }

    switch (msgCtx->msgMode) {
        case MSGMODE_TEXT_CONTINUING:
            return msgCtx->stateTimer == 1;

        case MSGMODE_TEXT_DISPLAYING:
        case MSGMODE_TEXT_AWAIT_INPUT:
        case MSGMODE_TEXT_DELAYED_BREAK:
        case MSGMODE_9:
        case MSGMODE_TEXT_AWAIT_NEXT:
        case MSGMODE_TEXT_DONE:
        case MSGMODE_E:
        case MSGMODE_OCARINA_FAIL:
        case MSGMODE_SETUP_DISPLAY_SONG_PLAYED:
        case MSGMODE_DISPLAY_SONG_PLAYED:
        case MSGMODE_DISPLAY_SONG_PLAYED_TEXT_BEGIN:
        case MSGMODE_16:
        case MSGMODE_17:
        case MSGMODE_19:
        case MSGMODE_SONG_DEMONSTRATION:
        case MSGMODE_SONG_DEMONSTRATION_DONE:
        case MSGMODE_SONG_PROMPT:
        case MSGMODE_33:
        case MSGMODE_SONG_PROMPT_SUCCESS:
        case MSGMODE_SONG_PROMPT_FAIL:
        case MSGMODE_OCARINA_AWAIT_INPUT:
        case MSGMODE_22:
        case MSGMODE_SCARECROW_LONG_RECORDING_START:
        case MSGMODE_SCARECROW_LONG_RECORDING_ONGOING:
        case MSGMODE_SCARECROW_SPAWN_RECORDING_START:
        case MSGMODE_SCARECROW_SPAWN_RECORDING_ONGOING:
        case MSGMODE_SCARECROW_SPAWN_RECORDING_DONE:
        case MSGMODE_34:
        case MSGMODE_35:
        case MSGMODE_36:
        case MSGMODE_37:
            return true;

        case MSGMODE_OCARINA_STARTING:
        case MSGMODE_SONG_DEMONSTRATION_STARTING:
        case MSGMODE_SONG_PROMPT_STARTING:
        case MSGMODE_32:
        case MSGMODE_OCARINA_PLAYING:
            return (msgCtx->ocarinaAction != OCARINA_ACTION_FREE_PLAY) &&
                   (msgCtx->ocarinaAction != OCARINA_ACTION_CHECK_NOTIME);

        default:
            return false;
    }
}

static bool cn_is_scene_title_mode(u8 msgMode) {
    return (msgMode >= MSGMODE_SCENE_TITLE_CARD_FADE_IN_BACKGROUND) &&
           (msgMode <= MSGMODE_SCENE_TITLE_CARD_FADE_OUT_BACKGROUND);
}

static bool cn_is_text_visible(MessageContext* msgCtx) {
    return (msgCtx->textBoxType == TEXTBOX_TYPE_CLEAR) ||
           (msgCtx->textBoxType == TEXTBOX_TYPE_OCARINA) ||
           (msgCtx->textBoxType == TEXTBOX_TYPE_4) ||
           (msgCtx->textBoxType == TEXTBOX_TYPE_CLEAR_DISPLAY_ALL) ||
           (msgCtx->textBoxType == TEXTBOX_TYPE_B) ||
           (msgCtx->textBoxType == TEXTBOX_TYPE_OCARINA_FREE_PLAY) ||
           (msgCtx->textboxColorAlphaCurrent != 0) ||
           (msgCtx->textboxColorAlphaTarget != 0);
}

static void cn_draw_scene_title(PlayState* play, Gfx** gfxP) {
    MessageContext* msgCtx = &play->msgCtx;
    const CnPage* page;
    Gfx* gfx = *gfxP;
    Color_RGB8 color = { 255, 245, 217 };
    bool dayTelop = (sTextId >= 0x1BB2) && (sTextId <= 0x1BB6);
    s16 glyphSize = CN_SCENE_TITLE_GLYPH_DRAW_SIZE;
    s16 line = 0;
    s16 x;
    s16 y = msgCtx->textPosYTarget;
    u16 i;

    if ((sMessage == NULL) || (sPageIndex < 0) || (sPageIndex >= sMessage->pageCount)) {
        return;
    }
    page = &gCnPages[sMessage->firstPage + sPageIndex];
    x = msgCtx->textPosXTarget + (dayTelop ? msgCtx->lineIndent[0] : 0);

    gDPPipeSync(gfx++);
    gDPSetAlphaCompare(gfx++, G_AC_NONE);
    gDPSetRenderMode(gfx++, G_RM_XLU_SURF, G_RM_XLU_SURF2);
    gDPSetCombineLERP(gfx++, 0, 0, 0, PRIMITIVE, TEXEL0, 0, PRIMITIVE, 0,
                      0, 0, 0, PRIMITIVE, TEXEL0, 0, PRIMITIVE, 0);
    gDPSetTextureFilter(gfx++, G_TF_BILERP);
    *gfxP = gfx;

    for (i = 0; i < page->commandCount; i++) {
        u16 command = gCnCommands[page->commandOffset + i];
        if (command == CN_COMMAND_NEWLINE) {
            if (!dayTelop || (++line >= ARRAY_COUNT(msgCtx->lineIndent))) {
                break;
            }
            x = msgCtx->textPosXTarget + msgCtx->lineIndent[line];
            y = msgCtx->textPosYTarget + (msgCtx->lineHeight * line);
            color = cn_color(0, msgCtx);
            continue;
        }
        if (command == CN_COMMAND_COLOR) {
            if ((++i < page->commandCount) && dayTelop && (line > 0)) {
                color = cn_color(gCnCommands[page->commandOffset + i], msgCtx);
            }
            continue;
        }
        if (command < CN_COMMAND_INPUT_BANK) {
            const u8* glyph = cn_find_glyph_in(gCnGlyphBitmapsTitle, command);
            if (glyph != NULL) {
                cn_draw_glyph(gfxP, glyph, x, y, glyphSize, color,
                              msgCtx->textColorAlpha, false);
            }
            x += glyphSize;
        }
    }
}

static bool cn_is_numeric_input(u8 textboxEndType) {
    return (textboxEndType == TEXTBOX_ENDTYPE_INPUT_BANK) ||
           (textboxEndType == TEXTBOX_ENDTYPE_INPUT_DOGGY_RACETRACK_BET) ||
           (textboxEndType == TEXTBOX_ENDTYPE_INPUT_BOMBER_CODE) ||
           (textboxEndType == TEXTBOX_ENDTYPE_INPUT_LOTTERY_CODE) ||
           (textboxEndType == TEXTBOX_ENDTYPE_64);
}

static void cn_normalize_dog_bet_input(MessageContext* msgCtx) {
    char* digits = &msgCtx->decodedBuffer.schar[msgCtx->codeBufOffset];
    if ((digits[0] < '0') || (digits[0] > '9')) {
        digits[0] = '0';
    }
    digits[1] = '0';
    msgCtx->rupeesSelected = (digits[0] - '0') * 10;
}

RECOMP_HOOK("func_80149048") void cn_dog_bet_input(PlayState* play) {
    cn_normalize_dog_bet_input(&play->msgCtx);
}

static void cn_draw_numeric_input(PlayState* play, Gfx** gfxP) {
    MessageContext* msgCtx = &play->msgCtx;
    Color_RGB8 color = cn_color(1, msgCtx);
    s16 count;
    s16 step = (s16)(16.0f * msgCtx->textCharScale);
    s16 glyphSize = cn_glyph_size(play);
    s16 digitOffsetX = 9 - (glyphSize / 2);
    s16 inputLine = msgCtx->inputLineNumber;
    s16 x = msgCtx->lineIndent[inputLine] + (step * 5) + digitOffsetX;
    s16 y = msgCtx->textPosYTarget + (msgCtx->lineHeight * inputLine);
    s16 i;

    if (msgCtx->textboxEndType == TEXTBOX_ENDTYPE_INPUT_BOMBER_CODE) {
        count = 5;
    } else if ((msgCtx->textboxEndType == TEXTBOX_ENDTYPE_INPUT_BANK) ||
               (msgCtx->textboxEndType == TEXTBOX_ENDTYPE_INPUT_LOTTERY_CODE)) {
        count = 3;
    } else if (msgCtx->textboxEndType == TEXTBOX_ENDTYPE_INPUT_DOGGY_RACETRACK_BET) {
        count = 2;
    } else {
        return;
    }

    for (i = 0; i < count; i++) {
        u16 digit;
        if ((msgCtx->textboxEndType == TEXTBOX_ENDTYPE_INPUT_BOMBER_CODE) ||
            (msgCtx->textboxEndType == TEXTBOX_ENDTYPE_INPUT_LOTTERY_CODE)) {
            digit = '0' + msgCtx->codeGuessDigits[i];
        } else {
            digit = msgCtx->decodedBuffer.schar[msgCtx->codeBufOffset + i];
        }
        const u8* glyph = cn_find_glyph(digit);
        if (glyph != NULL) {
            cn_draw_glyph(gfxP, glyph, x, y, glyphSize, color, sSavedTextAlpha, true);
        }
        x += step;
    }
}

static void cn_blank_vanilla_text(MessageContext* msgCtx) {
    u16 i = 0;
    if (cn_is_numeric_input(msgCtx->textboxEndType)) {
        return;
    }
    while (i <= msgCtx->decodedTextLen) {
        u8 value = msgCtx->decodedBuffer.schar[i];
        if (((sTextId == 0x0450) || (sTextId == 0x046E)) &&
            (i >= msgCtx->codeBufOffset) && (i < (msgCtx->codeBufOffset + 3))) {
            i++;
            continue;
        }
        if ((value == MESSAGE_TEXT_SPEED) || (value == MESSAGE_SHIFT)) {
            i += 2;
        } else if ((value == MESSAGE_BOX_BREAK_DELAYED) || (value == MESSAGE_FADE) ||
                   (value == MESSAGE_FADE_SKIPPABLE) || (value == MESSAGE_SFX) ||
                   (value == MESSAGE_DELAY)) {
            i += 3;
        } else if ((value <= MESSAGE_DELAY) || (value >= MESSAGE_END)) {
            i++;
        } else {
            msgCtx->decodedBuffer.schar[i++] = ' ';
        }
    }
}

RECOMP_HOOK("Message_OpenText") void cn_message_open(PlayState* play, u16 textId) {
    sPlay = play;
}

RECOMP_HOOK_RETURN("Message_OpenText") void cn_message_open_return(void) {
    cn_select_message(sPlay->msgCtx.currentTextId);
}

/* Message_PauseMenu_ShowDescription in current decomp naming. */
RECOMP_HOOK("func_801514B0") void cn_pause_description(
    PlayState* play, u16 textId, u8 textBoxPos) {
    sPlay = play;
}

RECOMP_HOOK_RETURN("func_801514B0") void cn_pause_description_return(void) {
    cn_select_message(sPlay->msgCtx.currentTextId);
}

RECOMP_HOOK("Message_DecodeNES") void cn_message_decode(PlayState* play) {
    u16 textId;
    sPlay = play;
    if (cn_owls_never_quit_loaded() && (play->msgCtx.currentTextId == 0x0C01) &&
        (play->msgCtx.msgBufPos == 269)) {
        /* Skip the two retail warning pages and decode the final choice page. */
        play->msgCtx.msgBufPos = 530;
    }
    textId = cn_desired_message_id(play);
    if (sTextId != textId) {
        cn_select_message(textId);
    }
}

RECOMP_HOOK_RETURN("Message_DecodeNES") void cn_message_decode_return(void) {
    if (sMessage != NULL) {
        if (sPlay->msgCtx.textboxEndType == TEXTBOX_ENDTYPE_INPUT_DOGGY_RACETRACK_BET) {
            cn_normalize_dog_bet_input(&sPlay->msgCtx);
        }
        if ((sPageIndex + 1) < sMessage->pageCount) {
            sPageIndex++;
        }
        cn_blank_vanilla_text(&sPlay->msgCtx);
    }
}

RECOMP_HOOK("Message_DrawMain") void cn_message_draw(PlayState* play, Gfx** gfxP) {
    sPlay = play;
    sGfxP = gfxP;
    sCredit = play->msgCtx.textIsCredits ? cn_find_credit(play->msgCtx.currentTextId) : NULL;
    sCreditTextHidden = (sCredit != NULL);
    if (sCreditTextHidden) {
        sSavedCreditTextAlpha = play->msgCtx.textColorAlpha;
        play->msgCtx.textColorAlpha = 0;
    }
    sDrawTextThisFrame = cn_message_draws_text_this_frame(&play->msgCtx);
    if ((play->msgCtx.currentTextId == 0x0C01) &&
        (play->msgCtx.msgMode == MSGMODE_TEXT_DISPLAYING) &&
        (play->msgCtx.textDrawPos < play->msgCtx.decodedTextLen)) {
        /* Reveal the hidden retail owl text once. decodedTextLen points at
         * the page-end control; do not keep resetting textDrawPos, because
         * the retail renderer must advance past it on the following frame. */
        play->msgCtx.textDrawPos = play->msgCtx.decodedTextLen;
    }
    if (cn_is_better_double_sot_prompt()) {
        /* Follow the engine's first, second, and third text-line baselines. */
        play->msgCtx.choicePosY[1] =
            play->msgCtx.textPosYTarget + play->msgCtx.lineHeight;
        play->msgCtx.choicePosY[2] =
            play->msgCtx.textPosYTarget + (play->msgCtx.lineHeight * 2);
    }
    sVanillaTextHidden = cn_is_numeric_input(play->msgCtx.textboxEndType) &&
                         sDrawTextThisFrame;
    if (sVanillaTextHidden) {
        sSavedTextAlpha = play->msgCtx.textColorAlpha;
        play->msgCtx.textColorAlpha = 0;
    }
}

RECOMP_HOOK_RETURN("Message_DrawMain") void cn_message_draw_return(void) {
    if (sCreditTextHidden) {
        sPlay->msgCtx.textColorAlpha = sSavedCreditTextAlpha;
        if (sDrawTextThisFrame) {
            cn_draw_credits(sPlay, sGfxP, sCredit, sSavedCreditTextAlpha);
        }
    }
    if (sVanillaTextHidden) {
        sPlay->msgCtx.textColorAlpha = sSavedTextAlpha;
    }
    if (sCreditTextHidden) {
        return;
    }
    if ((sMessage != NULL) && cn_is_scene_title_mode(sPlay->msgCtx.msgMode)) {
        cn_draw_scene_title(sPlay, sGfxP);
    } else if ((sMessage != NULL) && sDrawTextThisFrame &&
               cn_is_text_visible(&sPlay->msgCtx)) {
        cn_draw_page(sPlay, sGfxP);
        if (cn_is_numeric_input(sPlay->msgCtx.textboxEndType) &&
            ((sPlay->msgCtx.textboxEndType != TEXTBOX_ENDTYPE_INPUT_BANK) ||
             (sPlay->msgCtx.msgMode == MSGMODE_TEXT_DONE))) {
            cn_draw_numeric_input(sPlay, sGfxP);
        }
    }
}
