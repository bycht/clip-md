# TODO_FILENAME.md — 文件名关键词提取实现任务

## Phase 1：关键词提取核心

### keyword_extractor.py（新建）
- [x] 创建 extract_keywords(text: str, count: int = 4) → list[str] 函数
- [x] 创建 **warmup()** 函数：封装 `jieba.initialize()`，try/except 捕获失败 log warning，不崩溃。外部模块调用此函数预热，不直接 import jieba
- [x] **整个 extract_keywords 函数包裹 try/except**：任何异常（jieba 崩溃等）捕获后 log warning，返回空列表走 fallback
- [x] **输入截断**：只取 text 前 500 字参与提取，避免超长文本性能问题
- [x] 实现去噪：正则清除 Markdown 符号（#、**、```、- 、> 、[]() 等）
- [x] 实现去噪：过滤常见中文对话废话（"好的"、"以下是"、"当然可以"、"我来帮你"、"没问题"）
- [x] 实现去噪：过滤常见英文对话废话（"Sure"、"Here's"、"Let me"、"Of course"）
- [x] 实现去噪：去除 URL 和文件路径
- [x] 实现去噪：去除 emoji（正则 `[\U00010000-\U0010ffff]`）
- [x] 中文分词：集成 jieba，调用 jieba.cut()
- [x] 英文分词：按空格 + 标点分词
- [x] 混合文本处理：分别分词后合并结果，**统一按词频排序，不区分语言**
- [x] 中文停用词表：硬编码为 Python set（的、是、在、了、和、与 等）
- [x] 英文停用词表：硬编码为 Python set（the、is、a、an、in、on 等）
- [x] 代码关键词停用表：硬编码为 Python set（import、def、class、return、function、const、let、var、if、else、for、while、print、self 等），**默认过滤**
- [x] 过滤短词：中文词长度 < 2 跳过，英文词长度 < 3 跳过
- [x] 按词频（TF）排序，**去重**：相同关键词只取一次（避免 `Python_Python.md`）
- [x] 返回前 count 个不重复关键词
- [x] Fallback：提取不出关键词时返回空列表

### 单元测试
- [x] 测试典型中文 Markdown 文本 → 提取出有意义的关键词
- [x] 测试典型英文 Markdown 文本 → 提取出有意义的关键词
- [x] 测试中英混合文本 → 关键词统一按词频排序
- [x] 测试纯代码片段 → 代码关键词（import/def/class）被过滤，验证 fallback
- [x] 测试纯数字 / 纯符号 → 验证 fallback 行为
- [x] 测试含 emoji 文本 → emoji 被清除，不出现在关键词中
- [x] 测试对话废话开头的文本 → 确认废话被跳过
- [x] 测试全是停用词/特殊字符的文本 → 返回空列表
- [x] 测试同一个词重复出现 → 不返回重复关键词（如不会出现 `Python_Python`）
- [x] 测试超长文本（>500字）→ 确认只处理前 500 字，不超时
- [x] 测试 jieba 异常场景（mock jieba.cut 抛异常）→ 捕获异常返回空列表

---

## Phase 2：文件名生成模块 + 集成

### filename_generator.py（新建）
- [x] 创建 generate_filename(text: str) → str 函数，返回完整文件名（含 .md 后缀）
- [x] 调用 keyword_extractor.extract_keywords(text, 4)
- [x] **三级 fallback 链全部封装在此模块内**：
  - 关键词非空 → 拼接为 `关键词1_关键词2.md`
  - 关键词为空 → fallback 到正文前 10 字 `.md`（内部实现 extract_first_10_chars 辅助函数）
  - 前 10 字清洗后也为空 → fallback 到时间戳 `20260404_143022.md`
- [x] 创建 clean_filename(name: str) → str 辅助函数：
  - 非法字符移除（`\ / : * ? " < > |`）
  - emoji 移除
  - 空格替换下划线
  - 连续下划线合并为单个
  - 总长度限制 50 字符（超出截断）
  - **截断后去掉末尾下划线**
- [x] **每一级 fallback 后都校验**：清洗结果为空或仅剩下划线 → 跳到下一级

### filename_generator 单元测试
- [x] 输入正常中文文本 → 返回 `关键词1_关键词2.md`
- [x] 输入正常英文文本 → 返回合理文件名
- [x] 输入纯符号 → 走到时间戳 fallback
- [x] 输入含非法字符的文本 → 文件名干净无非法字符
- [x] 输入超长文本 → 文件名 ≤ 50 字符，末尾不是下划线
- [x] mock keyword_extractor 返回空 → 正确走 fallback

### file_saver.py（修改 — 瘦身为纯 IO）
- [x] 移除所有文件名生成逻辑（三级 fallback、清洗等）
- [x] 调用 `filename_generator.generate_filename(text)` 获取文件名
- [x] 保留重复文件名追加序号 `_1`、`_2` 逻辑（resolve_duplicate）
- [x] 保留异步写入逻辑（QThread）
- [x] file_saver 只负责：拿文件名 → 解决重复 → 写入文件 → emit 信号

### main.py（修改）
- [x] 启动时在子线程中调用 **keyword_extractor.warmup()**（不直接 import jieba）
- [x] 预热失败不崩溃（warmup 内部已处理）

### requirements.txt（修改）
- [x] 添加 jieba 依赖

---

## Phase 3：验证

- [ ] 手动测试：复制一段中文 AI 对话 → 检查文件名是否有意义
- [ ] 手动测试：复制一段英文 AI 对话 → 检查文件名
- [ ] 手动测试：复制中英混合文本 → 检查关键词是否合理
- [ ] 手动测试：复制纯代码 → 检查是否 fallback 到前 10 字（而非 import_def.md）
- [ ] 手动测试：复制纯符号 / 特殊字符 → 检查三级 fallback 是否走到时间戳
- [ ] 手动测试：复制含 emoji 的文本 → 文件名不含 emoji
- [ ] 手动测试：复制超长文本（>500字）→ 保存正常，无明显延迟
- [ ] 手动测试：重复保存同一内容 → 检查序号递增
- [ ] 手动测试：文件名刚好 50 字符截断 → 末尾不是下划线
- [ ] 手动测试：清洗后文件名为空的边界情况 → 检查是否正确走到下一级 fallback
- [ ] 打包测试：PyInstaller 打包时添加 jieba 词典（`--collect-data jieba` 或 spec 文件配置 datas），确认 .exe 运行后 jieba 正常加载
- [ ] 打包测试：故意删除 jieba 词典文件 → 确认程序不崩溃，fallback 正常
