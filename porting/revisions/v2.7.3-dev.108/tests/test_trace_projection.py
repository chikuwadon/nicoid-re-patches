import importlib.util,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[4]
path=root/'porting/source-ownership/trace_projection.py'
spec=importlib.util.spec_from_file_location('trace_projection',path)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Test(unittest.TestCase):
    raw=b'public final class T {\n    public static int one(int a,int b){return a-b;}\n}\n'
    good={'name':'one','alias':'uniqueOne','declaration':'    public static int one(int a,int b){','arguments':['a','b']}
    def test_exact(self):
        v=m.derive(self.raw,[self.good])
        self.assertEqual(v,b'public final class T {\n    public static int uniqueOne(int a,int b){return a-b;}\n    public static int one(int a,int b){return uniqueOne(a,b);}\n}\n')
    def test_fail_closed(self):
        cases=[
            (self.raw,[{**self.good,'arguments':['b','a']}]),
            (self.raw,[{**self.good,'declaration':'    public static int missing(int a,int b){'}]),
            (self.raw.replace(b'public final class T',b'public final class uniqueOne'),[self.good]),
            (self.raw.replace(b'\n}\n',b'\n}'),[self.good]),
            (self.raw,[self.good,self.good]),
            (self.raw,[{**self.good,'alias':'not a java name'}])
        ]
        for raw,rows in cases:
            with self.subTest(rows=rows),self.assertRaises(ValueError):m.derive(raw,rows)
if __name__=='__main__':unittest.main()
