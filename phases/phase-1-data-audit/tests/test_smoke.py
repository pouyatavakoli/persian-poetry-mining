import json
import sqlite3
from pathlib import Path
from ganjoor_audit.modules.extract import extract_poem
from ganjoor_audit.modules.storage import connect_db, insert_rows

def test_extract_synthetic_poem(tmp_path):
    root=tmp_path/"repo"; (root/"poets"/"poet-a").mkdir(parents=True)
    poem={"Id":1,"CatId":2,"Title":"Test","FullUrl":"/poet-a/test",
          "Verses":[{"VOrder":1,"Position":"Right","Text":"به نام خدا","CoupletIndex":1}],
          "Sections":[],"LiteraryTags":[],"Tags":[]}
    path=root/"poets"/"poet-a"/"1.json"
    path.write_text(json.dumps(poem,ensure_ascii=False),encoding="utf-8")
    result=extract_poem(path,root,{"poet-a":{"Id":10,"Nickname":"Poet A"}})
    assert result is not None
    poem_row,verse_rows,*_=result
    assert poem_row["poet"]=="Poet A"
    assert poem_row["word_count_whitespace"]==3
    assert len(verse_rows)==1
