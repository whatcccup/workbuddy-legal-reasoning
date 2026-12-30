"""Locate and verify the Chinese Legal-Skills-Chinese distribution. Python 3.9+."""
import argparse
import hashlib
import io
import http.client
import zlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile

REPO = 'THUYRan/Legal-Skills-Chinese'
PIN = '91545b6b1fadc5928d159a2957d4878e562881e3'
URL = f'https://codeload.github.com/{REPO}/zip/{PIN}'
LIMIT = 16 * 1024 * 1024
HOME = Path(os.environ.get('WORKBUDDY_CONFIG_DIR') or Path.home() / '.workbuddy').expanduser().absolute()
STORE = HOME / 'legal-reasoning'
CONFIG = STORE / 'library.json'
LIB = STORE / ('Legal-Skills-Chinese-' + PIN[:7])


def result(status, **detail):
    return dict(status=status, commit=PIN, **detail)


def load_lock():
    lock = json.loads(Path(__file__).with_name('source-lock.json').read_text(encoding='utf-8'))
    files = lock['files']
    if (lock['commit'] != PIN or lock['repository'] != REPO or len(files) != 95 or
            sum(k.endswith('/SKILL.md') for k in files) != 38 or 'README.md' not in files):
        raise ValueError('版本清单不完整，请恢复原专家包。')
    for name in files:
        if any(part in ('', '.', '..') for part in name.split('/')) or ':' in name or '\\' in name:
            raise ValueError('版本清单包含无效路径。')
    return files


def check(root, files):
    # Extra local files are never used. Missing illustrations do not block reading the skills.
    bad, missing = [], []
    count = 0
    for name, expected in files.items():
        path = root / name
        try:
            if not path.exists() and not path.is_symlink():
                if not name.startswith('assets/'):
                    missing.append(name)
                continue
            if (path.is_symlink() or path.resolve() != path or not path.is_file() or
                    path.stat().st_size > 1024 * 1024 or
                    hashlib.sha256(path.read_bytes()).hexdigest() != expected):
                bad.append(name)
            elif name.endswith('/SKILL.md'):
                count += 1
        except (OSError, RuntimeError):
            bad.append(name)
    return result('invalid' if bad or missing else 'ready', root=str(root), verified=count,
                  missing=missing, changed_or_unreadable=bad)


def roots():
    if CONFIG.exists():
        saved = json.loads(CONFIG.read_text(encoding='utf-8'))
        if saved['commit'] != PIN or not isinstance(saved['root'], str) or not Path(saved['root']).is_absolute():
            raise ValueError('原库配置有误，请明确指定中文原库根目录重新绑定。')
        yield Path(saved['root'])
    yield LIB
    # Only fixed names directly in the workspace or the standard Downloads folder.
    for parent in (Path.cwd(), Path.home() / 'Downloads'):
        if parent == Path.cwd() and (parent / 'skills' / 'case-retrieval' / 'SKILL.md').is_file():
            yield parent
        for suffix in ('', '-' + PIN, '-' + PIN[:7], '-main', '-master'):
            yield parent / ('Legal-Skills-Chinese' + suffix)


def discover(files, requested=None):
    if requested is not None:
        folder = requested.expanduser().resolve()
        if folder.name == 'skills' and not (folder / 'skills').is_dir():
            folder = folder.parent
        return check(folder, files)
    first_invalid = None
    seen = set()
    for candidate in roots():
        if not candidate.is_dir() or candidate.is_symlink():
            continue
        root = candidate.resolve()
        if root in seen:
            continue
        seen.add(root)
        report = check(root, files)
        if report['status'] == 'ready':
            return report
        if first_invalid is None:
            first_invalid = report
    return first_invalid or result('needs_source', source=URL, destination=str(LIB))


def bind(report):
    if report['status'] != 'ready':
        return report
    data = json.dumps({'commit': PIN, 'root': report['root']}, ensure_ascii=False, indent=2) + '\n'
    if not CONFIG.exists() or CONFIG.read_bytes() != data.encode('utf-8'):
        STORE.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=STORE, delete=False) as tmp:
            tmp.write(data)
        try:
            os.replace(tmp.name, CONFIG)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    report['config'] = str(CONFIG)
    return report


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('下载地址发生跳转，已停止。可改用官方固定版本 ZIP。')


def fetch():
    request = urllib.request.Request(URL, headers={'User-Agent': 'Legal-Reasoning-Setup/1.5'})
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=45) as response:
        if response.status != 200 or response.geturl() != URL:
            raise ValueError('未取得指定版本。')
        data = response.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError('下载包超过大小限制。')
    return io.BytesIO(data)


def unpack(source, folder, files):
    # Read only exact, pinned paths. Never extract arbitrary archive entries or run source code.
    prefix = 'Legal-Skills-Chinese-' + PIN + '/'
    with zipfile.ZipFile(source) as archive:
        entries = archive.infolist()
        names = {entry.filename for entry in entries}
        if len(names) != len(entries) or len(entries) > 500:
            raise ValueError('原库 ZIP 条目重复或数量异常。')
        for name, digest in files.items():
            if prefix + name not in names:
                raise ValueError('请使用固定提交的官方 ZIP，缺少 ' + name)
            entry = archive.getinfo(prefix + name)
            if entry.file_size > 1024 * 1024 or stat.S_ISLNK(entry.external_attr >> 16):
                raise ValueError('原库 ZIP 条目异常 ' + name)
            data = archive.read(entry)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError('原库 ZIP 内容不匹配 ' + name)
            dest = folder / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open('xb') as f:
                f.write(data)


def install(files, archive=None):
    if LIB.exists() or LIB.is_symlink():
        report = check(LIB.resolve(), files)
        if report['status'] != 'ready' or LIB.is_symlink():
            return result('occupied', destination=str(LIB), error='已有目录不可用，已保留。请指定其他完整原库，或自行移走旧目录后重试。')
        return bind(report)
    if archive is not None:
        archive = archive.expanduser()
        if not archive.is_file() or archive.stat().st_size > LIMIT:
            raise ValueError('请指定可读且不超过 16 MB 的官方 ZIP。')
    source = archive if archive is not None else fetch()
    STORE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STORE, prefix='incoming-') as temporary:
        folder = Path(temporary).resolve() / 'source'
        unpack(source, folder, files)
        report = check(folder, files)
        if report['status'] != 'ready':
            raise ValueError('校验未通过，未安装。')
        if LIB.exists() or LIB.is_symlink():
            raise ValueError('安装目录已变化，请重新检查。')
        folder.rename(LIB)
    return bind(check(LIB.resolve(), files))


def main():
    parser = argparse.ArgumentParser(description='法律推理专家团 · 原库配置，默认只检查。')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--setup', action='store_true', help='本地探测，核验后保存路径')
    mode.add_argument('--root', type=Path, help='验证并绑定用户提供的原库根目录')
    mode.add_argument('--zip', type=Path, help='从固定版本的官方 ZIP 离线安装')
    mode.add_argument('--confirm-download', action='store_true', help='仅在用户明确同意本次下载后使用')
    args = parser.parse_args()
    files = load_lock()
    if args.zip is not None:
        return install(files, args.zip)
    report = discover(files, args.root)
    if args.confirm_download and report['status'] != 'ready':
        return install(files)
    if args.setup or args.root is not None or args.confirm_download:
        return bind(report)
    return report


if __name__ == '__main__':
    try:
        response = main()
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, zipfile.BadZipFile, EOFError,
            http.client.HTTPException, zlib.error) as exc:
        response = result('error', error=str(exc))
    print(json.dumps(response, ensure_ascii=True))
    sys.exit(0 if response['status'] == 'ready' else 2)
