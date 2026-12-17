#!/usr/bin/env python3
"""Checks plugins.yml and builds what is made from it: thumbnails/, pictures/, plugins.json and the list in the README.

    python scripts/build.py              # check, then build (asks pypi.org for the newest version of each plugin)
    python scripts/build.py --check      # check only, writes nothing (what a pull request gets)
    python scripts/build.py --online     # also ask the code host and PyPI whether each repo and package exists

Needs PyYAML and Pillow.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request

import yaml
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Where the files of this repository are read from by the website and by anything else
RAW = 'https://raw.githubusercontent.com/dgtlmoon/changedetection.io-awesome-plugins/master'
SITE = 'https://changedetection.io/plugins'

THUMBNAIL_SIZE = (640, 400)     # width, and the most height: the picture in the list
PICTURE_SIZE = (1280, 1600)     # the most width and the most height: the pictures on the plugin's own page
SCREENSHOT_MIN_WIDTH = 700
SCREENSHOT_MAX_BYTES = 1_500_000
MAX_SCREENSHOTS = 4

README_START, README_END = '<!-- plugins:start -->', '<!-- plugins:end -->'

REQUIRED = ('id', 'name', 'description', 'author', 'repo', 'pypi', 'license', 'type', 'screenshots')
OPTIONAL = ('min_version', 'self_hosted_only', 'saas_included', 'features')
MAX_LENGTH = {'name': 40, 'description': 200, 'author': 80, 'license': 60}
MAX_FEATURES, MAX_FEATURE_LENGTH, MAX_CAPTION_LENGTH = 12, 90, 120

# What a plugin adds to changedetection.io, and how the list names it
TYPES = {
    'processor': 'Processor',       # a new kind of monitor (register_processor)
    'fetcher': 'Fetcher',           # another way to fetch a page (register_content_fetcher)
    'conditions': 'Conditions',     # operators and facts for the conditions of a monitor
    'interface': 'Interface',       # pages, settings tabs, sidebar items
    'other': 'Other',
}

# Nothing of this list is markup. A character that would be markup on a web page or in a markdown table is refused.
NOT_PLAIN_RE = re.compile(r'[<>|`\[\]\n\r\\]')


def is_plain(value, limit):
    return isinstance(value, str) and value != '' and len(value) <= limit and not NOT_PLAIN_RE.search(value)


def screenshot_name(plugin_id, position):
    """screenshots/<id>.png for the first picture, <id>-2.png, <id>-3.png ... for the next."""
    return f'{plugin_id}.png' if position == 1 else f'{plugin_id}-{position}.png'


def check(plugins, online=False):
    """Every problem found, as a list of sentences. Empty when the file is fine."""
    problems = []
    if not isinstance(plugins, list) or not plugins:
        return ['plugins.yml: "plugins" has to be a list with at least one plugin in it']

    seen, pictures = {}, set()
    for position, plugin in enumerate(plugins, start=1):
        if not isinstance(plugin, dict):
            problems.append(f'plugin {position}: is not a set of "key: value" lines')
            continue
        where = f'plugin {position} ({plugin.get("id", "no id")})'

        for key in REQUIRED:
            if plugin.get(key) in (None, '', []):
                problems.append(f'{where}: "{key}" is missing')
        for key in plugin:
            if key not in REQUIRED + OPTIONAL:
                problems.append(f'{where}: "{key}" is not a key of this list')

        for key, limit in MAX_LENGTH.items():
            value = plugin.get(key)
            if value is None:
                continue
            if not isinstance(value, str):
                problems.append(f'{where}: "{key}" has to be text (quote it)')
            elif NOT_PLAIN_RE.search(value):
                problems.append(f'{where}: "{key}" has a character that is not allowed (< > | ` [ ] \\ or a line break)')
            elif len(value) > limit:
                problems.append(f'{where}: "{key}" is longer than {limit} characters')

        plugin_id = plugin.get('id')
        id_is_fine = isinstance(plugin_id, str) and re.fullmatch(r'[a-z0-9][a-z0-9-]{1,39}', plugin_id)
        if plugin_id is not None:
            if not id_is_fine:
                problems.append(f'{where}: "id" is 2 to 40 of a-z, 0-9 and "-". It is the end of the address of the plugin\'s page')
            elif plugin_id in seen:
                problems.append(f'{where}: the id is already used by plugin {seen[plugin_id]}')
            else:
                seen[plugin_id] = position

        repo = plugin.get('repo')
        if repo is not None and not (isinstance(repo, str) and re.fullmatch(r'https://(github\.com|gitlab\.com|codeberg\.org)/[\w.-]+/[\w.-]+', repo)):
            problems.append(f'{where}: "repo" is the https address of a repository on github.com, gitlab.com or codeberg.org')

        pypi = plugin.get('pypi')
        if pypi is not None and not (isinstance(pypi, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,98}[A-Za-z0-9]', pypi)):
            problems.append(f'{where}: "pypi" is the name of the package on pypi.org')

        if plugin.get('type') is not None and plugin.get('type') not in TYPES:
            problems.append(f'{where}: "type" is one of {", ".join(TYPES)}')

        version = plugin.get('min_version')
        if version is not None and not re.fullmatch(r'\d+\.\d+\.\d+', str(version)):
            problems.append(f'{where}: "min_version" is a changedetection.io version such as 0.71.2')

        for key in ('self_hosted_only', 'saas_included'):
            if plugin.get(key) not in (None, True, False):
                problems.append(f'{where}: "{key}" is true or false')
        if plugin.get('self_hosted_only') is True and plugin.get('saas_included') is True:
            problems.append(f'{where}: "self_hosted_only" and "saas_included" cannot both be true')

        features = plugin.get('features')
        if features is not None:
            if not isinstance(features, list) or len(features) > MAX_FEATURES:
                problems.append(f'{where}: "features" is a list of {MAX_FEATURES} lines at most')
            else:
                for feature in features:
                    if not is_plain(feature, MAX_FEATURE_LENGTH):
                        problems.append(f'{where}: a line of "features" is not plain text of {MAX_FEATURE_LENGTH} characters at most: {str(feature)[:40]!r}')

        captions = plugin.get('screenshots')
        if captions is not None:
            if not isinstance(captions, list) or not 1 <= len(captions) <= MAX_SCREENSHOTS:
                problems.append(f'{where}: "screenshots" is a list of 1 to {MAX_SCREENSHOTS} lines, each says what its picture shows')
            else:
                for number, caption in enumerate(captions, start=1):
                    if not is_plain(caption, MAX_CAPTION_LENGTH):
                        problems.append(f'{where}: line {number} of "screenshots" is not plain text of {MAX_CAPTION_LENGTH} characters at most')
                    if id_is_fine:
                        name = screenshot_name(plugin_id, number)
                        pictures.add(name)
                        problems += [f'{where}: {problem}' for problem in check_screenshot(name)]

        if online and isinstance(repo, str):
            if not exists(repo):
                problems.append(f'{where}: {repo} does not answer')
            if isinstance(pypi, str) and not exists(f'https://pypi.org/pypi/{pypi}/json'):
                problems.append(f'{where}: there is no package "{pypi}" on pypi.org')

    # A picture that no plugin of the list uses
    for name in sorted(os.listdir(os.path.join(ROOT, 'screenshots'))):
        if name not in pictures:
            problems.append(f'screenshots/{name}: belongs to no line of "screenshots" in the list (screenshots/<id>.png, then <id>-2.png, <id>-3.png ...)')
    return problems


def check_screenshot(name):
    path = os.path.join(ROOT, 'screenshots', name)
    if not os.path.isfile(path):
        return [f'screenshots/{name} is missing']
    problems = []
    if os.path.getsize(path) > SCREENSHOT_MAX_BYTES:
        problems.append(f'screenshots/{name} is larger than {SCREENSHOT_MAX_BYTES // 1000} kB')
    try:
        with Image.open(path) as image:
            if image.format != 'PNG':
                problems.append(f'screenshots/{name} is not a PNG')
            elif image.width < SCREENSHOT_MIN_WIDTH:
                problems.append(f'screenshots/{name} is {image.width} pixels wide, {SCREENSHOT_MIN_WIDTH} or more is needed')
    except Exception as e:
        problems.append(f'screenshots/{name} cannot be read as a picture ({e})')
    return problems


def exists(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'awesome-plugins-check'})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status == 200
    except (urllib.error.URLError, TimeoutError):
        return False


def pypi_version(package):
    """The newest release of a package on pypi.org, None when it cannot be asked or is not a plain version."""
    request = urllib.request.Request(f'https://pypi.org/pypi/{package}/json', headers={'User-Agent': 'awesome-plugins-check'})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            version = json.load(response)['info']['version']
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError):
        return None
    return version if isinstance(version, str) and re.fullmatch(r'\d+(\.\d+){0,3}[A-Za-z0-9.]{0,12}', version) else None


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def make_picture(source, target, size, enlarge):
    """The picture no wider than size[0], never cut at the sides. One that is then taller than size[1] loses its bottom."""
    max_width, max_height = size
    with Image.open(source) as image:
        image = image.convert('RGB')
        width = max_width if enlarge else min(image.width, max_width)
        if width != image.width:
            image = image.resize((width, max(1, round(image.height * width / image.width))), Image.LANCZOS)
        image = image.crop((0, 0, width, min(image.height, max_height)))
        image.save(target, 'PNG', optimize=True)
        return image.size


def build(plugins):
    json_path = os.path.join(ROOT, 'plugins.json')
    try:
        with open(json_path, encoding='utf-8') as f:
            before = {plugin['id']: plugin for plugin in json.load(f)['plugins']}
    except (OSError, ValueError, KeyError):
        before = {}

    wanted = {'thumbnails': set(), 'pictures': set()}
    for folder in wanted:
        os.makedirs(os.path.join(ROOT, folder), exist_ok=True)

    built = []
    for plugin in plugins:
        old = before.get(plugin['id'], {})
        old_pictures = {picture.get('url'): picture for picture in old.get('pictures', [])}
        entry = {
            'id': plugin['id'],
            'name': plugin['name'],
            'description': plugin['description'],
            'author': plugin['author'],
            'repo': plugin['repo'],
            'pypi': plugin['pypi'],
            'license': plugin['license'],
            'type': plugin['type'],
            'min_version': str(plugin['min_version']) if plugin.get('min_version') else None,
            # Not offered on the hosted changedetection.io service, only for an installation of your own
            'self_hosted_only': bool(plugin.get('self_hosted_only')),
            # Comes with the paid hosted changedetection.io service, nothing to install there
            'saas_included': bool(plugin.get('saas_included')),
            'features': list(plugin.get('features') or []),
            'install': f"pip install {plugin['pypi']}",
            # Of the plugin itself, asked from pypi.org at each build (every day). The last known one when PyPI does not answer.
            'version': pypi_version(plugin['pypi']) or old.get('version'),
            'page': f"{SITE}/{plugin['id']}",
            'pictures': [],
        }
        for number, caption in enumerate(plugin['screenshots'], start=1):
            name = screenshot_name(plugin['id'], number)
            source = os.path.join(ROOT, 'screenshots', name)
            digest = sha256(source)
            url = f'{RAW}/pictures/{name}'
            target = os.path.join(ROOT, 'pictures', name)
            was = old_pictures.get(url, {})
            # Only when the picture changed: the same picture gives other bytes with another Pillow
            if os.path.isfile(target) and was.get('screenshot_sha256') == digest and was.get('width') and was.get('height'):
                size = (was['width'], was['height'])
            else:
                size = make_picture(source, target, PICTURE_SIZE, enlarge=False)
            wanted['pictures'].add(name)
            entry['pictures'].append({'url': url, 'caption': caption, 'width': size[0], 'height': size[1], 'screenshot_sha256': digest})
            if number == 1:
                thumbnail = os.path.join(ROOT, 'thumbnails', name)
                if not os.path.isfile(thumbnail) or old.get('screenshot_sha256') != digest:
                    make_picture(source, thumbnail, THUMBNAIL_SIZE, enlarge=True)
                wanted['thumbnails'].add(name)
                entry['thumbnail'] = f'{RAW}/thumbnails/{name}'
                entry['screenshot_sha256'] = digest
        built.append(entry)

    for folder, names in wanted.items():
        for name in os.listdir(os.path.join(ROOT, folder)):
            if name not in names:
                os.remove(os.path.join(ROOT, folder, name))

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump({'format': 1, 'plugins': built}, f, indent=2, ensure_ascii=False)
        f.write('\n')

    readme_path = os.path.join(ROOT, 'README.md')
    with open(readme_path, encoding='utf-8') as f:
        readme = f.read()
    start, end = readme.index(README_START) + len(README_START), readme.index(README_END)
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme[:start] + '\n' + readme_list(built) + '\n' + readme[end:])


def readme_list(plugins):
    rows = ['| | |', '|---|---|']
    for plugin in plugins:
        picture = f'<a href="{plugin["page"]}"><img src="thumbnails/{plugin["id"]}.png" width="320" alt="{plugin["name"]}"></a>'
        facts = [TYPES[plugin['type']]]
        if plugin['min_version']:
            facts.append(f'changedetection.io {plugin["min_version"]} or newer')
        facts.append(plugin['license'])
        if plugin['self_hosted_only']:
            facts.append('self-hosted only')
        if plugin['saas_included']:
            facts.append('**included in the [hosted service](https://changedetection.io)**')
        text = [
            f'**[{plugin["name"]}]({plugin["page"]})**' + (f' {plugin["version"]}' if plugin['version'] else '') + f' by {plugin["author"]}',
            plugin['description'],
            ' · '.join(facts),
            f'`{plugin["install"]}`',
            f'[About it]({plugin["page"]}) · [Source code]({plugin["repo"]})',
        ]
        rows.append(f'| {picture} | {"<br><br>".join(text)} |')
    return '\n'.join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--check', action='store_true', help='check only, write nothing')
    parser.add_argument('--online', action='store_true', help='also ask whether each repo and package exists')
    args = parser.parse_args()

    with open(os.path.join(ROOT, 'plugins.yml'), encoding='utf-8') as f:
        data = yaml.safe_load(f)
    plugins = data.get('plugins') if isinstance(data, dict) else None

    problems = check(plugins, online=args.online)
    if problems:
        print('\n'.join(problems))
        return 1
    print(f'{len(plugins)} plugin(s), all fine')
    if not args.check:
        build(plugins)
    return 0


if __name__ == '__main__':
    sys.exit(main())
