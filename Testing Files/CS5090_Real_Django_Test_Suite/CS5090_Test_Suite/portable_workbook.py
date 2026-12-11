"""Small standalone XLSX exporter for the local runner (standard library only).
Stores model-supplied strings as literal inline strings, never formulas.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as E
import re
NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'
E.register_namespace('',NS);E.register_namespace('r',REL)
def tag(n):return '{'+NS+'}'+n
def sub(parent,n,**attr):return E.SubElement(parent,tag(n),attr)
def xml(root):
    ns=root.tag.split('}')[0][1:]
    E.register_namespace('',ns)
    try:return E.tostring(root,encoding='utf-8',xml_declaration=True)
    finally:E.register_namespace('',NS)
def col(i):
    s='';i+=1
    while i:i,r=divmod(i-1,26);s=chr(65+r)+s
    return s
def text(s):return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]','',str(s))[:32767]
def write_workbook(path,tables):
    path=Path(path);temp=path.with_suffix('.tmp.xlsx')
    book=E.Element(tag('workbook'));views=sub(book,'bookViews');sub(views,'workbookView',activeTab='0');sheets=sub(book,'sheets')
    relationships=E.Element('{'+PKG+'}Relationships');types=E.Element('{'+CT+'}Types')
    def rel(root,id,kind,target):E.SubElement(root,'{'+PKG+'}Relationship',Id=id,Type=REL+'/'+kind,Target=target)
    def override(part,kind):E.SubElement(types,'{'+CT+'}Override',PartName=part,ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.'+kind+'+xml')
    E.SubElement(types,'{'+CT+'}Default',Extension='rels',ContentType='application/vnd.openxmlformats-package.relationships+xml');E.SubElement(types,'{'+CT+'}Default',Extension='xml',ContentType='application/xml')
    override('/xl/workbook.xml','sheet.main');override('/xl/styles.xml','styles');rootrels=E.Element('{'+PKG+'}Relationships');rel(rootrels,'rId1','officeDocument','xl/workbook.xml')
    styles='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF23465F"/><bgColor indexed="64"/></patternFill></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFill="1" applyFont="1"/><xf numFmtId="10" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'''
    with ZipFile(temp,'w',ZIP_DEFLATED) as z:
        for i,(name,rows) in enumerate(tables.items(),1):
            rid=f'rId{i}';E.SubElement(sheets,tag('sheet'),{'name':name,'sheetId':str(i),'{'+REL+'}id':rid});rel(relationships,rid,'worksheet',f'worksheets/sheet{i}.xml');override(f'/xl/worksheets/sheet{i}.xml','worksheet')
            ws=E.Element(tag('worksheet'));views=sub(ws,'sheetViews');view=sub(views,'sheetView',workbookViewId='0');sub(view,'pane',ySplit='1',topLeftCell='A2',activePane='bottomLeft',state='frozen');cols=sub(ws,'cols')
            for j,h in enumerate(rows[0]):
                width=min(52,max(12,len(str(h))+3,max((len(str(r[j])) for r in rows[1:30] if j<len(r)),default=0)+2));sub(cols,'col',min=str(j+1),max=str(j+1),width=str(width),customWidth='1')
            data=sub(ws,'sheetData')
            for k,row in enumerate(rows,1):
                rr=sub(data,'row',r=str(k))
                for j,v in enumerate(row):
                    if v is None:continue
                    style='1' if k==1 else ('2' if rows[0][j] in ('Req rate','Change rate','Full rate') else '0');cell=sub(rr,'c',r=f'{col(j)}{k}',s=style)
                    if isinstance(v,(int,float)) and not isinstance(v,bool):sub(cell,'v').text=str(v)
                    else:
                        cell.set('t','inlineStr');s=sub(sub(cell,'is'),'t');s.set('{http://www.w3.org/XML/1998/namespace}space','preserve');s.text=text(v)
            sub(ws,'autoFilter',ref=f'A1:{col(len(rows[0])-1)}{len(rows)}');z.writestr(f'xl/worksheets/sheet{i}.xml',xml(ws))
        rel(relationships,f'rId{len(tables)+1}','styles','styles.xml');z.writestr('xl/styles.xml',styles);z.writestr('xl/workbook.xml',xml(book));z.writestr('xl/_rels/workbook.xml.rels',xml(relationships));z.writestr('_rels/.rels',xml(rootrels));z.writestr('[Content_Types].xml',xml(types))
    temp.replace(path)
