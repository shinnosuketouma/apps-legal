#!/usr/bin/env python3
"""apps-legal 静的ページジェネレータ。

6アプリ × (privacy / terms / support) × (en / ja) + index.html を生成する。
内容は各アプリの実際の依存関係（package.json / app.json 確認済み）から導出:
  - popcorn 以外: 分析SDK・広告SDK・トラッキングSDKなし。
  - popcorn: 無料の方に AdMob の広告あり（許可した方だけ IDFA を使う）。本文は POPCORN_PRIVACY / POPCORN_TERMS に書く。
    事実の元はアプリのリポジトリ popcorn の docs/spec/04-architecture.md と src/data/ads.ts・src/lib/contact.ts
  - mindset / mybody / popcorn / punchline: アカウントなし・データは端末内のみ（ローカル型）
  - punchline100: Supabase によるアカウント・サーバー保存・公開ページあり（クラウド型）。
    APPS に "cloud" キーを持つアプリは cloud_privacy_body / cloud_terms_body を使う。
  - ps: Supabase にメモ・写真・手紙などを保存し、手紙の生成のために AI 事業者へメモと写真を送る。本文は PS_PRIVACY / PS_TERMS に書く。
    事実の元はアプリのリポジトリ ps の docs/spec/03-data.md と supabase/functions
  - mindset / mybody / popcorn / punchline100 / ps: RevenueCat によるサブスクリプション課金あり
  - punchline: 課金なし（2026-08 時点で未実装のため記載しない）
再生成: python3 scripts/generate.py [アプリのID ...]（省くと全アプリ）
注意: ps のページは HTML を直接直してあり、PS_PRIVACY などより新しい。ps を再生成すると古い内容に戻る（2027-01-01 確認）。
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://shinnosuketouma.github.io/apps-legal"
CONTACT = "support@fromm.love"
EFFECTIVE = {"en": "August 1, 2026", "ja": "2026年8月1日"}
OPERATOR = {"en": "Fromm Inc. (株式会社Fromm)", "ja": "株式会社Fromm"}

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
        "effective": {"en": "January 1, 2027", "ja": "2027年1月1日"},
        "tagline": {
            "en": "A conversation memo app: save what you want to tell someone, organized by person.",
            "ja": "話したいことを「誰に」で整理する会話メモアプリ。",
        },
        "faq": {
            "en": [
                ("Are my memos uploaded anywhere?", "No. Your records are stored only on your device. There is no account and no cloud."),
                ("What happens if I delete the app?", "All of your records are deleted with it. You can restore them only if you have a backup file, so create one first in Settings → Backup & Restore. Deleting the app does not cancel your subscription."),
                ("How do I cancel my subscription?", "Open Settings → your name → Subscriptions on your iPhone, select Popcorn, and tap Cancel."),
                ("How do I restore a purchase?", "Tap “Restore Purchases” in the app's settings or plan screen while signed in with the same Apple Account."),
            ],
            "ja": [
                ("メモはどこかにアップロードされますか？", "いいえ。記録は端末の中だけに保存されます。アカウントもクラウドもありません。"),
                ("アプリを削除するとどうなりますか？", "記録はすべて削除されます。戻せるのはバックアップのファイルがある場合だけなので、先に設定の「バックアップと復元」で作ってください。アプリを削除しても、サブスクリプションは解約されません。"),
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
    "punchline100": {
        "name": "パンチライン（punchline100）",
        "accent": "#D1462F",
        "tagline": {
            "en": "Crystallize your own beliefs into up to 100 sharp lines and publish them as your own book.",
            "ja": "自分の思想を最大100の短い言葉に結晶させ、一冊の公開ページとして世に出すアプリ。",
        },
        "local_data": {
            "en": [
                "Words you write before signing in, and editor drafts in progress (kept on your device until you sign in and merge them)",
                "Your sign-in session token (stored in the device keychain / secure storage)",
                "App settings such as theme and notification preferences",
            ],
            "ja": [
                "サインイン前に書いた言葉と、編集中の下書き（サインインしてマージするまで端末内に保持）",
                "サインインのセッショントークン（端末のキーチェーン／セキュアストレージに保存）",
                "テーマ・通知設定などのアプリの設定",
            ],
        },
        "permissions": {
            "en": [
                ("Photo Library (save only)", "Used only when you choose to save a card image to your photo library."),
                ("Notifications", "Used only for local reminders you schedule (a weekly writing nudge, and a free-trial reminder). No push notifications are sent from a server."),
                ("Clipboard", "Used only when you copy or paste text yourself, for example copying your public page URL. Clipboard contents are never transmitted."),
            ],
            "ja": [
                ("写真ライブラリ（保存のみ）", "カード画像を写真に保存する操作をしたときのみ使用します。"),
                ("通知", "端末内で完結するリマインダー（週1回の追記ナッジ、無料トライアルのお知らせ）のみに使用します。サーバーからのプッシュ通知はありません。"),
                ("クリップボード", "公開ページのURLをコピーするなど、あなた自身がコピー・ペーストの操作をしたときのみ使用します。クリップボードの内容が送信されることはありません。"),
            ],
        },
        "has_iap": True,
        "cloud": {
            # サインイン方法（lib/auth-context.tsx: Apple / Google OAuth / Email OTP）
            "auth": {
                "en": [
                    ("Sign in with Apple", "We receive an Apple-issued user identifier and the email address you choose to share (this may be Apple's private relay address). We never receive your Apple Account password."),
                    ("Sign in with Google", "We receive your Google account's user identifier and email address. We never receive your Google password."),
                    ("Email (one-time code)", "We receive the email address you enter and send a one-time sign-in code to it. There is no password to store."),
                ],
                "ja": [
                    ("Appleでサインイン", "Appleが発行する識別子と、あなたが共有を選んだメールアドレス（Appleのプライベートリレーのアドレスの場合があります）を受け取ります。Apple Accountのパスワードを受け取ることはありません。"),
                    ("Googleでサインイン", "Googleアカウントの識別子とメールアドレスを受け取ります。Googleのパスワードを受け取ることはありません。"),
                    ("メール（ワンタイムコード）", "入力されたメールアドレスを受け取り、そのアドレスに1回限りのサインインコードを送信します。パスワードは保存しません。"),
                ],
            },
            # サーバー（Supabase）に保存されるデータ（supabase/migrations/0001_init.sql）
            "server_data": {
                "en": [
                    "Your account identifier and email address",
                    "Your profile: username (used in your public page URL), display name, tagline, and an avatar image URL if you enter one",
                    "Your book: title, subtitle, cover theme, and whether it is published",
                    "Your chapters and the words (title and body text) you write",
                ],
                "ja": [
                    "アカウントの識別子とメールアドレス",
                    "プロフィール: ユーザー名（公開ページのURLに使われます）・表示名・肩書き・入力した場合はアバター画像のURL",
                    "本: タイトル・サブタイトル・表紙テーマ・公開状態",
                    "作成した章と言葉（タイトルと本文）",
                ],
            },
            # 公開ページ（app/u/[username].tsx + RLS の is_published）
            "public": {
                "en": "Your book is private by default. When you choose to publish it, your profile (username, display name, tagline, avatar) and the contents of your book become readable by anyone who has the URL, without signing in. Public pages may be indexed by search engines and copied or archived by others. Only publish what you are comfortable showing the world, and do not include information you want to keep private. You can unpublish at any time in the app, but we cannot recall copies that others have already made.",
                "ja": "本は既定では非公開です。あなたが公開を選ぶと、プロフィール（ユーザー名・表示名・肩書き・アバター）と本の内容が、URLを知る誰でもサインインせずに閲覧できる状態になります。公開ページは検索エンジンに登録されたり、第三者に複製・保存されたりする可能性があります。世に出してよい内容だけを公開し、知られたくない情報は含めないでください。公開はアプリからいつでも停止できますが、既に第三者が取得した複製まで取り消すことはできません。",
            },
            # 委託先（第三者サービス）
            "processors": {
                "en": [
                    ("Supabase", "Hosts the database and authentication for the App. Your account and book data are stored on Supabase's infrastructure.", "https://supabase.com/privacy"),
                    ("RevenueCat", "Validates in-app purchases. Receives a randomly generated anonymous identifier and purchase receipt information.", "https://www.revenuecat.com/privacy"),
                    ("Apple / Google", "Process sign-in and payment. We never receive your password or payment details.", ""),
                ],
                "ja": [
                    ("Supabase", "本アプリのデータベースと認証をホストしています。アカウントと本のデータは Supabase の基盤上に保存されます。", "https://supabase.com/privacy"),
                    ("RevenueCat", "アプリ内課金の検証に使用します。ランダムに生成された匿名の識別子と購入レシート情報を受け取ります。", "https://www.revenuecat.com/privacy"),
                    ("Apple / Google", "サインインと決済を処理します。開発者があなたのパスワードや決済情報を受け取ることはありません。", ""),
                ],
            },
        },
        "faq": {
            "en": [
                ("Do I need an account?", "No. You can write words without signing in — they are kept on your device. You need an account only to sync across devices and to publish your book."),
                ("Who can see my book?", "Nobody, unless you publish it. A published book and its profile are readable by anyone who has the URL, without signing in."),
                ("How do I make my book private again?", "Open the app's settings and turn publishing off. The public page stops being served, but copies others already saved cannot be recalled."),
                ("How do I delete my account and data?", "Email support@fromm.love from the address on your account. We delete your account and all of its data (profile, book, chapters, words) and confirm when it is done."),
                ("How do I cancel my subscription?", "Subscriptions are managed by Apple. Open Settings → your name → Subscriptions on your iPhone, select the app, and tap Cancel."),
                ("How do I restore a purchase?", "Tap “Restore Purchases” in the app while signed in with the same Apple Account."),
            ],
            "ja": [
                ("アカウントは必要ですか？", "いいえ。サインインしなくても言葉を書けます（端末内に保存されます）。アカウントが必要なのは、複数端末での同期と、本を公開する場合だけです。"),
                ("本は誰が見られますか？", "公開しない限り誰にも見られません。公開した本とプロフィールは、URLを知る誰でもサインインせずに閲覧できます。"),
                ("公開をやめるには？", "アプリの設定で公開をオフにしてください。公開ページの配信は停止しますが、既に第三者が保存した複製を取り消すことはできません。"),
                ("アカウントとデータを削除するには？", "アカウントに登録しているメールアドレスから support@fromm.love までご連絡ください。アカウントとそのすべてのデータ（プロフィール・本・章・言葉）を削除し、完了をお知らせします。"),
                ("サブスクリプションの解約方法は？", "サブスクリプションはAppleが管理しています。iPhoneの「設定」→ ご自身の名前 →「サブスクリプション」→ 本アプリ →「キャンセル」から解約できます。"),
                ("購入の復元方法は？", "同じApple Accountでサインインした状態で、アプリ内の「購入を復元」をタップしてください。"),
            ],
        },
    },
    "ps": {
        "name": "P.S.",
        "accent": "#A33B2E",
        "effective": {"en": "December 26, 2026", "ja": "2026年12月26日"},
        # プライバシーポリシーだけの施行日（利用規約とサポートは上の日付）
        "effective_privacy": {"en": "December 28, 2026", "ja": "2026年12月28日"},
        "tagline": {
            "en": "Write a note at night, and a letter that accepts you just as you are arrives in the morning.",
            "ja": "夜にメモを書くと、翌朝、そのままのあなたを肯定する手紙が届く日記アプリ。",
        },
        "faq": {
            "en": [
                ("Do I need an account?", "No. You can start writing right away. If you connect your Apple Account from My Page → Link account, your notes and letters can be carried over to a new device."),
                ("Will my notes come back on a new device?", "Yes, if you connected your Apple Account on the old device. Connect the same account on the new one. If you never connected an account, notes and letters cannot be brought back; only Premium can be restored."),
                ("Who writes the letters?", "An AI service writes them from your notes and the photos you attached. This is a Premium feature. Letters are not medical or professional advice."),
                ("A letter did not arrive this morning.", "A letter is written only when you are a Premium member, have agreed to how your notes are handled, and wrote a note since the previous cutoff (4:00 AM in your time zone). You can agree from “Receive letters” on the letters screen. It can also be delayed or skipped when something goes wrong on our side."),
                ("How do I cancel my subscription?", "Subscriptions are managed by the store. On iPhone, open Settings → your name → Subscriptions → P.S. → Cancel. You can also open the same screen from the bottom of My Page. Deleting your account does not cancel the subscription."),
                ("How do I restore a purchase?", "On the Premium screen, tap “Restore purchases” while signed in to the store with the same account you purchased with."),
                ("How do I delete my data?", "My Page → Delete account. Your notes, photos, letters, partners, and settings are deleted and cannot be recovered."),
                ("I forgot my passcode.", "Start from the lock screen and verify with your device's own passcode, Face ID, or your connected Apple Account."),
            ],
            "ja": [
                ("アカウントは必要ですか？", "いいえ。すぐに書き始められます。マイページの「アカウント連携」で Apple Account と連携すると、機種を変えてもメモと手紙を引き継げます。"),
                ("機種変更でメモは引き継げますか？", "前の端末で Apple Account と連携していれば引き継げます。新しい端末で同じアカウントと連携してください。連携していなかった場合、メモと手紙は戻せません（Premium だけは「購入を復元」で戻せます）。"),
                ("手紙は誰が書いていますか？", "あなたが書いたメモと添えた写真をもとに、AI が書いています。Premium の機能です。手紙は、医療や専門家の助言ではありません。"),
                ("今朝、手紙が届きませんでした。", "手紙が届くのは、メモの取り扱いに同意した Premium の方が、前回の締め切り（あなたの地域の午前4時）のあとにメモを書いたときです。同意は、手紙の画面の「手紙を受け取る」からできます。不具合などで遅れることや、届かないこともあります。"),
                ("サブスクリプションの解約方法は？", "サブスクリプションはストアが管理しています。iPhone では「設定」→ ご自身の名前 →「サブスクリプション」→ P.S. →「キャンセル」から解約できます。マイページの下の「プランの解約・変更」からも開けます。アカウントを削除しても、サブスクリプションは解約されません。"),
                ("購入の復元方法は？", "購入したときと同じアカウントでストアにサインインした状態で、Premium の画面の「購入を復元」をタップしてください。"),
                ("データを削除するには？", "マイページの「アカウントを削除」から削除できます。メモ・写真・手紙・パートナー・設定が消え、元に戻せません。"),
                ("パスコードを忘れました。", "ロックの画面から、端末のパスコードや Face ID、または連携した Apple Account で本人確認をすると解除できます。"),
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
<p class="meta">{updated}: {a.get(f"effective_{kind}", a.get("effective", EFFECTIVE))[lang]}</p>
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


def cloud_privacy_body(app_id: str, lang: str) -> str:
    """アカウント・サーバー保存・公開ページを持つアプリ用のプライバシーポリシー。"""
    a = APPS[app_id]
    c = a["cloud"]
    name = a["name"]
    if lang == "en":
        s = [f"<p>This Privacy Policy explains how {esc(name)} (the “App”), provided by {esc(OPERATOR['en'])}, handles your information.</p>"]
        s.append('<div class="note"><p><strong>Summary:</strong> you can use the App without an account, and what you write stays on your device. If you sign in, your book is synced to our server so you can use it across devices. Your book is private until you choose to publish it — and once published, it is readable by anyone with the URL. There is no analytics SDK, no advertising SDK, and no tracking.</p></div>')
        s.append("<h2>1. Data stored on your device</h2>")
        s.append("<p>The following data is stored <strong>only on your device</strong> and is not transmitted to us:</p>")
        s.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in a["local_data"]["en"]) + "</ul>")
        s.append("<h2>2. Signing in</h2>")
        s.append("<p>An account is optional. If you create one, we receive the following depending on the method you choose:</p><dl>")
        for method, why in c["auth"]["en"]:
            s.append(f"<dt>{esc(method)}</dt><dd>{esc(why)}</dd>")
        s.append("</dl>")
        s.append("<h2>3. Data stored on our server</h2>")
        s.append("<p>Once you are signed in, the following is stored in our database so that it is available on your devices and, if you publish, on your public page:</p>")
        s.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in c["server_data"]["en"]) + "</ul>")
        s.append("<p>We use this data only to operate the App for you. We do not sell it, and we do not use it for advertising or profiling.</p>")
        s.append("<h2>4. Publishing your book</h2>")
        s.append(f'<div class="note"><p>{esc(c["public"]["en"])}</p></div>')
        s.append("<h2>5. Device permissions</h2><dl>")
        for perm, why in a["permissions"]["en"]:
            s.append(f"<dt>{esc(perm)}</dt><dd>{esc(why)}</dd>")
        s.append("</dl>")
        n = 6
        if a["has_iap"]:
            s.append(f"<h2>{n}. In-app purchases</h2>")
            s.append("<p>The App offers optional subscriptions. Payment is processed entirely by Apple or Google; we never see your payment details. To validate purchases, the App uses RevenueCat, which receives a randomly generated anonymous identifier and purchase receipt information.</p>")
            n += 1
        s.append(f"<h2>{n}. Service providers</h2><dl>")
        for provider, why, url in c["processors"]["en"]:
            link = f' <a href="{url}">{url}</a>' if url else ""
            s.append(f"<dt>{esc(provider)}</dt><dd>{esc(why)}{link}</dd>")
        s.append("</dl>")
        n += 1
        s.append(f"<h2>{n}. Analytics, advertising, and tracking</h2>")
        s.append("<p>The App contains no analytics SDK, no advertising SDK, and no tracking technology. It does not use the Apple advertising identifier (IDFA) and does not display App Tracking Transparency prompts because there is nothing to track.</p>")
        n += 1
        s.append(f"<h2>{n}. Data retention and deletion</h2>")
        s.append("<ul>"
                 "<li>Data you keep on your device is deleted when you delete the App.</li>"
                 "<li>You can unpublish your book at any time in the App, which stops the public page from being served.</li>"
                 "<li>You can delete individual words, chapters, or your whole book in the App at any time.</li>"
                 f'<li>To delete your account and everything stored with it, email <a href="mailto:{CONTACT}">{CONTACT}</a> from the address on your account. We delete it and confirm when it is done.</li>'
                 "<li>We retain server data only while your account exists.</li>"
                 "</ul>")
        n += 1
        s.append(f"<h2>{n}. Children's privacy</h2>")
        s.append("<p>The App is not directed at children under 13, and we do not knowingly collect personal information from them. If you believe a child has created an account, contact us and we will delete it.</p>")
        n += 1
        s.append(f"<h2>{n}. Changes to this policy</h2>")
        s.append("<p>If we change this policy, we will update this page and the effective date above. Material changes will be noted in the App's release notes.</p>")
        n += 1
        s.append(f"<h2>{n}. Contact</h2>")
        s.append(f'<p>For privacy questions, contact <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>')
        return "\n".join(s)
    else:
        s = [f"<p>本プライバシーポリシーは、{esc(OPERATOR['ja'])}が提供する「{esc(name)}」（以下「本アプリ」）における情報の取り扱いを定めるものです。</p>"]
        s.append('<div class="note"><p><strong>要約:</strong> アカウントなしでも利用でき、その場合あなたが書いた言葉は端末内に留まります。サインインすると、複数の端末で使えるように本がサーバーへ同期されます。本はあなたが公開を選ぶまで非公開で、公開後はURLを知る誰でも閲覧できます。分析SDK・広告SDK・トラッキングはありません。</p></div>')
        s.append("<h2>1. 端末内に保存されるデータ</h2>")
        s.append("<p>以下のデータは<strong>端末内にのみ</strong>保存され、開発者に送信されることはありません:</p>")
        s.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in a["local_data"]["ja"]) + "</ul>")
        s.append("<h2>2. サインインについて</h2>")
        s.append("<p>アカウントの作成は任意です。作成する場合、選んだ方法に応じて以下の情報を取得します:</p><dl>")
        for method, why in c["auth"]["ja"]:
            s.append(f"<dt>{esc(method)}</dt><dd>{esc(why)}</dd>")
        s.append("</dl>")
        s.append("<h2>3. サーバーに保存されるデータ</h2>")
        s.append("<p>サインイン後は、複数の端末で利用できるように、また公開した場合は公開ページに表示するために、以下のデータをデータベースに保存します:</p>")
        s.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in c["server_data"]["ja"]) + "</ul>")
        s.append("<p>これらのデータは本アプリをあなたに提供する目的にのみ使用します。販売は行わず、広告やプロファイリングにも使用しません。</p>")
        s.append("<h2>4. 本の公開について</h2>")
        s.append(f'<div class="note"><p>{esc(c["public"]["ja"])}</p></div>')
        s.append("<h2>5. 端末の権限</h2><dl>")
        for perm, why in a["permissions"]["ja"]:
            s.append(f"<dt>{esc(perm)}</dt><dd>{esc(why)}</dd>")
        s.append("</dl>")
        n = 6
        if a["has_iap"]:
            s.append(f"<h2>{n}. アプリ内課金</h2>")
            s.append("<p>本アプリは任意のサブスクリプションを提供します。決済はすべてApple（またはGoogle）が処理し、開発者があなたの決済情報を知ることはありません。購入の検証には RevenueCat を使用しており、ランダムに生成された匿名の識別子と購入レシート情報のみが同社に送信されます。</p>")
            n += 1
        s.append(f"<h2>{n}. 委託先・第三者サービス</h2><dl>")
        for provider, why, url in c["processors"]["ja"]:
            link = f' <a href="{url}">{url}</a>' if url else ""
            s.append(f"<dt>{esc(provider)}</dt><dd>{esc(why)}{link}</dd>")
        s.append("</dl>")
        n += 1
        s.append(f"<h2>{n}. 分析・広告・トラッキング</h2>")
        s.append("<p>本アプリには分析SDK・広告SDK・トラッキング技術は一切含まれていません。広告識別子（IDFA）も使用しないため、App Tracking Transparency の許可ダイアログも表示されません。</p>")
        n += 1
        s.append(f"<h2>{n}. データの保持と削除</h2>")
        s.append("<ul>"
                 "<li>端末内のデータは、本アプリを削除すると一緒に削除されます。</li>"
                 "<li>本の公開はアプリからいつでも停止でき、停止すると公開ページの配信も止まります。</li>"
                 "<li>個々の言葉・章・本そのものは、アプリからいつでも削除できます。</li>"
                 f'<li>アカウントと、それに紐づくすべてのデータの削除をご希望の場合は、アカウントに登録しているメールアドレスから <a href="mailto:{CONTACT}">{CONTACT}</a> までご連絡ください。削除のうえ完了をご連絡します。</li>'
                 "<li>サーバー上のデータは、アカウントが存在する間のみ保持します。</li>"
                 "</ul>")
        n += 1
        s.append(f"<h2>{n}. 子どものプライバシー</h2>")
        s.append("<p>本アプリは13歳未満の子どもを対象としておらず、子どもから意図的に個人情報を収集することはありません。子どもがアカウントを作成したと思われる場合はご連絡ください。削除いたします。</p>")
        n += 1
        s.append(f"<h2>{n}. 本ポリシーの変更</h2>")
        s.append("<p>本ポリシーを変更する場合は、本ページと上記の施行日を更新します。重要な変更は本アプリのリリースノートでお知らせします。</p>")
        n += 1
        s.append(f"<h2>{n}. お問い合わせ</h2>")
        s.append(f'<p>プライバシーに関するお問い合わせは <a href="mailto:{CONTACT}">{CONTACT}</a> までご連絡ください。</p>')
        return "\n".join(s)


def cloud_terms_body(app_id: str, lang: str) -> str:
    """アカウント・公開ページを持つアプリ用の利用規約。"""
    a = APPS[app_id]
    name = a["name"]
    if lang == "en":
        s = [f"<p>These Terms of Use (the “Terms”) govern your use of {esc(name)} (the “App”), provided by {esc(OPERATOR['en'])}. By using the App, you agree to these Terms.</p>"]
        s.append("<h2>1. License</h2>")
        s.append("<p>We grant you a personal, non-exclusive, non-transferable license to use the App on devices that you own or control, in accordance with these Terms and the app store terms that apply to you.</p>")
        s.append("<h2>2. Accounts</h2>")
        s.append("<p>You can use the App without an account. If you create one, you are responsible for the accuracy of the information you provide and for keeping access to your account secure. The App is not intended for children under 13. You may request deletion of your account at any time by emailing us.</p>")
        s.append("<h2>3. Your content</h2>")
        s.append("<p>The words you write are yours. We claim no ownership of them. You grant us only the limited permission needed to operate the App: to store your content, to display it back to you across your devices, and — <strong>only while you choose to publish</strong> — to display it on a public page that anyone with the URL can read. This permission ends when you unpublish or delete the content, except for copies that third parties already made while it was public.</p>")
        s.append("<p>You are responsible for what you write and publish, including that it does not infringe copyright or other rights, and that you have the right to share any information about other people that it contains.</p>")
        s.append("<h2>4. Publishing</h2>")
        s.append("<p>Your book is private by default. Publishing makes your profile and the contents of your book readable by anyone with the URL, without signing in, and it may be indexed by search engines. Publish only what you are willing to show publicly. You can unpublish at any time in the App.</p>")
        s.append("<h2>5. Prohibited conduct</h2>")
        s.append("<p>You may not reverse engineer, resell, or redistribute the App; interfere with or place an unreasonable load on our servers; access other users' data; use the App in violation of applicable law; or publish content that infringes the rights of others or that is unlawful, defamatory, harassing, or hateful.</p>")
        n = 6
        if a["has_iap"]:
            s.append(f"<h2>{n}. Subscriptions</h2>")
            s.append("<ul>"
                     "<li>The App offers optional auto-renewing subscriptions. Prices are shown in the App before purchase.</li>"
                     "<li>Payment is charged to your Apple Account (or Google account) at confirmation of purchase.</li>"
                     "<li>Subscriptions renew automatically unless cancelled at least 24 hours before the end of the current period.</li>"
                     "<li>If a free trial is offered, any unused portion is forfeited when you purchase a subscription.</li>"
                     "<li>You can manage or cancel subscriptions in your device Settings → your name → Subscriptions.</li>"
                     "<li>Use “Restore Purchases” in the App to restore an active subscription on a new device.</li>"
                     "</ul>")
            n += 1
        s.append(f"<h2>{n}. Suspension and removal</h2>")
        s.append("<p>We may unpublish content or suspend an account that violates these Terms or applicable law. Where practical we will tell you why, and you can contact us to respond.</p>")
        n += 1
        s.append(f"<h2>{n}. Disclaimer</h2>")
        s.append("<p>The App is provided “as is” without warranties of any kind. To the maximum extent permitted by law, we disclaim all warranties, express or implied, including fitness for a particular purpose and uninterrupted availability of the service.</p>")
        n += 1
        s.append(f"<h2>{n}. Limitation of liability</h2>")
        s.append("<p>To the maximum extent permitted by law, we are not liable for any indirect, incidental, or consequential damages arising from your use of the App, including loss of content. Please keep your own copy of anything important — the App offers export for this purpose. Nothing in these Terms limits liability that cannot be limited under applicable law.</p>")
        n += 1
        s.append(f"<h2>{n}. Changes to the service</h2>")
        s.append("<p>We may change, suspend, or discontinue the App or any part of it. If we discontinue the service entirely, we will give reasonable advance notice in the App or by email so that you can export your content.</p>")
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
        s.append("<p>開発者は、本規約および適用されるアプリストアの利用規約に従い、あなたが所有または管理するデバイス上で本アプリを利用する、個人的・非独占的・譲渡不能の権利を許諾します。</p>")
        s.append("<h2>2. アカウント</h2>")
        s.append("<p>本アプリはアカウントなしでも利用できます。アカウントを作成する場合、登録情報の正確性と、アカウントへのアクセスを安全に保つことについてはあなたの責任となります。本アプリは13歳未満の方を対象としていません。アカウントの削除は、メールでご連絡いただければいつでも承ります。</p>")
        s.append("<h2>3. あなたのコンテンツ</h2>")
        s.append("<p>あなたが書いた言葉はあなたのものです。開発者がその権利を取得することはありません。開発者は、本アプリを提供するために必要な範囲でのみ利用の許諾を受けます。すなわち、コンテンツを保存すること、あなたの各端末に表示すること、そして<strong>あなたが公開を選んでいる間に限り</strong>、URLを知る誰でも閲覧できる公開ページに表示することです。この許諾は、あなたが公開を停止またはコンテンツを削除した時点で終了します（公開中に第三者が取得した複製を除きます）。</p>")
        s.append("<p>書き込み・公開する内容については、著作権その他の他者の権利を侵害しないこと、および含まれる他人に関する情報を共有する権利があることを含め、あなたの責任となります。</p>")
        s.append("<h2>4. 公開について</h2>")
        s.append("<p>本は既定では非公開です。公開すると、プロフィールと本の内容が、URLを知る誰でもサインインせずに閲覧できる状態になり、検索エンジンに登録される可能性もあります。公開してよい内容のみを公開してください。公開はアプリからいつでも停止できます。</p>")
        s.append("<h2>5. 禁止事項</h2>")
        s.append("<p>本アプリのリバースエンジニアリング、転売、再配布、サーバーへの妨害行為や過度な負荷をかける行為、他の利用者のデータへのアクセス、法令に違反する利用、および他者の権利を侵害する内容・違法な内容・名誉毀損・ハラスメント・差別的な内容の公開を禁止します。</p>")
        n = 6
        if a["has_iap"]:
            s.append(f"<h2>{n}. サブスクリプション</h2>")
            s.append("<ul>"
                     "<li>本アプリは任意の自動更新サブスクリプションを提供します。価格は購入前にアプリ内に表示されます。</li>"
                     "<li>料金は購入確定時にApple Account（またはGoogleアカウント）に請求されます。</li>"
                     "<li>現在の期間終了の24時間前までに解約しない限り、サブスクリプションは自動更新されます。</li>"
                     "<li>無料トライアルが提供されている場合、サブスクリプション購入時に未使用分は失効します。</li>"
                     "<li>解約・管理は端末の「設定」→ ご自身の名前 →「サブスクリプション」から行えます。</li>"
                     "<li>機種変更時は、アプリ内の「購入を復元」で有効なサブスクリプションを復元できます。</li>"
                     "</ul>")
            n += 1
        s.append(f"<h2>{n}. 公開停止・アカウントの停止</h2>")
        s.append("<p>本規約または法令に違反するコンテンツの公開停止、およびアカウントの利用停止を行うことがあります。可能な範囲で理由をお知らせします。異議がある場合はご連絡ください。</p>")
        n += 1
        s.append(f"<h2>{n}. 免責事項</h2>")
        s.append("<p>本アプリは現状有姿で提供され、明示・黙示を問わずいかなる保証もいたしません。サービスが中断なく提供されることも保証しません。</p>")
        n += 1
        s.append(f"<h2>{n}. 責任の制限</h2>")
        s.append("<p>法令で認められる最大限の範囲において、開発者は本アプリの利用から生じる間接損害・付随的損害・結果的損害（コンテンツの喪失を含む）について責任を負いません。大切な内容はご自身でも控えを保管してください（本アプリには書き出し機能があります）。ただし、法令上制限できない責任はこの限りではありません。</p>")
        n += 1
        s.append(f"<h2>{n}. サービスの変更・終了</h2>")
        s.append("<p>開発者は本アプリまたはその一部を変更・停止・終了することがあります。サービスを完全に終了する場合は、コンテンツを書き出せるよう、アプリ内またはメールで相当の事前告知を行います。</p>")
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


# P.S. の本文。(見出し, 本文の HTML) の並び。見出しの番号は自動で付く。先頭の見出しなしの項目は前書き
def ps_sections(sections: list[tuple[str, str]]) -> str:
    out = []
    n = 0
    for heading, body in sections:
        if heading:
            n += 1
            out.append(f"<h2>{n}. {esc(heading)}</h2>")
        out.append(body)
    return "\n".join(out)


PS_MAIL = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'

PS_PRIVACY = {
    "ja": [
        ("", f"""<p>本プライバシーポリシーは、{OPERATOR['ja']}が提供する「P.S.」（以下「本アプリ」）における情報の取り扱いを定めるものです。</p>
<div class="note"><p><strong>要約:</strong> あなたが書いたメモは、機種変更で引き継いだり手紙を届けたりするために、端末と私たちのサーバーに保存されます。Premium で手紙を受け取ることに同意した場合だけ、メモの本文と添えた写真は、手紙を書くために AI の事業者（Anthropic）へ送られます。メモや手紙がほかの利用者に見えることはありません。広告・利用状況の分析・トラッキングはありません。</p></div>"""),
        ("取得する情報", """<p>本アプリのサーバーに、次の情報を保存します。</p>
<dl>
<dt>あなたが書いた物・作った物</dt><dd>メモの本文と日時、メモに添えた写真、手紙の宛名に使う名前、あなたが作ったパートナー（名前・特徴・自由記述）、オリジナルテーマ</dd>
<dt>届いた手紙</dt><dd>手紙の本文と追伸、書いたパートナーの名前、お気に入り、読んだ日時</dd>
<dt>設定</dt><dd>表示言語、タイムゾーン、テーマ、フォント、選んだパートナー、振り返りの通知の時刻と文、AI への送信に同意した内容の版と、最後に同意・取り消しをした日時</dd>
<dt>アカウント</dt><dd>自動で作られる匿名の利用者番号。アカウント連携をした場合は、Apple から受け取る識別子とメールアドレス（非公開を選んだ場合は Apple が作る転送用のアドレス）</dd>
<dt>購入</dt><dd>Premium かどうか、有効期限、購入の確認に使う識別子。クレジットカードなどの決済情報は、私たちには届きません</dd>
<dt>通知の宛先</dt><dd>手紙の通知を許可した場合の、端末への通知の送り先（トークン）と OS の種類</dd>
<dt>お問い合わせ</dt><dd>アプリから送った件名・内容・返信先のメールアドレスと、アプリの版・機種・OS・表示言語</dd>
<dt>接続の記録</dt><dd>サーバーに接続したときの IP アドレスや日時など（下の委託先のサーバーに自動で残ります）</dd>
</dl>
<p>メモ・手紙・設定・写真は、通信がなくても使えるように端末の中にも保存されます。端末のバックアップ（iCloud など）を使っている場合は、その中にも含まれます。</p>
<p>パスコードは端末の中にだけ保存され、私たちには送られません。Face ID や指紋の情報は OS が扱い、本アプリは確認の結果だけを受け取ります。</p>"""),
        ("使う目的", """<ul>
<li>メモ・手紙・設定を保存し、あなたの端末に表示するため</li>
<li>手紙を書いて届けるため、通知を送るため</li>
<li>Premium の購入を確認するため</li>
<li>お問い合わせに答え、不具合を調べて直すため</li>
<li>不正な利用や障害を防ぐため</li>
</ul>
<p>情報を販売することはありません。広告やプロファイリングにも使いません。</p>"""),
        ("手紙と AI について", """<div class="note"><p>Premium の方には、アプリの中で送る内容と送り先を説明し、同意をもらいます。同意した方がメモを書いたときだけ、翌朝の手紙を書くために、次の情報を AI の事業者 <strong>Anthropic</strong>（米国）へ送ります。</p>
<ul>
<li>対象の期間に書いたメモの本文と日時</li>
<li>そのメモに添えた写真（1通につき新しい順に3枚まで）</li>
<li>手紙の宛名（名前）</li>
<li>パートナーの設定（あなたが作ったパートナーの特徴と自由記述を含む）</li>
<li>表示言語</li>
</ul></div>
<p>写真は、AI が短い説明文にしてから手紙の材料にします。説明文は手紙を書くためだけに使い、私たちのサーバーには保存しません。メールアドレスと利用者番号は送りません。Premium でない方と、同意していない方のメモと写真は送りません。同意しなくても、手紙のほかの機能は使えます。</p>
<p>同意は、パートナーを選ぶ画面のいちばん下の「手紙が届くまでと、メモの取り扱い」から、いつでも取り消せます。取り消すと、そのあとメモと写真は AI の事業者へ送られず、新しい手紙は届かなくなります。届いた手紙は残ります。</p>
<p>Anthropic の商用の規約では、送った内容は AI の学習に使われないことになっています。手紙は、AI がメモと写真をもとに自動で書いた文章です。</p>
<p>メモや写真には、ほかの人の個人情報や、AI の事業者に送られて困る内容を入れないようにしてください。</p>"""),
        ("外部のサービスの利用", """<p>本アプリを動かすために、次の種類の外部の事業者を利用し、それぞれの目的に必要な情報だけを渡します。</p>
<ul>
<li>データの保存とログイン</li>
<li>手紙の作成（AI。3 章のとおり）</li>
<li>購入の確認と決済</li>
<li>通知の送信、アプリの更新とフォントの配信</li>
<li>お問い合わせの受付と管理</li>
</ul>
<p>これらの事業者には、米国など日本の外で情報を扱う事業者が含まれます。</p>
<p>上の場合と、法令にもとづく場合を除いて、あなたの同意なく情報を第三者に渡すことはありません。</p>"""),
        ("端末の権限", """<dl>
<dt>カメラ・写真</dt><dd>メモに写真を添えるとき、写真やシェア用の画像を端末に保存するときだけ使います。</dd>
<dt>通知</dt><dd>振り返りの通知（端末の中だけで動きます）と、手紙が届いた通知に使います。</dd>
<dt>Face ID・指紋</dt><dd>パスコードの代わりにロックを解除するために使います。</dd>
</dl>"""),
        ("分析・広告・トラッキング", "<p>本アプリには、利用状況の分析、広告、トラッキングの仕組みは入っていません。広告識別子（IDFA）も使いません。</p>"),
        ("保存する期間と削除", f"""<ul>
<li>メモはアプリの中で消せます。消すと、サーバーからもすぐに消えます。そのメモをもとに書かれた手紙は残ります。</li>
<li>マイページの「アカウントを削除」で、メモ・写真・手紙・パートナー・設定をサーバーと端末から消せます。元に戻すことはできません。</li>
<li>アカウント連携をしていない方がログアウトしたときも、同じようにサーバーのデータを消します。</li>
<li>アプリを端末から消しただけでは、サーバーのデータは消えません。先に「アカウントを削除」を行ってください。</li>
<li>お問い合わせは、受け取ってから1年で消します。アカウントを削除した場合は、利用者番号との結び付きだけを外し、返信のために1年まで残します。メールで受け取った控えは、対応に必要な間だけ残します。</li>
<li>手紙を作った処理の記録（日時や成否。本文は含みません）は、90日で消します。</li>
</ul>
<p>自分の情報の開示・訂正・削除などを求める場合は、{PS_MAIL} までご連絡ください。ご本人であることを確かめたうえで対応します。</p>"""),
        ("安全のための対策", "<p>通信は暗号化し、サーバーのデータは本人だけが読めるように制限しています。メモや手紙の本文を、動作の記録（ログ）に残しません。運営者は、お問い合わせへの対応や障害の復旧に必要な場合を除き、メモや手紙の内容を見ません。</p>"),
        ("子どものプライバシー", "<p>本アプリは13歳未満の方を対象としていません。13歳未満の方の情報を取得したと分かった場合は、削除します。</p>"),
        ("本ポリシーの変更", "<p>本ポリシーを変更する場合は、本ページと上記の施行日を更新します。重要な変更は、アプリの中かリリースノートでお知らせします。</p>"),
        ("お問い合わせ", f"<p>アプリのマイページの「お問い合わせ」か、{PS_MAIL} までご連絡ください。</p>"),
    ],
    "en": [
        ("", f"""<p>This Privacy Policy explains how P.S. (the “App”), provided by {OPERATOR['en']}, handles your information.</p>
<div class="note"><p><strong>Summary:</strong> The notes you write are stored on your device and on our server, so that they can move to a new device and so that letters can be delivered. Only if you have Premium and agree to receive letters, the text of your notes and the photos attached to them are sent to an AI provider (Anthropic) to write them. Your notes and letters are never visible to other users. There is no advertising, no usage analytics, and no tracking.</p></div>"""),
        ("Information we collect", """<p>We store the following on our server.</p>
<dl>
<dt>What you write and create</dt><dd>The text and time of your notes, photos you attach, the name your letters are addressed to, partners you create (name, traits, free text), and original themes</dd>
<dt>Letters you receive</dt><dd>The text and postscript, the name of the partner who wrote it, favorites, and when you read it</dd>
<dt>Settings</dt><dd>Display language, time zone, theme, font, chosen partner, the time and text of your reminders, the version of the AI sharing terms you agreed to, and when you last agreed or withdrew</dd>
<dt>Account</dt><dd>An anonymous user ID created automatically. If you connect an account, the identifier and email address we receive from Apple (a relay address if you choose to hide yours)</dd>
<dt>Purchases</dt><dd>Whether you have Premium, its expiry date, and an identifier used to verify it. We never receive your card or other payment details</dd>
<dt>Notification address</dt><dd>If you allow letter notifications, the push token and OS type of your device</dd>
<dt>Inquiries</dt><dd>The subject, message, and reply-to email you send from the App, with your app version, device model, OS version, and display language</dd>
<dt>Connection records</dt><dd>Your IP address, the time of access, and similar data, recorded automatically by the servers of the providers listed below</dd>
</dl>
<p>Notes, letters, settings, and photos are also stored on your device so that the App works offline. If you use device backups such as iCloud, they are included there.</p>
<p>Your passcode is stored only on your device and is never sent to us. Face ID and fingerprint data are handled by the OS; the App only receives the result.</p>"""),
        ("How we use it", """<ul>
<li>To store your notes, letters, and settings and show them on your devices</li>
<li>To write and deliver letters, and to send notifications</li>
<li>To verify Premium purchases</li>
<li>To answer inquiries and to investigate and fix problems</li>
<li>To prevent abuse and outages</li>
</ul>
<p>We do not sell your information, and we do not use it for advertising or profiling.</p>"""),
        ("Letters and AI", """<div class="note"><p>If you have Premium, the App explains what is sent and to whom, and asks for your consent. Only if you have agreed and write a note, the following is sent to the AI provider <strong>Anthropic</strong> (United States) to write the next morning's letter.</p>
<ul>
<li>The text and time of the notes written in the relevant period</li>
<li>Photos attached to those notes (up to the 3 most recent per letter)</li>
<li>The name the letter is addressed to</li>
<li>Your partner's settings (including the traits and free text of a partner you created)</li>
<li>Your display language</li>
</ul></div>
<p>AI first turns each photo into a short description, which is used only to write the letter and is not stored on our server. Your email address and your user ID are not sent. Notes and photos of people who do not have Premium, or who have not agreed, are not sent. You can use everything except letters without agreeing.</p>
<p>You can withdraw your consent at any time from “How letters are written and how notes are handled” at the bottom of the screen where you choose a partner. After that, your notes and photos are no longer sent to the AI provider and you will not receive new letters. Letters you have already received will stay.</p>
<p>Under Anthropic's commercial terms, what we send is not used to train AI models. Letters are written automatically by AI based on your notes and photos.</p>
<p>Please do not write other people's personal information, or anything you would not want sent to an AI provider, in your notes or photos.</p>"""),
        ("Use of external services", """<p>To run the App, we use the following types of external service providers, and give each only the information needed for its purpose.</p>
<ul>
<li>Data storage and sign-in</li>
<li>Writing letters (AI, as described in section 3)</li>
<li>Verifying purchases and processing payments</li>
<li>Sending notifications, and delivering app updates and fonts</li>
<li>Receiving and managing inquiries</li>
</ul>
<p>Some of these providers handle information outside Japan, including in the United States.</p>
<p>Except as described above or as required by law, we do not provide your information to third parties without your consent.</p>"""),
        ("Device permissions", """<dl>
<dt>Camera and photos</dt><dd>Used only when you attach a photo to a note, or save a photo or share image to your device.</dd>
<dt>Notifications</dt><dd>Used for reminders (which run only on your device) and to tell you that a letter has arrived.</dd>
<dt>Face ID and fingerprint</dt><dd>Used to unlock the App instead of the passcode.</dd>
</dl>"""),
        ("Analytics, advertising, and tracking", "<p>The App contains no usage analytics, no advertising, and no tracking technology. It does not use the advertising identifier (IDFA).</p>"),
        ("Retention and deletion", f"""<ul>
<li>You can delete notes in the App. They are removed from our server right away. Letters already written from a deleted note remain.</li>
<li>My Page → Delete account removes your notes, photos, letters, partners, and settings from our server and your device. This cannot be undone.</li>
<li>If you log out without having connected an account, your data on our server is deleted in the same way.</li>
<li>Removing the App from your device does not delete the data on our server. Please use “Delete account” first.</li>
<li>Inquiries are deleted one year after we receive them. If you delete your account, we remove the link to your user ID and keep the inquiry for up to one year so that we can reply. Copies received by email are kept only as long as needed to respond.</li>
<li>Records of letter processing (times and results, without any text) are deleted after 90 days.</li>
</ul>
<p>To request access to, correction of, or deletion of your information, contact {PS_MAIL}. We will respond after confirming your identity.</p>"""),
        ("Security", "<p>Communication is encrypted, and data on our server is restricted so that only you can read it. We do not record the text of notes or letters in logs. We do not look at the content of your notes or letters except where necessary to answer your inquiry or recover from a failure.</p>"),
        ("Children's privacy", "<p>The App is not directed at children under 13. If we learn that we have collected information from a child under 13, we will delete it.</p>"),
        ("Changes to this policy", "<p>If we change this policy, we will update this page and the effective date above. Material changes will be announced in the App or its release notes.</p>"),
        ("Contact", f"<p>Use “Contact us” on My Page in the App, or email {PS_MAIL}.</p>"),
    ],
}

PS_TERMS = {
    "ja": [
        ("", f"<p>本利用規約（以下「本規約」）は、{OPERATOR['ja']}が提供する「P.S.」（以下「本アプリ」）の利用条件を定めるものです。本アプリを利用することにより、本規約に同意したものとみなされます。</p>"),
        ("利用許諾", "<p>開発者は、本規約および適用されるアプリストアの利用規約に従い、あなたが所有または管理するデバイス上で本アプリを利用する、個人的・非独占的・譲渡不能の権利を許諾します。</p>"),
        ("アカウント", "<p>本アプリは登録なしで利用できます。アカウント連携をしていない場合、機種変更・アプリの削除・ログアウトのあとに、メモや手紙を戻すことはできません。連携したアカウントとパスコードの管理は、あなたの責任となります。本アプリは13歳未満の方を対象としていません。</p>"),
        ("あなたのコンテンツ", '<p>あなたが書いたメモや添えた写真は、あなたのものです。開発者がその権利を取得することはありません。開発者は、本アプリを提供するために必要な範囲（保存、あなたの端末への表示、手紙の作成のための AI 事業者への送信）でのみ取り扱います。詳しくは<a href="../../privacy/ja/">プライバシーポリシー</a>をご覧ください。</p>\n<p>書く内容やシェアする画像が、他者の権利を侵害しないことについては、あなたの責任となります。</p>'),
        ("手紙について", '<div class="note"><p>手紙は、あなたのメモをもとに AI が自動で書いた文章です。人が書いた物ではなく、内容が正しいことや、あなたの状況に合うことは保証しません。</p><p>本アプリは医療・心理療法・緊急時の支援を提供するものではありません。心や体のことで困っているときは、医療機関や専門の相談窓口にご相談ください。緊急のときは、お住まいの地域の緊急通報先へ連絡してください。</p></div>\n<p>手紙は、メモが無い日や不具合があったときには届きません。届く時刻が遅れることもあります。届いた手紙は、個人的な範囲で自由にお使いいただけます。</p>'),
        ("サブスクリプション（Premium）", """<ul>
<li>本アプリは任意の自動更新サブスクリプションを提供します。内容・期間・価格は、購入前にアプリ内に表示されます。</li>
<li>料金は購入確定時に Apple Account（または Google アカウント）に請求されます。</li>
<li>現在の期間が終わる24時間前までに解約しない限り、サブスクリプションは自動で更新されます。</li>
<li>無料トライアルがある場合、期間が終わると有料の期間が自動で始まります。トライアル中に購入した場合、残りの期間は失効します。</li>
<li>解約・管理は、端末の「設定」→ ご自身の名前 →「サブスクリプション」か、マイページの「プランの解約・変更」から行えます。アプリやアカウントを削除しても、解約されません。</li>
<li>機種変更のときは、「購入を復元」で有効なサブスクリプションを戻せます。</li>
<li>返金は、各ストアの決まりに従います。</li>
<li>Premium が終わると、届いた手紙は読めなくなり、限定のテーマ・フォントなどは使えなくなります。データは消えず、再開すると元に戻ります。</li>
</ul>"""),
        ("禁止事項", "<p>本アプリのリバースエンジニアリング、転売、再配布、サーバーへの妨害行為や過度な負荷をかける行為、他の利用者のデータへのアクセス、法令に違反する利用、および他者の権利を侵害する利用を禁止します。これらに当たる場合、利用を制限することがあります。</p>"),
        ("免責事項", "<p>本アプリは現状有姿で提供され、明示・黙示を問わずいかなる保証もいたしません。サービスが中断なく提供されることも保証しません。</p>"),
        ("責任の制限", "<p>法令で認められる最大限の範囲において、開発者は本アプリの利用から生じる間接損害・付随的損害・結果的損害（メモや手紙の喪失を含む）について責任を負いません。大切な内容は、ご自身でも控えを保管してください。ただし、開発者の故意または重大な過失による場合など、法令上制限できない責任はこの限りではありません。</p>"),
        ("サービスの変更・終了", "<p>開発者は本アプリまたはその一部を変更・停止・終了することがあります。サービスを完全に終了する場合は、メモを控えられるよう、アプリ内などで相当の事前告知を行います。</p>"),
        ("本規約の変更", "<p>本規約は、本ページと上記の施行日を更新することにより変更できるものとします。重要な変更は、アプリの中かリリースノートで事前にお知らせします。変更後に本アプリの利用を継続した場合、変更に同意したものとみなされます。</p>"),
        ("準拠法・管轄", "<p>本規約は日本法に準拠します。本アプリに関する紛争については、東京地方裁判所を第一審の専属的合意管轄裁判所とします。</p>"),
        ("お問い合わせ", f"<p>本規約に関するお問い合わせ: アプリのマイページの「お問い合わせ」、または {PS_MAIL}</p>"),
    ],
    "en": [
        ("", f"<p>These Terms of Use (the “Terms”) govern your use of P.S. (the “App”), provided by {OPERATOR['en']}. By using the App, you agree to these Terms.</p>"),
        ("License", "<p>We grant you a personal, non-exclusive, non-transferable license to use the App on devices that you own or control, in accordance with these Terms and the app store terms that apply to you.</p>"),
        ("Accounts", "<p>You can use the App without registering. If you have not connected an account, your notes and letters cannot be recovered after you change devices, delete the App, or log out. You are responsible for managing your connected account and your passcode. The App is not intended for children under 13.</p>"),
        ("Your content", '<p>The notes you write and the photos you attach are yours. We claim no ownership of them. We handle them only as needed to provide the App: storing them, showing them on your devices, and sending notes and photos to an AI provider to write letters. See the <a href="../privacy/">Privacy Policy</a> for details.</p>\n<p>You are responsible for ensuring that what you write and the images you share do not infringe the rights of others.</p>'),
        ("Letters", '<div class="note"><p>Letters are written automatically by AI based on your notes and photos. They are not written by a person, and we do not guarantee that they are accurate or suited to your situation.</p><p>The App does not provide medical care, psychotherapy, or emergency support. If you are struggling with your mental or physical health, please contact a medical institution or a professional support line. In an emergency, contact your local emergency number.</p></div>\n<p>No letter arrives on days without notes or when a failure occurs, and delivery may be delayed. You may freely use the letters you receive for personal purposes.</p>'),
        ("Subscriptions (Premium)", """<ul>
<li>The App offers optional auto-renewing subscriptions. The features, period, and price are shown in the App before purchase.</li>
<li>Payment is charged to your Apple Account (or Google account) at confirmation of purchase.</li>
<li>Subscriptions renew automatically unless cancelled at least 24 hours before the end of the current period.</li>
<li>If a free trial is offered, a paid period begins automatically when it ends. Any unused portion is forfeited if you purchase during the trial.</li>
<li>You can manage or cancel in your device Settings → your name → Subscriptions, or from the bottom of My Page. Deleting the App or your account does not cancel a subscription.</li>
<li>Use “Restore purchases” to restore an active subscription on a new device.</li>
<li>Refunds follow the rules of each store.</li>
<li>When Premium ends, letters you received can no longer be read, and Premium themes, fonts, and other features become unavailable. The data is not deleted and returns when you resubscribe.</li>
</ul>"""),
        ("Prohibited conduct", "<p>You may not reverse engineer, resell, or redistribute the App; interfere with or place an unreasonable load on our servers; access other users' data; use the App in violation of applicable law; or infringe the rights of others. We may restrict your use if you do so.</p>"),
        ("Disclaimer", "<p>The App is provided “as is” without warranties of any kind. To the maximum extent permitted by law, we disclaim all warranties, express or implied, including fitness for a particular purpose and uninterrupted availability of the service.</p>"),
        ("Limitation of liability", "<p>To the maximum extent permitted by law, we are not liable for any indirect, incidental, or consequential damages arising from your use of the App, including loss of notes or letters. Please keep your own copy of anything important. Nothing in these Terms limits liability that cannot be limited under applicable law, such as liability for our willful misconduct or gross negligence.</p>"),
        ("Changes to the service", "<p>We may change, suspend, or discontinue the App or any part of it. If we discontinue the service entirely, we will give reasonable advance notice in the App or by similar means so that you can keep a copy of your notes.</p>"),
        ("Changes to these Terms", "<p>We may update these Terms by updating this page and the effective date above. Material changes will be announced in advance in the App or its release notes. Continued use of the App after a change constitutes acceptance.</p>"),
        ("Governing law", "<p>These Terms are governed by the laws of Japan. Any disputes shall be subject to the exclusive jurisdiction of the Tokyo District Court as the court of first instance.</p>"),
        ("Contact", f"<p>Questions about these Terms: use “Contact us” on My Page in the App, or email {PS_MAIL}.</p>"),
    ],
}


POPCORN_PRIVACY = {
    "ja": [
        ("", f"""<p>本プライバシーポリシーは、{OPERATOR['ja']}が提供する「Popcorn」（以下「本アプリ」）における情報の取り扱いを定めるものです。</p>
<div class="note"><p><strong>要約:</strong> 友だちの名前・写真・メモなどの記録は、あなたの端末の中だけに保存され、私たちが見ることはありません。無料でお使いの方には Google の広告を表示し、そのために端末の情報などが Google へ送られます。Popcorn Pro の方には広告を表示しません。</p></div>"""),
        ("端末の中だけに保存する情報", """<ul>
<li>友だちの名前・写真・誕生日などのプロフィールと、グループ</li>
<li>会話のタネ、やりたいこと、メモ</li>
<li>本アプリの設定</li>
</ul>
<p>これらを私たちのサーバーや広告の事業者へ送ることはありません。端末のバックアップ（iCloud など）や機種変更の引き継ぎを使うと、その中に含まれることがあります。その扱いは Apple の定めに従います。</p>
<p>あなたが作ったバックアップや書き出しのファイルには、名前やメモなどがそのまま入っています（バックアップには写真も入ります）。保存先や渡す相手にご注意ください。</p>"""),
        ("端末の外へ送る情報", """<dl>
<dt>広告（無料でお使いの方だけ）</dt><dd>広告の表示、効果の測定、不正の防止のため、Google の広告サービス「AdMob」が、IP アドレス（おおよその場所の推定に使われることがあります）、端末の情報、広告の表示や操作の記録などを受け取ります</dd>
<dt>購入</dt><dd>Popcorn Pro の購入を確かめるため、課金の管理サービス「RevenueCat」が、自動で作られる匿名の番号、購入の記録、端末やアプリの情報を受け取ります。支払いは Apple が処理し、カード番号などの決済情報は私たちには届きません</dd>
<dt>お問い合わせ</dt><dd>アプリから送った件名・内容・返信先のメールアドレスと、受付番号、アプリと OS の版、表示言語。回答、不具合の調査、本アプリの改善に使います</dd>
<dt>接続の情報</dt><dd>上の通信、アプリの更新の確認、Web ページの表示のときの IP アドレスなど。お問い合わせでは、短い時間に大量に送られるのを防ぐためにも使います</dd>
</dl>
<p>お問い合わせには、友だちの個人情報など、不要な情報を書かないでください。</p>"""),
        ("広告とトラッキング", """<p>端末の確認画面でトラッキングを許可した場合だけ、広告識別子（IDFA）も使われ、あなたの興味に合わせた広告が表示されることがあります。許可しない場合は、個人に合わせない広告を Google に求めます。許可は、端末の「設定」→「プライバシーとセキュリティ」→「トラッキング」でいつでも変えられます。</p>
<p>同意が必要な地域では、広告を表示する前に同意を確認します。同意は、本アプリの設定からいつでも変えられます。</p>
<p>Google での取り扱い: <a href="https://policies.google.com/technologies/partner-sites">Google のサービスを使用するサイトやアプリから収集した情報の Google による使用</a></p>"""),
        ("外部のサービスの利用", """<p>本アプリを動かすために、次の事業者を利用します。</p>
<ul>
<li>広告: Google（AdMob）</li>
<li>購入の確認と決済: Apple、<a href="https://www.revenuecat.com/privacy">RevenueCat</a></li>
<li>アプリの更新: Expo</li>
<li>お問い合わせの受付と管理: Cloudflare、Discord</li>
</ul>
<p>これらの事業者は、米国など日本の外で情報を扱うことがあります。</p>
<p>上の場合と、法令にもとづく場合を除いて、あなたの同意なく情報を第三者に渡すことはありません。</p>"""),
        ("端末の権限", """<dl>
<dt>写真</dt><dd>あなたが選んだ写真を、友だちやグループのアイコンにするために使います。写真は端末の中に保存され、アップロードされることはありません。</dd>
<dt>通知</dt><dd>無料トライアルが終わる前のお知らせに使います。端末の中だけで動き、サーバーからの通知はありません。</dd>
<dt>トラッキング</dt><dd>あなたの興味に合わせた広告を表示するために使います。</dd>
</dl>
<p>どれも、許可しなくても本アプリを使えます。</p>"""),
        ("保存する期間と削除", f"""<ul>
<li>端末の中の記録は、本アプリの設定の「すべての記録を削除」か、本アプリの削除で消せます。元に戻すことはできません。作ったバックアップや書き出しのファイルは、ご自身で消してください。</li>
<li>お問い合わせは、受け取ってから1年で消します。大量の送信を防ぐために、送り元の IP アドレスを読み取れない形に変えて数え、2日で消します。</li>
<li>外部の事業者が受け取った情報の保存期間は、それぞれの事業者の定めに従います。</li>
</ul>
<p>自分の情報の開示・訂正・削除などを求める場合は、{PS_MAIL} までご連絡ください。ご本人であることを確かめたうえで対応します。</p>"""),
        ("子どものプライバシー", "<p>本アプリは13歳未満の方を対象としていません。13歳未満の方の情報を受け取ったと分かった場合は、削除します。</p>"),
        ("本ポリシーの変更", "<p>本ポリシーを変更する場合は、本ページと上記の施行日を更新します。重要な変更は、アプリの中かリリースノートでお知らせします。</p>"),
        ("お問い合わせ", f"<p>{OPERATOR['ja']}<br>アプリの設定の「お問い合わせ」か、{PS_MAIL} までご連絡ください。</p>"),
    ],
    "en": [
        ("", f"""<p>This Privacy Policy explains how Popcorn (the “App”), provided by {OPERATOR['en']}, handles your information.</p>
<div class="note"><p><strong>Summary:</strong> Your records, such as your friends' names, photos, and notes, are stored only on your device, and we cannot see them. If you use the App for free, we show ads from Google, and device information is sent to Google for that purpose. Popcorn Pro members do not see ads.</p></div>"""),
        ("Information stored only on your device", """<ul>
<li>Your friends' names, photos, birthdays, and other profile details, and your groups</li>
<li>Conversation topics, things you want to do, and notes</li>
<li>App settings</li>
</ul>
<p>We never send these to our servers or to advertising providers. If you use device backups (such as iCloud) or transfer data to a new device, they may be included, and Apple's terms apply to that data.</p>
<p>Backup and export files that you create contain names, notes, and other records as they are (backups also contain photos). Please be careful about where you save them and whom you give them to.</p>"""),
        ("Information sent from your device", """<dl>
<dt>Advertising (free users only)</dt><dd>To show ads, measure their performance, and prevent fraud, Google's advertising service AdMob receives your IP address (which may be used to estimate your general location), device information, and records of ad views and interactions</dd>
<dt>Purchases</dt><dd>To verify Popcorn Pro purchases, RevenueCat, a subscription management service, receives an automatically generated anonymous ID, purchase records, and device and app information. Apple processes payments, and we never receive your card number or other payment details</dd>
<dt>Inquiries</dt><dd>The subject, message, and reply email address you send from the App, with a reference number, the app and OS versions, and your display language. We use these to reply, investigate problems, and improve the App</dd>
<dt>Connection data</dt><dd>Your IP address and similar data when the App communicates as described above, checks for app updates, or shows web pages. For inquiries, it is also used to prevent large numbers of requests in a short time</dd>
</dl>
<p>Please do not include unnecessary information in inquiries, such as your friends' personal information.</p>"""),
        ("Advertising and tracking", """<p>Only if you allow tracking when your device asks, the advertising identifier (IDFA) is also used, and you may see ads based on your interests. If you do not allow it, we ask Google for non-personalized ads. You can change this at any time in your device Settings → Privacy &amp; Security → Tracking.</p>
<p>In regions where consent is required, we ask for it before showing ads. You can change your choice at any time in the App's settings.</p>
<p>How Google handles this data: <a href="https://policies.google.com/technologies/partner-sites">How Google uses information from sites or apps that use its services</a></p>"""),
        ("External services", """<p>We use the following providers to run the App.</p>
<ul>
<li>Advertising: Google (AdMob)</li>
<li>Purchase verification and payment: Apple, <a href="https://www.revenuecat.com/privacy">RevenueCat</a></li>
<li>App updates: Expo</li>
<li>Receiving and managing inquiries: Cloudflare, Discord</li>
</ul>
<p>These providers may handle information outside Japan, including in the United States.</p>
<p>Except as described above or as required by law, we do not provide your information to third parties without your consent.</p>"""),
        ("Device permissions", """<dl>
<dt>Photos</dt><dd>Used to set a photo you choose as the icon of a friend or group. Photos are stored on your device and never uploaded.</dd>
<dt>Notifications</dt><dd>Used to remind you before your free trial ends. This works only on your device, and no notifications are sent from a server.</dd>
<dt>Tracking</dt><dd>Used to show ads based on your interests.</dd>
</dl>
<p>You can use the App without allowing any of these.</p>"""),
        ("Retention and deletion", f"""<ul>
<li>You can delete the records on your device with “Delete All Data” in the App's settings or by deleting the App. This cannot be undone. Please delete any backup or export files yourself.</li>
<li>Inquiries are deleted one year after we receive them. To prevent mass sending, we count the IP address an inquiry came from in an unreadable form and delete it within 2 days.</li>
<li>Information received by external providers is kept according to each provider's terms.</li>
</ul>
<p>To request access to, correction of, or deletion of your information, contact {PS_MAIL}. We will respond after confirming your identity.</p>"""),
        ("Children's privacy", "<p>The App is not intended for children under 13. If we learn that we have received information from a child under 13, we will delete it.</p>"),
        ("Changes to this policy", "<p>If we change this policy, we will update this page and the effective date above. Material changes will be announced in the App or its release notes.</p>"),
        ("Contact", f"<p>{OPERATOR['en']}<br>Use “Contact Us” in the App's settings, or email {PS_MAIL}.</p>"),
    ],
}

POPCORN_TERMS = {
    "ja": [
        ("", f"<p>本利用規約（以下「本規約」）は、{OPERATOR['ja']}が提供する「Popcorn」（以下「本アプリ」）の利用条件を定めるものです。本アプリを利用することにより、本規約に同意したものとみなされます。</p>"),
        ("利用許諾", "<p>開発者は、本規約および Apple の App Store の利用規約に従い、あなたが所有または管理する Apple 製デバイス上で本アプリを利用する、個人的・非独占的・譲渡不能の権利を許諾します。本アプリは13歳未満の方を対象としていません。未成年の方は、保護者の同意を得てご利用ください。</p>"),
        ("あなたの記録とバックアップ", """<ul>
<li>あなたが書いた内容は、あなたのものです。開発者がその権利を取得することはありません。</li>
<li>記録は端末の中だけに保存されます。本アプリの削除、端末の故障や紛失などで失われた記録を、開発者が復元することはできません。大切な記録は、本アプリのバックアップなどで保存してください。</li>
<li>友だちなど、ほかの方の情報を書いたり、ファイルを渡したりするときは、その方のプライバシーにご配慮ください。</li>
</ul>"""),
        ("サブスクリプション（Popcorn Pro）", """<ul>
<li>本アプリは任意の自動更新サブスクリプションを提供します。内容・期間・価格は、購入前にアプリ内に表示されます。</li>
<li>料金は購入確定時に Apple Account に請求されます。無料トライアルがある場合は、トライアルの終了時に請求されます。</li>
<li>現在の期間（無料トライアルを含む）が終わる24時間前までに解約しない限り、サブスクリプションは自動で更新され、料金が請求されます。</li>
<li>解約・管理は、端末の「設定」→ ご自身の名前 →「サブスクリプション」から行えます。本アプリを削除しても、解約されません。</li>
<li>機種変更のときは、「購入を復元」で有効なサブスクリプションを戻せます。</li>
<li>返金は、Apple の決まりに従います。</li>
<li>Popcorn Pro が終わっても、それまでの記録は消えません。</li>
</ul>"""),
        ("広告", "<p>無料でお使いの方には、第三者の広告を表示します。広告の商品やサービスは、その広告主が提供するものです。</p>"),
        ("禁止事項", "<p>法令で認められる場合を除く本アプリのリバースエンジニアリング、転売、再配布、お問い合わせの大量送信などサーバーへの妨害行為、法令に違反する利用、および他者の権利やプライバシーを侵害する利用を禁止します。</p>"),
        ("免責事項", "<p>本アプリは現状有姿で提供され、法令で認められる範囲で、不具合が無いことや特定の目的に合うことを保証しません。</p>"),
        ("責任の制限", "<p>開発者の責任であなたに損害が生じた場合、開発者は、通常生じる範囲の損害について、あなたが過去12か月に本アプリに支払った金額を上限として責任を負います。ただし、開発者の故意または重大な過失による場合や、消費者契約法など法令上制限できない責任は、この限りではありません。</p>"),
        ("Apple について", """<ul>
<li>本規約は、あなたと開発者の間の契約であり、Apple との契約ではありません。本アプリとその内容の責任は開発者にあり、Apple は本アプリの保守やサポートの義務を負いません。</li>
<li>本アプリが保証に適合しない場合、あなたは Apple に通知し、購入代金の返金を受けられることがあります。法令で認められる最大限の範囲において、Apple は本アプリについてその他の保証の義務を負いません。</li>
<li>本アプリに関する請求（製造物責任、法令への不適合、消費者保護やプライバシーの法令によるものを含みます）や、知的財産権の侵害の申し立てには、Apple ではなく開発者が対応します。</li>
<li>あなたは、米国政府の禁輸の対象国やテロ支援国に指定された国に所在していないこと、および米国政府の取引禁止または制限の対象者リストに載っていないことを表明し、保証します。</li>
<li>本アプリの利用にあたり、通信の契約など、第三者の規約も守ってください。</li>
<li>Apple とその子会社は本規約の第三者受益者であり、あなたに対して本規約を行使できます。</li>
</ul>"""),
        ("サービスの変更・終了", "<p>開発者は本アプリまたはその一部を変更・停止・終了することがあります。終了する場合や、有料の機能を大きく減らす場合は、アプリ内などで相当の事前告知を行います。</p>"),
        ("本規約の変更", "<p>法令に従い、本規約を変更することがあります。変更する場合は、内容と施行日を、本ページのほか、アプリの中かリリースノートで事前にお知らせします。</p>"),
        ("準拠法・管轄", "<p>本規約は日本法に準拠します。本アプリに関する紛争については、東京地方裁判所を第一審の専属的合意管轄裁判所とします。ただし、お住まいの国の法令で認められた消費者の権利は失われません。</p>"),
        ("お問い合わせ", f"<p>{OPERATOR['ja']}<br>アプリの設定の「お問い合わせ」、または {PS_MAIL}</p>"),
    ],
    "en": [
        ("", f"<p>These Terms of Use (the “Terms”) govern your use of Popcorn (the “App”), provided by {OPERATOR['en']}. By using the App, you agree to these Terms.</p>"),
        ("License", "<p>We grant you a personal, non-exclusive, non-transferable license to use the App on Apple-branded devices that you own or control, in accordance with these Terms and Apple's App Store terms. The App is not intended for children under 13. If you are a minor, please use the App with the consent of a parent or guardian.</p>"),
        ("Your records and backups", """<ul>
<li>What you write is yours. We claim no ownership of it.</li>
<li>Your records are stored only on your device. We cannot recover records lost because the App was deleted or your device was broken or lost. Please keep anything important with the App's backup feature or by other means.</li>
<li>When you write about friends or other people, or give files to others, please respect those people's privacy.</li>
</ul>"""),
        ("Subscriptions (Popcorn Pro)", """<ul>
<li>The App offers optional auto-renewing subscriptions. The features, period, and price are shown in the App before purchase.</li>
<li>Payment is charged to your Apple Account at confirmation of purchase. If there is a free trial, payment is charged when the trial ends.</li>
<li>Subscriptions renew automatically and are charged unless cancelled at least 24 hours before the end of the current period, including a free trial.</li>
<li>You can manage or cancel in your device Settings → your name → Subscriptions. Deleting the App does not cancel a subscription.</li>
<li>Use “Restore Purchases” to restore an active subscription on a new device.</li>
<li>Refunds follow Apple's rules.</li>
<li>Your existing records are not deleted when Popcorn Pro ends.</li>
</ul>"""),
        ("Advertising", "<p>We show third-party ads to free users. The advertised products and services are provided by the advertisers.</p>"),
        ("Prohibited conduct", "<p>You may not reverse engineer the App except as permitted by law; resell or redistribute it; interfere with our servers, for example by sending large numbers of inquiries; use the App in violation of applicable law; or infringe the rights or privacy of others.</p>"),
        ("Disclaimer", "<p>The App is provided “as is”. To the extent permitted by law, we do not warrant that it is free of defects or fit for a particular purpose.</p>"),
        ("Limitation of liability", "<p>If we are liable for damage to you, our liability is limited to ordinary damages and to the amount you paid for the App in the past 12 months. This does not apply to our willful misconduct or gross negligence, or to liability that cannot be limited under applicable law, such as Japan's Consumer Contract Act.</p>"),
        ("Apple", """<ul>
<li>These Terms are between you and us, not Apple. We are responsible for the App and its content, and Apple has no obligation to provide maintenance or support for the App.</li>
<li>If the App fails to conform to any applicable warranty, you may notify Apple, and Apple may refund the purchase price. To the maximum extent permitted by law, Apple has no other warranty obligation for the App.</li>
<li>We, not Apple, are responsible for addressing claims relating to the App, including product liability, failure to conform to legal requirements, and consumer protection or privacy claims, and for claims that the App infringes intellectual property rights.</li>
<li>You represent and warrant that you are not located in a country that is subject to a U.S. Government embargo or that has been designated as a “terrorist supporting” country, and that you are not on any U.S. Government list of prohibited or restricted parties.</li>
<li>You must comply with applicable third-party terms, such as your wireless data agreement, when using the App.</li>
<li>Apple and its subsidiaries are third-party beneficiaries of these Terms and may enforce them against you.</li>
</ul>"""),
        ("Changes to the service", "<p>We may change, suspend, or discontinue the App or any part of it. If we discontinue it or significantly reduce paid features, we will give reasonable advance notice in the App or by similar means.</p>"),
        ("Changes to these Terms", "<p>We may change these Terms in accordance with the law. We will announce the changes and their effective date in advance on this page and in the App or its release notes.</p>"),
        ("Governing law", "<p>These Terms are governed by the laws of Japan. Any disputes shall be subject to the exclusive jurisdiction of the Tokyo District Court as the court of first instance. This does not take away consumer rights granted by the laws of the country where you live.</p>"),
        ("Contact", f"<p>{OPERATOR['en']}<br>Use “Contact Us” in the App's settings, or email {PS_MAIL}.</p>"),
    ],
}


def privacy_body(app_id: str, lang: str) -> str:
    a = APPS[app_id]
    if app_id == "ps":
        return ps_sections(PS_PRIVACY[lang])
    if app_id == "popcorn":
        return ps_sections(POPCORN_PRIVACY[lang])
    if "cloud" in a:
        return cloud_privacy_body(app_id, lang)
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
    if app_id == "ps":
        return ps_sections(PS_TERMS[lang])
    if app_id == "popcorn":
        return ps_sections(POPCORN_TERMS[lang])
    if "cloud" in a:
        return cloud_terms_body(app_id, lang)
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
<p class="meta">Privacy policies, terms of use, and support pages for apps by Fromm Inc. (株式会社Fromm).</p>
</header>
{body}
<footer><p><a href="mailto:{CONTACT}">{CONTACT}</a></p></footer>
</div>
</body>
</html>
"""


def main() -> None:
    count = 0
    for app_id in sys.argv[1:] or APPS:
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
