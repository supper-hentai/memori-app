import os
import urllib3
import requests
from urllib3.util import request

# 修复 urllib3 的编码问题
original_make_headers = urllib3.util.request.make_headers

def patched_make_headers(keep_alive=None, accept_encoding=None, user_agent=None, basic_auth=None, proxy_basic_auth=None, disable_cache=None):
    headers = original_make_headers(keep_alive, accept_encoding, user_agent, basic_auth, proxy_basic_auth, disable_cache)
    # 修复 headers 编码问题
    new_headers = {}
    for key, value in headers.items():
        if isinstance(value, str):
            try:
                # 尝试使用 latin-1 编码，如果失败则使用 utf-8
                value.encode('latin-1')
            except UnicodeEncodeError:
                # 对于无法用 latin-1 编码的字符，使用 utf-8 并进行 URL 编码
                value = value.encode('utf-8').decode('latin-1', errors='replace')
            new_headers[key] = value
        else:
            new_headers[key] = value
    return new_headers

# 应用补丁
urllib3.util.request.make_headers = patched_make_headers

# 修复 requests 的编码问题
original_prepare_headers = requests.models.PreparedRequest.prepare_headers

def patched_prepare_headers(self, headers):
    original_prepare_headers(self, headers)
    # 修复请求头中的中文字符编码
    if self.headers:
        new_headers = {}
        for key, value in self.headers.items():
            if isinstance(value, str):
                try:
                    value.encode('latin-1')
                except UnicodeEncodeError:
                    # 对于包含中文字符的header值，进行编码处理
                    value = value.encode('utf-8').decode('latin-1', errors='replace')
                new_headers[key] = value
            else:
                new_headers[key] = value
        self.headers = new_headers

# 应用补丁
requests.models.PreparedRequest.prepare_headers = patched_prepare_headers

print("✅ 编码修复补丁已应用")