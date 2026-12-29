"""Validate community source as data only. Python 3.11+."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tomllib

SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
FILES = {'plugin.toml', 'main.luau', 'README.md', 'LICENSE', 'tests.json'}
ICONS = {'text','space','calendar','duplicate','link','thermometer','number','code','phone','chart','email','globe','time','report'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def version(value):
    require(isinstance(value, str) and re.fullmatch(r'(0|[1-9][0-9]{0,8})(\.(0|[1-9][0-9]{0,8})){2}', value), 'Use a stable x.y.z version')
    return tuple(map(int, value.split('.')))


def validate(folder, template=False):
    require(not folder.is_symlink() and not any(p.is_symlink() for p in folder.parents), 'Symlink in path')
    require({f.name for f in folder.iterdir()} == FILES, 'Expected exactly five source files')
    files = {}
    for name in FILES:
        f = folder / name
        require(not f.is_symlink() and f.is_file() and f.stat().st_size <= 262144, 'Invalid file or size')
        files[name] = f.read_text(encoding='utf8')
        require(files[name].strip() and '\0' not in files[name], 'Expected plain text')
    m = tomllib.loads(files['plugin.toml'])
    for k in ('publisher','id'):
        require(isinstance(m[k],str) and len(m[k]) <= 64 and SLUG.fullmatch(m[k]), 'Invalid publisher or ID')
    require(m['publisher'] != 'kalmex', 'Reserved publisher')
    if not template:
        require((m['publisher'],m['id']) == (folder.parent.name, folder.name), 'Wrong source directory')
        require('Replace this template' not in files['LICENSE'], 'Supply the full licence')
    require(files['LICENSE'].splitlines()[0] in ['SPDX-License-Identifier: '+s for s in ('MIT','Apache-2.0','BSD-2-Clause','BSD-3-Clause')], 'Missing SPDX header')
    version(m['version'])
    require(version(m['minAppVersion']) <= (1,0,0), 'Requires newer app')
    require(type(m['apiVersion']) is int and m['apiVersion']==1, 'Unsupported API')
    for k in ('name','category','description','example','outputColumnSuffix'):
        require(isinstance(m[k],str) and m[k].strip() and len(m[k].encode()) <= (100 if k=='name' else 512), 'Invalid metadata')
    require(m['icon'] in ICONS and type(m['batchable']) is bool, 'Invalid icon or batch mode')
    require(m['runtime']=='luau' and m['entry']=='main.luau', 'Expected main.luau')
    require(m['scopes']==['column'] and m['output']=='appendColumns' and sorted(m['permissions'])==['appendColumns','readColumn'], 'Only append-only column tools are accepted')
    require(set(m)==set('publisher id version apiVersion minAppVersion name category description example icon runtime entry scopes permissions output outputColumnSuffix batchable'.split()), 'Unexpected manifest keys')
    tests=json.loads(files['tests.json'])
    require(type(tests) is list and 0<len(tests)<=100, 'Supply test cases')
    for case in tests:
        require(set(case)=={'input','expected'} and all(type(v) is list and all(isinstance(s,str) for s in v) for v in case.values()), 'Expected string arrays')
        require(0<len(case['input'])==len(case['expected']), 'Mismatched test row counts')
    package=json.dumps(dict(manifest=m, script=files['main.luau']),ensure_ascii=False).encode()
    require(len(package)<=524288,'Package exceeds 512 KiB')
    return m, package


def git(*args):
    return subprocess.check_output(['git',*args])


def review(base, author):
    paths = git('diff','--name-only','--no-renames','-z',base,'HEAD').decode().split('\0')[:-1]
    require(paths,'Empty change')
    changed=[Path(path) for path in paths if path.startswith('plugins/')]
    if not changed:
        print('Maintenance change. Maintainer review required.')
        return
    root=changed[0].parent
    require(len(root.parts)==4 and root.parts[:2]==('plugins','community') and all(Path(p).parent==root for p in paths),'Submit one plugin without infrastructure edits')
    m,_=validate(root)
    owners=json.loads(git('show',base+':owners.json'))
    require(type(owners.get(m['publisher'])) is int and owners[m['publisher']]==author,'Register the publisher in owners.json first')
    path=str(root/'plugin.toml')
    if git('ls-tree',base,'--',path):
        previous=tomllib.loads(git('show',base+':'+path).decode())
        require(version(m['version'])>version(previous['version']),'Increment the version')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--base')
    parser.add_argument('--author',type=int)
    parser.add_argument('--folder',type=Path)
    parser.add_argument('--package',type=Path)
    args=parser.parse_args()
    if args.base:
        require(re.fullmatch('[0-9a-f]{40}',args.base),'Invalid base revision')
        review(args.base,args.author)
    else:
        _,package=validate(args.folder or Path('templates/column-transform'),args.folder is None)
        if args.package:
            with args.package.open('xb') as output:
                output.write(package)
    print('Static checks passed. Runtime tests and human review are separate.')
