# -*- coding: utf-8 -*-
"""
严格依据官方手册《最强天龙17职业国语版新手攻略》重建新手攻略区。
- 内容严格对齐手册原文，保留全部精确数据，不概括丢失
- 保持3分区结构（welfare/strategy/huanhua，奖励领取已并入福利礼包）
- 保持暗金品牌风格，优化信息层次（新增 .guide-sec/.guide-tip/.guide-list）
- 图片31张及各步骤分配完全不变，只重做文字与排版
- 重建载荷分片 + 版本号升级 v20261207400000
"""
import zlib, base64, re, os

ROOT = r'F:\天龙传奇推广链接'
NEW_VER = 'v20261207400017'
import re as _re
VER_PAT = _re.compile(r"v2026\d{10}")

# 31 张攻略图原始分辨率（width, height），用于写宽高护栏、按比例分流布局
IMG_DIM = {
    "img1": (970, 546), "img2": (972, 543), "img3": (1080, 1920),
    "img4": (1038, 88), "img5": (892, 417), "img6": (887, 626),
    "img7": (283, 378), "img8": (393, 143), "img9": (888, 254),
    "img10": (885, 260), "img11": (1088, 222), "img12": (1095, 242),
    "img13": (1097, 196), "img14": (245, 550), "img15": (1279, 106),
    "img16": (189, 388), "img17": (904, 297), "img18": (914, 341),
    "img19": (590, 333), "img20": (1087, 564), "img21": (1085, 282),
    "img22": (1098, 637), "img23": (1098, 224), "img24": (1275, 106),
    "img25": (1027, 1023), "img26": (906, 370), "img27": (918, 442),
    "img28": (803, 617), "img29": (1050, 549), "img30": (970, 539),
    "img31": (1080, 6590),
}
# 低分辨率竖卡：限宽居中，避免全宽/双列拉伸发糊
NARROW = {"img7", "img14", "img16"}
# 超宽横幅：单列全宽展示，避免双列挤压导致文字过小
WIDE_BANNER = {"img4", "img9", "img10", "img11", "img12", "img13",
               "img15", "img17", "img21", "img23", "img24"}
# 竖版海报：单列居中，不与方图并排导致高度不齐
TALL_POSTER = {"img3"}

# ========== 样式 ==========
STYLE = """
    /* 攻略页宽度：覆盖桌面端视口高度反推的 .page 压缩，保持可读宽度，使配图网格能多列并排 */
    #manual { max-width: 480px; }
    /* 章节大标题：金色竖条 + 章节号 */
    .guide-sec {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #d4b87a;
      font-weight: bold;
      font-size: 15px;
      margin: 16px 0 10px;
      padding-bottom: 6px;
      border-bottom: 1px solid rgba(196,168,118,.25);
    }
    .guide-sec::before {
      content: '';
      flex-shrink: 0;
      width: 4px;
      height: 16px;
      background: linear-gradient(180deg, #d4b87a, #b8860b);
      border-radius: 2px;
    }
    /* 卡片 */
    .premium-card {
      background: linear-gradient(145deg,rgba(20,38,30,.95),rgba(10,20,15,.98));
      border: 1px solid rgba(196,168,118,.3);
      border-radius: 14px;
      margin: 12px 0;
      padding: 14px 16px;
      box-shadow: 0 6px 24px rgba(0,0,0,.5), inset 0 1px 0 rgba(196,168,118,.15), inset 0 0 30px rgba(0,0,0,.3);
      position: relative;
      overflow: hidden;
    }
    .premium-card::before {
      content: '';
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 2px;
      background: linear-gradient(90deg, transparent, rgba(212,184,122,.6), transparent);
    }
    /* 步骤 */
    .guide-step {
      display: flex;
      gap: 12px;
      align-items: flex-start;
      margin: 12px 0;
    }
    .guide-step-num {
      flex-shrink: 0;
      width: 28px;
      height: 28px;
      border-radius: 50%;
      background: linear-gradient(145deg, #d4b87a, #b8860b);
      color: #1a1a1a;
      font-weight: bold;
      font-size: 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 3px 10px rgba(212,184,122,.4);
      margin-top: 2px;
    }
    .guide-step-body { flex: 1; min-width: 0; }
    .guide-step-title {
      color: #e8d5a8;
      font-weight: bold;
      font-size: 14px;
      margin-bottom: 5px;
    }
    .guide-step-body p {
      color: #c8b898;
      font-size: 13px;
      line-height: 1.85;
      margin: 4px 0;
    }
    .guide-step-body b { color: #e8d5a8; }
    /* 提示框 */
    .guide-tip {
      background: rgba(212,184,122,.08);
      border: 1px solid rgba(212,184,122,.35);
      border-left: 3px solid #d4b87a;
      border-radius: 8px;
      padding: 8px 12px;
      margin: 8px 0;
      font-size: 13px;
      color: #d4c4a4;
      line-height: 1.7;
    }
    .guide-tip .tip-label { color: #d4b87a; font-weight: bold; margin-right: 4px; }
    /* 条目列表 */
    .guide-list { margin: 6px 0; }
    .guide-list-item {
      display: flex;
      gap: 8px;
      align-items: flex-start;
      background: rgba(20,38,30,.5);
      border: 1px solid rgba(196,168,118,.15);
      border-radius: 8px;
      padding: 7px 10px;
      margin: 5px 0;
      font-size: 13px;
      color: #c8b898;
      line-height: 1.7;
    }
    .guide-list-item .li-tag {
      flex-shrink: 0;
      background: linear-gradient(145deg, #d4b87a, #b8860b);
      color: #1a1a1a;
      font-weight: bold;
      font-size: 12px;
      padding: 1px 7px;
      border-radius: 10px;
      margin-top: 1px;
    }
    .guide-list-item b { color: #e8d5a8; }
    /* 配图：独立卡片，多图并排不拥挤，每张带图注 */
    .guide-fig-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
      gap: 10px;
      margin: 10px 0;
    }
    .guide-fig-card {
      background: rgba(0,0,0,.28);
      border: 1px solid rgba(196,168,118,.18);
      border-radius: 8px;
      padding: 6px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }
    .guide-fig-card img {
      width: 100%;
      max-width: 100%;
      height: auto;
      border-radius: 4px;
      display: block;
      background: #0a0f0c;
    }
    .guide-fig-cap {
      color: #d4b87a;
      font-size: 11px;
      text-align: center;
      padding: 5px 2px 3px;
      line-height: 1.4;
    }
    /* 全宽单图（长截图/战力榜用，保持完整不缩放变形） */
    .guide-fig-full { margin: 10px 0; }
    /* 分区快捷锚点导航（吸顶） */
    .guide-nav {
      position: sticky; top: 0; z-index: 40;
      display: flex; gap: 6px; padding: 8px 12px;
      background: rgba(10,20,15,.96);
      border-bottom: 1px solid rgba(196,168,118,.2);
      overflow-x: auto; -webkit-overflow-scrolling: touch;
    }
    .guide-nav button {
      flex: 1 0 auto; border: 1px solid rgba(196,168,118,.3);
      background: rgba(196,168,118,.08); color: #d8c8a8;
      border-radius: 999px; padding: 6px 12px; font-size: 12px;
      cursor: pointer; white-space: nowrap; transition: all .2s;
    }
    .guide-nav button.on {
      background: linear-gradient(180deg,rgba(212,184,122,.18),rgba(212,184,122,.06));
      border-color: rgba(212,184,122,.5); color: #e8d5a8; font-weight: 700;
    }
    .guide-fig-full img {
      width: 100%;
      max-width: 100%;
      height: auto;
      border-radius: 8px;
      display: block;
      border: 1px solid rgba(196,168,118,.18);
      background: rgba(0,0,0,.2);
    }
    .guide-fig-full-cap {
      color: #d4b87a;
      font-size: 12px;
      text-align: center;
      padding: 6px 2px 2px;
    }
    /* 低分辨率竖卡：限宽居中，不拉伸到全宽/双列，避免放大发糊 */
    .guide-fig-full.fig-narrow { max-width: 280px; margin: 10px auto; }
    .guide-fig-full.fig-narrow img { width: 100%; }
    /* 原像素竖窄图：按原始宽度居中，不拉满限宽卡，避免横向拉伸 */
    .guide-fig-full.fig-nat img { width: auto; max-width: 100%; height: auto; }
    /* 超宽横幅 / 竖版海报：单列全宽居中，不进双列网格 */
    .guide-fig-full.fig-wide img { width: 100%; }
    .guide-fig-full.fig-tall { max-width: 300px; margin: 10px auto; }
    /* 超长战力榜：点击放大灯箱 */
    .guide-fig-full.fig-long img { cursor: zoom-in; }
    .fig-lightbox {
      position: fixed; inset: 0; z-index: 9998; background: rgba(0,0,0,.92);
      display: none; align-items: flex-start; justify-content: center;
      overflow-y: auto; padding: 16px 10px;
    }
    .fig-lightbox.on { display: flex; }
    .fig-lightbox img { max-width: 88%; width: auto; height: auto; border-radius: 8px; }
    .fig-lightbox .lb-close {
      position: fixed; top: 12px; right: 14px; z-index: 9999;
      width: 36px; height: 36px; border-radius: 50%; border: 1px solid rgba(212,184,122,.5);
      background: rgba(10,20,15,.9); color: #e8d5a8; font-size: 20px; cursor: pointer;
      display: flex; align-items: center; justify-content: center;
    }
"""

# ========== HTML 构建辅助 ==========
def sec(title):
    return f'<div class="guide-sec">{title}</div>'

def step(num, title, body):
    return (f'<div class="guide-step"><div class="guide-step-num">{num}</div>'
            f'<div class="guide-step-body"><div class="guide-step-title">{title}</div>{body}</div></div>')

def tip(label, text):
    return f'<div class="guide-tip"><span class="tip-label">{label}</span>{text}</div>'

def li(tag, text):
    return f'<div class="guide-list-item"><span class="li-tag">{tag}</span><span>{text}</span></div>'

def _img_tag(name, cap, extra_cls=""):
    w, h = IMG_DIM[name]
    cls = f' class="{extra_cls}"' if extra_cls else ""
    return (f'<img src="assets/guide/{name}.jpg" width="{w}" height="{h}" '
            f'loading="lazy" alt="{cap}">')

def fig_card(name, cap):
    return (f'<div class="guide-fig-card">{_img_tag(name, cap)}'
            f'<div class="guide-fig-cap">{cap}</div></div>')

def figs(*pairs):
    """多图并排网格，每张带图注。横幅/竖海报/窄卡自动分流到全宽单列。"""
    cards, wide, narrow, tall = [], [], [], []
    for n, c in pairs:
        if n in WIDE_BANNER:
            wide.append(fig_full(n, c, "fig-wide"))
        elif n in NARROW:
            narrow.append(fig_full(n, c, "fig-narrow"))
        elif n in TALL_POSTER:
            tall.append(fig_full(n, c, "fig-tall"))
        else:
            cards.append(fig_card(n, c))
    out = ""
    if cards:
        out += f'<div class="guide-fig-grid">{"".join(cards)}</div>'
    out += "".join(wide) + "".join(narrow) + "".join(tall)
    return out

def fig_full(name, cap, extra_cls=""):
    """全宽单图（长截图/战力榜用），带图注；超长图挂灯箱。"""
    cls = extra_cls
    if name in NARROW:
        cls = (cls + " fig-narrow").strip()
    elif name in WIDE_BANNER:
        cls = (cls + " fig-wide").strip()
    if name == "img31":
        cls = (cls + " fig-long").strip()
    if name == "img14":
        cls = (cls + " fig-nat").strip()
    parts = [p for p in cls.split() if p]
    parts = list(dict.fromkeys(parts))  # 去重保序
    cls_attr = f' class="guide-fig-full {" ".join(parts)}"' if parts else ' class="guide-fig-full"'
    return (f'<div{cls_attr}>{_img_tag(name, cap)}'
            f'<div class="guide-fig-full-cap">{cap}</div></div>')

# ========== 分区一：福利礼包（一、基础领取礼包） ==========
WELFARE = f'''  <details data-section="welfare"><summary style="padding:10px 14px;color:#e8d5a8;font-weight:bold;font-size:13px;cursor:pointer;list-style:none;">福利礼包</summary>
    <div class="details-content" style="padding:10px 14px;color:#c8b898;font-size:13px;line-height:1.8;">
      <div class="premium-card">
        {sec("一、基础领取礼包")}
        {step(1, "注册账号（必看）", "<p>进入游戏前，务必先通过<b>专属注册链接</b>注册账号，尤其是准备开新区的玩家。请向代理索取专属链接后再进入游戏。</p>")}
        {step(2, "领取礼包步骤", "<p>进入<b>玩家中心</b>，一键领取 CDKEY 礼包码，内容发放至背包或邮箱。</p>")}
        {step(3, "检查礼包完整性", "<p>进入游戏后检查背包内礼包是否完整，如有遗漏联系代理核查。正常开局领完礼包后，背包内容如下：</p>")}
        <div class="guide-list">
          {li("①", "<b>重楼神装礼包</b>：重楼之锋×1、重楼之鳞×1、重楼之印×1、重楼之纹×1、重楼之角×1")}
          {li("②", "<b>六神兽元神礼包</b>：玄风元神×999、龙魂元神×999、玄武元神×999、鲲鹏元神×999、妖虎元神×999、麒麟元神×999")}
          {li("③", "<b>千万绑元资源礼包</b>：50万经验丹×170、18880绑定元宝×1200、1万银两×100、100万铜钱×10、1000储备×1100")}
          {li("④", "<b>乔峰拜帖礼包</b>：乔峰拜帖×1、100帮贡×999、保星符福袋×50、宝石提升符×88、5W经验丹×999")}
          {li("⑤", "<b>神兵百炼材料礼包</b>：蓝田玉令×15、新莽神符×10、地煞强化精华×100、自选天赐万灵宝箱×50、灵魂碎片·青×50")}
          {li("⑥", "<b>七级宝石套礼包</b>：7级血精石×11、7级祖母绿×4、7级紫玉×4、7级抗性自选×14、7级减抗自选×14、7级属性攻击自选×13")}
          {li("⑦", "<b>首充礼包</b>：血精石（7级）×1、松鼠珍兽蛋×2、豪侠·护腕×1、豪侠·战靴×1、18880绑定元宝×5、书生犇犇（永久）×1")}
        </div>
        {step(4, "版本简介", "<p><b>最强天龙17职业国语版</b>，开局即送全套7级宝石与海量神兽元神，起点领先，战力飙升快人一步。</p>")}
        {figs(("img1", "游戏场景界面"), ("img2", "首充赠礼界面"), ("img3", "新版本开服福利海报"))}
        {fig_full("img16", "首日登录·画戟开锋奖励")}
      </div>
      <div class="premium-card">
        {sec("累充奖励领取")}
        {step(1, "领取路径", "<p>路径：<b>商城 — 充值 — 总累充和每日累充</b>，按档位领取对应奖励，不遗漏。</p>")}
        {step(2, "总累充", "<p>按<b>累计充值总额</b>对应的档位，领取总累充奖励。</p>")}
        {step(3, "每日累充", "<p>按<b>每日充值金额</b>对应的档位，领取每日累充奖励，当日有效。</p>")}
        {tip("提示", "充值档位（初入江湖6元、三月卡、终身卡、6/38/68元、7日连充等）的详细权益见「新手攻略」相关打造步骤，此处按档位及时领取累充奖励即可。")}
        {figs(("img30", "总累充/每日累充领取"))}
      </div>
    </div>
  </details>
'''

# ========== 分区二：新手攻略（二~五章） ==========
# 等级提升
lvl_body = (
    "<p>注册完进入游戏后，把礼包码和第一天签到、7日领取完毕后，做完新手任务到了<b>20级</b>之后吃经验丹。加入帮派进行冲级，福利送的经验丹直接拿出来吃。</p>"
    + tip("提示", "69级之后，<b>69 / 74 / 79 / 84 / 89 / 94 / 99级</b>均需点满修炼才能继续升级；<b>69 / 79 / 89</b>需要找帮派城市NPC<b>吴维</b>突破后才可以升级！")
    + "<p><b>【帮贡获取方式】</b>帮贡在进游戏兑换完礼包后共计可以领取<b>10万</b>。</p>"
    + "<p>快速：充值元宝，去帮会城市找<b>乐善宴请</b>，或用元宝去商城购买；慢速就去吃席！</p>"
    + tip("帮贡与充值建议", "首次体验：<b>初入江湖·6元</b>，送的帮贡基本够用；长期玩家：<b>养成月卡（三月卡，连领30天）</b>，每天可领大量物资；预算1000+：<b>终身卡（一次买断终身领取）</b>，更省钱、长期耐玩。")
)
# 宝石
gem_body = (
    "<p>全身装备一共<b>15件</b>，一件<b>5个孔位</b>，总共<b>75颗</b>宝石。</p>"
    + "<p><b>渠道一·囤符提升：</b>宝石体系1级至9级，开局直接免费赠送一整套<b>7级</b>宝石——别人凑满全身7级要420张符，进服直接满身7级，起点领先。想再冲<b>8级、9级</b>才需宝石提升符，日常混江龙、每日签到、宝珠商城、神秘商城都能白拿。氪金玩家可通过累充、每日礼包、各类礼包拿大量提升符拉快节奏。</p>"
    + "<p><b>渠道二·璞玉玄机（抽奖）：</b>每块原石中隐藏一块随机宝石，使用<b>切石刀</b>将原石切成宝石。</p>"
    + li("原石来源", "日常「<b>反贼入侵</b>」副本掉落，或商城直接购买")
    + li("品级", "保底<b>5级</b>，封顶<b>9级</b>纯净雕琢宝石，切出即成品、不用二次加工")
    + tip("提示", "建议先打满全<b>7级</b>纯净雕琢宝石，再追求<b>8级→9级</b>；在宝石符不足的情况下，这样战力提升更高效。")
)
# 神器
shenqi_body = (
    "<p><b>1、</b>无脑用<b>绑元买五色神石</b>拉满（1-7阶拉满五色神石总需<b>30450神石 + 290神符</b>）。</p>"
    + "<p><b>2、</b>有充值元宝的情况下，可通过<b>宝珠商店、积分商城</b>兑换新莽神符，或<b>神秘商店</b>购买，也可通过购买礼包；升级至<b>92级</b>可开启神器<b>注魂</b>系统，战力大幅提升。</p>"
    + "<p><b>新莽神符获取建议：</b>通过积分商城、宝珠商城兑换，或神秘商店购买。</p>"
    + tip("充值建议", "小氪、中氪推荐首充<b>6元初入江湖、38元点石成金、68元渐入佳境</b>以及<b>7日连充</b>。累计100、300及每日300分别可获取10、40、20新莽神符，<b>日充300即可获得80个</b>。")
    + "<p><b>神秘商店（试炼通关后开启）：</b></p>"
    + li("举世无双", "通关英雄试炼「<b>举世无双</b>」章节，解锁神秘商城")
    + li("超凡入圣", "通关英雄试炼「<b>超凡入圣</b>」章节，解锁「入圣」分页")
    + li("返璞归真", "通关英雄试炼「<b>返璞归真</b>」章节，解锁「造化」分页")
)
# 暗器
anqi_body = (
    "<p>无氪情况下可通过<b>一条缥缈峰</b>获取暗器材料，还可通过签到、乾坤袋、银两商店、积分商店、宝珠商店、神秘商店获取材料；有氪金可自选所需礼包购买及累计、每日领取。</p>"
    + tip("提示", "暗器<b>1-100级</b>所需暗器修炼石总需<b>2850个</b>。<b>没有到达40级不要去洗技能书</b>，洗了也没有用；40级以后再洗出自己需要的技能。第一技能推荐<b>肃杀</b>，因为是所有属性，最高是所有属性的伤害提高<b>25%</b>。")
)
# 武魂
wuhun_body = (
    "<p>武魂材料可通过任务、活动、各种兑换商城获取，根据充值情况使用；【凝魂】的<b>润魂石</b>可通过元宝商城或绑元商城购买，白嫖玩家也建议洗满。武魂分为<b>精铸、升星、凝魂</b>。</p>"
    + "<p><b>精铸：</b></p>"
    + li("1-30级", "需要使用<b>灵魂碎片·青</b>")
    + li("31-60级", "需要使用<b>灵魂碎片·赤</b>")
    + li("61-300周天", "需要使用<b>灵魂碎片·橙</b>（<b>151周天-300周天</b>所需<b>聚魄丹</b>）")
    + tip("提示", "精铸有成功率机制（失败仍扣材料、提升下次成功率）。")
    + "<p><b>升星：</b>进阶分为<b>娥皇泪、湘君灵、常仪袂</b>，每个环节对应<b>9星</b>，9星后需要突破。</p>"
    + "<p><b>凝魂：</b>分为<b>太白、太岁、太阴、太阳</b>，每个里面分别有<b>4条属性</b>，可用<b>易魂石</b>洗成自己所需属性；使用<b>润魂石</b>进行凝魂，<b>4项凝满</b>后需升星进阶方可进行下一轮凝魂。属性一般为：属性—减属性—抗属性—身法（外功的少林、丐帮、慕容最好选<b>体力</b>）。</p>"
    + tip("提示", "武魂提升非常讲究技巧，<b>全程手动，千万不要点自动</b>！点击时切换凝魂一起点，2次没成功就去点凝魂，反复切换，配合润魂石升级。")
)
# 绶印
shouyin_body = (
    "<p>绶印材料需要<b>征战功勋、战勋令牌、唤灵液、翡翠心精</b>进行提升。征战功勋和战勋令牌通过充值及帮会贡献获得，每日捐献元宝/银两/铜币全部拉完。</p>"
    + "<p>升星需要用<b>唤灵液</b>，可在<b>征战商店/刻纹商店</b>每周兑换和购买；刻印需要开，通过元宝和绑元商店购买<b>卦签</b>去抽，把需要的放进刻纹位置，不需要的可熔炼后去刻纹商店购买高品级刻纹。</p>"
    + "<p><b>升星位共计8个：</b>乾、巽、坎、艮、坤、震、离、兑。</p>"
    + tip("刻印顺序", "体力 — 属性攻击 — 血 — 内功（外功）— 闪避 — 灵气 — 身法 — 全属性")
    + tip("宝珠用法", "升级时<b>关掉屏蔽成功效果</b>，不停快速点，最高<b>99级满</b>；千万不要慢慢点，花的会更多。")
)
# 名望头衔
mingwang_body = (
    "<p><b>名望升阶：</b>消耗<b>蓝田令牌→紫髓令牌→雕龙令牌→鲲鹏令牌</b>。</p>"
    + "<p><b>令牌来源：</b>藏宝阁每周限购<b>20个蓝牌、10个紫牌、5个橙牌</b>；参加游戏活动有各种牌子领取，充值累计、每日累计、礼包都有获取。</p>"
    + "<div class=\"guide-list\">"
    + li("绿英杰>蓝泰斗", "升级所需：<b>5-10-20</b>（蓝田玉令）")
    + li("蓝泰斗>紫无双", "升级所需：<b>8-8-8</b>（紫髓玉令）")
    + li("紫无双>橙唯心", "升级所需：<b>6-10-16-16-16-16</b>（雕龙玉令）")
    + li("橙唯心>红涅槃", "升级所需：<b>16-16-16-16-16</b>（雕龙玉令）")
    + li("红涅槃>红鸿蒙", "升级所需：<b>16-24-32-40-48</b>（鲲鹏玉令）")
    + "</div>"
    + tip("合成规则", "<b>7个蓝牌合1个紫牌</b>，<b>3个紫牌合1个橙牌</b>，<b>2个橙牌合1个红牌</b>。")
)
# 经脉
jingmai_body = (
    "<p>用银两打开银两商城，共计开出来<b>12个英雄谱</b>（王语嫣、慕容博、慕容复、萧远山、段誉、段延庆、李秋水、阿紫、虚竹、鸠摩智、天山童姥、丁春秋），看个人运气，需要花费银两大概在<b>1800万银两</b>左右。</p>"
    + "<p>新秀到泰斗的箱子分别为：<b>350、380、400、420、450、480</b>（每种箱子约300-500个可开出橙色英雄）。</p>"
    + "<p><b>经脉的8个分别为：</b>段誉—段延庆—丁春秋—天山童姥—乔峰—无崖子—李秋水—王语嫣或慕容复。英雄谱500左右即30级，1000以上尽量搞到50-150级，<b>180级满</b>，经脉花钱但属性加得最多，潜能果点满。</p>"
    + "<p><b>经脉材料：</b>潜能果、回天珠、钥匙。</p>"
    + li("潜能果", "橙色潜能搞满前期约<b>4组</b>，全部搞完<b>8组</b>")
    + li("回天珠", "内功：属性-体力-灵气-身法；外功：属性-体力-力量-身法")
    + li("神秘钥匙", "4个英雄谱约需<b>1448把</b>，8个英雄谱约需<b>2960把</b>。务必在<b>元宝商城</b>购买，不要在绑元商城购买（绑元不够会自动扣元宝）")
    + tip("提示", "经脉全部培养满级后开启<b>淬灵夺宝</b>。突破丹每周神秘商店可买<b>2个</b>，全部点满需要<b>240颗</b>。经脉技能满级100级，觉醒段誉后可提升至<b>150级</b>，一共需要<b>1200颗元神丹</b>。需获取无崖子英雄谱推荐购买<b>328元独步武林</b>。")
)
# 龙纹
longwen_body = (
    "<p>龙纹成长需要<b>铸纹血玉</b>，血炼需要<b>玉龙髓</b>，龙元需要<b>龙元晶</b>凝元。</p>"
    + "<p>成长需要从<b>1升至99</b>大约需要<b>4000个</b>左右；血炼消耗玉龙髓进行血炼，<b>血炼值满后下一次血炼必定提升品阶</b>，每累计提升<b>10个品阶</b>，自动提升<b>1次</b>龙纹星级。</p>"
    + "<p><b>主龙元：</b>巨力、舍生、电跃、斩决/神钦。</p>"
    + "<p><b>辅助龙元：</b>4个穿刺防御、5个穿刺攻击、2个穿刺会心攻击、体力/穿刺会心防御。</p>"
)
# 护心镜
huxin_body = (
    "<p>护心镜分<b>属性与技能</b>两部分。属性最多<b>7条</b>；技能分<b>斩、御、续、绝</b>四种，1个护心镜每种技能只能存在1个，即最多<b>4个技能</b>，技能均只在<b>天外</b>生效。</p>"
    + "<p>品阶分为<b>仙/圣/灵</b>，<b>仙</b>是最好的，护心镜总计7条属性。</p>"
    + tip("合成策略", "1星就要把想要的属性洗出来并且洗为<b>仙</b>，然后合成，属性一条一条往上加（5合6、7合8因为不加属性条，用相同镜子合以保证想要属性、减少炸镜子几率）。仙镜合仙镜，炸成圣和灵后，圣合圣看有没有几率成仙，灵留着吃经验。")
)
# 神兽
shen_body = (
    "<p>现有<b>6个神兽</b>：龙 / 老虎 / 凤凰 / 麒麟 / 鲲鹏 / 玄武。每只神兽从出世到血脉共需<b>100+50+100+150+150=550个</b>神兽元神（7日领取完毕），元神除血脉外还用于升星/升级，多出来的别浪费。</p>"
    + "<p><b>宝宝经验：</b>银两商店买宝宝洗到完美后直接放生；积分商城（每周限购50个）、银两商店买灵兽精元（不限购）。</p>"
    + "<p><b>宠物技能：</b>交易商会每隔几分钟自动刷新宠物技能书。<b>附体的宠物不需要打技能</b>，三个阵法前期用前两个，85级后麒麟/鲲鹏出来再一次性附体。</p>"
    + "<p><b>血脉龙技能（麒麟、鹏一样）：</b></p>"
    + li("嗜血龙", "痛击—连击—法魂—狡猾—吸气—蛮兽—虚弱—摔绊")
    + li("咆哮龙", "痛击—连击—反噬咒—溅射—护援—吸气—进化决—散气")
    + li("凤凰主技能", "神佑/驱散或血迹（鲲一样）；迟钝—强身—蛮兽—反震—吸气—忠心—虚弱—破绽")
    + tip("提示", "17职业技能书每<b>1分多钟</b>刷新一次。")
    + "<p><b>内丹：</b>单职业内丹——属性—减属性—抗性—需针对的抗性（或减抗，也可双属性攻击）—血—闪避—会心—命中；四属性内丹——冰火玄毒—主减抗—附减抗—主抗—血。</p>"
    + "<p><b>涅槃：</b>生85级或95级的宝宝，投喂给需要的神兽。8-9星投喂：外功出减抗、体力（一般是血和抗性），内功出通灵和攻击属性系列。</p>"
    + tip("灵修值", "<b>85级8星</b>投喂后灵修值<b>120</b>，<b>85级9星</b>投喂后<b>290</b>；<b>95级8星</b>投喂后<b>185</b>，<b>95级9星</b>投喂后<b>505</b>。")
)
# 家园
jiayuan_body = (
    "<p>升级家园的主要来源：<b>池塘—农田—兽栏</b>，都弄<b>300绑元</b>的去生产；银两商店第一页家园材料每周购买。</p>"
    + "<p>池塘产出的<b>珍珠</b>，去风水用<b>龟壳</b>全部摇成一样的再升级。</p>"
)
# 装备
zhuangbei_body = (
    "<p>不管做什么等级的装备，推荐2个<b>玄学点位</b>：</p>"
    + li("点位一", "<b>镜湖131.48</b>，一片荷叶上面，曾出过很多4属性极品装备，评分都在<b>29100</b>左右")
    + li("点位二", "<b>地府孟婆左侧</b>，切记是拐杖的位置，不是拿碗的位置")
    + "<p>做装备技巧：背包里最少留出<b>30个格子</b>。保星符、打造符签到、7日、乾坤袋送了够过渡，需要更多可通过一条或充值获取，打造符交易行会隔一段时间刷新补货可买。</p>"
    + "<p><b>重楼肩：</b></p>"
    + li("126关", "通关英雄试炼<b>126关</b>，可获得超极品装备重楼肩")
    + li("143关", "进阶至<b>重楼肩·鬼</b>")
    + li("160关", "进阶至<b>重楼肩·神</b>")
    + li("176关", "进阶至<b>重楼肩·天</b>")
    + li("193关", "进阶至<b>真·重楼肩</b>")
    + "<p><b>高级重楼肩：</b>420关进阶<b>无双·重楼肩</b>；440关进阶<b>绝世·重楼肩</b>；470关进阶<b>至尊·重楼肩</b>；500关进阶<b>破天·重楼肩</b>。</p>"
    + "<p><b>元神丹：</b>英雄试炼<b>203关</b>后，首通部分关卡可获得元神丹奖励，可用于培养经脉技能。</p>"
    + tip("提示", "以上属玄学，做装备终究看运气。")
)

STRATEGY = f'''  <details data-section="strategy"><summary style="padding:10px 14px;color:#e8d5a8;font-weight:bold;font-size:13px;cursor:pointer;list-style:none;">新手攻略</summary>
    <div class="details-content" style="padding:10px 14px;color:#c8b898;font-size:13px;line-height:1.8;">
      <div class="premium-card">
        {sec("二、正式打造流程")}
        {step(1, "等级提升", lvl_body)}
        {figs(("img4", "6元·初入江湖礼包"), ("img5", "养成月卡·连领30天"), ("img6", "终身卡·一次买断"))}
        {step(2, "宝石打造", gem_body)}
        {fig_full("img7", "原石道具详情")}
        {step(3, "神器打造", shenqi_body)}
        {figs(("img8", "积分·宝珠代币入口"), ("img9", "积分商城·神器材料"), ("img10", "藏宝阁材料兑换"), ("img11", "神秘商城·无双分页"), ("img12", "神秘商城·入圣分页"))}
        {figs(("img13", "神秘商城·造化分页"), ("img14", "38元·点石成金礼包"))}
        {step(4, "暗器打造", anqi_body)}
        {fig_full("img15", "68元·渐入佳境礼包")}
        {step(5, "武魂打造", wuhun_body)}
        {step(6, "绶印打造", shouyin_body)}
        {figs(("img17", "商城·宗师段位材料页"), ("img18", "积分商城·暗器材料"))}
        {step(7, "名望头衔", mingwang_body)}
        {step(8, "经脉打造", jingmai_body)}
        {figs(("img19", "积分商城·暗器与珍稀材料"), ("img20", "神秘商城·造化分页"), ("img21", "神秘商城·入圣分页"), ("img22", "征战商店选购"))}
        {fig_full("img24", "328元·独步武林礼包")}
        {step(9, "龙纹打造", longwen_body)}
        {step(10, "护心镜打造", huxin_body)}
        {figs(("img23", "刻纹商店选购"), ("img25", "护心镜合成公式"))}
        {step(11, "神兽打造", shen_body)}
        {step(12, "家园打造", jiayuan_body)}
        {step(13, "装备打造", zhuangbei_body)}
        {figs(("img26", "积分商城·珍兽培养"), ("img27", "商城·基础材料页"))}
      </div>
      <div class="premium-card">
        {sec("三、开启神秘商店")}
        <p style="color:#c8b898;font-size:13px;line-height:1.85;margin:4px 0;">少侠可花费<b>绑定元宝</b>于神秘商城中购买心仪商品。通关英雄试炼<b>举世无双、超凡入圣、返璞归真</b>章节后，可购买神秘商店对应分页下的商品。神秘商城于<b>每周一0点</b>重置商品可购买次数。</p>
        {tip("目标", "以上打造完毕后，战力接近破百万。目标明确：<b>战力破百万 → 打试炼 → 开出神秘商店</b>。")}
        {figs(("img28", "抗性·减抗·减抗下限关系表"), ("img29", "神秘商城·珍稀材料总览"))}
      </div>
      <div class="premium-card">
        {sec("四、细节优化 &amp; 副本清理")}
        <p style="color:#c8b898;font-size:13px;line-height:1.85;margin:4px 0;">以上理顺完毕，即将全部打造过一遍，后续将背包内材料对应使用。</p>
        {li("副本一条", "开始做，会掉落大量材料、储备元宝、绑定元宝、神兽元神。没有打造方向时去<b>地宫</b>组队刷经验（地宫有神兽元神和绑元奖励）。")}
        {li("每日", "珍珑棋局、护宝神兽（跨服护宝神兽两者只有一次享受奖励）、镜湖记得参加，有稀有材料、宝石提升符、储备元宝、神兽元神、重楼玉等奖励。")}
        {li("每周", "天命副本、四大团本之一以及宋辽大战、大战扶风郡、要诀争夺战、横扫牡丹碗、秦皇陵、巅峰秦皇陵、演武堂、巅峰演武堂、门派竞技、领地争夺战、凤凰古城争夺战，有稀有材料、对应货币商城货币、珍兽要诀、名筏等奖励。")}
        {li("地宫五层", "元宝、神兽元神无限刷，越刷越富。")}
      </div>
      <div class="premium-card">
        {sec("五、特色Boss攻打")}
        <div class="guide-list">
          {li("镜湖混江龙", "储备元宝、绑定元宝、神兽珠子、重楼玉、宝石提升符")}
          {li("圣兽山BOSS", "储备元宝、绑定元宝、神兽珠子、重楼盔、雕纹刻刀、天命神符")}
          {li("地宫霸主", "顶级属性幻化，击杀即有机会掉落，全服见证强者荣耀")}
        </div>
      </div>
    </div>
  </details>
'''

# ========== 分区三：幻化战力榜（六、幻化战力榜） ==========
HUANHUA = f'''  <details data-section="huanhua"><summary style="padding:10px 14px;color:#e8d5a8;font-weight:bold;font-size:13px;cursor:pointer;list-style:none;">幻化战力榜</summary>
    <div class="details-content" style="padding:10px 14px;color:#c8b898;font-size:13px;line-height:1.8;">
      <div class="premium-card">
        {sec("六、幻化战力榜")}
        <p style="color:#c8b898;font-size:13px;line-height:1.85;margin:4px 0;">幻化系统为角色提供<b>永久战力加成</b>，通过特色Boss掉落与活动获取幻化，收集越多战力越高。参考战力榜搭配，向全服强者迈进。后续将更新更详细的介绍。</p>
        {fig_full("img31", "幻化战力榜")}
      </div>
    </div>
  </details>
'''

# ========== 组装 manual 块 ==========
MANUAL_BLOCK = f'''<div class="page" id="manual">
  <div style="display:flex;align-items:center;justify-content:center;padding:14px 12px 8px;border-bottom:1px solid rgba(212,184,122,.1);">
    <div id="section-title" style="color:#d4b87a;font-size:15px;font-weight:bold;letter-spacing:2px;">新手攻略</div>
  </div>
  <nav class="guide-nav">
    <button type="button" data-section="welfare">福利礼包</button>
    <button type="button" data-section="strategy">新手攻略</button>
    <button type="button" data-section="huanhua">幻化战力</button>
  </nav>
  <script src="assets/mohuan-01.js?v={NEW_VER}"></script>
  <style>
{STYLE}  </style>
{WELFARE}
{STRATEGY}
{HUANHUA}
</div>

<!-- ===== 底部导航(复用畅玩版结构,国语版配色) ===== -->
<div class="cta-bar">
  <div class="cta-grid">
    <a class="cta-btn cta-gold" href="http://tlsy17.ivemaf.com/?p=10863" target="_blank" rel="noopener noreferrer">立即注册</a>
    <a class="cta-btn cta-green" href="https://op.weimadan.top/DBYM" target="_blank" rel="noopener noreferrer">游戏下载</a>
    <a class="cta-btn cta-ghost" href="http://tlsy17.ivemaf.com/player/login" target="_blank" rel="noopener noreferrer">充值后台</a>
  </div>
</div>
<script src="assets/mohuan-02.js?v={NEW_VER}"></script>
<script src="assets/kefu.js?v={NEW_VER}"></script>
<script src="assets/mohuan-03.js?v={NEW_VER}"></script>
'''

# 长图灯箱脚本（独立普通字符串，避免 f-string 单引号冲突）
LIGHTBOX_SCRIPT = """
<!-- 长图灯箱：点击 .fig-long 内图片放大查看，点遮罩/关闭按钮退出（脚本由 mohuan-03.js 外部委托绑定，过严格 CSP） -->
<div class="fig-lightbox" id="figLightbox" aria-hidden="true">
  <button type="button" class="lb-close" id="figLightboxClose" aria-label="关闭">×</button>
  <img alt="放大查看">
</div>
"""

MANUAL_BLOCK = MANUAL_BLOCK + LIGHTBOX_SCRIPT

# ========== 解码当前载荷 ==========
b64 = ""
for fn in ["index_d1.js", "index_d2.js", "index_d3.js"]:
    t = open(os.path.join(ROOT, fn), encoding="utf-8").read()
    m = re.search(r'="([A-Za-z0-9+/=]*)"', t)
    b64 += m.group(1) if m else ""
html = zlib.decompress(base64.b64decode(b64), -15).decode("utf-8")

# ========== 替换 manual 块 ==========
start = html.find('<div class="page" id="manual">')
assert start != -1, "未找到 manual 块起始"
end = html.find('</body>', start)
assert end != -1, "未找到 </body>"
old_block = html[start:end]

html = html[:start] + MANUAL_BLOCK + html[end:]

# ========== 外壳骨架规整：平衡 #home 内部 div 配对，并将游离首页模块归回 #home 容器 ==========
HOME_OPEN = '<div class="page on" id="home">'
MANUAL_OPEN = '<div class="page" id="manual">'
_hi = html.find(HOME_OPEN); _mi = html.find(MANUAL_OPEN)
if _hi != -1 and _mi != -1 and _hi < _mi:
    _head = html[:_hi]
    _home_body = html[_hi+len(HOME_OPEN):_mi]
    _rest = html[_mi:]
    # 栈平衡：剔除 body 内出栈为空时遇到的孤立 </div>（历史多余闭合）
    _toks = list(re.finditer(r'<div\b[^>]*>|</div>', _home_body))
    _st = []
    _orphan = []
    for _m in _toks:
        if _m.group().startswith('</'):
            if _st:
                _st.pop()
            else:
                _orphan.append(_m.start())
        else:
            _st.append(_m.start())
    for _p in reversed(_orphan):
        _e = _home_body.find('</div>', _p) + len('</div>')
        _home_body = _home_body[:_p] + _home_body[_e:]
    html = _head + HOME_OPEN + _home_body + '</div>\n' + _rest
    print(f"[规整] 剔除孤立闭合标签 {len(_orphan)} 个，首页游离模块已归回 #home 容器")
else:
    print("[规整] home/manual 锚点缺失，跳过骨架规整")

# ========== 外壳清洗：删除首页「奖励领取」独立入口卡（已并入福利礼包，幂等） ==========
recharge_card = re.compile(r'\n    <div data-go="manual" data-section="recharge".*?\n    </div>', re.S)
_rc = recharge_card.findall(html)
assert len(_rc) <= 1, f"首页奖励领取卡命中数异常: {len(_rc)}"
if _rc:
    html = recharge_card.sub('', html, count=1)

# ========== 外壳清洗：删除首页「开局即享·免费福利」四张鸡肋展示卡（卖点已并入开服豪礼四宫格，幂等） ==========
adv_block = re.compile(r'<!-- 4大核心福利展示 -->[\s\S]*?(?=<!-- 开服豪礼卖点 -->)')
_adv = adv_block.findall(html)
assert len(_adv) <= 1, f"首页四卡块命中数异常: {len(_adv)}"
if _adv:
    html = adv_block.sub('', html, count=1)
    print("[清洗] 已移除首页「开局即享·免费福利」四卡及标题条")
else:
    print("[清洗] 首页四卡块已不存在（幂等跳过）")

# ========== 外壳注入：首页开服豪礼卖点文本卡（纯文本，不动轮播图） ==========
PERKS_ANCHOR = '  <!-- 玩家服务说明 -->'
assert html.count(PERKS_ANCHOR) == 1, "玩家服务说明锚点异常"
PERKS_HTML = '''  <!-- 开服豪礼卖点 -->
  <div style="width:94%;margin:0 auto 6px;text-align:center;">
    <div style="display:inline-block;font-size:12px;color:#b8a888;letter-spacing:3px;padding:4px 16px;border-top:1px solid rgba(212,184,122,.15);border-bottom:1px solid rgba(212,184,122,.15);">开服豪礼 · 上线即领</div>
  </div>
  <div style="width:94%;margin:6px auto 10px;display:grid;grid-template-columns:1fr 1fr;gap:8px;">
    <div style="background:linear-gradient(145deg,rgba(20,38,30,.95),rgba(10,20,15,.98));border:1px solid rgba(212,184,122,.18);border-radius:10px;padding:10px 12px;">
      <div style="font-size:13px;color:#d4b87a;font-weight:bold;margin-bottom:4px;">💰 充值比例 1:6480</div>
      <div style="font-size:11px;color:#b8a888;line-height:1.6;">首充双倍，起步领先</div>
    </div>
    <div style="background:linear-gradient(145deg,rgba(20,38,30,.95),rgba(10,20,15,.98));border:1px solid rgba(212,184,122,.18);border-radius:10px;padding:10px 12px;">
      <div style="font-size:13px;color:#d4b87a;font-weight:bold;margin-bottom:4px;">🎁 开服送礼</div>
      <div style="font-size:11px;color:#b8a888;line-height:1.6;">3000w 绑定元宝 · 110w 储备元宝 · 7级宝石套 · 绝世重楼套 · 满血脉六大神兽</div>
    </div>
    <div style="background:linear-gradient(145deg,rgba(20,38,30,.95),rgba(10,20,15,.98));border:1px solid rgba(212,184,122,.18);border-radius:10px;padding:10px 12px;">
      <div style="font-size:13px;color:#d4b87a;font-weight:bold;margin-bottom:4px;">✨ 同步官服</div>
      <div style="font-size:11px;color:#b8a888;line-height:1.6;">顶级幻化 · 绝美时装 · 炫酷坐骑</div>
    </div>
    <div style="background:linear-gradient(145deg,rgba(20,38,30,.95),rgba(10,20,15,.98));border:1px solid rgba(212,184,122,.18);border-radius:10px;padding:10px 12px;">
      <div style="font-size:13px;color:#d4b87a;font-weight:bold;margin-bottom:4px;">🎫 升级豪礼</div>
      <div style="font-size:11px;color:#b8a888;line-height:1.6;">丰富道具 · 大量充值卡</div>
    </div>
  </div>
'''
# ========== 幂等去重：清除外壳历史残留的重复「开服豪礼」整块，仅保留下方注入的一份 ==========
_perks_dup = re.compile(r'<!-- 开服豪礼卖点 -->[\s\S]*?grid-template-columns:1fr 1fr;gap:8px;[\s\S]*?</div>\s*</div>')
_dup_n = len(_perks_dup.findall(html))
html = _perks_dup.sub('', html)
print(f"[去重] 清除历史残留豪礼块 {_dup_n} 份，注入后仅保留 1 份")

html = html.replace(PERKS_ANCHOR, PERKS_HTML + PERKS_ANCHOR, 1)

# ========== 外壳清洗：删除核心数据区与开服豪礼四宫格之间的历史残留福利裸卡组（幂等） ==========
CORE_A = '<!-- 核心数据冲击区 -->'
PERKS_A = '<!-- 开服豪礼卖点 -->'
_ci = html.find(CORE_A)
_pi = html.find(PERKS_A)
if _ci != -1 and _pi != -1 and _ci < _pi:
    _head, _middle, _tail = html[:_ci], html[_ci:_pi], html[_pi:]
    _card = re.compile(
        r'<div style="background:linear-gradient\(145deg,rgba\(20,38,30,.95\),rgba\(10,20,15,.98\)\);border:1px solid rgba\(212,184,122,.18\);border-radius:10px;padding:10px 12px;">\s*'
        r'<div[^>]*>[^<]*</div>\s*<div[^>]*>[^<]*</div>\s*</div>'
    )
    _res_n = len(_card.findall(_middle))
    _middle = _card.sub('', _middle)
    html = _head + _middle + _tail
    print(f"[清洗] 核心数据区后历史残留福利裸卡 {_res_n} 张已删除")
else:
    print("[清洗] 核心数据区/豪礼锚点缺失，跳过残留裸卡清洗")

# ========== 最终兜底：清洗/注入完成后，对 #home 段做栈平衡，剔除残留孤立闭合 ==========
_h2 = html.find(HOME_OPEN); _m2 = html.find(MANUAL_OPEN)
if _h2 != -1 and _m2 != -1 and _h2 < _m2:
    _seg = html[_h2:_m2]
    _inner = _seg[len(HOME_OPEN):]
    # 闭合去留由栈判定：栈非空则保留并弹栈，栈空则作为孤立闭合计数跳过
    _toks = list(re.finditer(r'<div\b[^>]*>|</div>', _inner))
    _st = []; _orph = []
    for _m in _toks:
        if _m.group().startswith('</'):
            if _st:
                _st.pop()
            else:
                _orph.append(_m.start())
        else:
            _st.append(_m.start())
    for _p in reversed(_orph):
        _e = _inner.find('</div>', _p) + len('</div>')
        _inner = _inner[:_p] + _inner[_e:]
    _missing = len(_st)
    if _missing:
        _inner = _inner.rstrip() + '\n' + ('  </div>\n' * _missing)
    html = html[:_h2] + HOME_OPEN + _inner + '</div>\n' + html[_m2:]
    print(f"[兜底] home 段最终平衡：剔除孤立闭合 {len(_orph)} 个，补齐缺失闭合 {_missing} 个")
else:
    print("[兜底] home/manual 锚点缺失，跳过最终平衡")

# ========== 整份 HTML 版本号统一（外壳头部预加载/横幅资源 + 内联脚本） ==========
html = VER_PAT.sub(NEW_VER, html)

# ========== 校验图片 ==========
imgs_all = re.findall(r'assets/guide/(img\d+)\.jpg', MANUAL_BLOCK)
nums = sorted(int(x[3:]) for x in imgs_all)
assert len(imgs_all) == 31, f"图片数不为31: {len(imgs_all)}"
assert nums == list(range(1, 32)), f"编号不连续: {nums}"
print(f"[校验] 图片31张，编号img1→img31连续")

# ========== 护栏：与 guide-image-map.csv 对账 ==========
import csv as _csv
map_path = os.path.join(ROOT, "assets", "guide", "guide-image-map.csv")
if os.path.exists(map_path):
    with open(map_path, encoding="utf-8") as f:
        rows = list(_csv.DictReader(f))
    map_nums = sorted(int(r["img编号"][3:]) for r in rows)
    assert map_nums == list(range(1, 32)), "对账表编号不连续，缺图或重复"
    # 每张图在手册块内必须带非空图注
    for r in rows:
        tag = f'assets/guide/{r["img编号"]}.jpg'
        assert tag in MANUAL_BLOCK, f"对账表 {r['img编号']} 未出现在手册块"
        assert r["建议图注"].strip(), f"{r['img编号']} 图注为空"
    print(f"[护栏] 对账表 {len(rows)} 张图全部命中，图注非空")

# ========== 重建载荷分片 ==========
co = zlib.compressobj(9, zlib.DEFLATED, -15)
compressed = co.compress(html.encode("utf-8")) + co.flush()
b64_new = base64.b64encode(compressed).decode("ascii")
total = len(b64_new)
part = (total + 2) // 3
chunks = [b64_new[i:i+part] for i in range(0, total, part)]
while len(chunks) < 3:
    chunks.append("")
chunks = chunks[:3]

for lab, fn, ch in zip(["B64A", "B64B", "B64C"], ["index_d1.js", "index_d2.js", "index_d3.js"], chunks):
    open(os.path.join(ROOT, fn), "w", encoding="utf-8").write(f'var {lab}="{ch}";\n')
print(f"[载荷] 分片已重建：3片，b64总长{total}")

# ========== 版本号同步（外壳 + 内联脚本缓存号） ==========
for fn in ["version.json", "assets/mohuan-shell.js", "tl-mohuan.html", "tianlong.html",
           "assets/mohuan-01.js", "assets/mohuan-02.js", "assets/mohuan-03.js", "assets/kefu.js"]:
    p = os.path.join(ROOT, fn)
    if not os.path.exists(p):
        continue
    t = open(p, encoding="utf-8").read()
    c_old = len(VER_PAT.findall(t))
    t = VER_PAT.sub(NEW_VER, t)
    open(p, "w", encoding="utf-8").write(t)
    print(f"[版本] {fn}：{c_old}处 → {NEW_VER}")

print("\n===== 重建完成 =====")
