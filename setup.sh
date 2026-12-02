#!/usr/bin/env bash
set -e

echo "========================================="
echo "  Japan ETF Analyzer - 本番環境セットアップ"
echo "========================================="

PROJECT_ROOT=$(cd "$(dirname "$0")" && pwd)
cd "$PROJECT_ROOT"

# Python の版と venv の作成先（版上げ・パッチ更新では別名の venv を作り、backend/venv のリンクを切り替える）
# VENV_DIR を指定しないときは稼働中の backend/venv を対象にする（再実行で新しい venv を作り始めないため）
PYTHON_VERSION="${PYTHON_VERSION:-3.14.10}"
if [ -L backend/venv ] && [ ! -e backend/venv ]; then
    echo "Error: backend/venv のリンク先 $(readlink backend/venv) が無い（サイトと cron が止まっている）"
    echo "  残っている venv へ張り直す: ln -sfn <venv名> backend/venv（無ければ docs/06 4.4 で作る）"
    exit 1
fi
if [ -z "${VENV_DIR:-}" ]; then
    if [ -e backend/venv ]; then
        VENV_DIR=backend/venv
    else
        VENV_DIR=backend/venv-py314
    fi
fi
PYTHON_PATH="$HOME/.pyenv/versions/$PYTHON_VERSION/bin/python3"
echo "venv: $VENV_DIR"

# venv作成と依存関係インストール
# 完了印のある venv には pip install しない（稼働中の venv を書き換えないため）
MARKER="$VENV_DIR/.setup-complete"
echo ""
echo "[1/6] Creating virtual environment..."
if [ -f "$MARKER" ]; then
    echo "  ✓ $VENV_DIR は構築済み（venv 作成と pip install を飛ばす）"
elif [ -d "$VENV_DIR" ] && [ -e backend/venv ] && \
    [ "$(cd backend/venv && pwd -P)" = "$(cd "$VENV_DIR" && pwd -P)" ]; then
    echo "  ✓ $VENV_DIR は稼働中の backend/venv（完了印は無いが pip install を飛ばす）"
elif [ -d "$VENV_DIR" ] && [ ! -f "$VENV_DIR/pyvenv.cfg" ]; then
    echo "Error: $VENV_DIR は venv ではない（VENV_DIR の指定を確認。変数が空のまま渡していないか）"
    exit 1
elif [ -d "$VENV_DIR" ]; then
    echo "Error: $VENV_DIR に完了印（$MARKER）が無い"
    echo "  完了印の導入前に作った venv（切り戻し先など）の場合もある。消す前に中身を確かめる"
    echo "  構築途中で止まったものなら、削除して同じ指定で再実行:"
    echo "    rm -rf $VENV_DIR && PYTHON_VERSION=$PYTHON_VERSION VENV_DIR=$VENV_DIR ./setup.sh"
    exit 1
else
    if [ ! -x "$PYTHON_PATH" ]; then
        echo "Error: $PYTHON_PATH が無い（pyenv install $PYTHON_VERSION が必要。手順は docs/06 4.4）"
        exit 1
    fi
    echo "  Python: $("$PYTHON_PATH" --version)"
    # venv は作成先に直接作る（作った後に改名すると bin/activate が旧パスを指したままになる）
    "$PYTHON_PATH" -m venv "$VENV_DIR"
    echo "  ✓ venv created at $VENV_DIR"

    echo ""
    echo "[2/6] Installing backend dependencies..."
    # /tmp, /var/tmp が noexec の場合の対策
    export TMPDIR="$HOME/tmp"
    mkdir -p "$TMPDIR"
    # 推移依存と、ビルド隔離環境の numpy の版を固定する
    # （pip は PIP_CONSTRAINT をビルド隔離環境に適用しない）
    export PIP_CONSTRAINT="$PROJECT_ROOT/backend/constraints.txt"
    export PIP_BUILD_CONSTRAINT="$PROJECT_ROOT/backend/build-constraints.txt"
    # meson-python（numpy・pandas のビルド）は ninja に -j を付けないため、並列数を固定したラッパーを渡す
    if [ -x "$HOME/local/bin/ninja-j2" ]; then
        export NINJA="$HOME/local/bin/ninja-j2"
    fi
    # meson の cython 確認は pkg-config の python3 でヘッダを探す。無指定だと /usr/local の
    # python3.pc（3.8）を拾い「Cython requires Python 3.9+」で止まるため、venv の版の .pc を先に見せる
    export PKG_CONFIG_PATH="$(dirname "$(dirname "$PYTHON_PATH")")/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
    "$VENV_DIR/bin/python" -m pip install -r backend/requirements.txt
    touch "$MARKER"
    echo "  ✓ Dependencies installed"
fi

# backend/venv（cron と CGI が参照する唯一のパス）が無いときだけリンクを張る。
# 既にあるときの切替は手作業で行う: ln -sfn <venv名> backend/venv
# 別ツリーから VENV_DIR に他所の venv を指定したとき（docs/06 4.4）は張らない（そのツリーでは先が無いリンクになるため）
VENV_PARENT=$(cd "$(dirname "$VENV_DIR")" && pwd -P)
if [ "$VENV_PARENT" = "$(cd backend && pwd -P)" ] && \
    [ ! -e backend/venv ] && [ ! -L backend/venv ]; then
    ln -s "$(basename "$VENV_DIR")" backend/venv
    echo "  ✓ backend/venv -> $(basename "$VENV_DIR")"
fi

# .env確認
echo ""
echo "[3/6] Checking .env file..."
if [ ! -f ".env" ]; then
    echo "  Warning: .env file not found!"
    echo "  Please create .env from .env.example:"
    echo "    cp .env.example .env"
    echo "    vi .env  # Edit SECRET_KEY and other settings"
    echo ""
    echo "  Required variables:"
    echo "    - SECRET_KEY (generate with: python3 -c 'import secrets; print(secrets.token_hex(32))')"
    echo "    - DATABASE_URL (default: sqlite:///data/etf.db)"
    echo "    - USE_MOCK_DATA (true for testing, false for production)"
else
    echo "  ✓ .env file exists"
fi

# dataディレクトリ作成
echo ""
echo "[4/6] Creating data directory..."
mkdir -p data
echo "  ✓ data directory created"

# 権限設定
echo ""
echo "[5/6] Setting permissions..."
chmod 755 api/index.cgi
chmod 755 setup.sh
chmod 644 .htaccess
echo "  ✓ Permissions set"

# フロントエンドシンボリックリンク作成
echo ""
echo "[6/6] Creating frontend symbolic links..."
ln -sf frontend/dist/index.html index.html
ln -sf frontend/dist/assets assets
ln -sf frontend/dist/robots.txt robots.txt
ln -sf frontend/dist/sitemap.xml sitemap.xml
# notes/ シンボリックリンクは不要（OGP HTMLはバックエンドAPI動的生成、.htaccessでルーティング）
# 既存のシンボリックリンクがあれば削除
[ -L notes ] && rm notes
ln -sf frontend/dist/google92af733acccacf69.html google92af733acccacf69.html
echo "  ✓ Symbolic links created"

echo ""
echo "========================================="
echo "  Setup completed!"
echo "========================================="
echo ""
echo "Next steps:"
echo "  1. Create .env file (if not exists): cp .env.example .env"
echo "  2. Edit .env to set SECRET_KEY and other configs"
echo "  3. Initialize database:"
echo "       source backend/venv/bin/activate"
echo "       cd backend"
echo "       python scripts/init_db.py"
echo "       python scripts/seed_data.py"
echo "       python scripts/sync_etf_master.py"
echo "  4. Verify CGI execution:"
echo "       curl http://your-domain/japan-etf-analyzer/api/v1/"
echo ""
