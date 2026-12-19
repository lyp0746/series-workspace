# 校阅账（lint v2）

规则：`_series/spec/skeleton.md` v2　｜　对象：30 件（10 书 / 15 篇）
**error 1　warn 10**

| 件 | 等级 | 字数(正文/附录) | 附录 | 主要问题 |
|---|---|---:|---:|---|
| attention-sovereignty | ok | 139,429 / 6,791 | 5 |  |
| capacity-cascade | ok | 107,226 / 13,532 | 5 |  |
| constraint-collapse | ok | 242,947 / 5,874 | 6 |  |
| distinction-evolution | ok | 85,733 / 7,575 | 4 |  |
| emergence-critical | ok | 90,129 / 9,120 | 6 |  |
| entropy-spiral | ok | 142,675 / 22,074 | 6 |  |
| graph-fracture | ok / warn 4 | 262,231 / 14,548 | 6 | 同名小节「自己掀：五处」出现 5 次; 同名小节「自己掀：八处」出现 8 次; 同名小节「自己掀：六处」出现 8 次 |
| hotspot-bills | ok | 51,891 / 5,361 | 4 |  |
| impossibility-triangle | ok | 79,613 / 35,833 | 4 |  |
| interpretation-tradeoff | ok | 102,481 / 19,815 | 4 |  |
| knowledge-tradeoffs | ok | 46,136 / 4,344 | 2 |  |
| mind-forks | ok | 139,776 / 12,038 | 5 |  |
| prior-entrenchment | ok / warn 2 | 206,467 / 9,982 | 6 | 同名小节「三条判断句」出现 24 次; 同名小节「本章否证线 |
| resolution-grain | ok / warn 3 | 406,632 / 22,469 | 6 | 同名小节「反例与边界」出现 9 次; 同名小节「可测边界与本章小结」出现 7 次; 反向力量句仅 0 处 |
| ExternalVerification | error 1 / warn 1 | 38,164 / 5,083 | 6 | 附录小节过长：附录 D　60 例的两张表「D.6　B1′ 三段逐字稿; 反向力量句仅 0 处 |
| BureauRotationCession | ok | 38,496 / 4,773 | 6 |  |
| CapacityProxies | ok | 20,944 / 2,252 | 6 |  |
| ComputingDemystified | ok | 25,774 / 1,595 | 6 |  |
| DomainCrossSection | ok | 22,176 / 3,916 | 5 |  |
| HarnessEcology | ok | 20,004 / 2,333 | 6 |  |
| HunanRelaySystem | ok | 27,393 / 2,913 | 5 |  |
| IsomorphismStrength | ok | 19,214 / 4,851 | 5 |  |
| LedgerReconciliation | ok | 27,212 / 2,449 | 4 |  |
| MemoryAnchor | ok | 19,945 / 4,633 | 5 |  |
| MemoryStressTest | ok | 17,452 / 2,933 | 6 |  |
| MonarchCompetition | ok | 21,648 / 4,964 | 5 |  |
| OptimizationBoundary | ok | 20,422 / 4,399 | 6 |  |
| SeamLedger | ok | 25,087 / 1,467 | 6 |  |
| SleepingResidue | ok | 22,641 / 4,541 | 6 |  |
| WorldPeriodization | ok | 17,206 / 9,672 | 5 |  |

## ExternalVerification
- `05` **E** 附录小节过长：附录 D　60 例的两张表「D.6　B1′ 三段逐字稿（校勘」1650 字
- `17` w 反向力量句仅 0 处（建议 ≥1）

## graph-fracture
- `11` w 同名小节「自己掀：五处」出现 5 次（ch10.html,ch22.html,ch24.html,ch26.html）
- `11` w 同名小节「自己掀：八处」出现 8 次（ch16.html,ch29.html,ch30.html,ch35.html）
- `11` w 同名小节「自己掀：六处」出现 8 次（ch07.html,ch09.html,ch11.html,ch14.html）
- `17` w 反向力量句仅 0 处（建议 ≥1）

## prior-entrenchment
- `11` w 同名小节「三条判断句」出现 24 次（ch01.html,ch02.html,ch04.html,ch05.html）
- `11` w 同名小节「本章否证线（写死）」出现 24 次（ch01.html,ch02.html,ch04.html,ch05.html）

## resolution-grain
- `11` w 同名小节「反例与边界」出现 9 次（ch07.html,ch08.html,ch15.html,ch17.html）
- `11` w 同名小节「可测边界与本章小结」出现 7 次（ch25.html,ch33.html,ch34.html,ch35.html）
- `17` w 反向力量句仅 0 处（建议 ≥1）
