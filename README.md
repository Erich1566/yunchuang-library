# 芸窗文库 Yunchuang Library

**开源公益的字体与古籍数字出版库** —— 汇总用 [汉造字 HanFont Studio](https://github.com/Erich1566/hanfont-studio) 产生的开源字体，与用 [芸窗 guji-ai-typesetter](https://github.com/Erich1566/guji-ai-typesetter) 精排的古籍。

造得出（汉造字）· 排得好（芸窗）· 传得开（芸窗文库）

## 收什么

- **开源字体** `fonts/`：用汉造字创作、通过质量审计闸门（`hanfont inspect --audit --strict`）的字体，以 SIL Open Font License 1.1 发布，可自由使用与商用。
- **古籍精排本** `books/`：以公版底本为据、用芸窗精排的古籍 PDF，附排版源文件，可复排、可校订、可再版。

## 原则

1. **许可干净**：字体标明原创字与底字派生范围；古籍只用公版底本（影印本、旧刻本），不收现代出版社整理本的编辑成果。
2. **质量有门**：字体过审计闸门，古籍过校订清单，宁缺毋滥。
3. **源文件随行**：不只给成品 PDF/字体文件，排版源与造字说明一并公开，方便后来者接续。

## 目录

- `fonts/` —— 字体库，每款字体一个目录
- `books/` —— 古籍库，每部书一个目录
- `catalog.json` —— 机器可读总目录
- `docs/` —— 规范文档：[贡献指南](docs/CONTRIBUTING.md) · [许可说明](docs/LICENSING.md) · [质量标准](docs/QUALITY.md)

## 许可

- 字体：SIL Open Font License 1.1（各字体目录内附许可证）
- 古籍文本：公版原文；标点与排版成果以 CC BY 4.0 发布（各书目录内注明）
- 本仓库文档与目录数据：CC BY 4.0

公益项目，欢迎贡献字体、古籍精排与校订。贡献前请读[贡献指南](docs/CONTRIBUTING.md)。
