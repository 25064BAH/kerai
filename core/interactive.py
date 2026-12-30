"""Terminal pas à pas : le programme s'arrête quand il lit au-delà des saisies déjà tapées."""
import re

MARK = "\x06WAIT"
CPP = r'''#include <iostream>
#include <cstdio>
#include <cstdlib>
namespace { struct KeraiBuf : std::streambuf { std::streambuf* src;
 int_type stop(){ std::cout.flush(); std::fputs("\006WAIT", stdout); std::fflush(stdout); std::_Exit(0); }
 int_type underflow() override { int_type c = src->sgetc(); return c == traits_type::eof() ? stop() : c; }
 int_type uflow() override { int_type c = src->sbumpc(); return c == traits_type::eof() ? stop() : c; }
 KeraiBuf() : src(std::cin.rdbuf()) { std::cin.rdbuf(this); } } kerai_buf; }
'''
SCAN = r'''#include <stdio.h>
#include <stdlib.h>
__attribute__((unused)) static int kerai_read(int r){ if (r == EOF) { printf("\006WAIT"); fflush(stdout); exit(0); } return r; }
#define scanf(...) kerai_read(scanf(__VA_ARGS__))
'''
BASH = "read(){ builtin read \"$@\" || { printf '\\006WAIT'; exit 0; }; }\n"
# langages dont on sait détecter l'attente d'une saisie
LANGS = ("c", "cpp", "python", "java", "bash")


def instrument(lang: str, source: str) -> str:
    if lang == "cpp":
        return CPP + (SCAN if "scanf" in source else "") + '#line 1\n' + source
    if lang == "c":
        return SCAN + '#line 1\n' + source
    if lang == "bash":
        return BASH + source
    return source


def finish(lang: str, result: dict) -> dict:
    output, waiting = result.get("output", ""), False
    if MARK in output:
        output, waiting = output.split(MARK)[0], True
    elif lang == "python" and "EOFError" in output:
        output, waiting = output.split("Traceback (most recent call last)")[0], True
    elif lang == "java" and re.search(r"NoSuchElementException", output):
        output, waiting = output.split("Exception in thread")[0], True
    return {**result, "output": output, "ok": True if waiting else result.get("ok"), "waiting": waiting}
