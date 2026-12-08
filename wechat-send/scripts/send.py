#!/usr/bin/env python3
"""Send one authorized WeChat message using a skill-local PushPlus config."""
import argparse
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request

CONFIG_PATH = Path(__file__).resolve().parent.parent / '.env.pushplus'
ENDPOINT = 'https://www.pushplus.plus/send'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--title', required=True)
    content = parser.add_mutually_exclusive_group(required=True)
    content.add_argument('--content')
    content.add_argument('--content-file', type=Path)
    args = parser.parse_args()
    cfg = {}
    if CONFIG_PATH.exists():
        for line in CONFIG_PATH.read_text(encoding='utf-8').splitlines():
            if line.strip() and not line.lstrip().startswith('#'):
                key, value = line.split('=', 1)
                cfg[key.strip()] = value.strip()
    token = os.environ.get('PUSHPLUS_TOKEN', cfg.get('PUSHPLUS_TOKEN', ''))
    if not token:
        parser.error('缺少 PUSHPLUS_TOKEN，请配置 skill 根目录 .env.pushplus 或环境变量')
    text = args.content_file.read_text(encoding='utf-8') if args.content_file else args.content
    if not text.strip():
        parser.error('正文不能为空')
    payload = {'token': token, 'title': args.title, 'content': text,
               'channel': 'wechat', 'template': 'txt'}
    request = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode('utf-8'),
                                     headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.load(response)
        if not isinstance(result, dict):
            raise ValueError('服务端返回非对象 JSON')
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        message = str(exc).replace(token, '[REDACTED]')
        print(json.dumps({'accepted': False, 'delivery': 'unknown', 'error': message,
                          'note': '未自动重试，请先确认是否收到消息'}, ensure_ascii=False))
        return 1
    accepted = result.get('code') == 200
    output = {'accepted': accepted, 'delivery': 'unconfirmed' if accepted else 'rejected',
              'code': result.get('code'), 'message': result.get('msg'),
              'message_id': result.get('data') if accepted else None}
    print(json.dumps(output, ensure_ascii=False).replace(token, '[REDACTED]'))
    return 0 if accepted else 1


if __name__ == '__main__':
    sys.exit(main())
