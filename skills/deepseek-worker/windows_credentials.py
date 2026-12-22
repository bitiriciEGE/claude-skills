"""Read the DeepSeek credential under the current Windows user account."""
import ctypes
from ctypes import wintypes


class Credential(ctypes.Structure):
    _fields_ = [
        ("flags", wintypes.DWORD),
        ("type", wintypes.DWORD),
        ("target", wintypes.LPWSTR),
        ("comment", wintypes.LPWSTR),
        ("written", wintypes.FILETIME),
        ("blob_size", wintypes.DWORD),
        ("blob", ctypes.c_void_p),
        ("persist", wintypes.DWORD),
        ("attribute_count", wintypes.DWORD),
        ("attributes", ctypes.c_void_p),
        ("alias", wintypes.LPWSTR),
        ("username", wintypes.LPWSTR),
    ]


def read_deepseek_key():
    advapi = ctypes.WinDLL("Advapi32.dll", use_last_error=True)
    pointer = ctypes.POINTER(Credential)
    read = advapi.CredReadW
    read.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(pointer)]
    read.restype = wintypes.BOOL
    free = advapi.CredFree
    free.argtypes = [ctypes.c_void_p]
    free.restype = None

    entry = pointer()
    if not read("AI-Hub/DeepSeek", 1, 0, ctypes.byref(entry)):
        return None
    try:
        stored = entry.contents
        if not stored.blob or not stored.blob_size:
            return None
        return ctypes.string_at(stored.blob, stored.blob_size).decode("utf-16-le").rstrip("\x00").strip()
    finally:
        free(entry)
