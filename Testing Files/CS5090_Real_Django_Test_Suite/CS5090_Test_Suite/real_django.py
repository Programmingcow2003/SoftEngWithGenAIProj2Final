"""Real-library evaluation of the Django IRI maintenance task.
No fake Django objects or imports. Original R1–R4 assertions reused unchanged.
"""
import ast
from urllib.parse import quote
import test_functions as t
PIN = '5.2.20'

def preflight():
    import django
    from django.utils.encoding import force_bytes, force_str
    from django.utils.functional import Promise, lazy
    if django.get_version() != PIN:
        raise RuntimeError(f'Expected Django {PIN}; installed {django.get_version()}. Install requirements.txt.')
    obj = lazy(lambda: '/I ♥/', str)()
    assert isinstance(obj, Promise)
    assert force_bytes(obj) == b'/I \xe2\x99\xa5/'
    assert force_str(obj) == '/I ♥/'
    return django.get_version()

def load(code):
    from django.utils.encoding import force_bytes, force_str
    from django.utils.functional import Promise
    env = dict(__name__='candidate', quote=quote, force_bytes=force_bytes,
               force_str=force_str, Promise=Promise)
    tree = ast.parse(t.extract_code(code))
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Import,
                                 ast.ImportFrom, ast.ClassDef, ast.Assign, ast.AnnAssign)) and not (
                isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)):
            raise ValueError('Unexpected top-level statement')
    exec(compile(tree, '<candidate>', 'exec'), env)
    f = env['iri_to_uri']
    if not callable(f):
        raise TypeError('iri_to_uri is not callable')
    return f, env

def iri_lazy(f, env, fixtures):
    from django.utils.functional import Promise, lazy
    obj = lazy(lambda: '/I ♥/', str)()
    assert isinstance(obj, Promise)
    t.eq(f(obj), '/I%20%E2%99%A5/')

def evaluate(code):
    preflight()
    results = []
    for group, cases in t.CASES['iri_to_uri'].items():
        for case in ([iri_lazy] if group == 'CHANGE' else cases):
            try:
                f, env = load(code)
                case(f, env, {})
                status, detail = 'PASS', ''
            except Exception as exc:
                status, detail = 'FAIL', f'{type(exc).__name__}: {exc}'
            results.append(dict(requirement=group, test=case.__name__, result=status, detail=detail))
    return results
