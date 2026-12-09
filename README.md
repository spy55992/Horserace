# 賽馬 AI 預測對比

每個賽馬日對比 ChatGPT、Claude、Muse、Gemini 四個 AI 嘅連嬴預測（只計第一、二名）。

## 目標
一個賽馬日命中率 80% 以上。命中 = 實際第一、二名都喺嗰個 AI 嗰場嘅 3 匹連嬴盒子入面。

## 資料夾
- `prompts/`：四個 AI 嘅分析提示詞（開頭分析規則全部一樣）。
- `predictions/YYYY-MM-DD/<ai>.md`：每個賽馬日每個 AI 嘅預測，檔名用 AI 名：`chatgpt.md`、`claude.md`、`muse.md`、`gemini.md`。
- `learnings/<ai>.md`：每個 AI 賽後學到咩、下次改咩。

## 流程
1. 賽馬日之前，四個 AI 各自按提示詞出預測，上傳去 `predictions/<日期>/`。
2. 賽馬日完結後約晚上 12 點，Muse 收集四個 AI 嘅預測，對返馬會官方賽果，填入對比表。
3. 各 AI 讀賽果寫 learnings，下次分析之前先讀自己嘅 learnings。
