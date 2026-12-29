#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""
options.py -- a script of The tscaly Book, not of the port: the appendix
"The Options" is made with it, from the port's own table of options.

  options.py list DECLS          every declared option, a line each: the table
                                 it is in, its name, its short name, its kind,
                                 and what else the table says of it
  options.py try DECLS           every declared option tried once: given to the
                                 compiler on the command line of a small
                                 compilation, and -- a compiler or a watch
                                 option -- written into a tsconfig.json; a line
                                 each with what the step answered
  options.py rows DECLS TRIED    the tables of the appendix, DocBook, a
                                 section for each group of options, from the
                                 table and from what `try` printed
  options.py shared DECLS        the options a build shares with a compilation,
                                 DocBook
  options.py keys DECLS          the keys of the options that take one of a
                                 fixed set, DocBook
  options.py codes DECLS TRIED   the messages of the codes `try` met, DocBook

DECLS is packages/tsbase/0.1.0/tsbase/TsOptionDecls.scaly; the texts of the
categories are read from DiagnosticMessages.scaly beside it. `try` runs
../lib/scenario.py and the tscaly_exec on the PATH, in the directory it is
started in, which must hold the directories plain/ and configured/.

Python 3, standard library only.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

KINDS = {1: "string", 2: "number", 3: "boolean", 4: "object", 5: "list", 6: "list or element", 7: "one of"}


def chain(text, name, quoted):
    """the answers of `function NAME(i: int)`: {index: value}"""
    m = re.search(r"\n    function " + re.escape(name) + r"\(i: int\)[^\n]*\n    \{\n(.*?)\n    \}\n", text, re.S)
    if not m:
        return {}
    if quoted:
        pairs = re.findall(r'if i = (\d+)\n\s+return "((?:[^"\\]|\\.)*)"', m.group(1))
        return {int(i): v for i, v in pairs}
    pairs = re.findall(r"if i = (\d+)\n\s+return (\S+)", m.group(1))
    return {int(i): v for i, v in pairs}


def array(text, name):
    m = re.search(r"define " + name + r": int\[\] \[(.*?)\]", text, re.S)
    return [int(n) for n in re.findall(r"-?\d+", m.group(1))]


def count(text, name):
    return int(re.search(r"function " + name + r"\(\) returns int\n\s+(\d+)", text).group(1))


def messages(path):
    """code -> text, of DiagnosticMessages.scaly"""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    start = text.index("function text_of_1(")
    return {int(c): t for c, t in re.findall(r'if code = (\d+)\n\s+return "((?:[^"\\]|\\.)*)"', text[start:])}


def read(decls):
    with open(decls, encoding="utf-8") as f:
        text = f.read()
    texts = messages(os.path.join(os.path.dirname(decls), "DiagnosticMessages.scaly"))
    options = []
    kinds = array(text, "TSOPTION_KIND")
    flags = array(text, "TSOPTION_FLAGS")
    elements = array(text, "TSOPTION_ELEMENT_KIND")
    names = chain(text, "name_of", True)
    shorts = chain(text, "short_name_of", True)
    config_only = chain(text, "is_tsconfig_only", False)
    simple = chain(text, "show_in_simplified_help_view", False)
    categories = chain(text, "category_of", False)
    keys = chain(text, "enum_keys_text", True)
    common = int(re.search(r"function is_common_with_build\(i: int\) returns bool\n\s+\(i >= 0\) and \(i < (\d+)\)", text).group(1))
    for i in range(len(kinds)):
        options.append({
            "table": "compiler", "index": i, "name": names[i], "short": shorts.get(i, ""),
            "kind": kinds[i], "element": elements[i], "keys": keys.get(i, ""),
            "path": bool(flags[i] & 1), "command": bool(flags[i] & 2), "config": i in config_only,
            "build": i < common, "simple": i in simple,
            "category": texts.get(int(categories.get(i, "0")), ""),
        })
    for table in ("watch", "build"):
        names = chain(text, table + "_name_of", True)
        shorts = chain(text, table + "_short_name_of", True)
        kinds = chain(text, table + "_kind_of", False)
        config_only = chain(text, table + "_is_tsconfig_only", False)
        simple = chain(text, table + "_show_in_simplified_help_view", False)
        categories = chain(text, table + "_category_of", False)
        possible = chain(text, table + "_help_possible_values", True)
        for i in range(count(text, table + "_count")):
            options.append({
                "table": table, "index": i, "name": names[i], "short": shorts.get(i, ""),
                "kind": int(kinds[i]), "element": 1 if int(kinds[i]) == 5 else 0, "keys": possible.get(i, ""),
                "path": False, "command": False, "config": i in config_only,
                "build": False, "simple": i in simple,
                "category": texts.get(int(categories.get(i, "0")), ""),
            })
    return options


def kind_text(o):
    if o["kind"] == 5:
        return "list of " + ("keys" if o["element"] == 7 else "objects" if o["element"] == 4 else "strings")
    return KINDS[o["kind"]]


def first_key(o):
    found = re.findall(r"[A-Za-z0-9.]+", o["keys"])
    return found[0] if found else "x"


def notes(o):
    said = []
    if o["short"]:
        said.append("-" + o["short"])
    if o["config"]:
        said.append("tsconfig only")
    if o["command"]:
        said.append("command line only")
    if o["path"]:
        said.append("a path")
    if o["build"]:
        said.append("also with --build")
    if o["simple"]:
        said.append("in the short help")
    return said


def listing(options):
    for o in options:
        line = "%-8s %-34s %-15s %s" % (o["table"], o["name"], kind_text(o), ", ".join(notes(o)))
        print(line.rstrip())
        if o["category"]:
            print("%-8s %-34s category: %s" % ("", "", o["category"]))


# ---- the trial ----

def value_of(o):
    """(the command line's words behind the option, the value in a tsconfig.json)"""
    kind = o["kind"]
    if kind == 3:
        return [], True
    if kind == 2:
        return ["1"], 1
    if kind == 7:
        return [first_key(o)], first_key(o)
    if kind == 5:
        if o["element"] == 4:
            return ["x"], [{}]
        one = first_key(o) if o["element"] == 7 else "x"
        return [one], [one]
    if kind == 4:
        return ["x"], {}
    if o["name"] == "locale":
        return ["en"], "en"
    return ["x"], "x"


def answer(arguments):
    """one step through ../lib/scenario.py run: what it answered, in a few words"""
    done = subprocess.run([sys.executable, os.path.join("..", "lib", "scenario.py"), "run", "--names"] + arguments,
                          capture_output=True)
    out = done.stdout.decode("utf-8", "replace")
    stop = re.search(r"^UNPORTED: (.*)$", out, re.M)
    if stop:
        return "UNPORTED " + stop.group(1)
    status = re.search(r"^exit status: (.*)$", out, re.M)
    if done.returncode != 0 or not status:
        return "NO ANSWER (the process ended with %d)" % done.returncode
    code = re.search(r"error (TS\d+)", out)
    if status.group(1) == "Success":
        return "Success" + (" with " + code.group(1) if code else "")
    return (code.group(1) if code else "?") + (", files written" if status.group(1).endswith("Generated") else "")


def trial(options):
    seen = set()
    for o in options:
        if (o["table"], o["name"]) in seen:
            continue
        seen.add((o["table"], o["name"]))
        words, value = value_of(o)
        if o["table"] == "compiler":
            command = answer(["plain", "hello.ts", "--" + o["name"]] + words)
            section = "compilerOptions"
            more = []
        elif o["table"] == "watch":
            command = answer(["configured", "--watch", "--" + o["name"]] + words)
            section = "watchOptions"
            more = ["--watch"]
        else:
            command = answer(["configured", "--build", "--" + o["name"]] + words)
            section = None
        if section is None:
            config = "-"
        else:
            with tempfile.TemporaryDirectory() as scratch:
                with open(os.path.join(scratch, "hello.ts"), "w") as f:
                    f.write('const greeting: string = "hello";\nconsole.log(greeting);\n')
                with open(os.path.join(scratch, "tsconfig.json"), "w") as f:
                    json.dump({section: {o["name"]: value}, "files": ["hello.ts"]}, f)
                config = answer([scratch] + more)
        print("%-8s %-34s %-12s command line: %s; tsconfig.json: %s" % (o["table"], o["name"], " ".join(words), command, config))
        sys.stdout.flush()


# ---- DocBook ----

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tried(path):
    found = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"(\S+)\s+(\S+)\s+(.*?)\s*command line: (.*); tsconfig\.json: (.*)$", line.rstrip("\n"))
            if m:
                found[(m.group(1), m.group(2))] = (m.group(3), m.group(4), m.group(5))
    return found


def cell(result):
    if result == "-":
        return "<entry>-</entry>"
    if result.startswith("UNPORTED "):
        return "<entry>stops: <literal>%s</literal></entry>" % esc(result[len("UNPORTED "):])
    if result == "Success":
        return "<entry>taken</entry>"
    if result.startswith("Success with "):
        return "<entry>taken, says <literal>%s</literal></entry>" % esc(result[len("Success with "):])
    if result.endswith(", files written"):
        return "<entry><literal>%s</literal>, emits</entry>" % esc(result[:-len(", files written")])
    return "<entry><literal>%s</literal></entry>" % esc(result)


def rows(options, results):
    groups = {}
    for o in options:
        key = (o["table"], o["category"] if o["table"] == "compiler" else "")
        groups.setdefault(key, []).append(o)
    for (table, category), members in groups.items():
        if table == "compiler":
            title = category or "Without a Group"
            slug = re.sub(r"[^a-z]+", "-", title.lower()).strip("-")
        else:
            title = "The Options of Watching" if table == "watch" else "The Options of a Build"
            slug = table
        level = "    " if table != "compiler" else "      "
        print('%s<section xml:id="user-options-%s">' % (level, slug))
        print("%s  <title>%s</title>" % (level, esc(title)))
        print("%s  <informaltable>" % level)
        print('%s    <tgroup cols="4">' % level)
        for width in ("10*", "5*", "5*", "5*"):
            print('%s      <colspec colwidth="%s"/>' % (level, width))
        print("%s      <thead>" % level)
        print("%s        <row>" % level)
        for head in ("Option", "Kind", "On the command line", "In <filename role=\"made\">tsconfig.json</filename>"):
            print("%s          <entry>%s</entry>" % (level, head))
        print("%s        </row>" % level)
        print("%s      </thead>" % level)
        print("%s      <tbody>" % level)
        done = set()
        for o in sorted(members, key=lambda o: o["name"].lower()):
            if o["name"] in done:
                continue
            done.add(o["name"])
            shorts = [m["short"] for m in members if m["name"] == o["name"] and m["short"]]
            name = "<option>--%s</option>" % o["name"]
            term = name + "".join(", <option>-%s</option>" % esc(s) for s in shorts)
            index = "<indexterm><primary><option>--%s</option> (option)</primary></indexterm>" % o["name"]
            kind = kind_text(o)
            if o["config"]:
                kind += ", <filename role=\"made\">tsconfig.json</filename> only"
            value, command, config = results.get((o["table"], o["name"]), ("", "not tried", "not tried"))
            print("%s        <row>" % level)
            print("%s          <entry>%s%s</entry>" % (level, index, term))
            print("%s          <entry>%s</entry>" % (level, kind))
            print("%s          %s" % (level, cell(command)))
            print("%s          %s" % (level, cell(config)))
            print("%s        </row>" % level)
        print("%s      </tbody>" % level)
        print("%s    </tgroup>" % level)
        print("%s  </informaltable>" % level)
        print("%s</section>" % level)


def shared(options):
    names = [o["name"] for o in options if o["table"] == "compiler" and o["build"]]
    seen = []
    for n in names:
        if n not in seen:
            seen.append(n)
    print("      " + ",\n      ".join("<option>--%s</option>" % n for n in seen) + ".")


def keys(options):
    for o in options:
        # (a list whose elements are strings has no keys: its help says "string")
        if not o["keys"] or o["kind"] not in (5, 7) or (o["kind"] == 5 and o["element"] != 7):
            continue
        found = re.findall(r"[A-Za-z0-9.-]+", o["keys"])
        print("      <varlistentry>")
        print("        <term><option>--%s</option></term>" % o["name"])
        print("        <listitem>")
        print("          <para>%s.</para>" % ", ".join("<literal>%s</literal>" % esc(k) for k in found))
        print("        </listitem>")
        print("      </varlistentry>")


def codes(decls, results):
    texts = messages(os.path.join(os.path.dirname(decls), "DiagnosticMessages.scaly"))
    found = set()
    for value, command, config in results.values():
        found.update(re.findall(r"TS(\d+)", command + " " + config))
    for code in sorted(found, key=int):
        print("      <varlistentry>")
        print("        <term><literal>TS%s</literal></term>" % code)
        print("        <listitem>")
        print("          <para>%s</para>" % esc(texts.get(int(code), "")))
        print("        </listitem>")
        print("      </varlistentry>")


def main():
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in ("list", "try", "rows", "keys", "codes", "shared"):
        sys.stderr.write(__doc__)
        sys.exit(2)
    options = read(args[1])
    if args[0] == "list":
        listing(options)
    elif args[0] == "try":
        trial(options)
    elif args[0] == "rows":
        rows(options, tried(args[2]))
    elif args[0] == "codes":
        codes(args[1], tried(args[2]))
    elif args[0] == "shared":
        shared(options)
    else:
        keys(options)


if __name__ == "__main__":
    main()
