// LanguageDetector : sélection manuelle, puis extension, shebang, contenu. Sinon null (jamais de langage par défaut).
(root => {
  const EXT = { sh: "bash", bash: "bash", py: "python", c: "c", h: "c", cpp: "cpp", cc: "cpp", java: "java", js: "javascript", php: "php", html: "html", htm: "html", rb: "ruby", go: "go", rs: "rust", sql: "sql", cs: "csharp" };
  const SHEBANG = [[/^(ba|da|z)?sh$/, "bash"], [/^python[\d.]*$/, "python"], [/^node(js)?$/, "javascript"], [/^ruby$/, "ruby"], [/^php$/, "php"]];
  const CONTENT = [["php", /<\?php/], ["html", /^\s*<(!doctype|!--|[a-z][\w-]*[\s/>])/i],
    ["cpp", /#include\s*<(iostream|vector|string|algorithm|map)>|using namespace|std::|\bcout\b|\bcin\s*>>/], ["c", /#include\s*[<"]|\bprintf\s*\([^)]*\)\s*;/],
    ["csharp", /using System|Console\.Write/], ["java", /System\.out|public\s+(static\s+)?(final\s+)?(class|void)\b/],
    ["go", /^\s*package main|^\s*func\s+\w*\s*\(|:=/m], ["rust", /\bfn\s+\w+\s*\(|println!|\blet mut\b/],
    ["sql", /^\s*(select\s|create\s+table|insert\s+into|update\s+\w+\s+set|delete\s+from)/i],
    ["bash", /^\s*(fi|esac|done)\s*$|^\s*if \[|^\s*for \w+ in [^:\n]*;\s*do\b|^\s*(sudo|apt|chmod|mkdir|cd|ls|grep)\s|^\s*echo\b[^\n]*\$[\w{(]/m],
    ["ruby", /^\s*puts\b|^\s*end\s*$|\.each\s+do\b|^\s*require\s+['"]|attr_(accessor|reader)/m],
    ["python", /^\s*(def|class|if|for|while)\b.*:\s*$|^\s*(from\s+\S+\s+)?import\s+\w+\s*$|\bprint\s*\(|\binput\s*\(/m],
    ["javascript", /console\.|=>|\b(function|const|let|var)\s|document\./]];
  const detect_from_extension = name => EXT[(/\.([a-z0-9]+)$/i.exec(name || "") || [])[1]?.toLowerCase()] || null;
  const detect_from_shebang = code => {
    const m = /^#![ \t]*(\S+)(?:[ \t]+(?:-S[ \t]+)?(\S+))?/.exec(code || "");
    if (!m) return null;
    let exe = m[1].split("/").pop(); if (exe === "env") exe = m[2] || "";
    return (SHEBANG.find(([re]) => re.test(exe)) || [])[1] || null;
  };
  const detect_from_content = code => (CONTENT.find(([, re]) => re.test(code)) || [null])[0];
  const detect_language = (code, { manual = "", filename = "" } = {}) =>
    manual || detect_from_extension(filename) || detect_from_shebang(code) || (/^#!/.test(code) ? null : detect_from_content(code));
  const api = { detect_language, detect_from_shebang, detect_from_extension, detect_from_content };
  root.LanguageDetector = api;
  if (typeof module !== "undefined") module.exports = api;
})(typeof window === "undefined" ? globalThis : window);
