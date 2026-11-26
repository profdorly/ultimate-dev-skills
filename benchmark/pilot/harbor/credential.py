#!/usr/bin/env python3
"""Store a dedicated benchmark key using the macOS Keychain API, never argv or logs."""
import ctypes
import getpass
import sys

SERVICE = b'ultimate-dev-skills-benchmark-openai'
ACCOUNT = b'pilot'


def library():
    if sys.platform != 'darwin':
        raise RuntimeError('This helper requires macOS Keychain.')
    return ctypes.CDLL('/System/Library/Frameworks/Security.framework/Security')


def read_key():
    sec = library()
    size = ctypes.c_uint32()
    value = ctypes.c_void_p()
    status = sec.SecKeychainFindGenericPassword(None, len(SERVICE), SERVICE,
        len(ACCOUNT), ACCOUNT, ctypes.byref(size), ctypes.byref(value), None)
    if status:
        raise RuntimeError(f'Keychain read failed (status {status}); no key printed.')
    try:
        return ctypes.string_at(value, size.value).decode()
    finally:
        sec.SecKeychainItemFreeContent(None, value)


def store_key():
    value = getpass.getpass('Paste the dedicated OpenAI project key (hidden): ').strip().encode()
    if not value.startswith(b'sk-') or len(value) < 20:
        raise RuntimeError('Unexpected key format; nothing stored.')
    sec = library()
    status = sec.SecKeychainAddGenericPassword(None, len(SERVICE), SERVICE,
        len(ACCOUNT), ACCOUNT, len(value), value, None)
    if status:
        raise RuntimeError(f'Keychain store failed (status {status}); nothing printed. An entry may already exist.')
    print('Dedicated benchmark key saved in macOS Keychain. No API call was made.')


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('store','check'):
        raise SystemExit('Usage: python3 credential.py store|check (there is no show-key command)')
    if sys.argv[1] == 'store':
        store_key()
    else:
        read_key()
        print('Keychain entry is readable; key not printed. No API call was made.')
