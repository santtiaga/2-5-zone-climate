#!/usr/bin/env python3
"""Join PBW mesh-uniform inputs to PBX defaults and the decoded effect GLSL."""
from __future__ import annotations
import argparse, hashlib, json, re, struct
from pathlib import Path
import decode_panel_material_chain as chain


def sha(b): return hashlib.sha256(b).hexdigest()
def ascii_names(b): return [x.decode('ascii') for x in re.findall(rb'[A-Za-z_][A-Za-z0-9_./-]{2,}', b or b'')]


def pbx_meshes(root):
    data=(root/'scene.pbx').read_bytes(); top=list(chain.pbfields(data)); root_node=chain.first(top,1)
    resource_table=chain.first(top,3); materials={}
    for n,w,raw in chain.pbfields(resource_table):
        if n==1 and w==2:
            fs=list(chain.pbfields(raw));name=chain.as_text(chain.first(fs,1));effect=chain.as_text(chain.first(fs,3))
            if name:materials[name]=effect
    meshes=[]
    def walk(node):
        for n,w,raw in chain.pbfields(node):
            if n==11 and w==2:
                af=list(chain.pbfields(raw)); mm=chain.first(af,1); mp=chain.first(list(chain.pbfields(mm)),1) if mm else None
                path=mp.decode(errors='replace') if mp else None; mat=chain.as_text(chain.first(af,3))
                defaults=[]
                for fn,fw,u in af:
                    if fn==4 and fw==2:
                        uf=list(chain.pbfields(u));un=chain.first(uf,1)
                        if un:defaults.append(un.decode(errors='replace'))
                if path:meshes.append({'path':path,'mesh':path.rsplit('|',1)[-1],'material':mat,'effect':materials.get(mat),'pbx_defaults':sorted(set(defaults))})
            if n==10 and w==2:walk(raw)
    walk(root_node)
    return meshes,sha(data)


def pbw_meshes(root, allowed_paths):
    data=(root/'widget.pbw').read_bytes(); top=list(chain.pbfields(data)); body=chain.first(top,1); result={}
    for n,w,obj in chain.pbfields(body):
        if n!=7 or w!=2:continue
        fs=list(chain.pbfields(obj)); idraw=chain.first(fs,1)
        m=re.search(rb'.(\|[A-Za-z0-9_./|-]+)',idraw or b'')
        if not m:continue
        path=m.group(1).decode()
        if path not in allowed_paths:continue
        bindings=[]
        for fn,fw,b in fs:
            if fn!=4 or fw!=2:continue
            bf=list(chain.pbfields(b)); inp=chain.first(bf,1);src=chain.first(bf,2)
            names=ascii_names(inp);sources=ascii_names(src)
            if names:
                bindings.append({'uniform':names[-1],'source_terms':sources})
        if path in result:raise ValueError(f'duplicate PBW mesh object {path}')
        result[path]=bindings
    return result,sha(data)


def pbw_connections(root):
    data=(root/"widget.pbw").read_bytes(); body=chain.first(list(chain.pbfields(data)),1); edges=[]
    for n,w,raw in chain.pbfields(body):
        if n!=5 or w!=2:continue
        fs=list(chain.pbfields(raw)); source=chain.first(fs,1); target=chain.first(fs,2)
        names=ascii_names(source); source_name=names[-1] if names else None
        target_index=None; inputs=[]
        try:
            wrapper=chain.first(list(chain.pbfields(target)),2)
            record=chain.first(list(chain.pbfields(wrapper)),5)
            for fn,fw,value in chain.pbfields(record):
                if fn==1 and fw==0:target_index=value
                elif fn==3 and fw==2:
                    terms=ascii_names(value)
                    if terms:inputs.append(terms[-1])
        except Exception:pass
        edges.append({"source_output":source_name,"target_index":target_index,"target_inputs":inputs})
    return edges


def effect_sources(root):
    data=(root/'effects.res').read_bytes();rtype,index_offset,toc=chain.res_header(data)
    names=chain.sidecar_map(root/'effects.res.ids',toc); by_hash={}
    for i,(toc_hash,off) in enumerate(toc):
        dh=data[off+27:off+43];stored=data[off+43:off+59]
        if stored!=toc_hash:raise ValueError(f'{root}: effect metadata hash mismatch at TOC {i}')
        by_hash[dh]=names[i]['name']
    count=struct.unpack_from('<I',data,index_offset)[0];p=index_offset+4;out={}
    for di in range(count):
        dh=data[p+4:p+20];raw,comp,off,rs=struct.unpack_from('<IIII',data,p+20)
        if dh not in by_hash:raise ValueError('orphan effect payload')
        header=rs-(comp if comp else raw)
        if comp:raise ValueError('compressed effect payload not expected')
        source=data[off+header:off+rs].decode('utf-8','replace')
        out[by_hash[dh]]=source;p+=36
    return out,sha(data)


def decode_delivery(root):
    meshes,scene_sha=pbx_meshes(root);pbw,pbw_sha=pbw_meshes(root,{m['path'] for m in meshes});effects,effects_sha=effect_sources(root);edges=pbw_connections(root)
    rows=[];errors=[]
    for m in meshes:
        if m['path'] not in pbw:errors.append(f"missing PBW mesh object: {m['mesh']}");continue
        if m['effect'] not in effects:errors.append(f"missing effect source: {m['effect']}");continue
        src=effects[m['effect']]
        declarations=re.findall(r'uniform\s+(?:(?:lowp|mediump|highp)\s+)?\w+\s+(\w+)\s*;',src)
        samplers=sorted(set(re.findall(r'uniform\s+sampler\w*\s+(\w+)\s*;',src)))
        uniforms=sorted(set(declarations)-set(samplers)); pbw_bindings=pbw[m['path']]
        pbw_names={x['uniform'] for x in pbw_bindings}; defaults=set(m['pbx_defaults'])
        engine={'u_MVPMatrix','u_resolution'}
        unresolved=[];unused=[];active=[];unused_material_inputs=[]
        for name in sorted(set(uniforms)-pbw_names-defaults-engine):
            decl_count=len(re.findall(r'uniform\s+(?:(?:lowp|mediump|highp)\s+)?\w+\s+'+re.escape(name)+r'\s*;',src))
            occ_count=len(re.findall(r'\b'+re.escape(name)+r'\b',src))
            item={'name':name,'declarations':decl_count,'occurrences':occ_count}
            if occ_count==decl_count:unused.append(item)
            else:active.append(item)
        if active:unresolved.extend(active)
        for name in sorted(pbw_names | (defaults-pbw_names)):
            decl_count=len(re.findall(r'uniform\s+(?:(?:lowp|mediump|highp)\s+)?\w+\s+'+re.escape(name)+r'\s*;',src))
            occ_count=len(re.findall(r'\b'+re.escape(name)+r'\b',src))
            if not decl_count or occ_count<=decl_count:unused_material_inputs.append(name)
        if unused_material_inputs:errors.append(f"{m['mesh']}: PBW/PBX material inputs not referenced by shader body: {unused_material_inputs}")
        extra=sorted(pbw_names-set(uniforms))
        if extra:errors.append(f"{m['mesh']}: PBW uniform names absent from effect declarations: {extra}")
        rows.append({'mesh':m['mesh'],'mesh_resource_path':m['path'],'material':m['material'],'effect':m['effect'],
            'shader_uniforms':uniforms,'shader_samplers':samplers,'pbw_bindings':pbw_bindings,
            'pbx_default_uniforms':m['pbx_defaults'],'pbw_overrides_pbx':sorted(pbw_names & defaults),
            'pbw_only':sorted(pbw_names-defaults),'pbx_only':sorted(defaults-pbw_names),
            'engine_uniforms':sorted(set(uniforms)&engine),'declaration_only_uniforms':unused, 'unused_material_inputs':unused_material_inputs,
            'active_unresolved_uniforms':unresolved})
    if len(meshes)!=7:errors.append(f'expected 7 PBX mesh attachments, found {len(meshes)}')
    if len(pbw)!=7:errors.append(f'expected 7 PBW mesh objects matched to PBX, found {len(pbw)}')
    return {'delivery':root.name,'mesh_count':len(meshes),'pbw_mesh_object_count':len(pbw),
        'pbw_uniform_binding_count':sum(len(x['pbw_bindings']) for x in rows),
        'source_hashes':{'scene.pbx':scene_sha,'widget.pbw':pbw_sha,'effects.res':effects_sha},
        'pbw_connections':edges,'meshes':rows,'errors':errors}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('deliveries',nargs='+',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    deliveries=[decode_delivery(x) for x in a.deliveries];errors=[f"{d['delivery']}: {e}" for d in deliveries for e in d['errors']]
    unresolved=[{'delivery':d['delivery'],'mesh':m['mesh'],'effect':m['effect'],'uniforms':m['active_unresolved_uniforms']} for d in deliveries for m in d['meshes'] if m['active_unresolved_uniforms']]
    result={'source_build':'RAMSES 27.0.140 / GitHash 30966','deliveries':deliveries,
      'summary':{'deliveries':len(deliveries),'meshes':sum(d['mesh_count'] for d in deliveries),
      'pbw_uniform_bindings':sum(d['pbw_uniform_binding_count'] for d in deliveries),
      'active_unresolved_uniforms':sum(len(x['uniforms']) for x in unresolved)},'active_unresolved':unresolved,'errors':errors}
    out=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
    if a.out:a.out.write_text(out,encoding='utf-8')
    print(out,end='')
    if errors:raise SystemExit(1)


if __name__=='__main__':main()
