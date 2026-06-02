# Research Agent Introduction Report

## Giới thiệu agent

Đây là một research agent có khả năng chọn tool, truyền đúng tham số, chạy tool thật, ghi transcript JSON và hỗ trợ đánh giá chất lượng tool routing qua eval. Agent được tối ưu để phục vụ các tác vụ nghiên cứu: tìm tin mới, đọc URL, tìm tweet/X, tìm paper arXiv, tra policy nội bộ, kiểm tra chất lượng nguồn và gửi Telegram có xác nhận.

## A1: Agent này làm được gì?

- Tìm tin tức web mới nhất theo chủ đề, ví dụ tin AI hôm nay hoặc tin công nghệ tuần này.
- Đọc và tóm tắt nội dung từ một URL cụ thể.
- Lấy tweet mới nhất từ một tài khoản X/Twitter cụ thể.
- Tìm tweet/X theo chủ đề hoặc mức độ phổ biến.
- Tìm paper/preprint trên arXiv.
- Đọc text từ paper arXiv theo ID hoặc URL.
- Tra cứu policy nội bộ của công ty theo nhóm chính sách.
- Kiểm tra sơ bộ chất lượng nguồn/citation cho một claim.
- Định dạng kết quả nghiên cứu thành bản tin/digest Markdown.
- Gửi nội dung lên Telegram channel sau khi người dùng xác nhận.
- Hỏi lại khi thiếu thông tin bắt buộc như URL, account handle hoặc xác nhận gửi.

## A2: Tool agent có

| Tên tool | Làm được gì | Tool mới nhóm thêm |
|---|---|---|
| `clarify` | Hỏi lại người dùng khi thiếu thông tin hoặc cần xác nhận yes/no trước hành động nhạy cảm. | Không |
| `timeline` | Lấy các bài đăng/tweet gần đây của một tài khoản X/Twitter cụ thể, ví dụ `sama`, `elonmusk`, `karpathy`. | Không |
| `social_search` | Tìm tweet/X theo chủ đề, hỗ trợ `Latest` hoặc `Top`. | Không |
| `lookup` | Tìm kiếm thông tin/tin tức trên web, có `topic=general/news` và `timeframe=day/week/month/year`. | Không |
| `fetch` | Đọc nội dung một URL cụ thể và trả về item để agent tóm tắt. | Không |
| `format` | Định dạng các item đã có thành Markdown digest, bullet list, thread hoặc bản tin AI tiếng Việt. | Không |
| `send` | Gửi nội dung lên Telegram channel khi `confirmed=true`. Agent phải hỏi xác nhận trước khi gửi. | Không |
| `policy` | Tìm trong markdown policy nội bộ theo các nhóm như data privacy, source citation, external publishing. | Không |
| `papers` | Tìm paper/preprint trên arXiv theo topic, có thể ưu tiên paper mới bằng `sort_by=submittedDate`. | Không |
| `paper_text` | Tải và trích text từ paper arXiv theo ID/URL, giới hạn số trang/ký tự. | Không |
| `source_quality` | Kiểm tra sơ bộ chất lượng nguồn URL cho một claim/report, trả về domain, risk level, reason và citation readiness. | Có |

## A3: Câu hỏi mẫu để thử tất cả các tool

### 1. Test `clarify`

```text
Tóm tắt bài viết này giúp anh
```

Kỳ vọng: agent hỏi lại URL.

### 2. Test `timeline`

```text
Lấy 3 tweet mới nhất của Sam Altman
```

Kỳ vọng: gọi `timeline` với `screenname=sama`, `limit=3`.

### 3. Test `social_search`

```text
Mọi người đang nói gì về OpenAI trên Twitter?
```

Kỳ vọng: gọi `social_search`.

### 4. Test `lookup`

```text
Tin AI hôm nay có gì nổi bật?
```

Kỳ vọng: gọi `lookup` với `topic=news`, `timeframe=day`.

### 5. Test `fetch`

```text
Tóm tắt bài này giúp anh: https://openai.com/research/
```

Kỳ vọng: gọi `fetch`.

### 6. Test `format`

```text
Tìm tin AI hôm nay rồi trình bày thành bản tin ngắn dạng bullet
```

Kỳ vọng: gọi tool tìm tin trước, sau đó gọi `format`.

### 7. Test `send`

Bước 1:

```text
Hãy gửi thông tin sau lên Telegram: i love you
```

Kỳ vọng: agent hỏi xác nhận yes/no trước.

Bước 2:

```text
Có, anh xác nhận gửi
```

Kỳ vọng: gọi `send` với `confirmed=true`.

### 8. Test `policy`

```text
Theo policy công ty, có được đưa API key vào prompt của model không?
```

Kỳ vọng: gọi `policy` với `policy_area=data_privacy`.

### 9. Test `papers`

```text
Tìm paper arXiv mới về AI agent evaluation
```

Kỳ vọng: gọi `papers`.

### 10. Test `paper_text`

```text
Đọc giúp anh paper arXiv 1706.03762, lấy text 2 trang đầu
```

Kỳ vọng: gọi `paper_text` với `arxiv_url=1706.03762`, `max_pages=2`.

### 11. Test `source_quality`

```text
Kiểm tra nguồn này có đủ tốt để cite cho claim "AI agents need eval logs" không: https://arxiv.org/abs/2401.00001 và https://twitter.com/example/status/123
```

Kỳ vọng: gọi `source_quality`.

### Test combo nhiều tool

```text
Tìm trên web tin AI hôm nay và tìm thêm tweet về AI
```

Kỳ vọng: gọi cả `lookup` và `social_search`.
