# Subtitle Studio v0.1

Free, MIT-licensed, local-first subtitle editor for independent creators. Open `index.html` in a modern browser; no account, installation, API key or external library is required. Korean and English UI.

## Features
- Import UTF-8 SRT (including BOM and CRLF) and basic WebVTT files; export either format.
- Add, edit, remove, search and sort cues. Shift all timestamps forward or backward with millisecond precision; shifts producing invalid or negative times are rejected without altering the file.
- Open a local video, preview subtitle text, jump to a cue, and set timestamps from the playhead.
- Check invalid ranges, blank text, out-of-order cues, overlaps and reading speed (a 20 non-whitespace characters/second heuristic, not a universal accessibility standard).
- Undo up to 20 committed editing operations; responsive layout and sample cues.

## Usage
1. Open `index.html`, choose **Open SRT / VTT** or load the example.
2. Optionally open a local video file. Click **Edit** and apply changes to save each cue's edit.
3. Use the timing offset to move all cues. Positive values delay subtitles; negative values advance them.
4. Review warnings and errors, then export SRT or VTT. Export automatically orders cues by start time. Overlap warnings do not prevent export; invalid ranges and unsupported/empty text do.

## Privacy and limitations
- Video and subtitles are processed in the browser. The app makes no upload or analytics requests, uses no external libraries, and blocks network connections with a Content Security Policy. Hosting providers may log ordinary page requests.
- The current project is kept in memory only. Export before closing or refreshing. No autosave, speech recognition, machine translation, or burned-in video export.
- UTF-8 text only; 5 MiB and 5,000 cue import limit, 12,000 characters per cue, timestamps up to 999:59:59.999. The editor accepts comma or period millisecond separators. Empty lines and the timing delimiter `-->` inside cue text are unsupported.
- This is a basic text-and-time editor, not a complete WebVTT renderer. WebVTT cue identifiers, positioning, STYLE, REGION, NOTE and header metadata are not preserved; existing inline cue markup is kept as text and displayed literally in preview. Keep your original files.
- Video playback depends on the browser's supported media codecs. This project does not convert video formats.

## 한국어 사용 방법
`index.html`을 브라우저에서 열고 SRT/VTT 자막과 필요한 경우 영상 파일을 불러오세요. 자막 편집 후 변경 적용을 누르고, 전체 싱크 조절에서 초 단위로 시간을 이동할 수 있습니다. 오류를 확인한 뒤 SRT 또는 VTT로 저장하세요. 작업 내용은 메모리에만 저장되므로 페이지를 닫기 전에 반드시 내보내세요. 파일은 서버에 전송하지 않습니다. VTT 스타일·위치·식별자 등 특수 메타데이터는 보존되지 않으므로 원본도 보관하세요.

## Testing
A browser smoke test is included in `tests/smoke.py`. It covers import/export, time shifting and rejection of negative timestamps, undo, overlaps, search, cue editing, local video preview, language switching, mobile layout and absence of HTTP requests during the test. It loads the exact HTML into a Chromium page (direct `file://` navigation may be blocked in some test environments). Install Python Playwright and FFmpeg with libvpx support, then run:

```sh
pip install playwright
playwright install chromium
python tests/smoke.py
```

Set `CHROMIUM_PATH` to use a specific Chromium executable. The application itself does not require Python, Playwright or FFmpeg.

## Deployment
GitHub Pages: Settings → Pages → Deploy from a branch → `main` → `/(root)` → Save.

## Contributing
Bug reports and improvements are welcome. Include reproduction steps and expected/actual behavior. Never attach private subtitles or video footage to a public issue.

## License
MIT — see [LICENSE](LICENSE).
