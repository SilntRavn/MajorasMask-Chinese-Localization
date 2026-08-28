#!/usr/bin/env python3
"""Apply the approved race-specific speech styles to the Chinese message source."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


MESSAGE_RE = re.compile(r"^(MSGID\[([0-9A-F]{4})\]: )(.*)$")
CHOICE_MARKERS = ("{TWO_CHOICE}", "{THREE_CHOICE}")
TRAILING_LAYOUT_RE = re.compile(r"((?:\s|\{[^}]+\})*)$")
INTERJECTIONS = (
    "呜哇啊啊", "咿呀", "啊哈", "哎呀", "呀呼", "嘿嘿", "嘻嘻", "咳咳",
    "哦", "啊", "嗯", "呃", "哇", "唉", "哎", "咦", "嘿", "喂",
    "唔", "嚯", "呜", "哼", "咳",
)

# Manual review exceptions. These clauses are calls, acknowledgements,
# interjections, or deliberately unfinished leads rather than full sentences.
# Keeping this list in the transformer makes the reviewed source idempotent.
NO_TIC_CLAUSES = {
    "好", "好吧", "是", "是的", "不", "嗯", "唔", "啊", "哦", "哔",
    "真可惜", "太好了", "糟了", "抱歉", "等等", "什么", "什、什么",
    "真的", "真的吗", "怎么会", "谢天谢地", "有了", "好了", "哦——",
    "哦，对了", "啊，对了，对了", "是这样", "不行", "哦，没错",
    "哦，真的吗", "哦，真遗憾", "啊，那真遗憾", "呃，真的", "行，随你",
    "呼", "真、真的",
}

DEKU_NO_TIC_CLAUSES = {
    "先生", "公主殿下", "嘿，小德库果", "伟大的神明啊", "哦，伟大的神明啊",
    "嘻嘻嘻", "嘻嘻嘻嘻", "呼、呼哧", "笨蛋父王", "蠢猴子",
    "噢，我的公主", "我最疼爱的公主", "那副面具", "这个颜色",
    "那块石头", "而且", "那是", "啊，你", "惩——罚", "来人啊",
    "今天的最佳纪录是", "而且连续三天", "那就只好",
}

GORON_NO_TIC_CLAUSES = {
    "达玛尼", "伟大的达玛尼", "达米", "爸爸", "爸、爸爸，爸爸", "啊，达米",
    "可是", "那盏吊灯", "那就是", "在我还活着的时候",
    "要是不赶快想办法制止那哭声", "名字是", "我应该有预订才对",
    "达玛尼，你的确很了不起，可是",
    "原谅父亲吧，孩子", "如果你怜惜我那哭泣的孩子",
}

ZORA_NO_TIC_CLAUSES = {
    "米考", "哟，米考", "喂，米考", "错了", "快", "进去", "快进去",
    "闭嘴", "别吵", "哦，那太遗憾了", "别告诉我", "那首歌", "不过",
    "其实嘛", "幸好排练还没开始，不过", "关于露露的秘密",
    "喂，那边的你", "这旋律也太离谱了，伙计",
}


def remove_curated_tics(text: str, suffix: str, race: str) -> str:
    # Remove a stale second tic after a closing quote when the quoted sentence
    # already carries the speaker's tic before its punctuation.
    text = re.sub(
        re.escape(suffix) + r"([。！？…]+[”’」』])" + re.escape(suffix),
        suffix + r"\1",
        text,
    )
    body, choice = split_choice(text)
    parts = re.split(r"([。！？…]+)", body)
    exceptions = set(NO_TIC_CLAUSES)
    if race == "deku":
        exceptions.update(DEKU_NO_TIC_CLAUSES)
    elif race == "goron":
        exceptions.update(GORON_NO_TIC_CLAUSES)
    else:
        exceptions.update(ZORA_NO_TIC_CLAUSES)

    for index in range(0, len(parts), 2):
        unit = parts[index]
        visible = re.sub(r"\{[^}]+\}", "", unit).strip()
        if not visible.endswith(suffix):
            continue
        clause = visible[: -len(suffix)].strip()
        # A clause ending in a direct name/title reads as a call or address;
        # attaching a tic there produces forms such as "这位先生哔".
        is_named_call = clause.endswith(("米考", "达玛尼", "达米", "爸爸", "先生", "公主殿下"))
        is_player_call = re.search(r"\{NAME\}\s*" + re.escape(suffix) + r"$", unit) is not None
        deku_ticless_ending = race == "deku" and clause.endswith(("吗", "吧"))
        if (
            not clause
            or (clause in exceptions)
            or is_named_call
            or is_player_call
            or deku_ticless_ending
        ):
            suffix_pos = unit.rfind(suffix)
            parts[index] = unit[:suffix_pos] + unit[suffix_pos + len(suffix):]
    return "".join(parts) + choice


def id_range(start: str, end: str) -> set[str]:
    return {f"{value:04X}" for value in range(int(start, 16), int(end, 16) + 1)}


GORON_IDS = set().union(
    id_range("0664", "0684"),
    id_range("0C80", "0C8F"),
    id_range("0CE4", "0CEE"),
    id_range("0CF9", "0D21"),
    id_range("0D48", "0D4F"),
    id_range("0DAC", "0E07"),
    id_range("0E10", "0E32"),
    id_range("0E42", "0E52"),
    id_range("0E74", "0E99"),
    {"28B0", "28B2", "28B4", "28B5", "28B7", "28B9", "2956", "2958", "295B"},
)
GORON_INN_IDS = {"28B0", "28B2", "28B4", "28B5", "28B7", "28B9", "2956", "2958", "295B"}
GORON_CHILD_IDS = id_range("0E74", "0E99")
WITCH_IDS = id_range("0859", "087E")

DEKU_IDS = set().union(
    id_range("060E", "0619"),
    id_range("0625", "0626"),
    id_range("0628", "062C"),
    id_range("0800", "0811"),
    id_range("0820", "0833"),
    {"088D"},
    id_range("0898", "08A2"),
    id_range("0967", "0971"),
    id_range("15E0", "1638"),
    id_range("27D8", "27FA"),
)

# Zora dialogue is intentionally curated. Serious scenes such as Mikau's death and
# Lulu's loss of voice are omitted; everyday banter and lively reactions are styled.
ZORA_LA_IDS = {
    "1033", "1038", "1039", "11FB", "120C", "120D", "1211", "1214", "1219",
    "121D", "1225", "1226", "1232", "1234", "124C", "124D", "124E", "1251",
    "1253", "1254", "1255", "1256", "1264", "126E", "1270", "1272", "1283",
    "1288", "1289", "128D", "1298", "129B", "129F", "12A5", "12A6", "12AB",
    "12AE", "12AF", "12BE", "12FA", "1302", "2A94", "2AE1", "2B21", "2B27",
    "2B2A", "2B2D", "2B30",
}

ZORA_IDS = {
    "11F8", "11F9", "11FA", "1203", "1204", "1205", "1206", "1207", "1208",
    "1209", "120F", "1210", "1213", "1215", "1216", "1217", "1218", "1223",
    "1227", "1229", "1243", "1245", "1248", "1249", "124A", "124B", "124F",
    "1250", "1252", "1257", "125F", "1260", "1261", "1262", "1265", "1266",
    "1267", "1269", "126A", "126E", "1271", "1273", "1274", "1276", "1277",
    "1278", "127C", "127D", "127E", "1282", "1284", "1288", "128A", "128B",
    "128C", "128D", "128E", "128F", "1290", "1291", "1292", "1293", "1294",
    "1295", "1296", "129B", "129C", "129D", "129E", "12A0", "12A2", "12A3",
    "12A4", "12A6", "12A7", "12A8", "12A9", "12AA", "12AC", "12AD", "12B0",
    "12B1", "12B3", "12B4", "12B6", "12B7", "12B8", "12B9", "12BA", "12BB",
    "12BC", "12BF", "12C0", "12C2", "12C3", "12C5", "12C6", "12C7", "12C9",
    "12CA", "12CB", "12CD", "12E8", "12EC", "12EF", "12F1", "12F3", "12F5",
    "12F6", "12FA", "12FF", "2A98", "2A99", "2AE2", "2AE3", "2AE4", "2B23",
    "2B24", "2B25", "2B26", "2B28", "2B29", "2B2B", "2B2C", "2B2E", "2B2F",
    "2B31",
}


def split_choice(text: str) -> tuple[str, str]:
    positions = [text.find(marker) for marker in CHOICE_MARKERS if marker in text]
    if not positions:
        return text, ""
    position = min(positions)
    return text[:position], text[position:]


def add_suffix(
    text: str, suffix: str, preserve_terminal: tuple[str, ...] = ()
) -> str:
    body, choice = split_choice(text)
    # Put the suffix before every explicit sentence-ending mark.
    body = re.sub(
        rf"(?<![。！？])(?<!{re.escape(suffix)})([。！？]+)",
        lambda match: suffix + match.group(1),
        body,
    )
    # A terminal ellipsis is also a sentence ending; internal hesitation is not.
    body = re.sub(
        rf"(?<!…)(?<!{re.escape(suffix)})(……+)(?=(?:\{{(?:QUICKTEXT_DISABLE|DELAY(?::[0-9A-F]{{4}})?)\}})*"
        rf"(?:\{{BOX_BREAK(?:2|_DELAYED:[0-9A-F]{{4}})?\}}|(?:\{{[^}}]+\}})*$))",
        lambda match: suffix + match.group(1),
        body,
    )
    # Some original messages omit punctuation before their terminal control code.
    match = TRAILING_LAYOUT_RE.search(body)
    assert match is not None
    layout = match.group(1)
    insertion_point = len(body) - len(layout) if layout else len(body)
    visible = re.sub(r"\{[^}]+\}", "", body[:insertion_point]).rstrip()
    if visible and not visible.endswith(
        (suffix, *preserve_terminal, "。", "！", "？", "……", "…", "：", "；", "”", "’", "」", "』")
    ):
        body = body[:insertion_point] + suffix + layout
    # Standalone interjections keep their natural punctuation without a race tic.
    interjections = "|".join(map(re.escape, INTERJECTIONS))
    body = re.sub(
        rf"(?<![\u3400-\u9fff])({interjections}){re.escape(suffix)}([。！？]+)",
        r"\1\2",
        body,
    )
    return body + choice


def normalize_old_goron_tic(text: str) -> str:
    # These are the original inn guest's Japanese-style "goro" tics, not race nouns.
    text = re.sub(r"鼓隆(?=[，。！？…、]|(?:\{[^}]+\})*$)", "鼓咯", text)
    return text


def transform_line(line: str) -> tuple[str, str | None]:
    line = line.replace("飞瀑林地", "森林瀑布")
    line = line.replace("奥多瓦", "奥多尔瓦")
    line = line.replace("你也是德库小子", "你也是德库果")
    line = line.replace("德库小子", "小德库果")
    line = line.replace("德库族人", "德库果").replace("德库族", "德库果")
    match = MESSAGE_RE.match(line)
    if not match:
        return line, None
    prefix, text_id, text = match.groups()
    if text_id in WITCH_IDS:
        # Koume, Kotake, and their boat-archery dialogue are not Deku speech.
        text = text.replace("哔", "")
    race: str | None = None
    if text_id in GORON_IDS:
        if text_id in GORON_INN_IDS:
            text = normalize_old_goron_tic(text)
        suffix = "鼓咯"
        if text_id in GORON_CHILD_IDS:
            # The Goron Elder's son uses a childlike variant throughout his arc.
            text = text.replace("鼓咯", "咕咯")
            suffix = "咕咯"
        text = add_suffix(text, suffix, preserve_terminal=("鼓隆",))
        text = remove_curated_tics(text, suffix, "goron")
        race = "goron"
    elif text_id in DEKU_IDS:
        text = add_suffix(text, "哔")
        text = remove_curated_tics(text, "哔", "deku")
        race = "deku"
    elif text_id in ZORA_LA_IDS:
        text = add_suffix(text, "卓啦")
        text = remove_curated_tics(text, "卓啦", "zora_la")
        race = "zora_la"
    elif text_id in ZORA_IDS:
        text = add_suffix(text, "卓")
        text = remove_curated_tics(text, "卓", "zora")
        race = "zora"
    return prefix + text, race


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    original = args.path.read_text(encoding="utf-8")
    counts = {"goron": 0, "deku": 0, "zora": 0, "zora_la": 0}
    output_lines: list[str] = []
    for line in original.splitlines():
        transformed, race = transform_line(line)
        output_lines.append(transformed)
        if race is not None and transformed != line:
            counts[race] += 1
    output = "\n".join(output_lines) + ("\n" if original.endswith("\n") else "")

    changed = output != original
    print(
        f"changed={changed} goron={counts['goron']} deku={counts['deku']} "
        f"zora={counts['zora']} zora_la={counts['zora_la']}"
    )
    if args.check:
        return 1 if changed else 0
    args.path.write_text(output, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
