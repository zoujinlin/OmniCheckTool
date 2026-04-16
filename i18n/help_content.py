"""Embedded help / usage guide content — one entry per supported language.

Each value is Markdown-like plain text rendered inside a CTkTextbox.
Content switches automatically when the user changes language.
"""

from __future__ import annotations

HELP_CONTENT: dict[str, str] = {}

# ── English ──────────────────────────────────────────────────────────

HELP_CONTENT["en"] = """\
═══════════════════════════════════════════
  OmniCheckTool — Usage Guide
═══════════════════════════════════════════

▌ Basic Operations
───────────────────────────────────────────
1. Select a File
   • Drag and drop a file onto the drop zone, OR
   • Click the "Browse" button to open a file dialog.

2. Choose an Algorithm
   • Use the dropdown menu to select a hash algorithm.
   • Available: MD5, SHA-1, SHA-256, SHA-512, SHA3-256, CRC32.

3. Calculate Hash
   • Calculation starts automatically when a file is selected.
   • You can also click the "▶ Calculate" button manually.
   • A progress bar shows real-time completion status.

4. Compare with Expected Hash (Optional)
   • Paste a known hash into the "Expected Hash" field BEFORE
     calculating.
   • After calculation the result panel shows:
       ✅ Match   — hashes are identical
       ❌ Mismatch — hashes differ

5. Copy Result
   • Click "📋 Copy" to copy the hash to your clipboard.

6. History
   • All verifications are logged in the History panel.
   • Click "🗑 Clear" to remove all entries.

7. Settings
   • Click "⚙ Settings" to change the interface language.

8. Theme
   • Toggle between Light and Dark mode with the theme button.


▌ Algorithm Overview
───────────────────────────────────────────

• MD5  (Message-Digest Algorithm 5)
  128-bit hash. Fast, widely used for checksum verification.
  NOT recommended for cryptographic security — vulnerable to
  collision attacks.

• SHA-1  (Secure Hash Algorithm 1)
  160-bit hash. Stronger than MD5 but also considered
  cryptographically broken. Still used in legacy systems.

• SHA-256  (SHA-2 family, 256-bit)
  Part of the SHA-2 family designed by NSA. Widely used in
  TLS, SSL, Bitcoin, and software signing. Currently secure.

• SHA-512  (SHA-2 family, 512-bit)
  Larger variant of SHA-2. Preferred for 64-bit platforms
  where it can be faster than SHA-256.

• SHA3-256  (Keccak, 256-bit)
  The latest NIST standard (2015). Different internal structure
  (sponge construction) from SHA-2. Provides an independent
  security margin.

• CRC32  (Cyclic Redundancy Check, 32-bit)
  NOT a cryptographic hash. Designed for error detection in
  data transmission. Very fast but easily forged.


▌ Security Notes
───────────────────────────────────────────
• This tool runs 100% offline — no network requests, no
  telemetry, no cloud dependencies.
• Files are read in fixed 4 MiB chunks to keep memory usage
  constant regardless of file size.
• All computation runs in a background thread so the UI
  remains responsive.
"""

# ── 中文 (简体) ─────────────────────────────────────────────────────

HELP_CONTENT["zh_CN"] = """\
═══════════════════════════════════════════
  OmniCheckTool — 使用说明
═══════════════════════════════════════════

▌ 基本操作
───────────────────────────────────────────
1. 选择文件
   • 将文件拖拽到拖放区域，或
   • 点击"浏览"按钮打开文件对话框。

2. 选择算法
   • 使用下拉菜单选择哈希算法。
   • 可选：MD5、SHA-1、SHA-256、SHA-512、SHA3-256、CRC32。

3. 计算哈希
   • 选择文件后自动开始计算。
   • 也可手动点击"▶ 计算"按钮。
   • 进度条实时显示计算进度。

4. 与期望哈希值比对（可选）
   • 计算前，在"期望哈希"字段粘贴已知哈希值。
   • 计算完成后结果面板将显示：
       ✅ 匹配   — 哈希值一致
       ❌ 不匹配 — 哈希值不同

5. 复制结果
   • 点击"📋 复制"将哈希值复制到剪贴板。

6. 历史记录
   • 所有校验记录都保存在历史面板中。
   • 点击"🗑 清空"可删除所有记录。

7. 设置
   • 点击"⚙ 设置"可更改界面语言。

8. 主题
   • 使用主题按钮在亮色和暗色模式间切换。


▌ 算法原理简介
───────────────────────────────────────────

• MD5（消息摘要算法 5）
  128 位哈希值。速度快，广泛用于校验和验证。
  不建议用于密码学安全场景——已知存在碰撞攻击漏洞。

• SHA-1（安全散列算法 1）
  160 位哈希值。强度高于 MD5，但同样已被认为
  在密码学上不安全。仍在部分遗留系统中使用。

• SHA-256（SHA-2 系列，256 位）
  由美国国家安全局设计的 SHA-2 系列成员。广泛应用于
  TLS、SSL、比特币和软件签名。目前被认为安全。

• SHA-512（SHA-2 系列，512 位）
  SHA-2 的更大变体。在 64 位平台上可能比 SHA-256 更快。

• SHA3-256（Keccak 算法，256 位）
  最新的 NIST 标准（2015 年）。内部结构（海绵构造）
  与 SHA-2 完全不同，提供独立的安全冗余。

• CRC32（循环冗余校验，32 位）
  非密码学哈希。设计用于数据传输中的错误检测。
  速度极快，但容易被伪造。


▌ 安全说明
───────────────────────────────────────────
• 本工具 100% 离线运行——无网络请求、无遥测、无云依赖。
• 文件以固定 4 MiB 块读取，无论文件多大，内存占用恒定。
• 所有计算在后台线程中运行，界面始终保持流畅响应。
"""

# ── 中文 (繁體) ─────────────────────────────────────────────────────

HELP_CONTENT["zh_TW"] = """\
═══════════════════════════════════════════
  OmniCheckTool — 使用說明
═══════════════════════════════════════════

▌ 基本操作
───────────────────────────────────────────
1. 選擇檔案
   • 將檔案拖曳至拖放區域，或
   • 點擊「瀏覽」按鈕開啟檔案對話框。

2. 選擇演算法
   • 使用下拉選單選擇雜湊演算法。
   • 可選：MD5、SHA-1、SHA-256、SHA-512、SHA3-256、CRC32。

3. 計算雜湊
   • 選擇檔案後自動開始計算。
   • 也可手動點擊「▶ 計算」按鈕。
   • 進度條即時顯示計算進度。

4. 與預期雜湊值比對（可選）
   • 計算前，在「預期雜湊」欄位貼上已知雜湊值。
   • 計算完成後結果面板將顯示：
       ✅ 符合   — 雜湊值一致
       ❌ 不符合 — 雜湊值不同

5. 複製結果
   • 點擊「📋 複製」將雜湊值複製到剪貼簿。

6. 歷史紀錄
   • 所有校驗紀錄都保存在歷史面板中。
   • 點擊「🗑 清空」可刪除所有紀錄。

7. 設定
   • 點擊「⚙ 設定」可更改介面語言。

8. 主題
   • 使用主題按鈕在亮色和暗色模式間切換。


▌ 演算法原理簡介
───────────────────────────────────────────

• MD5（訊息摘要演算法 5）
  128 位元雜湊值。速度快，廣泛用於校驗和驗證。
  不建議用於密碼學安全場景——已知存在碰撞攻擊漏洞。

• SHA-1（安全雜湊演算法 1）
  160 位元雜湊值。強度高於 MD5，但同樣已被認為
  在密碼學上不安全。仍在部分遺留系統中使用。

• SHA-256（SHA-2 系列，256 位元）
  由美國國家安全局設計的 SHA-2 系列成員。廣泛應用於
  TLS、SSL、比特幣和軟體簽章。目前被認為安全。

• SHA-512（SHA-2 系列，512 位元）
  SHA-2 的更大變體。在 64 位元平台上可能比 SHA-256 更快。

• SHA3-256（Keccak 演算法，256 位元）
  最新的 NIST 標準（2015 年）。內部結構（海綿構造）
  與 SHA-2 完全不同，提供獨立的安全冗餘。

• CRC32（循環冗餘校驗，32 位元）
  非密碼學雜湊。設計用於資料傳輸中的錯誤檢測。
  速度極快，但容易被偽造。


▌ 安全說明
───────────────────────────────────────────
• 本工具 100% 離線運行——無網路請求、無遙測、無雲端依賴。
• 檔案以固定 4 MiB 區塊讀取，無論檔案多大，記憶體佔用恆定。
• 所有計算在背景執行緒中運行，介面始終保持流暢回應。
"""

# ── 日本語 ───────────────────────────────────────────────────────────

HELP_CONTENT["ja"] = """\
═══════════════════════════════════════════
  OmniCheckTool — 使用ガイド
═══════════════════════════════════════════

▌ 基本操作
───────────────────────────────────────────
1. ファイルを選択
   • ファイルをドロップゾーンにドラッグ＆ドロップ、または
   • 「参照」ボタンをクリックしてファイルダイアログを開きます。

2. アルゴリズムを選択
   • ドロップダウンメニューからハッシュアルゴリズムを選択。
   • 対応：MD5、SHA-1、SHA-256、SHA-512、SHA3-256、CRC32。

3. ハッシュを計算
   • ファイル選択後、自動的に計算が開始されます。
   • 「▶ 計算」ボタンを手動でクリックすることも可能。
   • プログレスバーで計算の進行状況をリアルタイム表示。

4. 期待ハッシュとの比較（任意）
   • 計算前に「期待ハッシュ」フィールドに既知のハッシュ値を
     貼り付けます。
   • 計算完了後、結果パネルに表示：
       ✅ 一致   — ハッシュ値が同じ
       ❌ 不一致 — ハッシュ値が異なる

5. 結果をコピー
   • 「📋 コピー」をクリックしてハッシュ値をクリップボードにコピー。

6. 履歴
   • すべての検証が履歴パネルに記録されます。
   • 「🗑 クリア」をクリックしてすべてのエントリを削除。

7. 設定
   • 「⚙ 設定」をクリックしてインターフェースの言語を変更。

8. テーマ
   • テーマボタンでライト/ダークモードを切り替え。


▌ アルゴリズム概要
───────────────────────────────────────────

• MD5（メッセージダイジェストアルゴリズム5）
  128ビットハッシュ。高速で、チェックサム検証に広く使用。
  暗号学的セキュリティには非推奨——衝突攻撃に脆弱。

• SHA-1（セキュアハッシュアルゴリズム1）
  160ビットハッシュ。MD5より強力だが、暗号学的に
  安全ではないと見なされています。

• SHA-256（SHA-2ファミリー、256ビット）
  NSAが設計したSHA-2ファミリーの一員。TLS、SSL、
  ビットコイン、ソフトウェア署名に広く使用。現在安全。

• SHA-512（SHA-2ファミリー、512ビット）
  SHA-2の大型バリアント。64ビットプラットフォームでは
  SHA-256より高速な場合があります。

• SHA3-256（Keccak、256ビット）
  最新のNIST標準（2015年）。SHA-2とは異なる内部構造
  （スポンジ構造）。独立したセキュリティマージンを提供。

• CRC32（巡回冗長検査、32ビット）
  暗号学的ハッシュではない。データ転送のエラー検出用に
  設計。非常に高速だが容易に偽造可能。


▌ セキュリティ注記
───────────────────────────────────────────
• 本ツールは100%オフライン動作——ネットワーク通信なし。
• ファイルは固定4MiBチャンクで読み取り、メモリ使用量は一定。
• すべての計算はバックグラウンドスレッドで実行、UIは常に応答。
"""

# ── 한국어 ───────────────────────────────────────────────────────────

HELP_CONTENT["ko"] = """\
═══════════════════════════════════════════
  OmniCheckTool — 사용 가이드
═══════════════════════════════════════════

▌ 기본 조작
───────────────────────────────────────────
1. 파일 선택
   • 파일을 드롭 영역으로 드래그 앤 드롭하거나
   • "찾아보기" 버튼을 클릭하여 파일 대화상자를 엽니다.

2. 알고리즘 선택
   • 드롭다운 메뉴에서 해시 알고리즘을 선택합니다.
   • 지원: MD5, SHA-1, SHA-256, SHA-512, SHA3-256, CRC32.

3. 해시 계산
   • 파일 선택 후 자동으로 계산이 시작됩니다.
   • "▶ 계산" 버튼을 수동으로 클릭할 수도 있습니다.
   • 진행률 표시줄이 실시간 완료 상태를 보여줍니다.

4. 예상 해시와 비교 (선택사항)
   • 계산 전 "예상 해시" 필드에 알려진 해시 값을 붙여넣으세요.
   • 계산 완료 후 결과 패널에 표시:
       ✅ 일치   — 해시 값이 동일
       ❌ 불일치 — 해시 값이 다름

5. 결과 복사
   • "📋 복사"를 클릭하여 해시 값을 클립보드에 복사합니다.

6. 기록
   • 모든 검증이 기록 패널에 저장됩니다.
   • "🗑 지우기"를 클릭하여 모든 항목을 삭제합니다.

7. 설정
   • "⚙ 설정"을 클릭하여 인터페이스 언어를 변경합니다.

8. 테마
   • 테마 버튼으로 라이트/다크 모드를 전환합니다.


▌ 알고리즘 개요
───────────────────────────────────────────

• MD5 (메시지 다이제스트 알고리즘 5)
  128비트 해시. 빠르고 체크섬 검증에 널리 사용됩니다.
  암호학적 보안에는 권장되지 않음 — 충돌 공격에 취약합니다.

• SHA-1 (보안 해시 알고리즘 1)
  160비트 해시. MD5보다 강하지만 역시 암호학적으로
  안전하지 않은 것으로 간주됩니다.

• SHA-256 (SHA-2 계열, 256비트)
  NSA가 설계한 SHA-2 계열의 일원. TLS, SSL, 비트코인,
  소프트웨어 서명에 널리 사용됩니다. 현재 안전합니다.

• SHA-512 (SHA-2 계열, 512비트)
  SHA-2의 더 큰 변형. 64비트 플랫폼에서는
  SHA-256보다 빠를 수 있습니다.

• SHA3-256 (Keccak, 256비트)
  최신 NIST 표준 (2015). SHA-2와 다른 내부 구조
  (스펀지 구조). 독립적인 보안 여유를 제공합니다.

• CRC32 (순환 중복 검사, 32비트)
  암호학적 해시가 아닙니다. 데이터 전송의 오류 감지용으로
  설계되었습니다. 매우 빠르지만 쉽게 위조 가능합니다.


▌ 보안 참고
───────────────────────────────────────────
• 이 도구는 100% 오프라인으로 실행 — 네트워크 요청 없음.
• 파일은 고정 4MiB 청크로 읽어 메모리 사용량이 일정합니다.
• 모든 계산은 백그라운드 스레드에서 실행, UI는 항상 반응합니다.
"""
