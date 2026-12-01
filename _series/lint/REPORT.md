# 校阅账（lint v2）

规则：`_series/spec/skeleton.md` v2　｜　对象：26 件（9 书 / 15 篇）
**error 0　warn 11**

| 件 | 等级 | 字数(正文/附录) | 附录 | 主要问题 |
|---|---|---:|---:|---|
| capacity-cascade | ok | 107,646 / 13,625 | 6 |  |
| distinction-evolution | ok | 85,079 / 6,871 | 6 |  |
| emergence-critical | ok | 89,980 / 9,126 | 6 |  |
| entropy-spiral | ok | 142,825 / 22,194 | 6 |  |
| graph-fracture | ok / warn 5 | 261,758 / 14,567 | 6 | 同名小节「自己掀：五处」出现 5 次; 同名小节「自己掀：八处」出现 8 次; 同名小节「自己掀：六处」出现 8 次 |
| hotspot-bills | ok | 51,891 / 5,358 | 4 |  |
| impossibility-triangle | ok | 79,825 / 36,349 | 5 |  |
| interpretation-tradeoff | ok | 100,326 / 20,112 | 6 |  |
| knowledge-tradeoffs | ok | 46,136 / 4,411 | 6 |  |
| mind-forks | ok | 138,314 / 9,832 | 4 |  |
| resolution-grain | ok / warn 3 | 406,453 / 21,947 | 6 | 同名小节「反例与边界」出现 9 次; 同名小节「可测边界与本章小结」出现 7 次; 反向力量句仅 0 处 |
| BureauRotationCession | ok | 38,496 / 4,773 | 6 |  |
| CapacityProxies | ok | 20,944 / 2,252 | 6 |  |
| ComputingDemystified | ok | 25,774 / 1,595 | 6 |  |
| DomainCrossSection | ok | 23,114 / 2,978 | 3 |  |
| HarnessEcology | ok | 20,004 / 2,333 | 6 |  |
| HunanRelaySystem | ok | 27,393 / 2,913 | 5 |  |
| IsomorphismStrength | ok | 21,437 / 2,628 | 3 |  |
| LedgerReconciliation | ok | 27,210 / 2,449 | 4 |  |
| MemoryAnchor | ok | 21,245 / 3,333 | 3 |  |
| MemoryStressTest | ok | 17,452 / 2,933 | 6 |  |
| MonarchCompetition | ok | 23,873 / 2,739 | 3 |  |
| OptimizationBoundary | ok | 20,422 / 4,399 | 6 |  |
| SeamLedger | ok | 25,087 / 1,467 | 6 |  |
| SleepingResidue | ok | 24,320 / 2,862 | 4 |  |
| WorldPeriodization | ok | 17,206 / 9,672 | 5 |  |

## _series
- `23` w build_book.py：11 份副本 / 3 个版本（应收敛为 1）
- `23` w build_epub.py：11 份副本 / 3 个版本（应收敛为 1）
- `23` w build_markdown.py：11 份副本 / 3 个版本（应收敛为 1）

## graph-fracture
- `11` w 同名小节「自己掀：五处」出现 5 次（ch10.html,ch22.html,ch24.html,ch26.html）
- `11` w 同名小节「自己掀：八处」出现 8 次（ch16.html,ch29.html,ch30.html,ch35.html）
- `11` w 同名小节「自己掀：六处」出现 8 次（ch07.html,ch09.html,ch11.html,ch14.html）
- `17` w 反向力量句仅 0 处（建议 ≥1）
- `27` w 39/39 章源文件无章标题（靠构建期注入）

## resolution-grain
- `11` w 同名小节「反例与边界」出现 9 次（ch07.html,ch08.html,ch15.html,ch17.html）
- `11` w 同名小节「可测边界与本章小结」出现 7 次（ch25.html,ch33.html,ch34.html,ch35.html）
- `17` w 反向力量句仅 0 处（建议 ≥1）
