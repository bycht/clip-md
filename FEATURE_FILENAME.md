# FEATURE_FILENAME.md — 文件名关键词提取优化

## 概述

将文件命名从"正文前 10 字"升级为"基于关键词提取的语义化命名"，让文件名更准确地概括保存内容。纯本地实现，不依赖网络 API。

## 当前问题

- 现有命名 `2026-04-04_正文前10字.md` 中，前 10 个字经常是无意义的对话开头（"好的，我来帮你"、"以下是关于这个"），无法概括内容
- 日期前缀没有必要，增加了文件名长度

## 改进方案

### 新文件名格式

```
关键词1_关键词2.md
```

- 提取 2 个关键词，用下划线连接
- 不加日期前缀
- 中英文均支持

### 示例

| 原文内容 | 旧文件名 | 新文件名 |
|---------|---------|---------|
| 关于 RAG 架构中 BM25 检索和稠密向量检索的对比... | `2026-04-04_关于RAG架构中B` | `RAG架构_BM25检索.md` |
| 我来帮你写一个 Python 爬虫，用 requests 库... | `2026-04-04_我来帮你写一个Py` | `Python爬虫_requests.md` |
| Here's how to implement OAuth 2.0 flow... | `2026-04-04_Here's_how` | `OAuth_implement.md` |

### 关键词提取逻辑

1. **去噪**：
   - **输入截断**：只取文本前 500 字参与关键词提取（500 字足够提取关键词，避免超长文本导致分词延迟）
   - 去掉 Markdown 符号（`#`、`**`、` ``` `、`- `、`> `、`[]()`等）
   - 去掉常见对话废话开头（中文："好的"、"以下是"、"当然可以"、"我来帮你"、"没问题"；英文："Sure"、"Here's"、"Let me"、"Of course"）
   - 去掉 URL、文件路径等干扰内容
   - **去掉 emoji**（正则 `[\U00010000-\U0010ffff]` 或使用 emoji 库），避免 Windows 文件名兼容性问题

2. **分词**：
   - 中文：使用 `jieba` 分词
   - 英文：按空格分词
   - 混合文本：两种方式结合，分别分词后合并结果，**统一按词频排序，不区分语言**

3. **去停用词**：
   - 中文停用词："的"、"是"、"在"、"了"、"和"、"与"、"对"、"个"、"一"、"不"、"会"、"可以"、"这"、"那"、"就"、"也"、"都"、"要"、"我"、"你"、"他" 等
   - 英文停用词："the"、"is"、"a"、"an"、"in"、"on"、"at"、"to"、"for"、"of"、"and"、"or"、"but"、"this"、"that"、"it"、"be"、"are"、"was" 等
   - 代码关键词（**默认过滤**，防止纯代码片段文件名无意义）："import"、"def"、"class"、"return"、"function"、"const"、"let"、"var"、"if"、"else"、"for"、"while"、"print"、"self"、"None"、"True"、"False"
   - 停用词全部**硬编码为 Python set**，不用外部文件，避免打包路径问题

4. **取关键词**：
   - 按 TF（词频）排序
   - **去重**：相同关键词只取一次，取下一个不同的词（避免 `Python_Python.md`）
   - 取前 2 个不重复的词
   - 优先取长度 ≥ 2 的中文词 / ≥ 3 的英文词（过滤单字和缩写）

5. **拼接**：`关键词1_关键词2.md`

### Fallback 规则（三级兜底）

1. **关键词提取失败或返回空** → 退化为正文前 10 个字（去掉 Markdown 符号、换行、emoji）
2. **前 10 个字清洗后也为空**（原文全是符号/Markdown/emoji）→ 退化为时间戳命名 `20260404_143022.md`
3. **extract_keywords 函数抛出任何异常**（jieba 崩溃等）→ 捕获异常，log warning，走第 1 级 fallback

**文件名清洗后如果变成空字符串或仅剩下划线**，从当前级别跳到下一级 fallback。

### 重复文件名处理

沿用现有逻辑，同名文件追加序号：

```
RAG架构_BM25检索.md       ← 首次
RAG架构_BM25检索_1.md     ← 第二次
RAG架构_BM25检索_2.md     ← 第三次
```

### 文件名清洗

- 移除非法字符（`\ / : * ? " < > |`）
- 移除 emoji（正则 `[\U00010000-\U0010ffff]`）
- 空格替换为 `_`
- 连续下划线合并为单个
- **截断后去掉末尾的下划线**（防止 `RAG架构_.md`）
- 文件名总长度限制在 50 字符以内（超出截断，截断后再去末尾下划线）

## 技术依赖

- `jieba`：中文分词（打包体积约 +15MB）
- 新增 `keyword_extractor.py` 模块

### jieba 注意事项

- **首次加载延迟**：jieba 第一次调用 `jieba.cut()` 时需加载词典（1-2 秒）。解决方案：在 `main.py` 启动时，在子线程中调用 `keyword_extractor.warmup()` 预热，用户无感知。关键词提取本身在 file_saver 的异步线程中执行，不会卡主线程 UI
- **预热封装**：`jieba` 是 `keyword_extractor` 的内部依赖，main.py 不直接 import jieba，而是调用 `keyword_extractor.warmup()`。这样以后换分词库只改 keyword_extractor 一个文件
- **预热失败处理**：如果预热失败（如打包后词典路径问题），log 一条 warning，不崩溃。后续首次保存时 jieba 会重试自动加载；如果仍然失败则 extract_keywords 捕获异常走 fallback
- **PyInstaller 打包兼容**：jieba 词典文件在打包成 .exe 后容易找不到路径。解决方案：在 PyInstaller spec 文件中手动添加 jieba 词典为 data file：`datas=[(jieba_dict_path, 'jieba')]`，或使用 `--collect-data jieba` 参数

## 架构设计（高内聚低耦合）

### 模块职责划分

```
keyword_extractor.py   — 纯关键词提取（分词、去噪、去停用词、返回关键词列表）
                         暴露 warmup() 封装 jieba 预热，外部不直接依赖 jieba
                              ↓
filename_generator.py  — 纯文件名生成（调用 keyword_extractor → 三级 fallback → 清洗 → 返回完整文件名）
                              ↓
file_saver.py          — 纯 IO（拿到文件名 → 解决重复序号 → 异步写入文件）
```

### 设计原则

- **keyword_extractor.py**：纯函数，输入文本输出关键词列表，不依赖任何其他业务模块。jieba 作为内部实现细节被封装，外部只看到 `extract_keywords()` 和 `warmup()` 两个接口
- **filename_generator.py**：纯函数，输入文本输出完整文件名字符串。封装三级 fallback 逻辑和文件名清洗，调用 keyword_extractor 但不知道 file_saver 的存在
- **file_saver.py**：只负责 IO，输入文本和保存路径，调用 filename_generator 获取文件名，处理重复序号，异步写入文件。不包含任何文件名生成逻辑
- **main.py**：调用 `keyword_extractor.warmup()` 而非直接 `import jieba`，不关心底层分词实现

### 依赖方向（单向，无循环）

```
main.py → keyword_extractor.warmup()
file_saver.py → filename_generator.py → keyword_extractor.py → jieba（内部）
```

## 涉及文件

- **新建**：`keyword_extractor.py` — 关键词提取 + warmup() 封装
- **新建**：`filename_generator.py` — 文件名生成 + 三级 fallback + 清洗
- **修改**：`file_saver.py` — 瘦身为纯 IO，调用 filename_generator 获取文件名
- **修改**：`main.py` — 启动时子线程调用 keyword_extractor.warmup()
- **修改**：`requirements.txt` — 添加 jieba 依赖
- **修改**：PyInstaller 打包配置 — 添加 jieba 词典 data file
- **修改**：项目结构（SPEC.md 中的项目结构需同步更新）
