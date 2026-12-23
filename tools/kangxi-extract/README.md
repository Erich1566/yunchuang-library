# 武英殿《康熙字典》字头提取

工作目录为 tools/kangxi-extract。pilot 是校样，禁止作为成品或规范字库发布。targets.txt 每行 25 字，共 500 个不同码点。依据现代汉语常用字频序的记忆，补入阅读、自然、日常用字，人工去重。未照录官方一级字表，顺序不代表统计排名。

## 离线重建

在与文库并列的 hanfont-studio 使用 b744b4f59129acc760dbb5a3219c1afd0cdd48f。Python 3 环境安装该项目 pyproject.toml 中的依赖。本次 OpenCV 5.1.0.95、NumPy 2.5.5、Pillow 10.2.0、fontTools 4.46.0。不要在汉造字仓库写构建产物。

```bash
cd tools/kangxi-extract
export PYTHONPATH="../../../hanfont-studio:${PYTHONPATH:-}"
export PYTHONDONTWRITEBYTECODE=1
python3 build.py pilot
cat pilot/audit.txt
```

随附无损小图、坐标和判读，因此上述步骤无需整页。重建 SVG、JSON、review.csv、proof.ttf 和 audit.txt。字体只映射私用区，按筛后次序编号，跨批对照请用卷页编号。最后执行 python3 -m hanfont inspect --audit --strict，原样传递退出码。请使用新目录测试规则变化，以免混入旧结果。

## 从三张原页复扫

将原 JPEG 放在 ../../research/wuyingdian-sample/，文件名及 SHA-256 见 pilot/scan.json。

```bash
python3 scan.py 30 60 90 --out cache/replay
diff pilot/scan.json cache/replay/scan.json
cp pilot/labels.txt cache/replay/
python3 build.py cache/replay
diff -r pilot/glyphs cache/replay/glyphs
diff pilot/audit.txt cache/replay/audit.txt
```

仅在清单完全相同时复用标注。detect.py 去长线后用 7、5、9 像素膨胀，合并邻近重复框。按双列小字的宽高、右邻或下接注文的两半墨量和中缝留白判定版式，外围椭圆带 120 个角度中有至少 84% 沾墨则判圈。版式只是近似，不能识别语义。extra.json 记录原图人工补框，坐标为左上 x、y、宽、高，单位像素，仅用于同一底本同一分辨率。更换底本须更换卷代号。

## 扩页与核字

原研究没有记录 Commons 文件名，须先核对 1716 内府刊本子集文件标题。将 TITLE 设为 Commons 文件名（含 .pdf，不含 File:）。先用空源目录取一张验证与原页图像、版心、页码是否吻合。联网接口本轮未验证。

```bash
python3 scan.py 30 --source cache/empty --title "$TITLE" --out cache/check
sha256sum cache/kxzd-zi-p30-1920.jpg
python3 scan.py {31..35} --title "$TITLE" --out cache/next
```

默认先用本地样本，再用 cache，最后按 Commons 文件名散列构造单页 JPEG URL。每页间隔 2 秒，限制 5 MB，非 JPEG 终止。其他集用 --volume 且每册唯一，例如 chou。已有图也可用 --source 指目录，按 kxzd-卷代号-p页号-1920.jpg 命名。scan.json 记录每页实际文件字节和本轮新下载的成功 JPEG 字节，不含 HTTP 开销或失败流量。保存每次运行的清单。

逐页看 sheet-*.png 和原页。在输出目录新建 labels.txt，每页一行，开头为卷代号连页号，随后按编号从 01 起空格分隔，每框一个标记。参照 pilot/labels.txt。注框、圈框、标题、残框、古文分别代表注文、圈号、标题、残框、附列古文。单字头未识读用 ?，已初读填原字。补框后重扫核对编号。执行 python3 build.py cache/next。人工判读决定取舍，不能直接把 pass 全部入库。review.csv 按 reason、confidence、variant 筛选。任何字头均待二审，异体、简繁和一字多形均不得自动替换。
