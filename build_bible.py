#!/usr/bin/env python3
import argparse,json,pathlib,urllib.request,concurrent.futures,hashlib
BOOKS='Genesis Exodus Leviticus Numbers Deuteronomy Joshua Judges Ruth 1Samuel 2Samuel 1Kings 2Kings 1Chronicles 2Chronicles Ezra Nehemiah Esther Job Psalms Proverbs Ecclesiastes SongofSolomon Isaiah Jeremiah Lamentations Ezekiel Daniel Hosea Joel Amos Obadiah Jonah Micah Nahum Habakkuk Zephaniah Haggai Zechariah Malachi Matthew Mark Luke John Acts Romans 1Corinthians 2Corinthians Galatians Ephesians Philippians Colossians 1Thessalonians 2Thessalonians 1Timothy 2Timothy Titus Philemon Hebrews James 1Peter 2Peter 1John 2John 3John Jude Revelation'.split()
COUNTS=[50,40,27,36,34,24,21,4,31,24,22,25,29,36,10,13,10,42,150,31,12,8,66,52,5,48,12,14,3,9,1,4,7,3,3,3,2,14,4,28,16,24,21,28,16,16,13,6,6,4,4,5,3,6,4,3,1,13,5,5,3,5,1,1,1,22]
BASE='https://raw.githubusercontent.com/bluesaurel/Korean-Bible-1961-KRV/main/data/'
def read_book(name,source_dir=None):
    if source_dir: raw=(source_dir/(name+'.json')).read_bytes()
    else:
        with urllib.request.urlopen(BASE+name+'.json',timeout=30) as response: raw=response.read(5000000)
    obj=json.loads(raw.decode('utf-8-sig')); assert obj['book']==name,name
    chapters=[]
    for i,c in enumerate(obj['chapters'],1):
        assert c['chapter']==i and c['verses'],(name,i)
        verses=[]
        for j,v in enumerate(c['verses'],1):
            assert v['verse']==j and isinstance(v['text'],str) and v['text'].strip(),(name,i,j)
            verses.append(v['text'])
        chapters.append(verses)
    assert len(chapters)==COUNTS[BOOKS.index(name)],name
    return {'name':name,'chapters':chapters}
def build(source_dir=None,out=pathlib.Path('dist')):
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool: data=list(pool.map(lambda name:read_book(name,source_dir),BOOKS))
    assert len(data)==66 and sum(len(b['chapters']) for b in data)==1189
    assert sum(len(c) for b in data for c in b['chapters'])==31102,'절 수 불일치'
    content=json.dumps(data,ensure_ascii=False,separators=(',',':')); safe=content.replace('<','\\u003c')
    html=pathlib.Path(__file__).with_name('index.html').read_text(); assert html.count('<!-- KRV_EMBED_SLOT -->')==1
    html=html.replace('<!-- KRV_EMBED_SLOT -->','<script type="application/json" id="krv-embedded">'+safe+'</script>')
    out.mkdir(parents=True,exist_ok=True); (out/'index.html').write_text(html); (out/'.nojekyll').touch()
    (out/'krv-validation.json').write_text(json.dumps({'source':BASE,'books':66,'chapters':1189,'verses':31102,'sha256':hashlib.sha256(content.encode()).hexdigest(),'validation':'structural only; not official text collation'},indent=2))
    print('PASS 66 books / 1189 chapters / 31102 verses')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--source-dir',type=pathlib.Path);ap.add_argument('--out',type=pathlib.Path,default=pathlib.Path('dist'));a=ap.parse_args();build(a.source_dir,a.out)
