#ifndef CN_STAFF_CREDITS_INC
#define CN_STAFF_CREDITS_INC

typedef struct {
    u16 textId;
    const u16* text;
    u16 length;
} CnCreditEntry;

static const u16 gCnCredit4E20[] = u"制作人/监制\n宫本茂";
static const u16 gCnCredit4E21[] = u"总监\n青沼英二\n游戏系统总监\n小泉欢晃";
static const u16 gCnCredit4E22[] = u"剧本总监\n高野充浩\n程序总监\n岩胁敏夫";
static const u16 gCnCredit4E23[] = u"音乐作曲\n近藤浩治\n美术总监\n今村孝矢";
static const u16 gCnCredit4E24[] = u"影视演出总监\n河越巧\n迷宫总监\n臼井健太";
static const u16 gCnCredit4E25[] = u"内存管理总监\n山田洋一";
static const u16 gCnCredit4E26[] = u"总监协助\n地图数据管理\n木村茂夫\n中村元\n白井太";
static const u16 gCnCredit4E27[] = u"影视演出协助\n森直树";
static const u16 gCnCredit4E28[] = u"程序员\n程序经理\n中乡俊彦\n主系统程序\n早川贤三";
static const u16 gCnCredit4E29[] = u"显示系统程序\n副岛康成\n头目程序\n森田和明";
static const u16 gCnCredit4E2A[] = u"敌人程序\n梅宫浩\n榊原政郎";
static const u16 gCnCredit4E2B[] = u"程序\n吉田茂树\n葛原贵光";
static const u16 gCnCredit4E2C[] = u"程序\n住吉伸启\n西胁笃";
static const u16 gCnCredit4E2D[] = u"程序\n坂口敦史\n竹下义隆";
static const u16 gCnCredit4E2E[] = u"技术程序\n松谷贤治\n工具程序\n山本雄一";
static const u16 gCnCredit4E2F[] = u"镜头程序\n小川昌敏\n影视演出程序\n佐佐木诚";
static const u16 gCnCredit4E30[] = u"音效程序\n稻垣阳司\n疋野光启\n前川琢也";
static const u16 gCnCredit4E31[] = u"设计人员\n角色设计\n春花良纪\n前川里美\n尾山佳之";
static const u16 gCnCredit4E32[] = u"敌人设计\n泷泽智\n荫山大辅";
static const u16 gCnCredit4E33[] = u"场景设计\n四方宏昌\n竹村启";
static const u16 gCnCredit4E34[] = u"场景设计\n山口一美\n菅原妙子";
static const u16 gCnCredit4E35[] = u"迷宫设计\n池松真一\n吉田繁树\n森本嘉久";
static const u16 gCnCredit4E36[] = u"特效设计\n黑梅知明\n道具设计\n滨口贵广";
static const u16 gCnCredit4E37[] = u"角色动画\n涩谷明夫\n松浦谦二";
static const u16 gCnCredit4E38[] = u"配音团队\n角色配音\n泷本富士子\n松本幸\n户部公尔\n丸田麻里\n大西健晴";
static const u16 gCnCredit4E39[] = u"角色配音\n桧山修之\n水泽润\n长嶝高士\n神宫司弥生";
static const u16 gCnCredit4E3A[] = u"支援团队\n监制\n手冢卓志\n图形支援\n细野刚史\n上原连\n动画支援\n松永浩志";
static const u16 gCnCredit4E3B[] = u"音乐支援\n峰岸透\n技术支援\n角井博信\n清水英明\n冈本慎吾\n安田芳人";
static const u16 gCnCredit4E3C[] = u"进度管理\n加藤圭三";
static const u16 gCnCredit4E3D[] = u"特别鸣谢\n龟田纯也\n森村尚也\n超级马力欧俱乐部\n《塞尔达传说 时之笛》制作人员";
static const u16 gCnCredit4E3E[] = u"执行制作人\n山内溥";
static const u16 gCnCredit4E3F[] = u"美国任天堂工程调试团队\n服部美穗\n丹·辛普森\n斯科特·卡拉汉\n迈克·拉西纳\n蒂姆·凯西";
static const u16 gCnCredit4E40[] = u"剧　终";
static const u16 gCnCredit4E41[] = u"剧　终";
static const u16 gCnCredit4E42[] = u"剧　终";
static const u16 gCnCredit4E43[] = u"剧　终";
static const u16 gCnCredit4E44[] = u"剧　终";
static const u16 gCnCredit4E45[] = u"剧　终";
static const u16 gCnCredit4E46[] = u"剧　终";
static const u16 gCnCredit4E47[] = u"剧　终";
static const u16 gCnCredit4E48[] = u"进度管理\n加藤圭三\n本地化支持\n后藤雅史\n中文本地化\nSilntRavn";
static const u16 gCnCredit4E49[] = u"中文界面文本\nSilntRavn\n本地化管理\n杰夫·米勒\n莱斯莉·斯旺";
static const u16 gCnCredit4E4A[] = u"特别鸣谢\n荒川实\n福田学 迈克\n盖尔·蒂尔登\n超级马力欧俱乐部";
static const u16 gCnCredit4E4B[] = u"美国任天堂工程调试团队\n镰田博\n雷乔尔·拉内特\n罗伯特·克龙比\n柯克·布坎南\n万谷嘉伸";

#define CN_CREDIT_ENTRY(id) { 0x##id, gCnCredit##id, (u16)(ARRAY_COUNT(gCnCredit##id) - 1) }
static const CnCreditEntry gCnCreditEntries[] = {
    CN_CREDIT_ENTRY(4E20), CN_CREDIT_ENTRY(4E21), CN_CREDIT_ENTRY(4E22),
    CN_CREDIT_ENTRY(4E23), CN_CREDIT_ENTRY(4E24), CN_CREDIT_ENTRY(4E25),
    CN_CREDIT_ENTRY(4E26), CN_CREDIT_ENTRY(4E27), CN_CREDIT_ENTRY(4E28),
    CN_CREDIT_ENTRY(4E29), CN_CREDIT_ENTRY(4E2A), CN_CREDIT_ENTRY(4E2B),
    CN_CREDIT_ENTRY(4E2C), CN_CREDIT_ENTRY(4E2D), CN_CREDIT_ENTRY(4E2E),
    CN_CREDIT_ENTRY(4E2F), CN_CREDIT_ENTRY(4E30), CN_CREDIT_ENTRY(4E31),
    CN_CREDIT_ENTRY(4E32), CN_CREDIT_ENTRY(4E33), CN_CREDIT_ENTRY(4E34),
    CN_CREDIT_ENTRY(4E35), CN_CREDIT_ENTRY(4E36), CN_CREDIT_ENTRY(4E37),
    CN_CREDIT_ENTRY(4E38), CN_CREDIT_ENTRY(4E39), CN_CREDIT_ENTRY(4E3A),
    CN_CREDIT_ENTRY(4E3B), CN_CREDIT_ENTRY(4E3C), CN_CREDIT_ENTRY(4E3D),
    CN_CREDIT_ENTRY(4E3E), CN_CREDIT_ENTRY(4E3F), CN_CREDIT_ENTRY(4E40),
    CN_CREDIT_ENTRY(4E41), CN_CREDIT_ENTRY(4E42), CN_CREDIT_ENTRY(4E43),
    CN_CREDIT_ENTRY(4E44), CN_CREDIT_ENTRY(4E45), CN_CREDIT_ENTRY(4E46),
    CN_CREDIT_ENTRY(4E47), CN_CREDIT_ENTRY(4E48), CN_CREDIT_ENTRY(4E49),
    CN_CREDIT_ENTRY(4E4A), CN_CREDIT_ENTRY(4E4B),
};
#undef CN_CREDIT_ENTRY

#endif
