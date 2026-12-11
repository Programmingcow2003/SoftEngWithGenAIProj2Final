"""Run original CS5090 assertions with fixture-aware imports."""
import ast, builtins, sys, types, urllib.parse
from pydub.audio_segment import audioop as real_audioop
import test_functions as t
original_feature=t.feature

def feature_alias(f,names,value,*args,**kwargs):
    if names[0]=='gain_during_overlay': names=[*names,'gain_dB','gain_db']
    return original_feature(f,names,value,*args,**kwargs)

def import_adapter(name, code, real_audio=False):
    env,fix=t.make_env(name)
    if name=="overlay":
        env["audioop"]=real_audioop
        if real_audio:
            from pydub import AudioSegment
            from pydub.utils import db_to_float
            env.update(AudioSegment=AudioSegment,db_to_float=db_to_float)
    def lazy(func,*resultclasses):
        return lambda *a,**k:t.Promise(func(*a,**k))
    modules={}
    def module(path,**attrs):
        m=types.ModuleType(path);m.__dict__.update(attrs);modules[path]=m
        return m
    functional=module('django.utils.functional',Promise=env['Promise'],lazy=lazy)
    def force_str(value, encoding='utf-8', strings_only=False, errors='strict'):
        if isinstance(value,bytes):return value.decode(encoding,errors)
        return str(value)
    env.update(force_str=force_str,force_text=force_str)
    encoding=module('django.utils.encoding',force_bytes=env['force_bytes'],force_str=force_str,force_text=force_str)
    http=module('django.utils.http',quote=env['quote'])
    utils=module('django.utils',functional=functional,encoding=encoding,http=http)
    module('django',utils=utils)
    request=module('urllib.request',urlopen=env['urlopen'])
    parse=module('urllib.parse',quote=env['quote'],quote_plus=env['quote_plus'],urlsplit=urllib.parse.urlsplit,urlunsplit=urllib.parse.urlunsplit)
    module('urllib',request=request,parse=parse)
    if name=='count_frames':
        # Record subprocess.run as well as Popen. Fast mode still must use stream copying.
        def mock_run(cmd,*args,**kwargs):
            x=fix['ff'];x.calls.append((list(cmd),kwargs))
            return types.SimpleNamespace(returncode=0,stdout='36\n',stderr='')
        env['subprocess'].run=mock_run
        module('subprocess',**vars(env['subprocess']))
        module('tqdm',tqdm=env['tqdm'])
    if name=='rotate':
        transform=module('skimage.transform',SimilarityTransform=env['SimilarityTransform'],warp=env['warp'])
        module('skimage',transform=transform)
    if name=='overlay':modules['audioop']=real_audioop
    allowed={'sys','os','shutil','re','json','logging','numpy','math','heapq','io','struct','threading'}
    def imp(n,g=None,l=None,fromlist=(),level=0):
        if level: raise ImportError('Relative imports are not supported by the fixture adapter')
        if n in modules:return modules[n] if fromlist else modules[n.split('.')[0]]
        if n in allowed or n.startswith('numpy.'):return builtins.__import__(n,g,l,fromlist,level)
        raise ImportError('No fixture for import '+n)
    env['__builtins__']=dict(vars(builtins),__import__=imp)
    tree=ast.parse(t.extract_code(code))
    for node in tree.body:
        if not isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.Import,ast.ImportFrom,ast.ClassDef,ast.Assign,ast.AnnAssign)) and not (isinstance(node,ast.Expr) and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str)):
            raise ValueError('Unexpected top-level statement; supply function and dependencies only')
    exec(compile(tree,'<candidate>','exec'),env)
    f=env.get(name)
    if not callable(f): raise ValueError('Expected function '+name)
    return f,env,fix

t.load=import_adapter
t.feature=feature_alias
if __name__=='__main__':
    t.__file__=__file__
    sys.exit(t.main())
