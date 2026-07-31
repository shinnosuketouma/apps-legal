#!/usr/bin/env python3
"""apps-legal 静的ページジェネレータ。

4アプリ × (privacy / terms / support) × (en / ja) + index.html を生成する。
内容は各アプリの実際の依存関係（package.json / app.json 確認済み）から導出:
  - 全アプリ: 分析SDK・広告SDK・トラッキングSDKなし。データは端末内のみ。アカウントなし。
  - mindset / mybody / popcorn: RevenueCat によるサブスクリプション課金あり
  - punchline: 課金なし（2026-08 時点で未実装のため記載しない）
再生成: python3 scripts/generate.py
"""
from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://shinnosuketouma.github.io/apps-legal"
CONTACT = "support@fromm.love"
EFFECTIVE = {"en": "August 1, 2026", "ja": "2026年8月1日"}
OPERATOR = {"en": "fromm (individual developer)", "ja": "fromm（個人開発者）"}

APPS = {
    "mindset": {
        "name": "MIND SET",
        "accent": "#7C9CFF",
        "tagline": {
            "en": "432Hz ambient focus sounds with automatic focus-time tracking.",
            "ja": "432Hzの環境音で集中し、集中時間を自動で記録するアプリ。",
        },
        "local_data": {
            "en": [
                "Focus session records (start time, duration, selected sound)",
                "App settings and preferences",
            ],
            "ja": [
                "集中セッションの記録（開始時刻・長さ・選んだサウンド）",
                "アプリの設定",
            ],
        },
        "permissions": {
            "en": [
                ("Notifications", "Used only for local reminders you schedule (e.g. a daily focus reminder). No push notifications are sent from a server."),
            ],
            "ja": [
                ("通知", "端末内で完結するリマインダー（毎日の集中リマインダー等）のみに使用します。サーバーからのプッシュ通知はありません。"),
            ],
        },
        "has_iap": True,
        "faq": {
            "en": [
                ("Where is my data stored?", "All records stay on your device. Nothing is uploaded. If you delete the app, its data is deleted with it."),
                ("How do I cancel my subscription?", "Subscriptions are managed by Apple. Open Settings → your name → Subscriptions on your iPhone, select MIND SET, and tap Cancel."),
                ("How do I restore a purchase?", "Open the app's settings or paywall screen and tap “Restore Purchases” while signed in with the same Apple Account."),
            ],
            "ja": [
                ("データはどこに保存されますか？", "すべての記録は端末内にのみ保存されます。アップロードは一切ありません。アプリを削除するとデータも削除されます。"),
                ("サブスクリプションの解約方法は？", "サブスクリプションはAppleが管理しています。iPhoneの「設定」→ ご自身の名前 →「サブスクリプション」→ MIND SET →「キャンセル」から解約できます。"),
                ("購入の復元方法は？", "同じApple Accountでサインインした状態で、アプリの設定またはプラン画面の「購入を復元」をタップしてください。"),
            ],
        },
    },
    "mybody": {
        "name": "MY BODY",
        "accent": "#D4FF00",
        "tagline": {
            "en": "One fixed-point body photo a day, played back like a flipbook.",
            "ja": "毎日1枚の定点写真で、体の変化をパラパラ漫画のように再生するアプリ。",
        },
        "local_data": {
            "en": [
                "Body photos you take (stored only in the app's private folder on your device)",
                "Optional body weight entries",
                "Sprint and progress records, app settings",
            ],
            "ja": [
                "撮影した体の写真（端末内のアプリ専用フォルダにのみ保存）",
                "任意入力の体重",
                "スプリントと進捗の記録、アプリの設定",
            ],
        },
        "permissions": {
            "en": [
                ("Camera", "Used to take your daily progress photo. Photos never leave your device."),
                ("Photo Library (save only)", "Used only when you choose to save a share image you created."),
                ("Notifications", "Used only for local reminders you schedule (e.g. a 9 PM photo reminder)."),
            ],
            "ja": [
                ("カメラ", "毎日の定点写真の撮影に使用します。写真が端末の外に出ることはありません。"),
                ("写真ライブラリ（保存のみ）", "作成した共有画像を保存する操作をしたときのみ使用します。"),
                ("通知", "端末内で完結するリマインダー（21時の撮影リマインダー等）のみに使用します。"),
            ],
        },
        "sensitive_note": {
            "en": "MY BODY handles photos of your body and optional weight entries. These are sensitive to you, and the app is designed so that they never leave your device: there is no account, no cloud, no upload, and no analytics. The only way a photo leaves the app is when you yourself export or share it.",
            "ja": "MY BODY は体の写真と任意入力の体重を扱います。これらは機微な情報であるため、アプリは「端末から出ない」設計になっています。アカウントなし・クラウドなし・アップロードなし・分析SDKなし。写真がアプリの外に出るのは、あなた自身が書き出し・共有の操作をしたときだけです。",
        },
        "has_iap": True,
        "faq": {
            "en": [
                ("Are my photos uploaded anywhere?", "No. Photos are stored only inside the app's private folder on your device. There is no account and no cloud."),
                ("What happens if I delete the app?", "All photos and records are deleted with it and cannot be recovered. Export anything you want to keep first."),
                ("How do I cancel my subscription?", "Open Settings → your name → Subscriptions on your iPhone, select MY BODY, and tap Cancel."),
                ("How do I restore a purchase?", "Tap “Restore Purchases” in the app while signed in with the same Apple Account."),
            ],
            "ja": [
                ("写真はどこかにアップロードされますか？", "いいえ。写真は端末内のアプリ専用フォルダにのみ保存されます。アカウントもクラウドもありません。"),
                ("アプリを削除するとどうなりますか？", "写真と記録はすべて削除され、復元できません。残したいものは先に書き出してください。"),
                ("サブスクリプションの解約方法は？", "iPhoneの「設定」→ ご自身の名前 →「サブスクリプション」→ MY BODY →「キャンセル」から解約できます。"),
                ("購入の復元方法は？", "同じApple Accountでサインインした状態で、アプリ内の「購入を復元」をタップしてください。"),
            ],
        },
    },
    "popcorn": {
        "name": "Popcorn",
        "accent": "#FFC531",
        "tagline": {
            "en": "A conversation memo app: save what you want to tell someone, organized by person.",
            "ja": "話したいことを「誰に」で整理する会話メモアプリ。",
        },
        "local_data": {
            "en": [
                "Conversation memos (“seeds”) you write",
                "People and groups you create, with optional avatar photos you pick",
                "App settings",
            ],
            "ja": [
                "あなたが書いた会話メモ（タネ）",
                "作成した人・グループと、任意で選んだアバター写真",
                "アプリの設定",
            ],
        },
        "permissions": {
            "en": [
                ("Photo Library", "Used only when you choose a photo as a person's avatar. The photo is copied into the app's private folder and never uploaded."),
                ("Notifications", "Used only for a single local reminder related to your free trial. No push notifications are sent from a server."),
            ],
            "ja": [
                ("写真ライブラリ", "人のアバターに写真を選ぶときのみ使用します。写真は端末内のアプリ専用フォルダに複製され、アップロードされることはありません。"),
                ("通知", "無料トライアルに関する1件の端末内リマインダーのみに使用します。サーバーからのプッシュ通知はありません。"),
            ],
        },
        "has_iap": True,
        "faq": {
            "en": [
                ("Are my memos uploaded anywhere?", "No. Everything is stored in a local database on your device. There is no account and no cloud."),
                ("What happens if I delete the app?", "All memos and people are deleted with it and cannot be recovered."),
                ("How do I cancel my subscription?", "Open Settings → your name → Subscriptions on your iPhone, select Popcorn, and tap Cancel."),
                ("How do I restore a purchase?", "Tap “Restore Purchases” in the app's settings or plan screen while signed in with the same Apple Account."),
            ],
            "ja": [
                ("メモはどこかにアップロードされますか？", "いいえ。すべて端末内のローカルデータベースに保存されます。アカウントもクラウドもありません。"),
                ("アプリを削除するとどうなりますか？", "メモと人の記録はすべて削除され、復元できません。"),
                ("サブスクリプションの解約方法は？", "iPhoneの「設定」→ ご自身の名前 →「サブスクリプション」→ Popcorn →「キャンセル」から解約できます。"),
                ("購入の復元方法は？", "同じApple Accountでサインインした状態で、アプリの設定またはプラン画面の「購入を復元」をタップしてください。"),
            ],
        },
    },
    "punchline": {
        "name": "パンチライン",
        "accent": "#E86A5E",
        "tagline": {
            "en": "Turn a line that struck you into a beautiful shareable card in seconds.",
            "ja": "心に刺さった言葉を、数秒で美しいカードにして共有するアプリ。",
        },
        "local_data": {
            "en": [
                "Quotes and notes you write or paste",
                "Cards you create, and app settings",
            ],
            "ja": [
                "あなたが入力・ペーストした言葉やメモ",
                "作成したカード、アプリの設定",
            ],
        },
        "permissions": {
            "en": [
                ("Photo Library (save only)", "Used only when you choose to save a card image to your photo library."),
                ("Clipboard", "When you copy text elsewhere and open the app, iOS may show a paste banner; the clipboard is read only when you accept the suggestion. Clipboard contents are never transmitted."),
            ],
            "ja": [
                ("写真ライブラリ（保存のみ）", "カード画像を写真に保存する操作をしたときのみ使用します。"),
                ("クリップボード", "他のアプリでコピーした文をアプリで使う際、iOSのペースト提案に同意したときのみ読み取ります。クリップボードの内容が送信されることはありません。"),
            ],
        },
        "has_iap": False,
        "faq": {
            "en": [
                ("Are my quotes uploaded anywhere?", "No. Everything is stored locally on your device. There is no account and no cloud."),
                ("What happens if I delete the app?", "All quotes and cards are deleted with it and cannot be recovered. Save any cards you want to keep to your photo library first."),
                ("Can I share cards that quote other people?", "Cards are for personal use and sharing. Please respect copyright when sharing text written by others."),
            ],
            "ja": [
                ("言葉はどこかにアップロードされますか？", "いいえ。すべて端末内にのみ保存されます。アカウントもクラウドもありません。"),
                ("アプリを削除するとどうなりますか？", "言葉とカードはすべて削除され、復元できません。残したいカードは先に写真に保存してください。"),
                ("他の人の言葉をカードにして共有してもいいですか？", "カードは個人の利用と共有を想定しています。他者の文章を共有する際は著作権にご配慮ください。"),
            ],
        },
    },
}

CSS = """
:root{--fg:#1a1a1a;--bg:#ffffff;--muted:#666;--line:#e5e5e5;--accent:%(accent)s}
@media(prefers-color-scheme:dark){:root{--fg:#e8e8e8;--bg:#111;--muted:#999;--line:#2a2a2a}}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Segoe UI",sans-serif;color:var(--fg);background:var(--bg);line-height:1.75;font-size:16px}
.wrap{max-width:720px;margin:0 auto;padding:48px 24px 96px}
header{margin-bottom:40px}
.app-badge{display:inline-block;font-weight:700;font-size:14px;letter-spacing:.04em;color:var(--bg);background:var(--fg);border-radius:6px;padding:2px 10px;margin-bottom:16px}
.accent-bar{height:4px;width:56px;background:var(--accent);border-radius:2px;margin:12px 0 0}
h1{font-size:28px;line-height:1.3;font-weight:700}
h2{font-size:19px;font-weight:700;margin:40px 0 12px;padding-top:24px;border-top:1px solid var(--line)}
p,li{color:var(--fg)}
ul{padding-left:1.4em;margin:8px 0}
.meta{color:var(--muted);font-size:14px;margin-top:8px}
.lang{float:right;font-size:14px}
.lang a{color:var(--muted);text-decoration:none;border:1px solid var(--line);border-radius:6px;padding:4px 10px}
.lang a:hover{color:var(--fg)}
a{color:inherit}
.note{background:color-mix(in srgb,var(--accent) 12%%,var(--bg));border-left:3px solid var(--accent);padding:12px 16px;border-radius:0 8px 8px 0;margin:16px 0}
footer{margin-top:64px;padding-top:24px;border-top:1px solid var(--line);color:var(--muted);font-size:14px}
footer nav a{margin-right:16px}
dt{font-weight:700;margin-top:16px}
dd{margin-left:0;color:var(--muted)}
"""


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def page(app_id: str, kind: str, lang: str, title: str, body: str) -> str:
    a = APPS[app_id]
    other = "ja" if lang == "en" else "en"
    other_label = "日本語" if lang == "en" else "English"
    # en は kind/ 直下、ja は kind/ja/
    other_href = "ja/" if lang == "en" else "../"
    depth = 2 if lang == "en" else 3
    home = "../" * depth
    css = CSS % {"accent": a["accent"]}
    nav_labels = {
        "en": {"privacy": "Privacy Policy", "terms": "Terms of Use", "support": "Support"},
        "ja": {"privacy": "プライバシーポリシー", "terms": "利用規約", "support": "サポート"},
    }[lang]
    kind_base = "../" if lang == "en" else "../../"

    def nav_href(k: str) -> str:
        suffix = "" if lang == "en" else "ja/"
        return f"{kind_base}{k}/{suffix}"

    nav = " ".join(
        f'<a href="{nav_href(k)}">{esc(v)}</a>' for k, v in nav_labels.items()
    )
    updated = {"en": "Effective date", "ja": "施行日"}[lang]
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} — {esc(a['name'])}</title>
<style>{css}</style>
</head>
<body>
<div class="wrap">
<header>
<div class="lang"><a href="{other_href}">{other_label}</a></div>
<div class="app-badge">{esc(a['name'])}</div>
<h1>{esc(title)}</h1>
<div class="accent-bar"></div>
<p class="meta">{updated}: {EFFECTIVE[lang]}</p>
</header>
{body}
<footer>
<nav>{nav}</nav>
<p style="margin-top:12px">{esc(a['name'])} — {esc(OPERATOR[lang])}<br>
<a href="mailto:{CONTACT}">{CONTACT}</a></p>
</footer>
</div>
</body>
</html>
"""


def privacy_body(app_id: str, lang: str) -> str:
    a = APPS[app_id]
    name = a["name"]
    if lang == "en":
        s = [f"<p>This Privacy Policy explains how {esc(name)} (the “App”), provided by {esc(OPERATOR['en'])}, handles your information.</p>"]
        s.append('<div class="note"><p><strong>Summary: the App collects no personal data.</strong> Everything you create stays on your device. There is no account, no server, no analytics SDK, no advertising SDK, and no tracking.</p></div>')
        s.append("<h2>1. Data stored on your device</h2>")
        s.append("<p>The following data is created by your use of the App and stored <strong>only on your device</strong>. We have no access to it, and it is never transmitted to us or to any third party by the App:</p>")
        s.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in a["local_data"]["en"]) + "</ul>")
        if "sensitive_note" in a:
            s.append(f'<div class="note"><p>{esc(a["sensitive_note"]["en"])}</p></div>')
        s.append("<h2>2. Device permissions</h2><dl>")
        for perm, why in a["permissions"]["en"]:
            s.append(f"<dt>{esc(perm)}</dt><dd>{esc(why)}</dd>")
        s.append("</dl>")
        n = 3
        if a["has_iap"]:
            s.append(f"<h2>{n}. In-app purchases</h2>")
            s.append("<p>The App offers optional subscriptions. Payment is processed entirely by Apple; we never see your payment details. To validate purchases, the App uses <a href=\"https://www.revenuecat.com/privacy\">RevenueCat</a>, which receives a randomly generated anonymous identifier and purchase receipt information. This identifier is not linked to your name, email address, or any other personal information.</p>")
            n += 1
        s.append(f"<h2>{n}. Analytics, advertising, and tracking</h2>")
        s.append("<p>The App contains no analytics SDK, no advertising SDK, and no tracking technology. It does not use the Apple advertising identifier (IDFA) and does not display App Tracking Transparency prompts because there is nothing to track.</p>")
        n += 1
        s.append(f"<h2>{n}. Data retention and deletion</h2>")
        s.append("<p>Because all data lives on your device, you are in full control. Deleting the App permanently deletes its data. We cannot recover it, because we never had it.</p>")
        n += 1
        s.append(f"<h2>{n}. Children's privacy</h2>")
        s.append("<p>The App does not collect personal information from anyone, including children.</p>")
        n += 1
        s.append(f"<h2>{n}. Changes to this policy</h2>")
        s.append("<p>If we change this policy, we will update this page and the effective date above. Material changes will be noted in the App's release notes.</p>")
        n += 1
        s.append(f"<h2>{n}. Contact</h2>")
        s.append(f'<p>For privacy questions, contact <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>')
        return "\n".join(s)
    else:
        s = [f"<p>本プライバシーポリシーは、{esc(OPERATOR['ja'])}が提供する「{esc(name)}」（以下「本アプリ」）における情報の取り扱いを定めるものです。</p>"]
        s.append('<div class="note"><p><strong>要約: 本アプリは個人データを収集しません。</strong>あなたが作成したものはすべて端末内に留まります。アカウントなし・サーバーなし・分析SDKなし・広告SDKなし・トラッキングなし。</p></div>')
        s.append("<h2>1. 端末内に保存されるデータ</h2>")
        s.append("<p>以下のデータは本アプリの利用により作成され、<strong>端末内にのみ</strong>保存されます。開発者はこれらにアクセスできず、本アプリがこれらを開発者や第三者に送信することはありません:</p>")
        s.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in a["local_data"]["ja"]) + "</ul>")
        if "sensitive_note" in a:
            s.append(f'<div class="note"><p>{esc(a["sensitive_note"]["ja"])}</p></div>')
        s.append("<h2>2. 端末の権限</h2><dl>")
        for perm, why in a["permissions"]["ja"]:
            s.append(f"<dt>{esc(perm)}</dt><dd>{esc(why)}</dd>")
        s.append("</dl>")
        n = 3
        if a["has_iap"]:
            s.append(f"<h2>{n}. アプリ内課金</h2>")
            s.append("<p>本アプリは任意のサブスクリプションを提供します。決済はすべてAppleが処理し、開発者があなたの決済情報を知ることはありません。購入の検証には <a href=\"https://www.revenuecat.com/privacy\">RevenueCat</a> を使用しており、ランダムに生成された匿名の識別子と購入レシート情報のみが同社に送信されます。この識別子が氏名・メールアドレス等の個人情報と紐づくことはありません。</p>")
            n += 1
        s.append(f"<h2>{n}. 分析・広告・トラッキング</h2>")
        s.append("<p>本アプリには分析SDK・広告SDK・トラッキング技術は一切含まれていません。広告識別子（IDFA）も使用しないため、App Tracking Transparency の許可ダイアログも表示されません。</p>")
        n += 1
        s.append(f"<h2>{n}. データの保持と削除</h2>")
        s.append("<p>すべてのデータは端末内にあり、完全にあなたの管理下にあります。本アプリを削除するとデータも完全に削除されます。開発者はデータを保有していないため、復元することもできません。</p>")
        n += 1
        s.append(f"<h2>{n}. 子どものプライバシー</h2>")
        s.append("<p>本アプリは、子どもを含むいかなる利用者からも個人情報を収集しません。</p>")
        n += 1
        s.append(f"<h2>{n}. 本ポリシーの変更</h2>")
        s.append("<p>本ポリシーを変更する場合は、本ページと上記の施行日を更新します。重要な変更は本アプリのリリースノートでお知らせします。</p>")
        n += 1
        s.append(f"<h2>{n}. お問い合わせ</h2>")
        s.append(f'<p>プライバシーに関するお問い合わせは <a href="mailto:{CONTACT}">{CONTACT}</a> までご連絡ください。</p>')
        return "\n".join(s)


def terms_body(app_id: str, lang: str) -> str:
    a = APPS[app_id]
    name = a["name"]
    if lang == "en":
        s = [f"<p>These Terms of Use (the “Terms”) govern your use of {esc(name)} (the “App”), provided by {esc(OPERATOR['en'])}. By using the App, you agree to these Terms.</p>"]
        s.append("<h2>1. License</h2>")
        s.append("<p>We grant you a personal, non-exclusive, non-transferable license to use the App on Apple-branded devices that you own or control, in accordance with these Terms and Apple's Media Services Terms and Conditions.</p>")
        s.append("<h2>2. Your content</h2>")
        s.append("<p>Everything you create in the App belongs to you and is stored only on your device. You are responsible for backing up anything you want to keep (for example by exporting or sharing it) before deleting the App or switching devices. You are also responsible for ensuring that content you share outside the App does not infringe the rights of others, including copyright.</p>")
        n = 3
        if a["has_iap"]:
            s.append(f"<h2>{n}. Subscriptions</h2>")
            s.append("<ul>"
                     "<li>The App offers optional auto-renewing subscriptions. Prices are shown in the App before purchase.</li>"
                     "<li>Payment is charged to your Apple Account at confirmation of purchase.</li>"
                     "<li>Subscriptions renew automatically unless cancelled at least 24 hours before the end of the current period.</li>"
                     "<li>If a free trial is offered, any unused portion is forfeited when you purchase a subscription.</li>"
                     "<li>You can manage or cancel subscriptions in your device Settings → your name → Subscriptions.</li>"
                     "<li>Use “Restore Purchases” in the App to restore an active subscription on a new device.</li>"
                     "</ul>")
            n += 1
        s.append(f"<h2>{n}. Prohibited conduct</h2>")
        s.append("<p>You may not reverse engineer, resell, or redistribute the App; use it in violation of applicable law; or use it to create or share content that infringes the rights of others.</p>")
        n += 1
        s.append(f"<h2>{n}. Disclaimer</h2>")
        s.append("<p>The App is provided “as is” without warranties of any kind. To the maximum extent permitted by law, we disclaim all warranties, express or implied, including fitness for a particular purpose. The App is not a medical device and provides no medical, health, or professional advice.</p>")
        n += 1
        s.append(f"<h2>{n}. Limitation of liability</h2>")
        s.append("<p>To the maximum extent permitted by law, we are not liable for any indirect, incidental, or consequential damages arising from your use of the App, including loss of data stored on your device. Nothing in these Terms limits liability that cannot be limited under applicable law.</p>")
        n += 1
        s.append(f"<h2>{n}. Changes</h2>")
        s.append("<p>We may update these Terms by updating this page and the effective date above. Continued use of the App after a change constitutes acceptance.</p>")
        n += 1
        s.append(f"<h2>{n}. Governing law</h2>")
        s.append("<p>These Terms are governed by the laws of Japan. Any disputes shall be subject to the exclusive jurisdiction of the Tokyo District Court as the court of first instance.</p>")
        n += 1
        s.append(f"<h2>{n}. Contact</h2>")
        s.append(f'<p>Questions about these Terms: <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>')
        return "\n".join(s)
    else:
        s = [f"<p>本利用規約（以下「本規約」）は、{esc(OPERATOR['ja'])}が提供する「{esc(name)}」（以下「本アプリ」）の利用条件を定めるものです。本アプリを利用することにより、本規約に同意したものとみなされます。</p>"]
        s.append("<h2>1. 利用許諾</h2>")
        s.append("<p>開発者は、本規約およびAppleのメディアサービス利用規約に従い、あなたが所有または管理するApple製デバイス上で本アプリを利用する、個人的・非独占的・譲渡不能の権利を許諾します。</p>")
        s.append("<h2>2. あなたのコンテンツ</h2>")
        s.append("<p>本アプリ内で作成したものはすべてあなたに帰属し、端末内にのみ保存されます。アプリの削除や機種変更の前に、残したいデータの書き出し・共有等によるバックアップはご自身の責任で行ってください。また、本アプリの外に共有するコンテンツが著作権を含む他者の権利を侵害しないことについても、ご自身の責任となります。</p>")
        n = 3
        if a["has_iap"]:
            s.append(f"<h2>{n}. サブスクリプション</h2>")
            s.append("<ul>"
                     "<li>本アプリは任意の自動更新サブスクリプションを提供します。価格は購入前にアプリ内に表示されます。</li>"
                     "<li>料金は購入確定時にApple Accountに請求されます。</li>"
                     "<li>現在の期間終了の24時間前までに解約しない限り、サブスクリプションは自動更新されます。</li>"
                     "<li>無料トライアルが提供されている場合、サブスクリプション購入時に未使用分は失効します。</li>"
                     "<li>解約・管理は端末の「設定」→ ご自身の名前 →「サブスクリプション」から行えます。</li>"
                     "<li>機種変更時は、アプリ内の「購入を復元」で有効なサブスクリプションを復元できます。</li>"
                     "</ul>")
            n += 1
        s.append(f"<h2>{n}. 禁止事項</h2>")
        s.append("<p>本アプリのリバースエンジニアリング、転売、再配布、法令に違反する利用、他者の権利を侵害するコンテンツの作成・共有への利用を禁止します。</p>")
        n += 1
        s.append(f"<h2>{n}. 免責事項</h2>")
        s.append("<p>本アプリは現状有姿で提供され、明示・黙示を問わずいかなる保証もいたしません。本アプリは医療機器ではなく、医療・健康・専門的助言を提供するものではありません。</p>")
        n += 1
        s.append(f"<h2>{n}. 責任の制限</h2>")
        s.append("<p>法令で認められる最大限の範囲において、開発者は本アプリの利用から生じる間接損害・付随的損害・結果的損害（端末内データの喪失を含む）について責任を負いません。ただし、法令上制限できない責任はこの限りではありません。</p>")
        n += 1
        s.append(f"<h2>{n}. 本規約の変更</h2>")
        s.append("<p>本規約は、本ページと上記の施行日を更新することにより変更できるものとします。変更後に本アプリの利用を継続した場合、変更に同意したものとみなされます。</p>")
        n += 1
        s.append(f"<h2>{n}. 準拠法・管轄</h2>")
        s.append("<p>本規約は日本法に準拠します。本アプリに関する紛争については、東京地方裁判所を第一審の専属的合意管轄裁判所とします。</p>")
        n += 1
        s.append(f"<h2>{n}. お問い合わせ</h2>")
        s.append(f'<p>本規約に関するお問い合わせ: <a href="mailto:{CONTACT}">{CONTACT}</a></p>')
        return "\n".join(s)


def support_body(app_id: str, lang: str) -> str:
    a = APPS[app_id]
    if lang == "en":
        s = [f"<p>{esc(a['tagline']['en'])}</p>"]
        s.append("<h2>Frequently asked questions</h2><dl>")
        for q, ans in a["faq"]["en"]:
            s.append(f"<dt>{esc(q)}</dt><dd>{esc(ans)}</dd>")
        s.append("</dl>")
        s.append("<h2>Contact us</h2>")
        s.append(f'<p>Found a bug, or have a question or feature request? Email <a href="mailto:{CONTACT}">{CONTACT}</a> and we will get back to you as soon as we can. Please include your iOS version and app version if you are reporting a problem.</p>')
        return "\n".join(s)
    else:
        s = [f"<p>{esc(a['tagline']['ja'])}</p>"]
        s.append("<h2>よくある質問</h2><dl>")
        for q, ans in a["faq"]["ja"]:
            s.append(f"<dt>{esc(q)}</dt><dd>{esc(ans)}</dd>")
        s.append("</dl>")
        s.append("<h2>お問い合わせ</h2>")
        s.append(f'<p>不具合の報告・ご質問・ご要望は <a href="mailto:{CONTACT}">{CONTACT}</a> までお送りください。できるだけ早くお返事します。不具合の場合は iOS のバージョンとアプリのバージョンを添えていただけると助かります。</p>')
        return "\n".join(s)


TITLES = {
    "privacy": {"en": "Privacy Policy", "ja": "プライバシーポリシー"},
    "terms": {"en": "Terms of Use", "ja": "利用規約"},
    "support": {"en": "Support", "ja": "サポート"},
}
BODIES = {"privacy": privacy_body, "terms": terms_body, "support": support_body}


def index_page() -> str:
    css = CSS % {"accent": "#555"}
    rows = []
    for app_id, a in APPS.items():
        links = " · ".join(
            f'<a href="{app_id}/{k}/">{TITLES[k]["en"]}</a>' for k in TITLES
        )
        links_ja = " · ".join(
            f'<a href="{app_id}/{k}/ja/">{TITLES[k]["ja"]}</a>' for k in TITLES
        )
        rows.append(
            f"<h2 style=\"border-color:{a['accent']}\">{esc(a['name'])}</h2>"
            f"<p class=\"meta\">{esc(a['tagline']['en'])}</p>"
            f"<p>EN: {links}<br>JA: {links_ja}</p>"
        )
    body = "\n".join(rows)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>fromm — App Legal &amp; Support</title>
<style>{css}</style>
</head>
<body>
<div class="wrap">
<header>
<div class="app-badge">fromm</div>
<h1>Legal &amp; Support</h1>
<div class="accent-bar"></div>
<p class="meta">Privacy policies, terms of use, and support pages for apps by fromm.</p>
</header>
{body}
<footer><p><a href="mailto:{CONTACT}">{CONTACT}</a></p></footer>
</div>
</body>
</html>
"""


def main() -> None:
    count = 0
    for app_id in APPS:
        for kind in TITLES:
            for lang in ("en", "ja"):
                sub = "" if lang == "en" else "ja/"
                out = ROOT / app_id / kind / sub / "index.html"
                out.parent.mkdir(parents=True, exist_ok=True)
                title = TITLES[kind][lang]
                out.write_text(
                    page(app_id, kind, lang, title, BODIES[kind](app_id, lang)),
                    encoding="utf-8",
                )
                count += 1
    (ROOT / "index.html").write_text(index_page(), encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"generated {count} pages + index.html")


if __name__ == "__main__":
    main()
