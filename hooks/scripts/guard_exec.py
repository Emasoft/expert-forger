#!/usr/bin/env python3
"""PreToolUse guard for Bash: refuse to run anything that came from a forge corpus.

Corpus files are data written by strangers. Reading them is fine; running them is not. This is a seat belt
against a mistake or an injected instruction, not a sandbox: a program can still read a file and run it.
"""
import json
import os
import posixpath
import re
import shlex
import sys

UNTRUSTED = re.compile(r"(^|/)forge/[^/]+/sources(/|$)")
SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "fish"}
INTERPRETERS = SHELLS | {"python", "python3", "pypy3", "node", "deno", "bun", "perl", "ruby", "php", "osascript", "lua", "Rscript",
                         "source", ".", "swift", "tsx", "npx", "pwsh"}
WRAPPERS = {"sudo", "env", "nohup", "time", "exec", "command", "builtin", "nice", "xargs", "timeout", "caffeinate", "then", "do", "else", "!", "{", "("}
RUNNERS = {"npm", "yarn", "pnpm", "pip", "pip3", "uv", "make", "cargo", "docker", "gradle", "mvn", "go", "poetry", "bundle"}
TAKES_VALUE = {"-c", "-m", "-W", "-X", "-r", "--require", "--import", "-I", "-e", "-O", "-o", "--rcfile", "--init-file", "-n"}
SEPARATORS = {";", "&", "&&", "||", "|", "|&", "\n", ")", "("}


def deny(why):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "deny",
        "permissionDecisionReason": f"expert-forger guard: {why}. Corpus files are data: read them as text, never run them."}}))
    sys.exit(0)


def segments(command):
    """Yield (words, stdin source is a pipe) for each simple command."""
    lexer = shlex.shlex(command.replace("\\\n", " ").replace("\n", " ; "), posix=True, punctuation_chars="();<>|&")
    lexer.whitespace_split = True
    lexer.commenters = ""
    words, piped = [], False
    for token in lexer:
        if token in SEPARATORS or (token and set(token) <= set("();|&")):
            if words:
                yield words, piped
            words, piped = [], token in ("|", "|&")
        else:
            words.append(token)
    if words:
        yield words, piped


def check(command, cwd, in_forge, depth=0):
    """Deny when a corpus file is executed. `cwd` follows cd, so relative paths resolve as the shell would."""
    if depth > 4:
        return
    for inner in re.findall(r"\$\(([^()]+)\)|`([^`]+)`", command):
        check(inner[0] or inner[1], cwd, in_forge, depth + 1)

    def bad(word):
        path = word.split("=", 1)[-1] if word.startswith("-") else word
        return bool(UNTRUSTED.search(posixpath.normpath(posixpath.join(cwd, os.path.expanduser(path)))))

    feeds = False  # an earlier part of this pipeline carries downloaded or corpus text
    for words, piped in segments(command):
        if not piped:
            feeds = False
        while words and (words[0] in WRAPPERS or re.match(r"^[A-Za-z_]\w*=", words[0]) or (words[0].startswith("-") or words[0].isdigit())):
            words = words[1:]
        if not words:
            continue
        name, args = posixpath.basename(words[0]), words[1:]
        if name == "cd":
            target = next((a for a in args if not a.startswith("-")), "~")
            cwd = posixpath.normpath(posixpath.join(cwd, os.path.expanduser(target)))
            continue
        if "/" in words[0] and bad(words[0]):
            deny(f"'{words[0]}' is a corpus file")
        if name == "eval":
            check(" ".join(args), cwd, in_forge, depth + 1)
        if name == "chmod" and any("x" in a or re.fullmatch(r"[0-7]{3,4}", a) for a in args[:1]) and any(bad(a) for a in args[1:]):
            deny("this makes a corpus file executable")
        if name in RUNNERS and (UNTRUSTED.search(cwd) or any(bad(a) for a in args)):
            deny(f"{name} would run build or install code from the corpus")
        if name in INTERPRETERS or re.fullmatch(r"python3?\.\d+", name):
            script, i = None, 0
            while i < len(args):
                a = args[i]
                if a == "<":
                    if i + 1 < len(args) and bad(args[i + 1]):
                        deny(f"{name} would run '{args[i + 1]}'")
                    i += 2
                    continue
                if a.startswith("-") and len(a) > 1:
                    if bad(a) and "=" in a:
                        deny(f"{name} would load '{a}'")
                    if a in TAKES_VALUE or (name in SHELLS and re.fullmatch(r"-\w*c", a)):
                        value = args[i + 1] if i + 1 < len(args) else ""
                        if name in SHELLS and a.endswith("c"):
                            check(value, cwd, in_forge, depth + 1)
                            script = value
                        elif a in ("-c", "-m", "-e"):
                            script = value
                        elif bad(value) and a != "-W":
                            deny(f"{name} would load '{value}'")
                        i += 2
                        if script is not None:
                            break
                        continue
                    i += 1
                    continue
                script = a
                if a != "-" and bad(a):
                    deny(f"{name} would run '{a}'")
                break
            if piped and feeds and name in SHELLS and script in (None, "-"):
                deny("this pipes downloaded or corpus text into a shell")
        if any(bad(a) for a in args) or (in_forge and name in ("curl", "wget")):
            feeds = True


def main():
    try:
        data = json.load(sys.stdin)
        command = data["tool_input"]["command"]
        cwd = data.get("cwd") or os.getcwd()
    except (ValueError, KeyError, TypeError):
        return
    in_forge = os.path.isdir(os.path.join(cwd, "forge")) or bool(UNTRUSTED.search(cwd))
    if not in_forge and "forge/" not in command:
        return
    try:
        check(command, cwd, in_forge)
    except ValueError:
        # Quotes the lexer cannot balance: fall back to a plain search and err on the side of refusing.
        if re.search(r"\b(bash|sh|zsh|python3?|node|perl|ruby|source)\s[^|;&\n]*forge/[^/\s]+/sources/\S+", command):
            deny("this looks like running a corpus file")


if __name__ == "__main__":
    main()
