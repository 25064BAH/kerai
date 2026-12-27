const assert = require("assert"), { detect_language: d } = require("../language_detector.js");
for (const s of ["/bin/bash", "/usr/bin/bash", "/usr/bin/env bash", "/bin/sh", "/usr/bin/env sh"]) assert.strictEqual(d(`#!${s}\n\necho "Bonjour";`), "bash");
const cases = { python: 'print("a")', c: '#include <stdio.h>', cpp: '#include <iostream>', java: 'public class A {}', javascript: 'console.log(1)', php: '<?php echo 1;', html: '<!doctype html>' };
for (const [k, v] of Object.entries(cases)) assert.strictEqual(d(v), k);
assert.strictEqual(d('echo "Bonjour";'), null);
assert.strictEqual(d('#!/bin/bash\necho 1', { manual: "python" }), "python");
assert.strictEqual(d('x', { filename: "a.sh" }), "bash");
console.log("détecteur : OK");
