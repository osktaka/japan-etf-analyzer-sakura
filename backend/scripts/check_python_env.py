"""Python 実行環境の切替前検査.

新しい venv（Python の版上げ・パッチ更新）へ切り替える前に、その venv の python で実行する。
本番（FreeBSD・自前ビルドの OpenSSL）で起きやすい欠落を、アプリが落ちる前に機械的に拾うのが目的:
標準拡張のビルド漏れ、OpenSSL のリンク先、CA の参照先、SMTP の STARTTLS、
アプリ依存の import と整合、yfinance（互換層経由）の実取得。

    backend/venv-py314/bin/python backend/scripts/check_python_env.py
    # 1.1.1 系の OpenSSL へ退避したとき
    ... check_python_env.py --allow-openssl-1.1

全項目 OK で exit 0、1つでも NG なら exit 1。
.env の値（SMTP ホスト等）は表示しない（出力をそのまま報告へ貼れるようにするため）。
DB には触れない（src.app を import しない）。3.9 でも動く構文で書く（旧 venv との比較用）。
"""

import argparse
import importlib
import importlib.metadata
import importlib.util
import os
import ssl
import subprocess
import sys
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = BACKEND_DIR.parent

STDLIB_EXTENSIONS = ["ssl", "_hashlib", "sqlite3", "ctypes", "lzma", "bz2", "zlib"]
APP_MODULES = ["flask", "sqlalchemy", "pandas", "numpy", "yfinance", "lxml"]
HTTPS_PROBE_URL = "https://pypi.org/simple/"
# (銘柄, 配当行が必要か)。^GSPC は配当・分割の無い分岐、1615.T は配当のある分岐を通す
# （互換層の両方の経路）。1615 の配当は年1回（7月中旬）なので期間は 1年にしている
YF_PROBE_SYMBOLS = [("^GSPC", False), ("1615.T", True)]
YF_PROBE_PERIOD = "1y"
# yfinance 0.1.63 の既定 UA は Yahoo に 429 で拒否される（アプリ側の各スクリプトと同じ差し替え）
BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def check_stdlib_extensions(_args):
    missing = []
    for name in STDLIB_EXTENSIONS:
        try:
            importlib.import_module(name)
        except ImportError as e:
            missing.append("{} ({})".format(name, e))
    if missing:
        return False, "import できない: " + ", ".join(missing)
    return True, ", ".join(STDLIB_EXTENSIONS)


def check_openssl_version(args):
    # 版の照合まで行う。/usr/local に別の OpenSSL 3.x があると、リンク順でそちらを拾っても
    # 「3.x」の判定だけでは通ってしまうため
    if args.expect_openssl:
        ok = ssl.OPENSSL_VERSION.startswith(args.expect_openssl)
        return ok, "{}（期待: {}*）".format(ssl.OPENSSL_VERSION, args.expect_openssl)
    major = ssl.OPENSSL_VERSION_INFO[0]
    if major >= 3:
        return True, ssl.OPENSSL_VERSION
    if major == 1 and ssl.OPENSSL_VERSION_INFO[1] == 1 and args.allow_openssl_1_1:
        return True, ssl.OPENSSL_VERSION + "（--allow-openssl-1.1。EOL 版）"
    return False, ssl.OPENSSL_VERSION + " は 3.x ではない"


def check_verify_paths(_args):
    paths = ssl.get_default_verify_paths()
    if paths.cafile and os.path.isfile(paths.cafile):
        return True, "cafile=" + paths.cafile
    if paths.capath and os.path.isdir(paths.capath) and os.listdir(paths.capath):
        return True, "capath=" + paths.capath
    return False, "CA が見つからない (openssl_cafile={}, openssl_capath={})".format(
        paths.openssl_cafile, paths.openssl_capath
    )


def check_https(_args):
    request = urllib.request.Request(HTTPS_PROBE_URL, method="HEAD")
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.status == 200, "{} -> {}".format(
            HTTPS_PROBE_URL, response.status
        )


def _read_env_file(path):
    values = {}
    if not path.is_file():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip("'\"")
    return values


def check_smtp_starttls(args):
    import smtplib

    env = _read_env_file(Path(args.env_file))
    host = os.environ.get("SMTP_HOST") or env.get("SMTP_HOST")
    port = int(os.environ.get("SMTP_PORT") or env.get("SMTP_PORT") or "587")
    if not host:
        return False, "SMTP_HOST が環境変数にも {} にも無い".format(args.env_file)
    # email_client._send_once と同じ手順（login と送信はしない）
    with smtplib.SMTP(host, port, timeout=20) as server:
        server.ehlo()
        server.starttls(context=ssl.create_default_context())
        server.ehlo()
    return True, "STARTTLS 成功（ホストは表示しない）"


def check_app_modules(_args):
    missing = []
    versions = []
    for name in APP_MODULES:
        try:
            importlib.import_module(name)
        except ImportError as e:
            missing.append("{} ({})".format(name, e))
            continue
        versions.append("{}={}".format(name, importlib.metadata.version(name)))
    if missing:
        return False, "import できない: " + ", ".join(missing)
    result = subprocess.run(
        [sys.executable, "-m", "pip", "check"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return False, "pip check: " + result.stdout.strip().replace("\n", " / ")
    return True, ", ".join(versions) + "; pip check OK"


def _load_yfinance_compat():
    # パッケージ src.external の __init__ を通さずファイルから読む（__init__ は他モジュールを
    # import するため、互換層と検査スクリプトだけを渡した環境でも動くようにする）
    path = BACKEND_DIR / "src" / "external" / "yfinance_compat.py"
    spec = importlib.util.spec_from_file_location("yfinance_compat", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_yfinance_history(_args):
    import requests

    original_prepare_request = requests.Session.prepare_request

    def prepare_request(self, request):
        request.headers["User-Agent"] = BROWSER_UA
        return original_prepare_request(self, request)

    requests.Session.prepare_request = prepare_request
    yf = _load_yfinance_compat().yf

    # 読み取りだけ。DB へ保存する update_etf_data 系は検査に使わない（既存行を調整後の値で上書きするため）
    details = []
    for symbol, needs_dividend in YF_PROBE_SYMBOLS:
        df = yf.Ticker(symbol).history(period=YF_PROBE_PERIOD)
        if df is None or df.empty:
            return False, "{} の history() が空".format(symbol)
        if df["Dividends"].isna().any():
            return False, "{} の Dividends に NaN".format(symbol)
        dividend_rows = int((df["Dividends"] > 0).sum())
        if needs_dividend and dividend_rows == 0:
            return (
                False,
                "{} の {} に配当行が無い（配当経路を検査できていない）".format(
                    symbol, YF_PROBE_PERIOD
                ),
            )
        details.append("{} {} 行（配当 {}）".format(symbol, len(df), dividend_rows))
    return True, ", ".join(details)


CHECKS = [
    ("stdlib_extensions", check_stdlib_extensions),
    ("openssl_version", check_openssl_version),
    ("verify_paths", check_verify_paths),
    ("https", check_https),
    ("smtp_starttls", check_smtp_starttls),
    ("app_modules", check_app_modules),
    ("yfinance_history", check_yfinance_history),
]


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--allow-openssl-1.1",
        dest="allow_openssl_1_1",
        action="store_true",
        help="OpenSSL 1.1.1 へ退避したときに openssl_version を OK とする",
    )
    parser.add_argument(
        "--expect-openssl",
        default="",
        help='ssl.OPENSSL_VERSION の前方一致で照合する（例: "OpenSSL 3.5."）',
    )
    parser.add_argument(
        "--env-file",
        default=str(PROJECT_ROOT / ".env"),
        help="SMTP_HOST・SMTP_PORT を読む .env（既定: プロジェクトルートの .env）",
    )
    parser.add_argument(
        "--skip",
        action="append",
        default=[],
        choices=[name for name, _ in CHECKS],
        help="飛ばす項目（開発環境で .env が無いときの smtp_starttls など）",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    print("python: {} ({})".format(sys.version.split()[0], sys.executable))
    all_ok = True
    for name, check in CHECKS:
        if name in args.skip:
            print("SKIP {}".format(name))
            continue
        try:
            ok, detail = check(args)
        except Exception as e:  # noqa: BLE001 - 1項目の例外で残りの検査を止めない
            ok, detail = False, "{}: {}".format(type(e).__name__, e)
        print("{} {}: {}".format("OK  " if ok else "NG  ", name, detail))
        all_ok = all_ok and ok
    print("RESULT: {}".format("ALL OK" if all_ok else "NG あり"))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
