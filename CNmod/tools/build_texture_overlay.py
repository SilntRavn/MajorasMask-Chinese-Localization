#!/usr/bin/env python3
"""Build verified Simplified Chinese UI texture replacements for RT64."""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from generate_title_credit import render_title_credit


ITEM_LABELS = {
    "AllNightMask": "不眠面具", "BigKey": "首领房间的钥匙", "BigPoe": "大妖灵",
    "BlastMask": "爆炸面具", "BlueFire": "蓝色火焰", "BluePotion": "蓝色药水",
    "BombBag20": "炸弹袋", "BombBag30": "大炸弹袋", "BombBag40": "特大炸弹袋",
    "Bombchu": "炸弹鼠", "Bomb": "炸弹", "BombersNotebook": "爆弹团笔记",
    "BremenMask": "布雷门面具", "Bug": "虫子", "BunnyHood": "兔子头箍",
    "CaptainsHat": "队长帽子", "ChateauRomani": "罗曼妮特酿", "CircusLeadersMask": "马戏团团长面具",
    "Compass": "罗盘", "CouplesMask": "鸳鸯面具", "DekuMask": "德库面具",
    "DekuNut": "德库坚果", "DekuPrincess": "德库公主", "DekuStick": "德库木棒",
    "DonGerosMask": "唐·盖洛面具", "DungeonMap": "迷宫地图", "ElegyOfEmptyness": "虚空挽歌",
    "EmptyBottle": "空瓶子", "EponasSong": "伊波娜之歌", "Fairy": "精灵",
    "FierceDeitysMask": "鬼神面具", "FireArrow": "火焰箭", "Fish": "鱼",
    "FullMilk": "牛奶", "GarosMask": "加罗面具", "GiantsMask": "巨人面具",
    "GibdoMask": "吉波得面具", "GildedSword": "金刚之剑", "GohtsRemains": "戈特的亡骸",
    "GoldDust": "碎金砂", "GoronLullaby": "鼓隆摇篮曲", "GoronMask": "鼓隆面具",
    "GreatFairysMask": "大精灵面具", "GreatFairysSword": "大精灵之剑", "GreenPotion": "绿色药水",
    "GyorgsRemains": "乔尔格的亡骸", "HalfMilk": "牛奶（1/2）", "HerosBow": "勇者之弓",
    "HerosShield": "勇者之盾", "Hookshot": "钩索", "HotSpringWater": "温泉水",
    "IceArrow": "寒冰箭", "KafeisMask": "卡菲面具", "KamarosMask": "卡玛洛面具",
    "KeatonMask": "奇顿面具", "KokiriSword": "科奇里之剑", "LandTitleDeed": "土地产权证",
    "LensOfTruth": "真实之镜", "LetterToKafei": "给卡菲的信", "LightArrow": "光之箭",
    "LullabyIntro": "摇篮曲前奏", "MagicalMushroom": "魔法蘑菇", "MagicBeans": "魔豆",
    "MaskOfScents": "嗅觉面具", "MaskOfTruth": "真实面具", "MirrorShield": "镜盾",
    "MoonsTear": "月之泪", "MountainTitleDeed": "山地产权证", "NewWaveBossaNova": "潮声波萨诺瓦",
    "OathToOrder": "誓约号令", "OcarinaOfTime": "时之笛", "OceanTitleDeed": "海洋产权证",
    "OdolwasRemains": "奥多尔瓦的亡骸", "PendantOfMemories": "回忆吊坠", "PictographBox": "照相箱",
    "PieceOfHeart": "心之碎片", "Poe": "妖灵", "PostmansHat": "邮差帽",
    "PowderKeg": "火药桶", "Quiver30": "箭筒", "Quiver40": "大箭筒",
    "Quiver50": "特大箭筒", "RazorSword": "神羽之剑", "RedPotion": "红色药水",
    "RomanisMask": "罗曼妮面具", "RoomKey": "房间钥匙", "SeaHorse": "海马",
    "SonataOfAwakening": "觉醒奏鸣曲", "SongOfHealing": "治愈之歌", "SongOfSoaring": "翱翔之歌",
    "SongOfStorms": "暴风雨之歌", "SongOfTime": "时之歌", "SpecialDeliveryToMama": "给妈妈的特快专递",
    "SpringWater": "泉水", "StoneMask": "石头面具", "StrayFairies": "迷途精灵",
    "SwampTitleDeed": "沼泽产权证", "TwinmoldsRemains": "双生莫尔德的亡骸", "ZoraEgg": "卓拉蛋",
    "ZoraMask": "卓拉面具",
}

ACTION_LABELS = {
    "Attack": "攻击", "Check": "查看", "Climb": "攀爬", "Curl": "蜷缩", "Dance": "跳舞",
    "Decide": "确定", "Dive": "下潜", "Down": "落下", "Drop": "放下", "Enter": "进入",
    "Explode": "爆炸", "Faster": "加速", "Grab": "抓取", "Info": "详情", "Jump": "跳跃",
    "March": "行进", "Next": "下一页", "Num1": "1", "Num2": "2", "Num3": "3", "Num4": "4",
    "Num5": "5", "Num6": "6", "Num7": "7", "Num8": "8", "Open": "打开", "Pound": "重击",
    "Punch": "出拳", "PutAway": "收起", "Quit": "退出", "Reel": "收线", "Return": "返回",
    "Shoot": "射击", "Snap": "拍照", "Speak": "说话", "Stop": "停止", "Surface": "上浮",
    "Swim": "游泳", "Throw": "投掷", "Warp": "传送",
}

ACTION_HASH_OVERRIDES = {
    "Enter": {"rice": "", "rt64": "1c3b95407e6d0ef0"},
    "Info": {"rice": "0483e651#3#0", "rt64": "12f312f289da6d0f"},
    "Num1": {"rice": "c9caceb5#3#0", "rt64": "8b8ae30994998dc3"},
    "Num2": {"rice": "edf6ecbe#3#0", "rt64": "994173a1a0230043"},
    "Num3": {"rice": "f0ebcc89#3#0", "rt64": "d06cbb5ae212e547"},
    "Num4": {"rice": "89bf7d4d#3#0", "rt64": "31a5f853a1af8b64"},
    "Num5": {"rice": "10cf9bc2#3#0", "rt64": "7af260425d58a6fd"},
    "Num6": {"rice": "2b07b07a#3#0", "rt64": "d56b14642174d052"},
    "Num7": {"rice": "ecdc9296#3#0", "rt64": "162841fd1ee9ddeb"},
    "Num8": {"rice": "d0ba8bdb#3#0", "rt64": "4c4aeef3322de388"},
    "Quit": {"rice": "", "rt64": "9836a8fed0f7e160"},
    "Reel": {"rice": "", "rt64": "44de5cd367eacdd3"},
}

TATL_C_UP_HASHES = {
    "rice": "e371b52e#3#0",
    "rt64": "91953923267c6078",
}

PAUSE_HASH_OVERRIDES = {
    "ToDecide": {"rice": "", "rt64": "79e02115241ee985"},
    "WoodfallTitle": {"rice": "", "rt64": "72d63ce509a38bf3"},
}

BOSS_TITLE_CARDS = {
    "Odolwa": {
        "subtitle": "密林假面战士",
        "name": "奥多尔瓦",
        "source": "objects/object_boss01/gOdolwaTitleCardTex.png",
        "hashes": {"rice": "", "rt64": "f627028e90f9410d"},
        "aliases": [
            {"rice": "2b4b28d4#3#1", "rt64": "d5091466670005d8"},
            {"rice": "6dfec6ff#3#1", "rt64": "0be4f7b25885c1ad"},
        ],
    },
    "Goht": {
        "subtitle": "假面机械兽", "name": "戈特",
        "source": "objects/object_boss_hakugin/gGohtTitleCardTex.png",
        "hashes": {"rice": "", "rt64": "7d1623cf16945d86"},
        "aliases": [
            {"rice": "a7ae1aae#3#1", "rt64": "d6ca2d64a481641f"},
            {"rice": "f327b993#3#1", "rt64": "4642b60c7ab8ef8f"},
        ],
    },
    "Gyorg": {
        "subtitle": "巨大假面鱼", "name": "乔尔格",
        "source": "objects/object_boss03/gGyorgTitleCardTex.png",
        "hashes": {"rice": "", "rt64": "c47eb1a8c03d9851"},
        "aliases": [
            {"rice": "a4afc8cb#3#1", "rt64": "d724c95820ca255f"},
            {"rice": "a60e1192#3#1", "rt64": "9d19d754e73251ba"},
        ],
    },
    "Twinmold": {
        "subtitle": "巨大假面虫", "name": "双生莫尔德",
        "source": "objects/object_boss02/gTwinmoldTitleCardTex.png",
        "hashes": {"rice": "", "rt64": "614fee8812393bca"},
        "aliases": [
            {"rice": "dc432adb#3#1", "rt64": "cb4803e83190bfc5"},
            {"rice": "6461209a#3#1", "rt64": "690867c66eb92e82"},
        ],
    },
    "MajorasMask": {
        "subtitle": "", "name": "魔吉拉的面具",
        "source": "objects/object_boss07/gMajorasMaskTitleCardTex.png",
        "hashes": {"rice": "", "rt64": "667101c1e3e04c70"},
        "aliases": [
            {"rice": "3263e6f7#3#1", "rt64": "f3c10ffbba78b3c0"},
            {"rice": "9320ff60#3#1", "rt64": "f0a267a2cc20a9b9"},
        ],
    },
    "MajorasIncarnation": {
        "subtitle": "", "name": "魔吉拉的化身",
        "source": "objects/object_boss07/gMajorasIncarnationTitleCardTex.png",
        "hashes": {"rice": "", "rt64": "aeab6032ce2ef285"},
        "aliases": [
            {"rice": "4b90fa71#3#1", "rt64": "fdca7e378db8567b"},
            {"rice": "998a0fad#3#1", "rt64": "2401ef0c58b3b67d"},
        ],
    },
    "MajorasWrath": {
        "subtitle": "", "name": "魔吉拉的魔人",
        "source": "objects/object_boss07/gMajorasWrathTitleCardTex.png",
        "hashes": {"rice": "", "rt64": "51834a790054271c"},
        "aliases": [
            {"rice": "907ffc87#3#1", "rt64": "ce8bb67e1078c998"},
            {"rice": "9a4e14df#3#1", "rt64": "4aa4961fe1aa5b76"},
        ],
    },
}

NES_DIGIT_HASHES = {
    "0": {"rice": "67f6987f#4#0", "rt64": "33f335e60b09be2a"},
    "1": {"rice": "c87d3ef6#4#0", "rt64": "a2fad790a523022f"},
    "2": {"rice": "5d0f7404#4#0", "rt64": "043e87fc135b8d9b"},
    "3": {"rice": "9885fbc3#4#0", "rt64": "d4a08206f26e9997"},
    "4": {"rice": "cb502b4c#4#0", "rt64": "36b3cd148a149f6e"},
    "5": {"rice": "a6376f9b#4#0", "rt64": "b7031b87ac1f01dc"},
    "6": {"rice": "f427c44f#4#0", "rt64": "6859fcc337cf1360"},
    "7": {"rice": "a5c016d2#4#0", "rt64": "70c5dcec62eb7ed4"},
    "8": {"rice": "7147a669#4#0", "rt64": "8bdb95b1156041ab"},
    "9": {"rice": "1d1f3365#4#0", "rt64": "4a11d4332788109f"},
}

# Hashes of the native 8x16 primary-text glyphs installed by the Interface_Draw
# hook. Do not add the old captured aliases: that list was shifted by three
# texture slots and mapped the timer separator to Digit7.
COUNTER_DIGIT_PATCHED_HASHES = {
    "0": {"rice": "", "rt64": "842beab8497d7565"},
    "1": {"rice": "", "rt64": "472184a8054b26a2"},
    "2": {"rice": "", "rt64": "1664d989aef54eb3"},
    "3": {"rice": "", "rt64": "0b8a02b3777bb962"},
    "4": {"rice": "", "rt64": "90dd16371a5dcee0"},
    "5": {"rice": "", "rt64": "ec2a93c94457836f"},
    "6": {"rice": "", "rt64": "94ef8b8c1504e399"},
    "7": {"rice": "", "rt64": "7a0a5bfff184d8b1"},
    "8": {"rice": "", "rt64": "df9d79a7347d86d1"},
    "9": {"rice": "", "rt64": "bade19f8d2f9a792"},
}

CLOCK_DAY_LABELS = {
    "FirstDay": {
        "label": "首日", "hashes": {"rice": "", "rt64": "a2634a2fda4ee40d"},
    },
    "SecondDay": {
        "label": "翌日", "hashes": {"rice": "", "rt64": "7b9bf4a7d4389c6c"},
    },
    "FinalDay": {
        "label": "最终日", "hashes": {"rice": "", "rt64": "6fa58f70c043c7c3"},
    },
}

# schedule_static labels used by the Bombers' Notebook. The hashes are the
# English MM Reloaded database entries paired with their RT64 v5 aliases.
BOMBERS_NOTEBOOK_LABELS = {
    "FirstDay": {
        "label": "首日", "size": (768, 352),
        "hashes": {"rice": "b3d42ea3#3#1", "rt64": "ec8c2c95a59ba7cc"},
    },
    "SecondDay": {
        "label": "翌日", "size": (768, 352),
        "hashes": {"rice": "f9f27fcb#3#1", "rt64": "afdf242708cefa62"},
    },
    "FinalDay": {
        "label": "最终日", "size": (768, 352),
        "hashes": {"rice": "dba490d5#3#1", "rt64": "2a9a3a5518389f41"},
    },
    "TimeOfDay": {
        "label": "日程表", "size": (768, 160),
        "hashes": {"rice": "3761b98d#4#0", "rt64": "bb4c92f43480e995"},
    },
}

BOMBERS_NOTEBOOK_DIGITS = {
    "0": {"rice": "7f016e68#4#0", "rt64": "2bd4037e57e8cbe9"},
    "1": {"rice": "e521357f#4#0", "rt64": "a85ce3b5d0d8772b"},
    "2": {"rice": "0d2d018d#4#0", "rt64": "fd06a03662007047"},
    "3": {"rice": "2231bde6#4#0", "rt64": "bf0f4b15f5b8d2df"},
    "4": {"rice": "6ff90e34#4#0", "rt64": "2d9e549825732460"},
    "5": {"rice": "a5924f50#4#0", "rt64": "0991dc0a3faa2442"},
    "6": {"rice": "6f1b87dc#4#0", "rt64": "ed9dc82dcebe0ce9"},
    "7": {"rice": "6b414b4a#4#0", "rt64": "b24b4e76f8618349"},
    "8": {"rice": "56bcd6fc#4#0", "rt64": "b23df2c7e97b5123"},
    "9": {"rice": "fdfa8860#4#0", "rt64": "b16f9a5257c0bc29"},
    "Colon": {"rice": "95015f8f#4#0", "rt64": "4a8792e6f759b887"},
}

PAUSE_LABELS = {
    "GreatBayTitle": "大海湾神殿", "SnowheadTitle": "雪之巅神殿", "StoneTowerTitle": "石塔神殿",
    "WoodfallTitle": "森林瀑布神殿",
    "ToDecide": "确定", "ToEquip": "装备", "ToMap": "区域地图", "ToMasks": "面具收藏",
    "ToPlayMelody": "演奏旋律", "ToQuestStatus": "征途状态", "ToSelectItem": "物品选择",
    "ToViewNotebook": "查看笔记",
}

PAUSE_LABEL_COLOR = (255, 193, 6)

MAP_LABELS = {
    "ClockTown": "时钟镇",
    "DekuPalace": "德库宫殿",
    "GoronVillage": "鼓隆村",
    "GreatBayCoast": "大海湾海岸",
    "GreatBay": "大海湾",
    "IkanaCanyon": "伊卡纳峡谷",
    "IkanaGraveyard": "伊卡纳墓地",
    "MilkRoad": "牛奶之路",
    "MountainVillage": "山村",
    "RomaniRanch": "罗曼妮牧场",
    "Snowhead": "雪之巅",
    "SouthernSwamp": "南方沼泽",
    "StoneTower": "石塔",
    "Woodfall": "森林瀑布",
    "ZoraCape": "卓拉海角",
    "ZoraHall": "卓拉大厅",
}

FILE_SELECT_LABELS = {
    "AreYouSureCopy": "确定复制吗？",
    "AreYouSureErase": "确定删除吗？",
    "CopyToWhichFile": "复制到哪个位置？",
    "CopyWhichFile": "复制哪个保存数据？",
    "DecideCancel": "A-确定  B-取消",
    "DecideSave": "A-确定  B-保存",
    "EraseWhichFile": "删除哪个保存数据？",
    "FileCopied": "复制完成",
    "FileEmpty": "该保存数据为空",
    "FileErased": "删除完成",
    "FileInUse": "正在使用",
    "FinalDay": "最终日",
    "FirstDay": "首日",
    "MASKS": "面具：",
    "Name": "输入名字",
    "NoEmptyFile": "没有空数据",
    "NoFileToCopy": "没有可复制的数据",
    "NoFileToErase": "没有可删除的数据",
    "OpenThisFile": "是否读取此数据？",
    "Options": "选项",
    "PleaseSelectAFile": "请选择一个保存数据",
    "PleaseWait": "请稍候",
    "SecondDay": "翌日",
}

# These title_static textures are absent from the English HD pack. Their RT64
# hashes are reproduced from the US ROM bytes with RT64's v5 TMEM hasher; the
# Rice pairs are the matching records from the pack's complete database.
FILE_SELECT_HASH_OVERRIDES = {
    "NoFileToCopy": {"rice": "cc85308f#3#1", "rt64": "409708fccffe0835"},
    "NoFileToErase": {"rice": "3d70a1a9#3#1", "rt64": "280768a32166164a"},
    "NoEmptyFile": {"rice": "33b3bb89#3#1", "rt64": "9ba293479760ed8d"},
    "FileEmpty": {"rice": "753402ef#3#1", "rt64": "79f8700d3c6f22fe"},
    "CopyWhichFile": {"rice": "fa7b318a#3#1", "rt64": "a698c4029120fa24"},
    "CopyToWhichFile": {"rice": "bda8d188#3#1", "rt64": "f72d3cd05b8db0f2"},
    "AreYouSureCopy": {"rice": "b7f909e1#3#1", "rt64": "525e7d848fcc5826"},
    "FileCopied": {"rice": "0f85772e#3#1", "rt64": "8721b4a502069a9e"},
    "PleaseSelectAFile": {"rice": "4e864b2f#3#1", "rt64": "bea782dc65f43e13"},
    "OpenThisFile": {"rice": "283bffa6#3#1", "rt64": "0dd36e162d9c3fa9"},
    "EraseWhichFile": {"rice": "55a61e9c#3#1", "rt64": "70315d4b47483b3d"},
    "AreYouSureErase": {"rice": "b7f90af0#3#1", "rt64": "6d5da25f3ad736f6"},
    "FileErased": {"rice": "cfd5f3f0#3#1", "rt64": "2c3f196ec883f539"},
    "Options": {"rice": "c2718399#3#1", "rt64": "b8f55422fc8dfa68"},
    "FileInUse": {"rice": "86b74de8#3#1", "rt64": "661e40306ab9e59f"},
    "Name": {"rice": "651db6fd#3#1", "rt64": "cd706cb658aa6741"},
    "DecideCancel": {"rice": "049c4cfa#3#1", "rt64": "5a35edfa1a6584a1"},
    "DecideSave": {"rice": "20077d68#3#1", "rt64": "eddc5d59545db7db"},
    "PleaseWait": {"rice": "3a4b7341#3#1", "rt64": "88f2164e0629220c"},
    "FirstDay": {"rice": "b9dc9042#4#0", "rt64": "c8e9126b194acc58"},
    "SecondDay": {"rice": "68cca12c#4#0", "rt64": "41cbfca5ad91890c"},
    "FinalDay": {"rice": "0dca4039#4#0", "rt64": "74a6270c2563cafa"},
    "MASKS": {"rice": "fb4721e7#4#0", "rt64": "708cacd22cbffbf5"},
}

FILE_SELECT_BUTTON_LABELS = {
    "CopyButton": "复制",
    "EraseButton": "删除",
    "YesButton": "确定",
    "QuitButton": "退出",
    "File1Button": "保存数据1",
    "File2Button": "保存数据2",
}

FILE_SELECT_BUTTON_HASH_OVERRIDES = {
    "CopyButton": {"rice": "35ede436#3#2", "rt64": "b60021a5abfe0c04"},
    "EraseButton": {"rice": "809511ef#3#2", "rt64": "51f195ecd0459d7c"},
    "YesButton": {"rice": "0e305e28#3#2", "rt64": "ab7be87d9ba2a22f"},
    "QuitButton": {"rice": "b42b6a9d#3#2", "rt64": "d301f60e2b7afaca"},
    "File1Button": {"rice": "259dab31#3#2", "rt64": "e3c11d70d29a39b8"},
    "File2Button": {"rice": "ccd002e7#3#2", "rt64": "4c66fc548d665de5"},
}

NAME_ENTRY_BUTTONS = {
    "BackspaceButton": {
        "source": "gFileSelBackspaceButtonTex.png",
        "label": "返回",
        "hashes": {"rice": "", "rt64": "a36758b017ff48f0"},
    },
    "ENDButton": {
        "source": "gFileSelENDButtonENGTex.png",
        "label": "完成",
        "hashes": {"rice": "", "rt64": "20db8a3d3aea9102"},
    },
}

RECOMP_BUTTONS = {
    "RewindButton": {
        "label": "时光回溯",
        "hashes": {"rice": "", "rt64": "155cf5662c9d5b72"},
    },
}

ZOOM_TEXT_HASHES = {"rice": "", "rt64": "6aecdfd90812480f"}

TITLE_CREDIT_HASHES = {"rice": "", "rt64": "cf3ec32d1f3c6473"}
TITLE_SCREEN_HASHES = [
    {"rice": "", "rt64": "a34234f6f6da209b"},
    {"rice": "", "rt64": "bb2f5b8cab2f8ad3"},
]

COMPOSITE_PAUSE_TITLES = {
    "Map": {
        "label": "地图",
        "parts": ["gPauseMap10ENGTex.png"],
        "hashes": [
            {"rice": "68cf5549#3#1", "rt64": "1ad77eac477f6505"},
        ],
        "alias_hashes": [[
            {"rice": "d4fa930c#3#1", "rt64": "3331b06be5d95bf8"},
            {"rice": "260f1508#3#1", "rt64": "03b94c7ce37cfad0"},
            {"rice": "29ca0ba7#3#1", "rt64": "3e0ea439910e3126"},
            {"rice": "da173d0b#3#1", "rt64": "60c712c065eb9592"},
            {"rice": "dbe82f9e#3#1", "rt64": "a8c4c4385f0ab42c"},
            {"rice": "427bd915#3#1", "rt64": "4c20e232154fa64f"},
        ]],
        "title_rect": (180, 30, 470, 155),
        "sample_rect": (20, 30, 170, 155),
    },
    "Masks": {
        "label": "面具",
        "parts": ["gPauseMasks10ENGTex.png"],
        "hashes": [
            {"rice": "0fae2dd0#3#1", "rt64": "9b9a0557826c5230"},
        ],
        "alias_hashes": [[
            {"rice": "9ad14e25#3#1", "rt64": "4ee5a6f57be914d6"},
            {"rice": "183bbb6a#3#1", "rt64": "03e0ded19a1000d3"},
            {"rice": "d47b0a6e#3#1", "rt64": "7b2d3056ff8509b6"},
            {"rice": "edebdb66#3#1", "rt64": "ea7164d109e7f559"},
            {"rice": "da4c9e34#3#1", "rt64": "4b3f1b04cf84bf8c"},
            {"rice": "d0749372#3#1", "rt64": "cef75edaae007883"},
        ]],
        "title_rect": (100, 30, 540, 155),
        "sample_rect": (10, 30, 100, 155),
    },
    "QuestStatus": {
        "label": "状态",
        "parts": [
            "gPauseQuestStatus00ENGTex.png",
            "gPauseQuestStatus10ENGTex.png",
            "gPauseQuestStatus20ENGTex.png",
        ],
        "hashes": [
            {"rice": "8dd07908#3#1", "rt64": "c45a7cdaf980810e"},
            {"rice": "bb3979ef#3#1", "rt64": "08f1c5cbc3158c11"},
            {"rice": "e3756e08#3#1", "rt64": "bac04b02df7b073d"},
        ],
        "alias_hashes": [
            [
                {"rice": "a9c06827#3#1", "rt64": "a9688cbc7947dd97"},
                {"rice": "f1a3f3fd#3#1", "rt64": "d65abaf9b7b8f400"},
                {"rice": "048fdaff#3#1", "rt64": "8515172b0dc933e5"},
                {"rice": "de1851cd#3#1", "rt64": "0c16fe4a5dad0063"},
                {"rice": "e1aa7218#3#1", "rt64": "1016a7fbd297dc48"},
                {"rice": "7bc016da#3#1", "rt64": "ac8575f2deedf086"},
            ],
            [
                {"rice": "93a186a2#3#1", "rt64": "415e3d8019af3afe"},
                {"rice": "8ebb9508#3#1", "rt64": "16665b935c1e88bf"},
                {"rice": "e22fb36e#3#1", "rt64": "0b3fcddd1b18bd05"},
                {"rice": "4ad5888d#3#1", "rt64": "69ccc94ccd5d473d"},
                {"rice": "230b5ce3#3#1", "rt64": "68c6b81866c2153b"},
                {"rice": "42083a05#3#1", "rt64": "3545d4025f7ca934"},
                {"rice": "719b3d17#3#1", "rt64": "c790cc45ba93cdc6"},
            ],
            [
                {"rice": "f26aac88#3#1", "rt64": "e93d3a60d5d5bf99"},
                {"rice": "f20db551#3#1", "rt64": "c8cc10d10b4705f9"},
                {"rice": "dd149a83#3#1", "rt64": "4dc6d2d0ed5d197e"},
                {"rice": "2ade9189#3#1", "rt64": "a3f4256c95690e21"},
                {"rice": "35b1ac9e#3#1", "rt64": "5fc5591481bece0b"},
                {"rice": "40ca0182#3#1", "rt64": "72177d5f9c9ca6a0"},
            ],
        ],
        "title_rect": (490, 25, 1435, 150),
        "sample_rect": (40, 25, 460, 150),
    },
    "SelectItem": {
        "label": "物品",
        "parts": [
            "gPauseSelectItem00ENGTex.png",
            "gPauseSelectItem10ENGTex.png",
            "gPauseSelectItem20ENGTex.png",
        ],
        "hashes": [
            {"rice": "a4829ddb#3#1", "rt64": "e961ec1ac291d7ac"},
            {"rice": "1686d3e8#3#1", "rt64": "2875cceb5a3251f5"},
            {"rice": "8a77f172#3#1", "rt64": "1e136b301236c6f4"},
        ],
        "alias_hashes": [
            [
                {"rice": "eba85eee#3#1", "rt64": "3843bce571d574b7"},
                {"rice": "234616d1#3#1", "rt64": "141613dd251af7e7"},
                {"rice": "1e6421a1#3#1", "rt64": "a7a4df51613b2cb4"},
                {"rice": "72bcc44f#3#1", "rt64": "dc9f23139a0575fa"},
            ],
            [
                {"rice": "e7d24120#3#1", "rt64": "bec3f1791402917f"},
                {"rice": "07c26eac#3#1", "rt64": "076b7522b5350507"},
                {"rice": "4821c931#3#1", "rt64": "a68a06b199fd8895"},
                {"rice": "268643f9#3#1", "rt64": "85e2be5ea5e5d367"},
                {"rice": "9343762b#3#1", "rt64": "274410da2b798b7b"},
                {"rice": "456e8df3#3#1", "rt64": "8cfefa43d00ed901"},
                {"rice": "b99083a2#3#1", "rt64": "41d86438ae0b52f0"},
            ],
            [
                {"rice": "7c1a3878#3#1", "rt64": "b9c20e5aef7aa58f"},
                {"rice": "3e44acd9#3#1", "rt64": "0db97e0b16cac1d7"},
                {"rice": "78a12a4f#3#1", "rt64": "76121a7b55218ce5"},
                {"rice": "8c0bb457#3#1", "rt64": "88651ac66bfd6f9c"},
            ],
        ],
        "title_rect": (560, 20, 1370, 150),
        "sample_rect": (40, 20, 540, 150),
    },
}

DAY_TELOP_TITLES = {
    "Day1": {
        "label": "首日破晓",
        "hashes": [
            {"rice": "1ff5d41a#4#0", "rt64": "ea44864f9d7acaa1"},
            {"rice": "de497747#4#0", "rt64": "2f83d1994c14f5f9"},
        ],
    },
    "Day2": {
        "label": "翌日破晓",
        "hashes": [
            {"rice": "a3c7f242#4#0", "rt64": "de96a39e0694ff64"},
            {"rice": "8665918f#4#0", "rt64": "78e6983380c7a549"},
        ],
    },
    "Day3": {
        "label": "最终日破晓",
        "hashes": [
            {"rice": "513afb67#4#0", "rt64": "d9a8db270c8a5793"},
            {"rice": "6cbdfad4#4#0", "rt64": "8f829ed5a769d1b9"},
        ],
    },
    "Day4": {
        "label": "新的一天破晓",
        "hashes": [
            {"rice": "659ce941#4#0", "rt64": "d457ae79079d9cec"},
            {"rice": "7ba663bb#4#0", "rt64": "fe379a84e03184a0"},
        ],
    },
}

DAY_TELOP_HOURS = {
    "Hours72": {
        "label": "—还剩 72 小时—",
        "hashes": {"rice": "c539484b#4#0", "rt64": "b543a475c0570e66"},
    },
    "Hours48": {
        "label": "—还剩 48 小时—",
        "hashes": {"rice": "175e8807#4#0", "rt64": "35ee2d95d91dfc73"},
    },
    "Hours24": {
        "label": "—还剩 24 小时—",
        "hashes": {"rice": "90e67135#4#0", "rt64": "8926f4acf21abda8"},
    },
}


def load_candidates(root: Path) -> dict[tuple[int, int], list[tuple[Path, np.ndarray]]]:
    groups: dict[tuple[int, int], list[tuple[Path, np.ndarray]]] = {}
    for path in root.rglob("*.dds"):
        try:
            image = Image.open(path).convert("RGBA")
        except Exception:
            continue
        groups.setdefault(image.size, []).append(
            (path, np.asarray(image, dtype=np.int16))
        )
    return groups


def similarity(source: np.ndarray, candidate: np.ndarray) -> float:
    mask = source[:, :, 3] > 20
    score = np.mean(np.abs(source[:, :, 3] - candidate[:, :, 3])) / 255.0
    if mask.any():
        score += np.mean(
            np.abs(source[:, :, :3][mask] - candidate[:, :, :3][mask])
        ) / 255.0
    return float(score)


def visible_content(image: Image.Image) -> Image.Image:
    alpha = np.asarray(image.getchannel("A"))
    ys, xs = np.where(alpha > 20)
    if not len(xs):
        return image
    return image.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def find_match(
    source_path: Path, candidates, trim_content: bool = False
) -> tuple[float, Path]:
    image = Image.open(source_path).convert("RGBA")
    if trim_content:
        image = visible_content(image)
    source = np.asarray(image, dtype=np.int16)
    matches = [
        item
        for group in candidates.values()
        for item in group
        if trim_content
        or abs(
            (item[1].shape[1] / item[1].shape[0]) - (image.width / image.height)
        ) < 0.01
    ]
    if not matches:
        raise ValueError(f"no DDS candidates with compatible aspect ratio for {image.size}")
    scored = []
    for path, pixels in matches:
        if trim_content:
            pixels = np.asarray(
                visible_content(Image.fromarray(pixels.astype(np.uint8), "RGBA")),
                dtype=np.int16,
            )
        if pixels.shape[:2] != source.shape[:2]:
            resized = Image.fromarray(pixels.astype(np.uint8), "RGBA").resize(
                image.size, Image.Resampling.LANCZOS
            )
            pixels = np.asarray(resized, dtype=np.int16)
        scored.append((similarity(source, pixels), path))
    return min(scored)


def fit_font(font_path: Path, text: str, max_width: int, max_height: int) -> ImageFont.FreeTypeFont:
    for size in range(max_height, 11, -1):
        font = ImageFont.truetype(str(font_path), size)
        box = font.getbbox(text)
        if box[2] - box[0] <= max_width and box[3] - box[1] <= max_height:
            return font
    return ImageFont.truetype(str(font_path), 12)


def render_label(
    size: tuple[int, int], text: str, font_path: Path, italic_degrees: float,
    color_rgb: tuple[int, int, int] = (255, 245, 217),
) -> Image.Image:
    width, height = size
    safe_width = int(width * 0.88)
    safe_height = int(height * 0.76)
    font = fit_font(font_path, text, safe_width, safe_height)
    layer_width = width + height
    layer = Image.new("L", (layer_width, height), 0)
    draw = ImageDraw.Draw(layer)
    box = draw.textbbox((0, 0), text, font=font)
    x = (layer_width - (box[2] - box[0])) // 2 - box[0]
    y = (height - (box[3] - box[1])) // 2 - box[1]
    draw.text((x, y), text, fill=255, font=font)
    if italic_degrees:
        shear = math.tan(math.radians(italic_degrees))
        layer = layer.transform(
            layer.size,
            Image.Transform.AFFINE,
            (1, shear, -shear * (height * 0.72), 0, 1, 0),
            resample=Image.Resampling.BICUBIC,
        )
    left = (layer_width - width) // 2
    alpha = layer.crop((left, 0, left + width, height))
    color = Image.new("RGBA", size, (*color_rgb, 0))
    color.putalpha(alpha)
    return color


def align_label_to_source(
    image: Image.Image, source: Image.Image, *, height_ratio: float | None,
    horizontal_anchor: str,
) -> Image.Image:
    """Align visible label pixels to the measured bounds of the English source."""
    source_bbox = source.convert("RGBA").getbbox()
    image_bbox = image.getbbox()
    if source_bbox is None or image_bbox is None:
        return image

    glyphs = image.crop(image_bbox)
    if height_ratio is not None:
        target_height = round((source_bbox[3] - source_bbox[1]) * height_ratio)
        target_width = round(glyphs.width * target_height / glyphs.height)
        glyphs = glyphs.resize((target_width, target_height), Image.Resampling.LANCZOS)

    if horizontal_anchor == "left":
        x = source_bbox[0]
    elif horizontal_anchor == "right":
        x = source_bbox[2] - glyphs.width
    else:
        raise ValueError(f"unsupported horizontal anchor: {horizontal_anchor}")
    y = round((source_bbox[1] + source_bbox[3] - glyphs.height) / 2)

    aligned = Image.new("RGBA", image.size, (0, 0, 0, 0))
    aligned.alpha_composite(glyphs, (x, y))
    return aligned


def render_clock_day_label(
    size: tuple[int, int], text: str, font_path: Path,
    color_rgb: tuple[int, int, int] = (255, 245, 217),
) -> Image.Image:
    """Render clock labels at one font size without distorting glyph proportions."""
    width, height = size
    # All three labels use the same 260 px size and the same horizontal fit.
    font_size = 260
    font = ImageFont.truetype(str(font_path), font_size)
    layer = Image.new("L", (width * 2, height), 0)
    draw = ImageDraw.Draw(layer)
    box = draw.textbbox((0, 0), text, font=font)
    x = (layer.width - (box[2] - box[0])) // 2 - box[0]
    y = (height - (box[3] - box[1])) // 2 - box[1]
    draw.text((x, y), text, fill=255, font=font)
    shear = math.tan(math.radians(8.0))
    layer = layer.transform(
        layer.size,
        Image.Transform.AFFINE,
        (1, shear, -shear * (height * 0.72), 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
    )
    bbox = layer.getbbox()
    if bbox is None:
        alpha = Image.new("L", size, 0)
    else:
        glyphs = layer.crop(bbox)
        # Final Day is the width reference. Apply its horizontal fit ratio to
        # every label so each character has the same width and height; never
        # stretch a two-character label to the three-character total width.
        reference = Image.new("L", (width * 2, height), 0)
        reference_draw = ImageDraw.Draw(reference)
        reference_box = reference_draw.textbbox((0, 0), "最终日", font=font)
        reference_x = (reference.width - (reference_box[2] - reference_box[0])) // 2 - reference_box[0]
        reference_y = (height - (reference_box[3] - reference_box[1])) // 2 - reference_box[1]
        reference_draw.text((reference_x, reference_y), "最终日", fill=255, font=font)
        reference = reference.transform(
            reference.size,
            Image.Transform.AFFINE,
            (1, shear, -shear * (height * 0.72), 0, 1, 0),
            resample=Image.Resampling.BICUBIC,
        )
        reference_bbox = reference.getbbox()
        assert reference_bbox is not None
        reference_width = reference_bbox[2] - reference_bbox[0]
        # Scale the former 280 px / 94%-width reference proportionally with
        # the requested font size, preserving the exact narrowing ratio.
        reference_font_size = int(height * 0.65)
        fitted_reference_width = round(width * 0.94 * font_size / reference_font_size)
        horizontal_scale = fitted_reference_width / reference_width
        fitted_width = max(1, round(glyphs.width * horizontal_scale))
        glyphs = glyphs.resize((fitted_width, glyphs.height), Image.Resampling.LANCZOS)
        alpha = Image.new("L", size, 0)
        alpha.paste(glyphs, ((width - glyphs.width) // 2, (height - glyphs.height) // 2))
    color = Image.new("RGBA", size, (*color_rgb, 0))
    color.putalpha(alpha)
    return color


def render_boss_title_card(
    size: tuple[int, int], subtitle: str, name: str, font_path: Path,
) -> Image.Image:
    """Render the two-line boss title in cream 8-degree New Variety italic."""
    width, height = size
    margin = 160
    image = Image.new("RGBA", (width + margin * 2, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if subtitle:
        lines = (
            (subtitle, int(width * 0.96), int(height * 0.34), int(height * 0.19)),
            (name, int(width * 0.94), int(height * 0.58), int(height * 0.67)),
        )
    else:
        lines = ((name, int(width * 0.98), int(height * 0.64), int(height * 0.50)),)
    for text, max_width, max_height, center_y in lines:
        if not text:
            continue
        font = fit_font(font_path, text, max_width, max_height)
        box = draw.textbbox((0, 0), text, font=font)
        x = margin + (width - (box[2] - box[0])) // 2 - box[0]
        y = center_y - (box[3] - box[1]) // 2 - box[1]
        draw.text(
            (x, y), text, font=font, fill=(255, 245, 217, 255),
        )
    shear = math.tan(math.radians(8.0))
    image = image.transform(
        image.size,
        Image.Transform.AFFINE,
        (1, shear, -shear * (height * 0.66), 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
    )
    return image.crop((margin, 0, margin + width, height))


def build_boss_title_cards(
    source_root: Path, output_dir: Path, font_path: Path,
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    for key, spec in BOSS_TITLE_CARDS.items():
        source = source_root / spec["source"]
        size = Image.open(source).size
        relative = Path("CN") / "Boss Titles" / f"{key}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        full_image = render_boss_title_card(
            size, spec["subtitle"], spec["name"], font_path
        )
        full_image.save(target)
        path = str(relative.with_suffix("")).replace("/", "\\")
        mappings = [("rom_derived_boss_title", spec["hashes"], path)]
        aliases = spec.get("aliases", [])
        if aliases:
            if len(aliases) != 2:
                raise ValueError(f"boss title {key} must have top and bottom aliases")
            hd_image = full_image.resize(
                (size[0] * 2, size[1] * 2), Image.Resampling.NEAREST
            )
            split_y = 32 * (size[1] // 40) * 2
            segment_specs = (
                ("Top", hd_image.crop((0, 0, hd_image.width, split_y))),
                ("Bottom", hd_image.crop((0, split_y, hd_image.width, hd_image.height))),
            )
            for hashes, (suffix, segment) in zip(aliases, segment_specs):
                segment_relative = relative.with_name(f"{key}{suffix}.png")
                segment.save(output_dir / segment_relative)
                segment_path = str(segment_relative.with_suffix("")).replace("/", "\\")
                mappings.append(
                    ("mm_reloaded_boss_title_segment", hashes, segment_path)
                )
        for mapping, hashes, mapping_path in mappings:
            entries.append({
                "hashes": hashes,
                "path": mapping_path,
                "operation": "preload",
            })
            report.append({
                "source": spec["source"],
                "label": f"{spec['subtitle']} / {spec['name']}",
                "status": "accepted", "mapping": mapping,
                **hashes,
            })
    return entries, report


def restore_button_background(
    source: Image.Image, clean_button: Image.Image, has_file_slot: bool,
    left_fraction: float = 0.16,
) -> Image.Image:
    """Replace only the labeled center with the pack's clean button material."""
    image = source.convert("RGBA")
    width, height = image.size
    clean = clean_button.convert("RGBA").resize(
        image.size, Image.Resampling.LANCZOS
    )
    mask = Image.new("L", image.size, 0)
    draw = ImageDraw.Draw(mask)
    right = width * (0.86 if has_file_slot else 0.92)
    draw.rectangle(
        (int(width * left_fraction), 0, int(right), height), fill=255
    )
    mask = mask.filter(ImageFilter.GaussianBlur(max(10, height // 6)))
    return Image.composite(clean, image, mask)


def render_file_select_button(
    source: Image.Image, clean_button: Image.Image, text: str,
    font_path: Path, has_file_slot: bool, left_fraction: float = 0.16,
) -> Image.Image:
    image = restore_button_background(
        source, clean_button, has_file_slot, left_fraction
    )
    width, height = image.size
    max_width = int(width * (0.55 if has_file_slot else 0.50))
    font = fit_font(font_path, text, max_width, int(height * 0.58))
    # File-slot buttons reserve their right side for the save-data toggle.
    # Keep the save-data labels clear of the right-side slot toggle.
    anchor_x = int(width * (0.42 if has_file_slot else 0.50))

    mask = Image.new("L", image.size, 0)
    draw = ImageDraw.Draw(mask)
    box = draw.textbbox((0, 0), text, font=font)
    x = anchor_x - (box[2] - box[0]) // 2 - box[0]
    y = (height - (box[3] - box[1])) // 2 - box[1]
    draw.text((x, y), text, fill=255, font=font)

    shadow_mask = mask.filter(ImageFilter.GaussianBlur(max(2, height // 24)))
    shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    shadow.putalpha(shadow_mask.point(lambda value: min(125, value)))
    image = Image.alpha_composite(image, shadow)
    foreground = Image.new("RGBA", image.size, (255, 245, 217, 0))
    foreground.putalpha(mask)
    return Image.alpha_composite(image, foreground)


def load_ia16(path: Path, size: tuple[int, int]) -> Image.Image:
    raw = path.read_bytes()
    if len(raw) != size[0] * size[1] * 2:
        raise ValueError(f"unexpected IA16 size for {path}: {len(raw)}")
    image = Image.new("RGBA", size)
    image.putdata(
        [(raw[i], raw[i], raw[i], raw[i + 1]) for i in range(0, len(raw), 2)]
    )
    return image


def build_recomp_buttons(
    rewind_texture: Path, source_dir: Path, output_dir: Path, font_path: Path
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    clean_button = Image.open(source_dir / "gFileSelBlankButtonTex.png")
    copy_button = restore_button_background(
        Image.open(source_dir / "gFileSelCopyButtonENGTex.png"),
        clean_button,
        False,
    )
    for key, spec in RECOMP_BUTTONS.items():
        relative = Path("CN") / "Recomp Buttons" / f"{key}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        copy_button.save(target)
        entries.append(
            {
                "hashes": spec["hashes"],
                "path": str(relative.with_suffix("")).replace("/", "\\"),
                "operation": "preload",
            }
        )
        report.append(
            {
                "source": str(rewind_texture),
                "label": spec["label"],
                "status": "accepted",
                "mapping": "runtime_binary_derived",
                **spec["hashes"],
            }
        )
    return entries, report


def build_zoom_text(
    output_dir: Path, font_path: Path
) -> tuple[list[dict], list[dict]]:
    size = (1088, 128)
    image = Image.new("RGBA", size, (0, 0, 0, 0))
    anchors = (40, 640)
    for index, label in enumerate(("缩放", "查看")):
        half = render_label(
            (size[0] // 2, size[1]), label, font_path, 8.0, (255, 245, 217)
        )
        bbox = half.getchannel("A").getbbox()
        if bbox is None:
            continue
        text = half.crop(bbox)
        image.alpha_composite(text, (anchors[index], (size[1] - text.height) // 2))
    relative = Path("CN") / "Pause Menu" / "ZoomText.png"
    target = output_dir / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target)
    entry = {
        "hashes": ZOOM_TEXT_HASHES,
        "path": str(relative.with_suffix("")).replace("/", "\\"),
        "operation": "preload",
    }
    report = {
        "source": "Recomp/Mods/Map Overhaul/zoomText.dds",
        "label": "缩放 / 查看",
        "status": "accepted",
        "mapping": "english_pack_key",
        **ZOOM_TEXT_HASHES,
    }
    return [entry], [report]


def build_title_credit(
    output_dir: Path, year_font_path: Path, chinese_font_path: Path,
    suffix_font_path: Path, copyright_texture_path: Path,
) -> tuple[list[dict], list[dict]]:
    relative = Path("CN") / "Title Screen" / "TranslationCredit.png"
    target = output_dir / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    render_title_credit(
        year_font_path, chinese_font_path, suffix_font_path, copyright_texture_path
    ).save(target)
    entry = {
        "hashes": TITLE_CREDIT_HASHES,
        "path": str(relative.with_suffix("")).replace("/", "\\"),
        "operation": "stall",
    }
    report = {
        "source": "NRM embedded title credit IA8 texture",
        "label": "© 2026 月陨中文译本 | SilntRavn",
        "status": "accepted",
        "mapping": "mod_embedded_texture",
        **TITLE_CREDIT_HASHES,
    }
    entries = [entry]
    reports = [report]
    for name, hashes in zip(("TitleSubtitle", "PressStart"), TITLE_SCREEN_HASHES):
        relative = Path("CN") / "Title Screen" / f"{name}.png"
        entries.append({
            "hashes": hashes,
            "path": str(relative.with_suffix("" )).replace("/", "\\"),
            "operation": "stall",
        })
        reports.append({
            "source": f"preserved title screen texture: {name}",
            "label": name,
            "status": "accepted",
            "mapping": "preserved_title_screen_texture",
            **hashes,
        })
    return entries, reports


def build_nes_digits(
    source_dir: Path, output_dir: Path, font_path: Path
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    for digit, hash_pair in NES_DIGIT_HASHES.items():
        codepoint = 0x30 + int(digit)
        source_path = source_dir / f"gMsgChar{codepoint:02X}Digit{digit}Tex.png"
        source = Image.open(source_path)
        size = source.size
        relative = Path("CN") / "NES Font Digits" / f"Digit{digit}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        image = render_label(size, digit, font_path, 0.0, (255, 245, 217))
        align_label_to_source(
            image, source, height_ratio=1.0, horizontal_anchor="left"
        ).save(target)
        entries.append(
            {
                "hashes": hash_pair,
                "path": str(relative.with_suffix("")).replace("/", "\\"),
                "operation": "preload",
            }
        )
        report.append(
            {
                "source": source_path.name,
                "label": digit,
                "status": "accepted",
                "mapping": "rom_derived",
                **hash_pair,
            }
        )
    return entries, report


def build_counter_digits(
    source_dir: Path, output_dir: Path, font_path: Path
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    for digit in COUNTER_DIGIT_PATCHED_HASHES:
        source_path = source_dir / f"gCounterDigit{digit}Tex.png"
        size = Image.open(source_path).size
        relative = Path("CN") / "HUD Counter Digits" / f"Digit{digit}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        render_label(
            size, digit, font_path, 5.0, (255, 245, 217)
        ).save(target)
        entries.append(
            {
                "hashes": COUNTER_DIGIT_PATCHED_HASHES[digit],
                "path": str(relative.with_suffix("")).replace("/", "\\"),
                "operation": "preload",
            }
        )
        report.append(
            {
                "source": source_path.name,
                "label": digit,
                "status": "accepted",
                "mapping": "nrm_native_counter_patch",
                **COUNTER_DIGIT_PATCHED_HASHES[digit],
            }
        )
    return entries, report


def build_clock_days(
    output_dir: Path, font_path: Path
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    for key, spec in CLOCK_DAY_LABELS.items():
        relative = Path("CN") / "Three Day Clock" / f"{key}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        render_clock_day_label((768, 432), spec["label"], font_path).save(target)
        entries.append({
            "hashes": spec["hashes"],
            "path": str(relative.with_suffix("")).replace("/", "\\"),
            "operation": "preload",
        })
        report.append({
            "source": "runtime_native_clock_day",
            "label": spec["label"],
            "status": "accepted",
            **spec["hashes"],
        })
    return entries, report


def build_bombers_notebook(
    output_dir: Path, font_path: Path
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    for key, spec in BOMBERS_NOTEBOOK_LABELS.items():
        relative = Path("CN") / "Bombers Notebook" / f"{key}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if key == "TimeOfDay":
            image = render_label(
                spec["size"], spec["label"], font_path, 0.0, (255, 255, 255)
            )
        else:
            width, height = spec["size"]
            font = fit_font(font_path, spec["label"], int(width * 0.82), int(height * 0.68))
            image = Image.new("RGBA", spec["size"], (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)
            box = draw.textbbox((0, 0), spec["label"], font=font, stroke_width=10)
            x = (width - (box[2] - box[0])) // 2 - box[0]
            y = (height - (box[3] - box[1])) // 2 - box[1]
            draw.text(
                (x, y), spec["label"], font=font, fill=(255, 255, 255, 255),
                stroke_width=10, stroke_fill=(0, 0, 0, 255),
            )
        image.save(target)
        entries.append({
            "hashes": spec["hashes"],
            "path": str(relative.with_suffix("")).replace("/", "\\"),
            "operation": "preload",
        })
        report.append({
            "source": key, "label": spec["label"], "status": "accepted",
            "mapping": "schedule_static", **spec["hashes"],
        })

    for key, hash_pair in BOMBERS_NOTEBOOK_DIGITS.items():
        relative = Path("CN") / "Bombers Notebook" / f"Digit{key}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        render_label(
            (256, 272), ":" if key == "Colon" else key,
            font_path, 0.0, (255, 255, 255),
        ).save(target)
        entries.append({
            "hashes": hash_pair,
            "path": str(relative.with_suffix("")).replace("/", "\\"),
            "operation": "preload",
        })
        report.append({
            "source": key, "label": key, "status": "accepted",
            "mapping": "schedule_static", **hash_pair,
        })
    return entries, report


def build_tatl_c_up(
    icon_path: Path, output_dir: Path
) -> tuple[list[dict], list[dict]]:
    canvas_size = (512, 192)
    icon = Image.open(icon_path).convert("RGBA")
    alpha_bbox = icon.getchannel("A").getbbox()
    if alpha_bbox is None:
        raise ValueError(f"Tatl icon has no visible pixels: {icon_path}")
    icon = icon.crop(alpha_bbox)
    scale = min(220 / icon.width, 176 / icon.height)
    icon = icon.resize(
        (max(1, round(icon.width * scale)), max(1, round(icon.height * scale))),
        Image.Resampling.LANCZOS,
    )
    image = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    image.alpha_composite(
        icon,
        ((canvas_size[0] - icon.width) // 2, (canvas_size[1] - icon.height) // 2),
    )
    relative = Path("CN") / "Action Prompts" / "Tatl.png"
    target = output_dir / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target)
    entry = {
        "hashes": TATL_C_UP_HASHES,
        "path": str(relative.with_suffix("")).replace("/", "\\"),
        "operation": "preload",
    }
    report = {
        "source": icon_path.name,
        "label": "精灵图标",
        "status": "accepted",
        "mapping": "english_pack_verified",
        **TATL_C_UP_HASHES,
    }
    return [entry], [report]


def tile_patch(patch: Image.Image, size: tuple[int, int]) -> Image.Image:
    output = Image.new("RGBA", size)
    x = 0
    mirror = False
    while x < size[0]:
        tile = patch.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if mirror else patch
        output.alpha_composite(tile, (x, 0))
        x += tile.width
        mirror = not mirror
    return output.crop((0, 0, size[0], size[1]))


def restore_title_strip(
    image: Image.Image, title_rect: tuple[int, int, int, int],
    sample_rect: tuple[int, int, int, int],
) -> Image.Image:
    image = image.convert("RGBA")
    left, top, right, bottom = title_rect
    width = right - left
    title_height = bottom - top
    feather_margin = 48
    patch_top = max(0, top - feather_margin)
    patch_bottom = min(image.height, bottom + feather_margin)
    half = (width + 1) // 2
    left_available = left
    right_available = image.width - right

    if left_available >= 48 and right_available >= 48:
        left_width = min(half, left_available)
        right_width = min(width - half, right_available)
        left_sample = image.crop((left - left_width, top, left, bottom)).transpose(
            Image.Transpose.FLIP_LEFT_RIGHT
        ).resize((half, title_height), Image.Resampling.LANCZOS)
        right_sample = image.crop((right, top, right + right_width, bottom)).transpose(
            Image.Transpose.FLIP_LEFT_RIGHT
        ).resize((width - half, title_height), Image.Resampling.LANCZOS)
        replacement = Image.new("RGBA", (width, title_height))
        replacement.paste(left_sample, (0, 0))
        replacement.paste(right_sample, (half, 0))

        blend_width = min(96, width // 5)
        if blend_width > 1:
            center = half
            left_full = left_sample.resize((width, title_height), Image.Resampling.LANCZOS)
            right_full = right_sample.resize((width, title_height), Image.Resampling.LANCZOS)
            blend = Image.new("L", (width, title_height), 0)
            blend_draw = ImageDraw.Draw(blend)
            blend_draw.rectangle((center + blend_width // 2, 0, width, title_height), fill=255)
            for x in range(center - blend_width // 2, center + blend_width // 2 + 1):
                alpha = round(255 * (x - (center - blend_width // 2)) / blend_width)
                blend_draw.line((x, 0, x, title_height), fill=max(0, min(255, alpha)))
            replacement = Image.composite(right_full, left_full, blend)
    else:
        sample = image.crop(sample_rect).resize(
            (sample_rect[2] - sample_rect[0], title_height), Image.Resampling.LANCZOS
        )
        replacement = tile_patch(sample, (width, title_height))

    top_margin = top - patch_top
    bottom_margin = patch_bottom - bottom
    expanded = Image.new("RGBA", (width, patch_bottom - patch_top))
    if top_margin > 0:
        expanded.paste(
            replacement.crop((0, 0, width, 1)).resize((width, top_margin)),
            (0, 0),
        )
    expanded.paste(replacement, (0, top_margin))
    if bottom_margin > 0:
        expanded.paste(
            replacement.crop((0, title_height - 1, width, title_height)).resize(
                (width, bottom_margin)
            ),
            (0, top_margin + title_height),
        )

    layer = image.copy()
    layer.paste(expanded, (left, patch_top))
    mask = Image.new("L", image.size, 0)
    mask_draw = ImageDraw.Draw(mask)
    for y in range(patch_top, top):
        alpha = round(255 * (y - patch_top + 1) / max(1, top_margin))
        mask_draw.line((left, y, right, y), fill=alpha)
    mask_draw.rectangle(title_rect, fill=255)
    for y in range(bottom, patch_bottom):
        alpha = round(255 * (patch_bottom - y) / max(1, bottom_margin))
        mask_draw.line((left, y, right, y), fill=alpha)
    return Image.composite(layer, image, mask)


def render_pause_title(
    image: Image.Image, text: str, font_path: Path,
    title_rect: tuple[int, int, int, int],
) -> Image.Image:
    width, height = image.size
    max_width = min(430, int((title_rect[2] - title_rect[0]) * 0.72))
    font = fit_font(font_path, text, max_width, 108)
    layer_width = width + 160
    mask = Image.new("L", (layer_width, height), 0)
    draw = ImageDraw.Draw(mask)
    box = draw.textbbox((0, 0), text, font=font)
    center_x = (title_rect[0] + title_rect[2]) // 2 + 80
    x = center_x - (box[2] - box[0]) // 2 - box[0]
    y = 84 - (box[3] - box[1]) // 2 - box[1]
    draw.text((x, y), text, fill=235, font=font)
    shear = math.tan(math.radians(8.0))
    mask = mask.transform(
        mask.size,
        Image.Transform.AFFINE,
        (1, shear, -shear * (height * 0.66), 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
    ).crop((80, 0, 80 + width, height))
    shadow_mask = mask.filter(ImageFilter.GaussianBlur(3))
    shadow = Image.new("RGBA", image.size, (80, 80, 80, 0))
    shadow.putalpha(shadow_mask.point(lambda value: value * 70 // 255))
    image = Image.alpha_composite(image, shadow)
    foreground = Image.new("RGBA", image.size, (8, 8, 8, 0))
    foreground.putalpha(mask)
    return Image.alpha_composite(image, foreground)


def build_composite_pause_titles(
    source_dir: Path, output_dir: Path, font_path: Path
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    for key, spec in COMPOSITE_PAUSE_TITLES.items():
        parts = [Image.open(source_dir / name).convert("RGBA") for name in spec["parts"]]
        composite = Image.new(
            "RGBA", (sum(part.width for part in parts), max(part.height for part in parts))
        )
        x = 0
        for part in parts:
            composite.alpha_composite(part, (x, 0))
            x += part.width
        clean_base = source_dir / "cn_clean" / f"{key}.png"
        if clean_base.exists():
            composite = Image.open(clean_base).convert("RGBA")
            if composite.size != (
                sum(part.width for part in parts), max(part.height for part in parts)
            ):
                raise ValueError(f"unexpected clean pause title size: {clean_base}")
        else:
            composite = restore_title_strip(
                composite, spec["title_rect"], spec["sample_rect"]
            )
        composite = render_pause_title(
            composite, spec["label"], font_path, spec["title_rect"]
        )
        x = 0
        for index, (name, hash_pair, source_part) in enumerate(
            zip(spec["parts"], spec["hashes"], parts)
        ):
            relative = Path("CN") / "Pause Composite Titles" / f"{key}{index}.png"
            target = output_dir / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            composite.crop((x, 0, x + source_part.width, source_part.height)).save(target)
            x += source_part.width
            entries.append(
                {
                    "hashes": hash_pair,
                    "path": str(relative.with_suffix("")).replace("/", "\\"),
                    "operation": "preload",
                }
            )
            for alias_hash in spec["alias_hashes"][index]:
                entries.append(
                    {
                        "hashes": alias_hash,
                        "path": str(relative.with_suffix("")).replace("/", "\\"),
                        "operation": "preload",
                    }
                )
            report.append(
                {
                    "source": name,
                    "label": spec["label"],
                    "status": "accepted",
                    "mapping": "rom_derived_composite",
                    **hash_pair,
                }
            )
            for alias_hash in spec["alias_hashes"][index]:
                report.append(
                    {
                        "source": name,
                        "label": spec["label"],
                        "status": "accepted",
                        "mapping": "mm_reloaded_language_alias",
                        **alias_hash,
                    }
                )
    return entries, report


def render_telop_text(
    size: tuple[int, int], text: str, font_path: Path,
    max_width: int, max_height: int,
    color: tuple[int, int, int] = (255, 245, 217),
    shadow: bool = True,
) -> Image.Image:
    width, height = size
    font = fit_font(font_path, text, max_width, max_height)
    layer_width = width + max(128, width // 10)
    mask = Image.new("L", (layer_width, height), 0)
    draw = ImageDraw.Draw(mask)
    box = draw.textbbox((0, 0), text, font=font)
    x = (layer_width - (box[2] - box[0])) // 2 - box[0]
    y = (height - (box[3] - box[1])) // 2 - box[1]
    draw.text((x, y), text, fill=255, font=font)
    shear = math.tan(math.radians(8.0))
    mask = mask.transform(
        mask.size,
        Image.Transform.AFFINE,
        (1, shear, -shear * (height * 0.68), 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
    )
    left = (layer_width - width) // 2
    mask = mask.crop((left, 0, left + width, height))
    result = Image.new("RGBA", size, (0, 0, 0, 0))
    if shadow:
        shadow_mask = mask.filter(ImageFilter.GaussianBlur(max(3, height // 90)))
        shadow_layer = Image.new("RGBA", size, (0, 0, 0, 0))
        shadow_layer.putalpha(shadow_mask.point(lambda value: value * 115 // 255))
        result = Image.alpha_composite(result, shadow_layer)
    foreground = Image.new("RGBA", size, (*color, 0))
    foreground.putalpha(mask)
    return Image.alpha_composite(result, foreground)


def build_day_telop(
    output_dir: Path, font_path: Path
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    for key, spec in DAY_TELOP_TITLES.items():
        composite = Image.alpha_composite(
            Image.new(
                "RGBA", (4096, 1024),
                (0, 0, 0, 0 if key == "Day4" else 255),
            ),
            render_telop_text(
                (4096, 1024), spec["label"], font_path, 3000, 560,
                color=(0, 0, 0) if key == "Day4" else (255, 245, 217),
                shadow=key != "Day4",
            ),
        )
        for index, hash_pair in enumerate(spec["hashes"]):
            relative = Path("CN") / "Day Telop" / f"{key}_{index}.png"
            target = output_dir / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            image = composite.crop((index * 2048, 0, (index + 1) * 2048, 1024))
            image.save(target)
            entries.append(
                {
                    "hashes": hash_pair,
                    "path": str(relative.with_suffix("")).replace("/", "\\"),
                    "operation": "preload",
                }
            )
            report.append(
                {
                    "source": key,
                    "part": index,
                    "label": spec["label"],
                    "status": "accepted",
                    "mapping": "english_pack_verified",
                    **hash_pair,
                }
            )
    for key, spec in DAY_TELOP_HOURS.items():
        image = Image.alpha_composite(
            Image.new("RGBA", (2304, 512), (0, 0, 0, 255)),
            render_telop_text(
                (2304, 512), spec["label"], font_path, 2050, 290
            ),
        )
        relative = Path("CN") / "Day Telop" / f"{key}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        image.save(target)
        entries.append(
            {
                "hashes": spec["hashes"],
                "path": str(relative.with_suffix("")).replace("/", "\\"),
                "operation": "preload",
            }
        )
        report.append(
            {
                "source": key,
                "label": spec["label"],
                "status": "accepted",
                "mapping": "english_pack_verified",
                **spec["hashes"],
            }
        )
    return entries, report


def build_file_select_buttons(
    source_dir: Path, output_dir: Path, font_path: Path
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    clean_button = Image.open(source_dir / "gFileSelBlankButtonTex.png")
    clean_source_dir = output_dir.parent / "texture-work" / "file-select-buttons-clean"
    clean_source_dir.mkdir(parents=True, exist_ok=True)
    for key, label in FILE_SELECT_BUTTON_LABELS.items():
        source_path = source_dir / f"gFileSel{key}ENGTex.png"
        hash_pair = FILE_SELECT_BUTTON_HASH_OVERRIDES[key]
        relative = Path("CN") / "File Select Buttons" / f"{key}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        cleaned = clean_button.copy() if key == "BackspaceButton" else restore_button_background(
            Image.open(source_path), clean_button, key.startswith("File")
        )
        cleaned.save(clean_source_dir / f"{key}.png")
        cleaned.save(target)
        entries.append(
            {
                "hashes": hash_pair,
                "path": str(relative.with_suffix("")).replace("/", "\\"),
                "operation": "preload",
            }
        )
        report.append(
            {
                "source": source_path.name,
                "label": label,
                "status": "accepted",
                "mapping": "rom_derived",
                "rice": hash_pair["rice"],
                "rt64": hash_pair["rt64"],
            }
        )
    return entries, report


def build_name_entry_buttons(
    source_dir: Path, output_dir: Path, font_path: Path
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    clean_button = Image.open(source_dir / "gFileSelBlankButtonTex.png")
    for key, spec in NAME_ENTRY_BUTTONS.items():
        source_path = source_dir / spec["source"]
        source = Image.open(source_path).convert("RGBA")
        if key == "ENDButton":
            image = clean_button.convert("RGBA").resize(
                source.size, Image.Resampling.LANCZOS
            )
        else:
            pixels = np.asarray(source).copy()
            luminance = pixels[:, :, :3].mean(axis=2)
            coverage = np.clip((128.0 - luminance) / 128.0, 0.0, 1.0)[:, :, None]
            pixels[:, :, :3] = np.clip(
                pixels[:, :, :3] * (1.0 - coverage)
                + np.array((255, 245, 217)) * coverage,
                0, 255,
            ).astype(np.uint8)
            image = Image.fromarray(pixels, "RGBA")

        relative = Path("CN") / "File Select Buttons" / f"{key}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        image.save(target)
        entries.append({
            "hashes": spec["hashes"],
            "path": str(relative.with_suffix("")).replace("/", "\\"),
            "operation": "preload",
        })
        report.append({
            "source": source_path.name,
            "label": spec["label"],
            "status": "accepted",
            "mapping": "rom_derived",
            **spec["hashes"],
        })
    return entries, report


def rice_key_from_path(path: Path) -> str:
    match = re.search(r"#([0-9A-Fa-f]{8})#(\d+)#(\d+)(?:_all)?\.dds$", path.name)
    if match is None:
        raise ValueError(f"unrecognized Rice filename: {path.name}")
    return f"{match.group(1).lower()}#{match.group(2)}#{match.group(3)}"


def make_hash_lookup(database_path: Path) -> dict[str, dict[str, str]]:
    database = json.loads(database_path.read_text(encoding="utf-8-sig"))
    return {
        entry["hashes"]["rice"].lower(): entry["hashes"]
        for entry in database["textures"]
        if entry.get("hashes", {}).get("rice")
    }


def build_group(
    source_dir: Path,
    prefix: str,
    suffix: str,
    labels: dict[str, str],
    output_dir: Path,
    output_group: str,
    font_path: Path,
    italic_degrees: float,
    candidates,
    hashes,
    threshold: float,
    skip_unmapped: bool = False,
    font_overrides: dict[str, Path] | None = None,
    color_rgb: tuple[int, int, int] = (255, 245, 217),
    trim_content: bool = False,
    hash_overrides: dict[str, dict[str, str]] | None = None,
) -> tuple[list[dict], list[dict]]:
    entries = []
    report = []
    for source_path in sorted(source_dir.glob("*.png")):
        key = source_path.stem.removeprefix(prefix).removesuffix(suffix)
        if key not in labels:
            if skip_unmapped:
                report.append({"source": source_path.name, "status": "unsupported_background_texture"})
                continue
            raise KeyError(f"missing translation for {source_path.name}")
        hash_pair = (hash_overrides or {}).get(key)
        if hash_pair is not None:
            score = 0.0
            matched_path = source_path
        else:
            score, matched_path = find_match(source_path, candidates, trim_content)
        row = {
            "source": source_path.name,
            "label": labels[key],
            "score": round(score, 8),
            "matched_dds": str(matched_path) if hash_pair is None else None,
        }
        if (hash_pair is None) and (score > threshold):
            row["status"] = "rejected"
            report.append(row)
            continue
        if hash_pair is None:
            rice_key = rice_key_from_path(matched_path)
            hash_pair = hashes.get(rice_key)
            if hash_pair is None:
                row["status"] = "missing_hash"
                report.append(row)
                continue
        else:
            rice_key = hash_pair["rice"]
            row["mapping"] = "rom_derived"
        relative = Path("CN") / output_group / f"{key}.png"
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        matched_image = Image.open(matched_path)
        render_font = (font_overrides or {}).get(key, font_path)
        image = render_label(
            matched_image.size, labels[key], render_font, italic_degrees, color_rgb
        )
        if output_group == "File Select" and key == "MASKS":
            image = align_label_to_source(
                image, Image.open(source_path), height_ratio=0.9,
                horizontal_anchor="left",
            )
        image.save(target)
        entries.append(
            {
                "hashes": hash_pair,
                "path": str(relative.with_suffix("")).replace("/", "\\"),
                "operation": "preload",
            }
        )
        row.update({"status": "accepted", "rice": rice_key, "rt64": hash_pair["rt64"]})
        report.append(row)
    return entries, report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--english-dds", type=Path, required=True)
    parser.add_argument("--english-database", type=Path, required=True)
    parser.add_argument("--title-font", type=Path, required=True)
    parser.add_argument("--text-font", type=Path, required=True)
    parser.add_argument("--action-test-font", type=Path)
    parser.add_argument("--credit-year-font", type=Path, required=True)
    parser.add_argument("--credit-chinese-font", type=Path, required=True)
    parser.add_argument("--credit-suffix-font", type=Path, required=True)
    parser.add_argument("--credit-copyright-texture", type=Path, required=True)
    parser.add_argument("--rewind-texture", type=Path, required=True)
    parser.add_argument(
        "--tatl-icon", type=Path,
        default=Path(__file__).resolve().parents[1] / "fonts" / "tatl.png",
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--threshold", type=float, default=0.01)
    args = parser.parse_args()

    candidates = load_candidates(args.english_dds)
    file_select_root = args.english_dds / "MLE" / "File Select"
    file_candidates = (
        load_candidates(file_select_root) if file_select_root.exists() else candidates
    )
    hashes = make_hash_lookup(args.english_database)
    args.output.mkdir(parents=True, exist_ok=True)

    item_entries, item_report = build_group(
        args.source_root / "item_name_static", "gItemName", "ENGTex", ITEM_LABELS,
        args.output, "Item Names", args.title_font, 8.0, candidates, hashes, args.threshold,
    )
    action_font_overrides = {}
    if args.action_test_font is not None:
        action_font_overrides = {
            key: args.action_test_font for key in ACTION_LABELS
        }
    action_entries, action_report = build_group(
        args.source_root / "do_action_static", "gDoAction", "ENGTex", ACTION_LABELS,
        args.output, "Action Prompts", args.text_font, 0.0, candidates, hashes, args.threshold,
        font_overrides=action_font_overrides,
        hash_overrides=ACTION_HASH_OVERRIDES,
    )
    pause_entries, pause_report = build_group(
        args.source_root / "icon_item_jpn_static", "gPause", "ENGTex", PAUSE_LABELS,
        args.output, "Pause Menu", args.title_font, 8.0, candidates, hashes, args.threshold,
        skip_unmapped=True, hash_overrides=PAUSE_HASH_OVERRIDES,
        color_rgb=PAUSE_LABEL_COLOR,
    )
    map_entries, map_report = build_group(
        args.source_root / "map_name_static", "gMapPoint", "ENGTex", MAP_LABELS,
        args.output, "Map Names", args.title_font, 8.0, candidates, hashes, args.threshold,
    )
    file_entries, file_report = build_group(
        args.source_root / "file_manager", "gFileSel", "ENGTex", FILE_SELECT_LABELS,
        args.output, "File Select", args.title_font, 0.0, file_candidates, hashes, 0.04,
        color_rgb=(255, 245, 217),
        trim_content=True,
        hash_overrides=FILE_SELECT_HASH_OVERRIDES,
    )
    button_entries, button_report = build_file_select_buttons(
        args.source_root / "misc" / "title_static", args.output, args.title_font
    )
    name_entry_entries, name_entry_report = build_name_entry_buttons(
        args.source_root / "misc" / "title_static", args.output, args.title_font
    )
    recomp_button_entries, recomp_button_report = build_recomp_buttons(
        args.rewind_texture, args.source_root / "misc" / "title_static",
        args.output, args.title_font,
    )
    zoom_entries, zoom_report = build_zoom_text(args.output, args.title_font)
    title_credit_entries, title_credit_report = build_title_credit(
        args.output, args.credit_year_font, args.credit_chinese_font,
        args.credit_suffix_font, args.credit_copyright_texture,
    )
    nes_digit_entries, nes_digit_report = build_nes_digits(
        args.source_root / "nes_font_static", args.output, args.text_font
    )
    counter_digit_entries, counter_digit_report = build_counter_digits(
        args.source_root / "parameter_static", args.output, args.text_font
    )
    clock_day_entries, clock_day_report = build_clock_days(
        args.output, args.title_font
    )
    notebook_entries, notebook_report = build_bombers_notebook(
        args.output, args.text_font
    )
    boss_title_entries, boss_title_report = build_boss_title_cards(
        args.source_root, args.output, args.title_font
    )
    tatl_entries, tatl_report = build_tatl_c_up(args.tatl_icon, args.output)
    composite_title_entries, composite_title_report = build_composite_pause_titles(
        args.source_root / "icon_item_jpn_static", args.output, args.title_font
    )
    day_telop_entries, day_telop_report = build_day_telop(
        args.output, args.title_font
    )
    source_entries = (
        item_entries + action_entries + pause_entries + map_entries + file_entries
        + button_entries + name_entry_entries + recomp_button_entries + zoom_entries + composite_title_entries
        + day_telop_entries + nes_digit_entries
        + counter_digit_entries + clock_day_entries + notebook_entries + boss_title_entries
        + title_credit_entries
        + tatl_entries
    )
    texture_entries = []
    entries_by_hash: dict[str, dict] = {}
    deduplicated = []
    for entry in source_entries:
        rt64_hash = entry["hashes"]["rt64"]
        existing = entries_by_hash.get(rt64_hash)
        if existing is None:
            entries_by_hash[rt64_hash] = entry
            texture_entries.append(entry)
            continue
        existing_path = args.output / (existing["path"].replace("\\", "/") + ".png")
        duplicate_path = args.output / (entry["path"].replace("\\", "/") + ".png")
        if existing_path.read_bytes() != duplicate_path.read_bytes():
            raise ValueError(
                f"RT64 hash {rt64_hash} maps to different generated images: "
                f"{existing_path} and {duplicate_path}"
            )
        duplicate_path.unlink()
        deduplicated.append(
            {"rt64": rt64_hash, "kept": existing["path"], "removed": entry["path"]}
        )
    database = {
        "configuration": {
            "autoPath": "rice", "configurationVersion": 3, "hashVersion": 5,
            "defaultOperation": "stream", "defaultShift": "none",
        },
        "extraFiles": [], "operationFilters": [], "shiftFilters": [],
        "textures": texture_entries,
    }
    (args.output / "rt64.json").write_text(
        json.dumps(database, ensure_ascii=False, indent=4) + "\n", encoding="utf-8"
    )
    report = {
        "accepted": len(texture_entries),
        "accepted_sources": len(source_entries),
        "deduplicated": deduplicated,
        "rejected": sum(
            row["status"] != "accepted"
            for row in item_report + action_report + pause_report + map_report + file_report
        ),
        "items": item_report,
        "actions": action_report,
        "pause_menu": pause_report,
        "map_names": map_report,
        "file_select": file_report,
        "file_select_buttons": button_report,
        "name_entry_buttons": name_entry_report,
        "recomp_buttons": recomp_button_report,
        "zoom_text": zoom_report,
        "title_credit": title_credit_report,
        "nes_font_digits": nes_digit_report,
        "hud_counter_digits": counter_digit_report,
        "three_day_clock": clock_day_report,
        "bombers_notebook": notebook_report,
        "boss_titles": boss_title_report,
        "tatl_c_up": tatl_report,
        "composite_pause_titles": composite_title_report,
        "day_telop": day_telop_report,
    }
    (args.output / "mapping-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"accepted": report["accepted"], "rejected": report["rejected"]}))


if __name__ == "__main__":
    main()
