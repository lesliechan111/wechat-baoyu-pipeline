# Third-Party Notices

This repository includes and adapts four modular skills from **JimLiu/baoyu-skills**:

- `skills/baoyu-post-to-wechat` (`v1.118.2`)
- `skills/baoyu-cover-image` (`v1.117.5`)
- `skills/baoyu-article-illustrator` (`v1.117.4`)
- `skills/baoyu-image-gen` (`v2.2.0`)

Source repository: https://github.com/JimLiu/baoyu-skills

Original license:

```text
MIT License

Copyright (c) 2026 Jim Liu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Summary of Local Adaptations

1. `skills/baoyu-image-gen/scripts/providers/seedream.ts` & `main.ts`: Defaulted to `doubao-seedream-5-0-flash-260915`, added support for Volcengine Ark `5-0-flash/lite/pro` and `ep-*` endpoints, added `normal` (1K WeChat-friendly) and `2k` aspect-ratio pixel mapping, plus serial throttling and 429 exponential backoff.
2. `skills/baoyu-post-to-wechat/scripts/md-to-wechat.ts`: Added `afterwork-ai` theme handling and prevented stripping the first `<h2>` when a document intentionally omits `#` H1 headings.
3. `skills/baoyu-post-to-wechat/scripts/wechat-article.ts`: Added relative `<img src>` path resolution in `--html` mode and a non-destructive `--dry-run` pre-flight check.
4. `skills/baoyu-post-to-wechat/scripts/wechat-api.ts`: Added automatic cover resolution fallback (`--cover` -> frontmatter -> article `cover.{jpg,png}` -> `WECHAT_DEFAULT_COVER` -> `~/.baoyu-skills/default-cover/` -> first body image) and surfaced resolved cover details in `--dry-run`.
