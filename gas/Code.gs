/**
 * 愛知県 壮行会（アトツギ甲子園プレピッチ大会）参加申込 受付スクリプト
 * 申込フォーム(site/index.html)から送られた内容を、このスプレッドシートの「申込」シートに1行ずつ追記します。
 *
 * 設置手順:
 *  1. 申込用スプレッドシート「【参加申込】愛知県 壮行会 アトツギ甲子園プレピッチ大会（2027.1.18）」を開く → 拡張機能 → Apps Script
 *     https://docs.google.com/spreadsheets/d/1ZYw4GicKImdAvZR7zH6w5ti5fX6GhLG3N0AkDlnKeto/edit
 *  2. このファイルの内容を貼り付けて保存
 *  3. デプロイ → 新しいデプロイ → 種類「ウェブアプリ」
 *     実行ユーザー: 自分 / アクセスできるユーザー: 全員
 *  4. 表示された「ウェブアプリURL」(https://script.google.com/macros/s/.../exec) を
 *     config.json の form_endpoint に設定し、scripts/build.py を実行
 */
const SHEET_NAME = '申込';
const NOTIFY_TO = '';   // 申込ごとに通知メールを受け取る場合はアドレスを設定（空なら送らない）
const HEADERS = ['受付日時', 'お名前', 'ふりがな', '会社・団体名', '役職', 'メールアドレス', '電話番号',
  '区分', '懇親会', '来年に向けての関心', '知ったきっかけ', '応援メッセージ・質問', '個人情報同意', '送信元ページ'];
const KEYS = ['name', 'kana', 'company', 'title', 'email', 'tel', 'category', 'party', 'future', 'source', 'message', 'agree', 'page'];

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const p = (e && e.parameter) || {};
    if (!p.name || !p.email || p.agree !== '同意') return out_({ ok: false, error: 'missing' });
    const sheet = sheet_();
    // 先頭が = + - @ の値は数式として解釈されないよう ' を付ける
    const safe = v => { v = String(v || '').slice(0, 2000); return /^[=+\-@]/.test(v) ? "'" + v : v; };
    sheet.appendRow([new Date()].concat(KEYS.map(k => safe(p[k]))));
    if (NOTIFY_TO) {
      MailApp.sendEmail(NOTIFY_TO, '【壮行会】参加申込がありました：' + p.name,
        HEADERS.slice(1).map((h, i) => h + '：' + (p[KEYS[i]] || '')).join('\n'));
    }
    return out_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}

function doGet() { return out_({ ok: true, service: 'sokokai-entry' }); }

function sheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) { sh = ss.getSheets()[0]; sh.setName(SHEET_NAME); }  // 最初のシートを「申込」として使う
  if (sh.getLastRow() === 0) { sh.appendRow(HEADERS); sh.setFrozenRows(1); }
  return sh;
}

function out_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
