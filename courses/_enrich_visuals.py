# -*- coding: utf-8 -*-
"""Enrich all day HTML concept blocks with examples + offline flow visuals."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def flow(caption: str, steps: list[str]) -> str:
    parts = [f'<div class="flow"><div class="flow-caption">{caption}</div><div class="flow-row">']
    for i, s in enumerate(steps):
        if i:
            parts.append('<div class="flow-arrow">→</div>')
        em = ' em' if i == len(steps) - 1 else ''
        parts.append(f'<div class="flow-step{em}"><span class="n">{i+1:02d}</span>{s}</div>')
    parts.append('</div></div>')
    return ''.join(parts)

def layers(caption: str, items: list[tuple[str, str]]) -> str:
    rows = ''.join(
        f'<div class="layer"><div class="layer-name">{a}</div><div>{b}</div></div>'
        for a, b in items
    )
    return f'<div class="flow"><div class="flow-caption">{caption}</div><div class="flow-stack">{rows}</div></div>'

def examples(title: str, items: list[tuple[str, str]]) -> str:
    grid = ''.join(
        f'<div class="ex-item"><strong>{a}</strong>{b}</div>' for a, b in items
    )
    return f'<div class="example-box"><div class="ex-label">實例 · {title}</div><div class="ex-grid">{grid}</div></div>'

def memo(text: str) -> str:
    return f'<div class="memo"><strong>記憶口訣：</strong>{text}</div>'

def roles(items: list[tuple[str, str]]) -> str:
    chips = ''.join(
        f'<div class="role-chip"><div class="who">{a}</div><div class="do">{b}</div></div>'
        for a, b in items
    )
    return f'<div class="role-map">{chips}</div>'

def viz(example_html: str, visual_html: str, memo_text: str) -> str:
    return (
        f'\n      <div class="viz-block" data-enriched="1">\n'
        f'        {example_html}\n'
        f'        {visual_html}\n'
        f'        {memo(memo_text)}\n'
        f'      </div>'
    )

# Keyword → visual factory (title_lower matched)
TEMPLATES: list[tuple[list[str], callable]] = []

def add(keys, factory):
    TEMPLATES.append((keys, factory))

add(["cia", "机密", "機密", "三性"], lambda t: viz(
    examples("电信场景对照", [
        ("机密性 C", "客户通话记录／身分证号被未授权下载"),
        ("完整性 I", "基站设定档被改、安全日志被清空"),
        ("可用性 A", "核心网元或客服系统遭勒索无法上线"),
    ]),
    '<div class="triad">'
    '<div class="triad-card c"><div class="letter">C</div><div class="name">Confidentiality</div><div class="desc">谁能看</div></div>'
    '<div class="triad-card i"><div class="letter">I</div><div class="name">Integrity</div><div class="desc">有没有被改</div></div>'
    '<div class="triad-card a"><div class="letter">A</div><div class="name">Availability</div><div class="desc">能不能用</div></div>'
    '</div>',
    "写报告先问：伤的是 C、I 还是 A？",
))

add(["纵深", "縱深", "defense in depth", "分层", "分層"], lambda t: viz(
    examples("对外 VPN", [
        ("边界", "防火墙 + MFA + 地理限制"),
        ("侦测", "异常登入告警 + EDR"),
        ("应変", "断开会话、重设凭证"),
    ]),
    layers("纵深分层示意", [
        ("监控", "SIEM／Hunt／CTI 回馈"),
        ("端点", "EDR／强化基线"),
        ("身分", "MFA／最小权限"),
        ("网络", "分段／防火墙"),
        ("边界", "WAF／邮件闸道／VPN"),
    ]),
    "一层挂了，下一层还要能看见或挡住。",
))

add(["预防", "預防", "detect", "respond", "recover", "应変", "應變", "复原", "復原", "protect", "生命周期", "生命週期"], lambda t: viz(
    examples("钓鱼→勒索链路", [
        ("预防", "邮件闸道挡附件、补丁"),
        ("侦测", "EDR 见加密行为告警"),
        ("应変", "隔离主机、断 C2"),
        ("复原", "干净映像＋验证"),
    ]),
    flow("防禦闭环", ["预防 Protect", "侦测 Detect", "应変 Respond", "复原 Recover", "改进 Lessons"]),
    "SOC 偏侦测；IR 偏应変复原；Hunt 补侦测盲区；CTI 给优先序。",
))

add(["soc", "分流", "告警", "tier", "playbook", "siem"], lambda t: viz(
    examples("告警处理", [
        ("L1", "Enrich＋Playbook 初判"),
        ("L2", "关联调查、短应変"),
        ("升级", "活跃横向→IR；假设主题→Hunt"),
    ]),
    flow("SOC 当日路径", ["告警进队", "分流", "Enrichment", "调查／结案", "升级或回馈"]),
    "先分流再深挖；没证据链不要乱结案。",
))

add(["pir", "需求", "情报周期", "情報生命", "intelligence cycle", "rfi"], lambda t: viz(
    examples("好 PIR", [
        ("弱", "关注勒索软件"),
        ("强", "90天内哪些团伙打电信？初始存取与双勒索手法？我们哪些对外服务最危险？"),
    ]),
    flow("情报生命周期", ["需求", "蒐集", "处理", "分析", "传播", "回馈"]),
    "没有回馈的情报＝单向广播。",
))

add(["kill chain", "杀伤链", "殺傷鏈"], lambda t: viz(
    examples("断链点", [
        ("传递", "邮件闸道拦截"),
        ("C2", "DNS／防火墙挡域名"),
        ("行动", "备份与权限限制减损"),
    ]),
    flow("Kill Chain", ["侦察", "武器化", "传递", "利用", "安装", "C2", "目标行动"]),
    "越早断链，损失越小。",
))

add(["diamond", "钻石", "鑽石"], lambda t: viz(
    examples("追踪入口", [
        ("基础设施", "同一 C2 域名连到多家受害"),
        ("能力", "同家族恶意程序变体"),
    ]),
    flow("Diamond 四顶点", ["对手 Adversary", "能力 Capability", "基础设施 Infra", "受害者 Victim"]),
    "追踪队常从 Infra／Capability 展开。",
))

add(["att&ck", "att&amp;ck", "technique", "ttp"], lambda t: viz(
    examples("对映练习", [
        ("叙事", "用户点钓鱼宏→powershell"),
        ("对映", "T1566 + T1059.001"),
    ]),
    layers("ATT&CK 用法", [
        ("Tactic", "对手目标（如 Execution）"),
        ("Technique", "怎么做（如 PowerShell）"),
        ("Detection", "要什么资料才能看见"),
    ]),
    "IOC 会过期；TTP 较持久。",
))

add(["hunt", "狩猎", "狩獵", "假设", "假設"], lambda t: viz(
    examples("假设句型", [
        ("若", "对手用罕见排程常驻"),
        ("则应见", "14天内新排程指向临时目录脚本"),
    ]),
    flow("狩猎循环", ["假设", "选资料", "查询", "分析", "结论", "移交／检测化"]),
    "否定结果也要记录——减少重复劳动。",
))

add(["ioc", "enrich", "tip", "stix", "taxii"], lambda t: viz(
    examples("IOC 最低栏位", [
        ("必填", "值／类型／来源／置信度／TTL／建议动作"),
        ("禁忌", "无脉絡永久黑名单"),
    ]),
    flow("情报进管线", ["验证", "标准化", "分发", "命中回馈", "过期淘汰"]),
    "能进 SIEM／EDR 的情报才算营運化。",
))

add(["围堵", "圍堵", "contain", "eradicate", "根除"], lambda t: viz(
    examples("围堵选择", [
        ("网络", "隔离 VLAN／挡 C2"),
        ("身分", "停用帐号／撤 token"),
        ("主机", "EDR 隔离"),
    ]),
    flow("IR 核心段", ["确认事件", "范围界定", "围堵", "根除", "复原"]),
    "先止血再清场；打草惊蛇要有意識。",
))

add(["取证", "鑑識", "forensic", "pcap", "prefetch", "timeline", "时间线", "時間線"], lambda t: viz(
    examples("证据顺序", [
        ("先挥发性", "记忆体／连线／登入 session"),
        ("后持久", "磁盘映像／日志归档"),
    ]),
    flow("调查时间线", ["采集", "解析产物", "交叉验证", "重建叙事", "产出 IOC／报告"]),
    "时间戳要标来源与时区。",
))

add(["malware", "恶意", "惡意", "逆向", "yara", "sandbox"], lambda t: viz(
    examples("分析目标", [
        ("营运够用", "行为摘要＋C2＋落点＋ATT&CK"),
        ("深度", "完整逆向留给专家样本"),
    ]),
    flow("恶意程序分析", ["安全实验室", "静态", "动态", "提炼 IOC／TTP", "报告"]),
    "追踪队要的是可行动摘要，不是炫技。",
))

add(["ot", "ics", "purdue", "工控", "plc", "scada"], lambda t: viz(
    examples("IT vs OT", [
        ("IT", "偏机密／完整"),
        ("OT", "偏可用与人身／製程安全"),
    ]),
    layers("Purdue 简化", [
        ("L4/L5", "企业 IT"),
        ("DMZ", "中转／跳板"),
        ("L3", "营运管理"),
        ("L2/L1/L0", "控制与实体过程"),
    ]),
    "OT 监控偏好被动；乱主动扫描可能出事。",
))

add(["purple", "紫队", "紫隊", "emulation", "对手模拟", "對手模擬", "atomic"], lambda t: viz(
    examples("紫队闭环", [
        ("打", "按 Technique 执行"),
        ("看", "SIEM／EDR 有无告警"),
        ("改", "补规则／开资料"),
        ("再测", "回归确认"),
    ]),
    flow("紫队迭代", ["选题", "执行", "观察遥测", "改进", "回归"]),
    "目的是提升可观测性，不是赢红队。",
))

add(["detection", "检测", "檢測", "sigma", "false positive", "误报", "誤報", "fp", "fn", "覆盖", "覆蓋"], lambda t: viz(
    examples("混淆矩阵", [
        ("FP", "正常变更被当攻击→疲劳"),
        ("FN", "真入侵没告警→最大风险"),
    ]),
    flow("检测生命週期", ["设计", "实作", "测试", "上线", "调校", "退役"]),
    "例外要有拥有者、理由、到期日。",
))

add(["red team", "红队", "紅隊", "渗透", "滲透", "lolbin", "roe"], lambda t: viz(
    examples("蓝队视角", [
        ("每一步攻击", "问：会留下什么日志？"),
        ("RoE", "范围、禁止项、紧急停止"),
    ]),
    flow("常见攻击路径", ["侦察", "初始存取", "执行／常驻", "横向", "目标行动"]),
    "学攻击是为了映射遥测，不是为了实场乱打。",
))

add(["资产", "資產", "攻击面", "攻擊面", "ad ", "身分", "身份", "供应链", "供應鏈"], lambda t: viz(
    examples("没盘点的后果", [
        ("无主人", "告警不知重不重要"),
        ("无 EDR", "狩猎盲区"),
        ("影子 IT", "无日志无法应変"),
    ]),
    flow("资产最小闭环", ["发现", "分类", "负责人", "监控覆盖", "定期复核"]),
    "防不了没盘点到的东西。",
))

add(["网络", "網路", "dns", "proxy", "firewall", "netflow", "分段", "ids", "ips"], lambda t: viz(
    examples("遥测选型", [
        ("NetFlow", "谁跟谁、流量多大——轻量长期"),
        ("PCAP", "要 payload／重建会话时才抓"),
    ]),
    flow("网络调查常用路径", ["防火墙日志", "DNS／Proxy", "Flow 异常", "缩小范围 PCAP"]),
    "先问要不要 payload，再决定 Flow 或 PCAP。",
))

add(["端点", "端點", "edr", "epp", "常驻", "常駐", "persistence", "进程", "程序"], lambda t: viz(
    examples("程序树红旗", [
        ("Office→脚本", "宏／钓鱼后续"),
        ("罕见父进程", "LOLBins 滥用"),
    ]),
    layers("常驻观察点", [
        ("排程／服务", "新建与 binPath"),
        ("Run Key", "登录启动"),
        ("EDR 遥测", "进程树＋命令列"),
    ]),
    "先找不该存在的常驻，再找恶意档。",
))

add(["云", "雲", "mfa", "登录", "登入", "sign-in", "oauth"], lambda t: viz(
    examples("地云串联", [
        ("钓鱼", "云端异常登录"),
        ("随后", "VPN 回地端横向"),
    ]),
    flow("身分调查栏位", ["帐号", "来源", "时间", "成功？", "MFA／装置"]),
    "现代入侵常身分先行。",
))

add(["工单", "工單", "交接", "通报", "溝通", "沟通", "raci"], lambda t: viz(
    examples("好工单", [
        ("要有", "现象／判断／置信度／证据连结／下一步"),
        ("对象", "IR 要细节；业务要可执行动作"),
    ]),
    flow("交接最小包", ["时间线", "影响实体", "已做动作", "未决问题", "请求支援"]),
    "接班的人只靠工单也要能续查。",
))

add(["osint", "归因", "歸因", "基础设施", "基礎設施", "置信"], lambda t: viz(
    examples("验证", [
        ("假多源", "十个帐号转同一篇＝仍是单源"),
        ("好陈述", "置信度中：单一商业来源＋未见内部命中"),
    ]),
    flow("OSINT 纪律", ["蒐集计划", "交叉验证", "标置信度", "存档出处", "才传播"]),
    "未验证不急报；急报必标置信度。",
))

DEFAULT = lambda t: viz(
    examples("对照思考", [
        ("场景", f"把「{t[:24]}」套到一次真实告警或报告段落"),
        ("产出", "用三句话写出：看见什么／为何重要／下一步谁做"),
    ]),
    flow("理解加速路径", ["概念", "举一例", "画流程", "对职缺应用", "教别人一句"]),
    "能举一例＋画出流程＝真正记住。",
)


def pick_viz(title: str) -> str:
    tl = title.lower()
    for keys, factory in TEMPLATES:
        if any(k.lower() in tl for k in keys):
            return factory(title)
    return DEFAULT(title)


def enrich_file(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    count = 0
    out = []
    i = 0
    marker = '<div class="concept">'
    while True:
        j = text.find(marker, i)
        if j < 0:
            out.append(text[i:])
            break
        out.append(text[i:j])
        # parse balanced div starting at j
        k = j + len(marker)
        depth = 1
        while k < len(text) and depth:
            next_open = text.find("<div", k)
            next_close = text.find("</div>", k)
            if next_close < 0:
                break
            if next_open >= 0 and next_open < next_close:
                depth += 1
                k = next_open + 4
            else:
                depth -= 1
                if depth == 0:
                    # concept is text[j:next_close+6]
                    block = text[j : next_close + 6]
                    if 'data-enriched="1"' in block or "viz-block" in block:
                        out.append(block)
                    else:
                        hm = re.search(r"<h3>(.*?)</h3>", block, re.S)
                        title = re.sub(r"<[^>]+>", "", hm.group(1)) if hm else ""
                        # insert viz before final </div>
                        enriched = block[: -len("</div>")] + pick_viz(title) + "\n    </div>"
                        out.append(enriched)
                        count += 1
                    i = next_close + 6
                    break
                k = next_close + 6
        else:
            out.append(text[j:])
            break
    if count:
        path.write_text("".join(out), encoding="utf-8")
    return count


def main():
    total_files = 0
    total_concepts = 0
    for path in sorted(ROOT.rglob("day-*.html")):
        n = enrich_file(path)
        if n:
            total_files += 1
            total_concepts += n
            print(f"+{n:2d} {path.relative_to(ROOT)}")
    print(f"DONE files_touched={total_files} concepts_added={total_concepts}")


if __name__ == "__main__":
    main()
