// 唯一配色与字体来源。镜头里禁止写死颜色。
export const T = {
  paper: "#f7f4ec",
  ink: "#1c1c1c",
  sub: "#6b6255",
  gold: "#8a6d2f",
  line: "#e2dccd",
  grey: "#b9b2a4",     // 灰条＝说不出
  // Okabe–Ito（与 figstyle.py 同一套）；三色语义由片目定义：
  // 旧片：甲 经学律学／乙 军事武人／丙 坞堡胥吏；
  // 本片：甲 精神分析系／乙 行为与认知系／丙 人本与系统系。
  a: "#0072B2",        // 甲
  b: "#D55E00",        // 乙
  c: "#009E73",        // 丙
  // 本机实际装了的思源系（SourceHanSansCN／NotoSansSC-VF／NotoSerifSC-VF），
  // 后面两档是 macOS／旧 Windows 的退路。
  fontSerif: '"Noto Serif SC","Source Han Serif SC","Songti SC","SimSun",serif',
  fontSans: '"Noto Sans SC","Source Han Sans CN","Microsoft YaHei","SimSun",sans-serif',
  // 节奏（ms → 帧由 fps 换算；见 docs/rhythm.md）
  enter: 350,
  exit: 250,           // = enter × 0.71
  stagger: 60,
} as const;

export const FPS = 30;
export const ms = (v: number) => Math.round((v / 1000) * FPS);
