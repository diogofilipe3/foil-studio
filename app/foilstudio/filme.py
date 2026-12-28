# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Grava a animação: vídeo MP4 (H.264) com o codificador que já vem no Windows, ou GIF, escrito aqui."""
import ctypes
import os
import struct
import uuid
from ctypes import POINTER, byref, c_int32, c_int64, c_uint32, c_uint64, c_void_p, c_wchar_p

import numpy as np

from .idioma import _t


class FilmError(OSError):
    pass


def _guid(s):
    return (ctypes.c_ubyte * 16)(*uuid.UUID(s).bytes_le)


_MEDIA = "-0000-0010-8000-00aa00389b71"
VIDEO, H264, RGB32 = (_guid(x + _MEDIA) for x in ("73646976", "34363248", "00000016"))
MAJOR, SUB, RATE, LACE, SIZE, FPS, ASPECT, STRIDE = map(_guid, (
    "48eba18e-f8c9-4687-bf11-0a74c9f96a8f", "f7e34c9a-42e8-4714-b74b-cb29d72c35e5", "20332624-fb0d-4d9e-bd0d-cbf6786c102e",
    "e2724bb8-e676-4806-b4b2-a8d6efb44ccd", "1652c33d-d6b2-4012-b834-72030849a37d", "c459a2e8-3d2c-4e44-b132-fee5156c7bb0",
    "c6376a1e-8d0a-4027-be45-6d9a0ad39bb6", "644b4e48-1e02-4516-b0eb-c01ca9d49ac6"))


def _ok(hr):
    if hr < 0:
        raise FilmError(_t("O Windows não conseguiu criar o vídeo (erro {0}). Experimenta guardar como GIF.").format(f"0x{hr & 0xffffffff:08X}"))


def _call(o, i, *a, types=()):
    """Chama a função número i da interface COM o."""
    f = ctypes.cast(o, POINTER(POINTER(c_void_p)))[0][i]
    hr = ctypes.WINFUNCTYPE(c_int32, c_void_p, *types)(f)(o, *a)
    _ok(hr)


def _free(o):
    if o:
        ctypes.WINFUNCTYPE(c_uint32, c_void_p)(ctypes.cast(o, POINTER(POINTER(c_void_p)))[0][2])(o)


class Mp4:
    """with Mp4(caminho, largura, altura, imagens por segundo) as v: v.add(imagem BGRA (altura, largura, 4))"""

    def __init__(self, path, w, h, fps):
        self.w, self.h, self.fps, self.n, self.sw = w, h, fps, 0, c_void_p()
        try:
            self.mf, rw = ctypes.WinDLL("mfplat"), ctypes.WinDLL("mfreadwrite")
        except (OSError, AttributeError):
            raise FilmError(_t("Este Windows não traz o codificador de vídeo. Guarda como GIF."))
        _ok(self.mf.MFStartup(0x20070, 0))
        a, b = c_void_p(), c_void_p()
        try:
            rw.MFCreateSinkWriterFromURL.argtypes = [c_wchar_p, c_void_p, c_void_p, c_void_p]
            _ok(rw.MFCreateSinkWriterFromURL(path, None, None, byref(self.sw)))
            for t, sub in ((a, H264), (b, RGB32)):
                _ok(self.mf.MFCreateMediaType(byref(t)))
                g = lambda k, v, t=t: _call(t, 24, k, v, types=(c_void_p, c_void_p))
                u4 = lambda k, v, t=t: _call(t, 21, k, v, types=(c_void_p, c_uint32))
                u8 = lambda k, v, t=t: _call(t, 22, k, v, types=(c_void_p, c_uint64))
                g(MAJOR, VIDEO)
                g(SUB, sub)
                u4(LACE, 2)
                u8(SIZE, w << 32 | h)
                u8(FPS, int(round(fps * 1000)) << 32 | 1000)
                u8(ASPECT, 1 << 32 | 1)
                if sub is H264:
                    u4(RATE, int(max(4e6, .35 * w * h * fps)))
                else:
                    u4(STRIDE, 4 * w)                              # linhas de cima para baixo
            i = c_uint32()
            _call(self.sw, 3, a, byref(i), types=(c_void_p, c_void_p))
            _call(self.sw, 4, 0, b, None, types=(c_uint32, c_void_p, c_void_p))
            _call(self.sw, 5)
        except BaseException:
            self.close()
            raise
        finally:
            _free(a)
            _free(b)

    def add(self, bgra):
        d = np.ascontiguousarray(bgra, np.uint8)
        if d.shape != (self.h, self.w, 4):
            raise ValueError("tamanho")
        s, b, p = c_void_p(), c_void_p(), c_void_p()
        t0, t1 = (int(round(k * 1e7 / self.fps)) for k in (self.n, self.n + 1))
        try:
            _ok(self.mf.MFCreateMemoryBuffer(c_uint32(d.nbytes), byref(b)))
            _call(b, 3, byref(p), None, None, types=(c_void_p, c_void_p, c_void_p))
            ctypes.memmove(p, d.ctypes.data, d.nbytes)
            _call(b, 4)
            _call(b, 6, d.nbytes, types=(c_uint32,))
            _ok(self.mf.MFCreateSample(byref(s)))
            _call(s, 42, b, types=(c_void_p,))
            _call(s, 36, t0, types=(c_int64,))
            _call(s, 38, t1 - t0, types=(c_int64,))
            _call(self.sw, 6, 0, s, types=(c_uint32, c_void_p))
        finally:
            _free(s)
            _free(b)
        self.n += 1

    def close(self):
        if self.mf:
            _free(self.sw)
            self.mf.MFShutdown()
            self.sw = self.mf = None

    def __enter__(self):
        return self

    def __exit__(self, kind, *_):
        try:
            if kind is None:
                _call(self.sw, 11)
        finally:
            self.close()


def _lzw(px, bits=8):
    """Compressão do GIF: códigos de tamanho variável, do bit menos significativo para o mais."""
    clear, end = 1 << bits, (1 << bits) + 1
    out, acc, na, size, nxt, table = bytearray(), clear, bits + 1, bits + 1, end + 1, {}
    it = iter(px)
    cur = next(it)
    for c in it:
        k = cur << 8 | c
        q = table.get(k)
        if q is not None:
            cur = q
            continue
        acc |= cur << na
        na += size
        while na >= 8:
            out.append(acc & 255)
            acc >>= 8
            na -= 8
        if nxt < 4096:
            table[k] = nxt
            if nxt == 1 << size:
                size += 1
            nxt += 1
        else:
            acc |= clear << na
            na += size
            size, nxt, table = bits + 1, end + 1, {}
        cur = c
    acc |= cur << na
    na += size
    if nxt == 1 << size and size < 12:                             # quem lê acrescenta mais uma entrada antes do código do fim
        size += 1
    acc |= end << na
    na += size
    while na > 0:
        out.append(acc & 255)
        acc >>= 8
        na -= 8
    return bytes(out)


class Gif:
    """O mesmo uso do Mp4. A paleta sai das primeiras imagens; os pontos que não mudam ficam transparentes, para o ficheiro ser pequeno."""

    def __init__(self, path, w, h, fps, sample):
        self.w, self.h, self.last = w, h, None
        self.delay = max(2, int(round(100 / fps)))
        q = np.concatenate([self._code(s).ravel() for s in sample])
        n = np.bincount(q, minlength=32768)
        top = np.argsort(-n, kind="stable")[:255]
        five = lambda k: np.stack([k >> 10 & 31, k >> 5 & 31, k & 31], -1).astype(np.int32)
        pal = five(top)
        every = five(np.arange(32768))
        self.near = np.concatenate([((e[:, None] - pal) ** 2).sum(-1).argmin(1) for e in np.array_split(every, 32)]).astype(np.uint8)
        rgb = np.zeros((256, 3), np.uint8)
        rgb[:255] = (pal * 255 + 15) // 31
        self.f = open(path, "wb")
        self.f.write(b"GIF89a" + struct.pack("<HHBBB", w, h, 0xF7, 0, 0) + rgb.tobytes() + b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00")

    @staticmethod
    def _code(a):
        a = a.astype(np.int32)
        return a[..., 2] >> 3 << 10 | a[..., 1] >> 3 << 5 | a[..., 0] >> 3

    def add(self, bgra):
        k = self.near[self._code(bgra)]
        px = k if self.last is None else np.where(k == self.last, 255, k).astype(np.uint8)
        self.last = k
        d = _lzw(px.tobytes())
        self.f.write(b"\x21\xf9\x04" + struct.pack("<BHB", 0x05, self.delay, 255) + b"\x00" + b"\x2c" + struct.pack("<HHHHB", 0, 0, self.w, self.h, 0) + b"\x08"
                     + b"".join(bytes([len(d[i:i + 255])]) + d[i:i + 255] for i in range(0, len(d), 255)) + b"\x00")

    def __enter__(self):
        return self

    def __exit__(self, kind, *_):
        with self.f:
            if kind is None:
                self.f.write(b"\x3b")


def temp(path):
    """Nome provisório com a mesma terminação, que o Windows usa para saber o formato."""
    a, b = os.path.splitext(path)
    return a + ".tmp" + b
