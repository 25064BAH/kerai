from core import interactive
from execution import code_executor


def step(lang, source, stdin):
    return interactive.finish(lang, code_executor.execute(lang, interactive.instrument(lang, source), stdin))


def test_terminal_pas_a_pas():
    programs = {
        "cpp": '#include <iostream>\nusing namespace std;\nint main(){double x; cout<<"x ? "; cin>>x; cout<<x*2;}',
        "c": '#include <stdio.h>\nint main(){int x; printf("x ? "); scanf("%d",&x); printf("%d",x*2);}',
        "python": 'x=int(input("x ? "))\nprint(x*2)',
        "bash": 'echo -n "x ? "\nread x\necho $((x*2))',
    }
    for lang, source in programs.items():
        first = step(lang, source, "")
        assert first["waiting"] and first["output"] == "x ? ", (lang, first)
        second = step(lang, source, "4\n")
        assert not second["waiting"] and second["output"].strip() == "x ? 8", (lang, second)


def test_aucun_avertissement_ajoute():
    result = step("cpp", "#include <iostream>\nint main(){std::cout << 10;}", "")
    assert result["output"] == "10", result
    result = step("c", '#include <stdio.h>\nint main(){printf("10");}', "")
    assert result["output"] == "10", result
